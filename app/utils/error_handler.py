import logging
import os

from flask import jsonify
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):
    log_dir = os.path.abspath(
        os.path.join(app.root_path, '..', 'logs')
    )
    os.makedirs(log_dir, exist_ok=True)

    file_handler = logging.FileHandler(
        os.path.join(log_dir, 'app_error.log'),
        encoding='utf-8'
    )
    file_handler.setLevel(logging.ERROR)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    ))

    if not any(
        isinstance(handler, logging.FileHandler)
        and getattr(handler, 'baseFilename', None)
        == file_handler.baseFilename
        for handler in app.logger.handlers
    ):
        app.logger.addHandler(file_handler)

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "status": "fail",
            "code": 400,
            "message": "Permintaan tidak valid"
        }), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "status": "fail",
            "code": 404,
            "message": "Endpoint atau data tidak ditemukan"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "status": "fail",
            "code": 405,
            "message": "Metode HTTP tidak diizinkan"
        }), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.error(
            "Internal Server Error: %s",
            error,
            exc_info=True
        )
        return jsonify({
            "status": "error",
            "code": 500,
            "message": "Terjadi kesalahan internal server"
        }), 500
