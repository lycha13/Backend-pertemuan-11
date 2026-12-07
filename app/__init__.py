
from flask import Flask, jsonify
from flask_cors import CORS

from app.config import Config
from app.extensions import db, jwt, init_mongo

# Models AgriManage
from app.models.administrasi_model import AdministrasiModel
from app.models.analisisdata_model import TanamanModel
from app.models.ppkl_model import LahanModel
from app.models.user_model import UserModel

# Routes AgriManage
from app.routes.administrasi_routes import admin_bp
from app.routes.analisisdata_routes import analisisdata_bp
from app.routes.ppkl_routes import ppkl_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.auth_jwt_routes import auth_bp

from app.utils.error_handler import register_error_handlers


def register_jwt_callbacks(jwt_manager):

    @jwt_manager.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token otorisasi diperlukan: {reason}"
        }), 401

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token JWT tidak valid: {reason}"
        }), 401

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": "Token JWT telah kedaluwarsa, silakan login ulang"
        }), 401


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)

    db.init_app(app)
    jwt.init_app(app)
    init_mongo(app)

    register_jwt_callbacks(jwt)

    app.register_blueprint(ppkl_bp)
    app.register_blueprint(analisisdata_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(mongo_bp)
    app.register_blueprint(auth_bp)

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app


