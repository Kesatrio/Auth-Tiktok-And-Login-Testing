# app.py
# entry point flask, tiap use case di Bab 2 dipetain jadi satu endpoint
#
# cara jalanin:
#   pip install -r requirements.txt
#   python app.py

from flask import Flask, request, jsonify

from models import init_db
from auth_controller import AuthController

app = Flask(__name__)
auth = AuthController()
init_db()


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(force=True) or {}
    result = auth.register(
        username=data.get("username"),
        email=data.get("email"),
        phone=data.get("phone"),
        password=data.get("password"),
    )
    return jsonify(result), (200 if result["success"] else 400)


@app.route("/verify-otp", methods=["POST"])
def verify_otp():
    data = request.get_json(force=True) or {}
    result = auth.verify_registration_otp(data.get("user_id"), data.get("code"))
    return jsonify(result), (200 if result["success"] else 400)


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(force=True) or {}
    result = auth.login(data.get("username_or_email"), data.get("password"))
    return jsonify(result), (200 if result["success"] else 401)


@app.route("/logout", methods=["POST"])
def logout():
    data = request.get_json(force=True) or {}
    result = auth.logout(data.get("token"))
    return jsonify(result), (200 if result["success"] else 400)


@app.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json(force=True) or {}
    result = auth.request_password_reset(data.get("email"))
    return jsonify(result), (200 if result["success"] else 400)


@app.route("/reset-password", methods=["POST"])
def reset_password():
    data = request.get_json(force=True) or {}
    result = auth.reset_password(data.get("user_id"), data.get("code"), data.get("new_password"))
    return jsonify(result), (200 if result["success"] else 400)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
