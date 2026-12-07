
from functools import wraps
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    get_jwt_identity,
    jwt_required,
)
from marshmallow import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app import extensions
from app.models.user_model import UserModel
from app.schemas.user_schema import UserLoginSchema, UserRegisterSchema


auth_bp = Blueprint(
    'auth_jwt',
    __name__,
    url_prefix='/api/v1/auth'
)

register_schema = UserRegisterSchema()
login_schema = UserLoginSchema()


# AUDIT LOG LOGIN KE MONGODB
def log_login_activity(username, status, message, user=None):
    try:
        if extensions.login_logs is None:
            raise RuntimeError("Koneksi MongoDB belum diinisialisasi")

        log_data = {
            "username": username,
            "status": status,
            "message": message,
            "ip_address": request.remote_addr,
            "created_at": datetime.now(timezone.utc)
        }

        if user:
            log_data["user_id"] = user.id
            log_data["role"] = user.role

        extensions.login_logs.insert_one(log_data)

        print("Audit log berhasil disimpan:", status)

    except Exception as err:
        print("Gagal menyimpan audit log:", err)


# ROLE-BASED ACCESS CONTROL
def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            user_role = claims.get("role")

            if user_role not in allowed_roles:
                return jsonify({
                    "status": "fail",
                    "code": 403,
                    "message": "Akses ditolak: hanya admin yang boleh melakukan tindakan ini"
                }), 403

            return fn(*args, **kwargs)

        return wrapper
    return decorator


# 1. REGISTER
@auth_bp.route('/register', methods=['POST'])
def register():
    raw_data = request.get_json(silent=True)

    if not raw_data:
        return jsonify({
            "status": "fail",
            "message": "Request body harus berformat JSON"
        }), 400

    try:
        valid_data = register_schema.load(raw_data)

    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "message": "Validasi gagal",
            "errors": err.messages
        }), 422

    existing_user = UserModel.query.filter(
        db.or_(
            UserModel.username == valid_data['username'],
            UserModel.email == valid_data['email']
        )
    ).first()

    if existing_user:
        return jsonify({
            "status": "fail",
            "message": "Username atau email sudah terdaftar"
        }), 409

    try:
        # Registrasi publik hanya mendapatkan role user
        new_user = UserModel(
            username=valid_data['username'],
            email=valid_data['email'],
            role='user'
        )

        new_user.set_password(valid_data['password'])

        db.session.add(new_user)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Registrasi akun berhasil",
            "data": new_user.to_dict()
        }), 201

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": "Gagal menyimpan akun ke database"
        }), 500


# 2. LOGIN
@auth_bp.route('/login', methods=['POST'])
def login():
    raw_data = request.get_json(silent=True)

    if not raw_data:
        return jsonify({
            "status": "fail",
            "message": "Request body harus berformat JSON"
        }), 400

    try:
        valid_data = login_schema.load(raw_data)

    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "message": "Validasi login gagal",
            "errors": err.messages
        }), 422

    user = UserModel.query.filter_by(
        username=valid_data['username']
    ).first()

    # LOGIN GAGAL
    if not user or not user.check_password(valid_data['password']):
        log_login_activity(
            username=valid_data['username'],
            status="failed",
            message="Kredensial username atau password salah"
        )

        return jsonify({
            "status": "fail",
            "message": "Kredensial username atau password salah"
        }), 401

    # KLAIM TAMBAHAN JWT
    additional_claims = {
        "username": user.username,
        "role": user.role
    }

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims
    )

    # LOGIN BERHASIL
    log_login_activity(
        username=user.username,
        status="success",
        message="Login berhasil",
        user=user
    )

    return jsonify({
        "status": "success",
        "message": "Login berhasil",
        "access_token": access_token,
        "token_type": "Bearer",
        "user": user.to_dict()
    }), 200


# 3. PROFILE
@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def user_profile():
    user_id = get_jwt_identity()
    claims = get_jwt()

    return jsonify({
        "status": "success",
        "data": {
            "user_id": user_id,
            "username": claims.get("username"),
            "role": claims.get("role")
        }
    }), 200


# 4. ADMIN ONLY
@auth_bp.route('/admin-only', methods=['GET'])
@jwt_required()
@role_required('admin')
def admin_dashboard():
    return jsonify({
        "status": "success",
        "message": "Selamat datang di Panel Kontrol Administrator"
    }), 200
