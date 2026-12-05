# auth_controller.py
# AuthController dari class diagram. Aturan validasi di bawah ini sengaja
# disamain sama yang dipakai buat boundary value testing di Bab 2:
#   - username: 4-20 karakter, cuma huruf/angka/underscore
#   - password: 8-20 karakter
#   - OTP: 6 digit, berlaku 5 menit, sekali pakai

import re
import secrets
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash, check_password_hash

from models import get_connection
from otp_service import OTPService

USERNAME_MIN, USERNAME_MAX = 4, 20
PASSWORD_MIN, PASSWORD_MAX = 8, 20
SESSION_VALID_HOURS = 24


class AuthController:
    def __init__(self):
        self.otp_service = OTPService()

    def _validate_username(self, username):
        if not username:
            return "Username tidak boleh kosong"
        if not (USERNAME_MIN <= len(username) <= USERNAME_MAX):
            return f"Username harus {USERNAME_MIN}-{USERNAME_MAX} karakter"
        if not re.fullmatch(r"[a-zA-Z0-9_]+", username):
            return "Username hanya boleh huruf, angka, underscore"
        return None

    def _validate_password(self, password):
        if not password:
            return "Password tidak boleh kosong"
        if not (PASSWORD_MIN <= len(password) <= PASSWORD_MAX):
            return f"Password harus {PASSWORD_MIN}-{PASSWORD_MAX} karakter"
        return None

    def register(self, username, email, phone, password):
        err = self._validate_username(username)
        if err:
            return {"success": False, "message": err}

        err = self._validate_password(password)
        if err:
            return {"success": False, "message": err}

        if not email or "@" not in email:
            return {"success": False, "message": "Email tidak valid"}

        conn = get_connection()
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?", (username, email)
        ).fetchone()
        if existing:
            conn.close()
            return {"success": False, "message": "Username atau email sudah terdaftar"}

        password_hash = generate_password_hash(password)
        cur = conn.execute(
            "INSERT INTO users (username, email, phone, password_hash) VALUES (?, ?, ?, ?)",
            (username, email, phone, password_hash),
        )
        conn.commit()
        user_id = cur.lastrowid
        conn.close()

        # langsung generate OTP abis daftar, user tinggal verifikasi
        self.otp_service.generate_otp(user_id, purpose="register")
        return {"success": True, "message": "Registrasi berhasil, silakan verifikasi OTP", "user_id": user_id}

    def verify_registration_otp(self, user_id, code):
        result = self.otp_service.verify_otp(user_id, code, purpose="register")
        if result["success"]:
            conn = get_connection()
            conn.execute("UPDATE users SET is_verified = 1 WHERE id = ?", (user_id,))
            conn.commit()
            conn.close()
        return result

    def login(self, username_or_email, password):
        if not username_or_email or not password:
            return {"success": False, "message": "Username/email dan password wajib diisi"}

        conn = get_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?",
            (username_or_email, username_or_email),
        ).fetchone()

        # sengaja disatuin pesan errornya biar ga ketauan username ada atau nggak
        if user is None or not check_password_hash(user["password_hash"], password):
            conn.close()
            return {"success": False, "message": "Username/email atau password salah"}

        if not user["is_verified"]:
            conn.close()
            return {"success": False, "message": "Akun belum terverifikasi OTP"}

        token = secrets.token_hex(32)
        expires_at = (datetime.now() + timedelta(hours=SESSION_VALID_HOURS)).isoformat()
        conn.execute(
            "INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
            (token, user["id"], expires_at),
        )
        conn.commit()
        conn.close()
        return {"success": True, "message": "Login berhasil", "session_token": token}

    def logout(self, token):
        conn = get_connection()
        row = conn.execute("SELECT * FROM sessions WHERE token = ?", (token,)).fetchone()
        if row is None:
            conn.close()
            return {"success": False, "message": "Sesi tidak ditemukan / sudah logout"}
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        conn.close()
        return {"success": True, "message": "Logout berhasil"}

    def request_password_reset(self, email):
        conn = get_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()
        if user is None:
            return {"success": False, "message": "Email tidak terdaftar"}
        self.otp_service.generate_otp(user["id"], purpose="reset_password")
        return {"success": True, "message": "OTP reset password terkirim", "user_id": user["id"]}

    def reset_password(self, user_id, code, new_password):
        result = self.otp_service.verify_otp(user_id, code, purpose="reset_password")
        if not result["success"]:
            return result

        err = self._validate_password(new_password)
        if err:
            return {"success": False, "message": err}

        conn = get_connection()
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (generate_password_hash(new_password), user_id),
        )
        conn.commit()
        conn.close()
        return {"success": True, "message": "Password berhasil direset"}
