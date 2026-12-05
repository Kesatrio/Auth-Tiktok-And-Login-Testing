# test_auth.py
# eksperimen testing buat Bab 2 -> hasilnya dibahas di Bab 3
# ada 3 jenis: black box, boundary value, sama path testing
#
# jalanin: python -m pytest test_auth.py -v

import pytest

from models import reset_db, get_connection
from auth_controller import AuthController


@pytest.fixture(autouse=True)
def fresh_db():
    reset_db()
    yield


@pytest.fixture
def auth():
    return AuthController()


# --- black box: username ---
@pytest.mark.parametrize("username,valid", [
    ("rio123", True),        # alfanumerik, 6 karakter -> valid
    ("ab", False),           # kurang dari 4 karakter
    ("", False),             # kosong
    ("rio kesatrio", False), # ada spasi
    ("rio@123", False),      # ada simbol
])
def test_black_box_username(auth, username, valid):
    hasil = auth.register(username=username, email="user1@mail.com", phone="0812", password="password123")
    assert hasil["success"] is valid


# --- black box: OTP ---
def test_otp_valid(auth):
    reg = auth.register(username="user_otp", email="otp@mail.com", phone="0812", password="password123")
    conn = get_connection()
    row = conn.execute("SELECT code FROM otp_codes WHERE user_id = ? ORDER BY id DESC LIMIT 1", (reg["user_id"],)).fetchone()
    conn.close()

    hasil = auth.verify_registration_otp(reg["user_id"], row["code"])
    assert hasil["success"] is True


def test_otp_salah(auth):
    reg = auth.register(username="user_otp2", email="otp2@mail.com", phone="0812", password="password123")
    hasil = auth.verify_registration_otp(reg["user_id"], "000000")
    assert hasil["success"] is False
    assert hasil["message"] == "OTP salah"


def test_otp_kosong(auth):
    reg = auth.register(username="user_otp3", email="otp3@mail.com", phone="0812", password="password123")
    hasil = auth.verify_registration_otp(reg["user_id"], "")
    assert hasil["success"] is False


# --- boundary value: panjang password (batas 8 - 20) ---
@pytest.mark.parametrize("password,valid", [
    ("a" * 7, False),   # di bawah batas min
    ("a" * 8, True),    # pas batas min
    ("a" * 20, True),   # pas batas max
    ("a" * 21, False),  # di atas batas max
])
def test_boundary_password(auth, password, valid):
    hasil = auth.register(
        username=f"user_{len(password)}",
        email=f"user{len(password)}@mail.com",
        phone="0812",
        password=password,
    )
    assert hasil["success"] is valid


# --- path testing: cabang if-else di login() ---
def test_login_salah(auth):
    hasil = auth.login("tidak_ada", "salahpassword")
    assert hasil["success"] is False
    assert hasil["message"] == "Username/email atau password salah"


def test_login_belum_verifikasi(auth):
    auth.register(username="belum_verif", email="belum@mail.com", phone="0812", password="password123")
    hasil = auth.login("belum_verif", "password123")
    assert hasil["success"] is False
    assert hasil["message"] == "Akun belum terverifikasi OTP"


def test_login_sukses(auth):
    reg = auth.register(username="sukses_login", email="sukses@mail.com", phone="0812", password="password123")
    conn = get_connection()
    row = conn.execute("SELECT code FROM otp_codes WHERE user_id = ? ORDER BY id DESC LIMIT 1", (reg["user_id"],)).fetchone()
    conn.close()
    auth.verify_registration_otp(reg["user_id"], row["code"])

    hasil = auth.login("sukses_login", "password123")
    assert hasil["success"] is True
    assert "session_token" in hasil
