# Implementasi Fitur Autentikasi & Registrasi User (mirip TikTok)

Implementasi untuk UAS RPL - Desain dan Testing Fitur Autentikasi dan
Registrasi User. Kode ini **mock/dummy** hasil rancangan sendiri
berdasarkan observasi fitur dari sisi user, **bukan** source code atau
database asli TikTok.

## Struktur Project

```
tiktok_auth/
├── app.py              # Entry point Flask, mapping endpoint <-> use case
├── auth_controller.py  # Class AuthController (logic utama)
├── otp_service.py      # Class OTPService (mock pengiriman & verifikasi OTP)
├── models.py           # Setup database SQLite (users, otp_codes, sessions)
├── test_auth.py        # Eksperimen testing: black box, boundary value, path testing
└── requirements.txt
```

## Mapping ke Class Diagram (Bab 2)

| Class di diagram | Implementasi                |
|---|---|
| `User`            | tabel `users` di `models.py` |
| `AuthController`  | `auth_controller.py`         |
| `OTPService`      | `otp_service.py`             |
| `Session`         | tabel `sessions` di `models.py` |

## Mapping Use Case -> Endpoint

| Use Case         | Endpoint             | Method |
|---|---|---|
| Register          | `/register`           | POST |
| Verifikasi OTP    | `/verify-otp`         | POST |
| Login             | `/login`              | POST |
| Logout            | `/logout`             | POST |
| Lupa Password     | `/forgot-password`    | POST |
| Reset Password    | `/reset-password`     | POST |

## Aturan Validasi (dipakai juga sebagai acuan Boundary Value Testing)

- **Username**: 4-20 karakter, hanya huruf/angka/underscore
- **Password**: 8-20 karakter
- **OTP**: 6 digit angka, berlaku 5 menit, sekali pakai

## Cara Menjalankan

```bash
pip install -r requirements.txt

# Jalankan server
python app.py

# Di terminal lain, contoh test manual pakai curl:
curl -X POST http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"rio123","email":"rio@mail.com","phone":"0812","password":"password123"}'
```

Karena OTP mock (tidak benar-benar kirim SMS/email), kode OTP akan
muncul di terminal tempat `python app.py` berjalan, formatnya:
`[MOCK OTP] user_id=1 purpose=register kode=483920`

## Menjalankan Eksperimen Testing (untuk Bab 3)

```bash
python -m pytest test_auth.py -v
```

Output pytest berisi daftar test case black box (username & OTP),
boundary value (panjang password 7/8/20/21 karakter), dan path testing
(3 jalur cabang if-else pada fungsi `login()`) — tinggal ambil
screenshot hasilnya untuk dilampirkan/dibahas di laporan Bab 3.

## Catatan

Ini implementasi dummy untuk tugas kuliah. Nggak ada data, kredensial,
atau skema database asli TikTok yang dipakai — semua hasil rancangan
sendiri dari pengamatan fitur di sisi user.
