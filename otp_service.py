# otp_service.py
# OTPService dari class diagram. Ini mock ya, jadi OTP-nya cuma di-print
# ke terminal, bukan beneran dikirim SMS/email (itu di luar scope tugas)

import random
import string
from datetime import datetime, timedelta

from models import get_connection

OTP_LENGTH = 6
OTP_VALID_MINUTES = 5


class OTPService:

    def generate_otp(self, user_id, purpose="register"):
        code = "".join(random.choices(string.digits, k=OTP_LENGTH))
        expires_at = (datetime.now() + timedelta(minutes=OTP_VALID_MINUTES)).isoformat()

        conn = get_connection()
        conn.execute(
            "INSERT INTO otp_codes (user_id, code, purpose, expires_at) VALUES (?, ?, ?, ?)",
            (user_id, code, purpose, expires_at),
        )
        conn.commit()
        conn.close()

        print(f"[MOCK OTP] user_id={user_id} ({purpose}) -> {code}")
        return code

    def verify_otp(self, user_id, code, purpose="register"):
        if not code:
            return {"success": False, "message": "OTP kosong"}

        conn = get_connection()
        row = conn.execute(
            """SELECT * FROM otp_codes
               WHERE user_id = ? AND purpose = ? AND is_used = 0
               ORDER BY id DESC LIMIT 1""",
            (user_id, purpose),
        ).fetchone()

        if row is None:
            conn.close()
            return {"success": False, "message": "OTP tidak ditemukan, minta kode baru"}

        if datetime.fromisoformat(row["expires_at"]) < datetime.now():
            conn.close()
            return {"success": False, "message": "OTP kadaluarsa"}

        if row["code"] != code:
            conn.close()
            return {"success": False, "message": "OTP salah"}

        conn.execute("UPDATE otp_codes SET is_used = 1 WHERE id = ?", (row["id"],))
        conn.commit()
        conn.close()
        return {"success": True, "message": "OTP valid"}
