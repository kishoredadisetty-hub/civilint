from flask import Blueprint, jsonify, request, session
from app import db
from models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}
    required = ["name", "email", "phone", "password"]

    for field in required:
        if not str(data.get(field, "")).strip():
            return jsonify({"error": f"{field.replace('_', ' ').title()} is required"}), 400

    email = data["email"].strip().lower()
    phone = data["phone"].strip()

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email is already registered"}), 409
    if User.query.filter_by(phone=phone).first():
        return jsonify({"error": "Phone number is already registered"}), 409

    try:
        ward_id = int(data.get("ward_id", 1))
    except (TypeError, ValueError):
        return jsonify({"error": "Ward must be a valid number"}), 400

    if ward_id < 1 or ward_id > 10:
        return jsonify({"error": "Ward must be between 1 and 10"}), 400

    role = data.get("role", "citizen")
    if role not in ("citizen", "ward_admin", "super_admin"):
        role = "citizen"

    user = User(
        name=data["name"].strip(),
        email=email,
        phone=phone,
        role=role,
        ward_id=ward_id,
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Registration successful", "user": user.to_dict()}), 201


@auth_bp.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    session.clear()
    session["user_id"] = user.id
    session["user_role"] = user.role

    return jsonify({"message": "Login successful", "user": user.to_dict()}), 200


@auth_bp.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"})


@auth_bp.get("/api/me")
def me():
    user_id = session.get("user_id") or request.headers.get("X-User-Id")
    if not user_id:
        return jsonify({"error": "Not logged in"}), 401

    try:
        user = db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        user = None
    if not user:
        session.clear()
        return jsonify({"error": "User not found"}), 401

    return jsonify({"user": user.to_dict()})
