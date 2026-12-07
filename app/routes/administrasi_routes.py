
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.repositories.administrasi_repo import AdministrasiRepository
from app.routes.auth_jwt_routes import role_required
from app.schemas.agrimanage_schema import AdministrasiSchema
from app.services.administrasi_services import AdministrasiService
from app.utils.response_helper import (
    error_response,
    fail_response,
    success_response
)

admin_bp = Blueprint(
    'admin_v1',
    __name__,
    url_prefix='/api/v1/administrasi'
)

service = AdministrasiService(AdministrasiRepository())
admin_create_schema = AdministrasiSchema()
admin_update_schema = AdministrasiSchema(partial=True)


# READ semua data
@admin_bp.route('', methods=['GET'])
@jwt_required()
@role_required('admin', 'user')
def get_admins():
    try:
        data, code = service.fetch_all()
        return success_response(data={"administrasi": data}, code=code)
    except SQLAlchemyError as e:
        return error_response(str(e))


# READ berdasarkan ID
@admin_bp.route('/<int:admin_id>', methods=['GET'])
@jwt_required()
@role_required('admin', 'user')
def get_admin_by_id(admin_id):
    try:
        data, code = service.get_admin_by_id(admin_id)

        if code != 200:
            return fail_response(data, code)

        return success_response(
            data={"administrasi": data},
            code=code
        )

    except SQLAlchemyError as e:
        return error_response(str(e))


# CREATE
@admin_bp.route('', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_admin():
    if not request.is_json:
        return fail_response(
            {"content_type": "Header harus application/json"}, 400
        )

    raw_payload = request.get_json(silent=True)

    if raw_payload is None or not isinstance(raw_payload, dict):
        return fail_response(
            {"json": "Sintaksis JSON rusak, kosong, atau bukan objek JSON"},
            400
        )

    try:
        validated_data = admin_create_schema.load(raw_payload)
        res, code = service.add_admin(validated_data)

        if code == 400:
            return fail_response(res, code)

        return success_response(
            data={"administrasi": res},
            message="Data administrasi disimpan",
            code=code
        )

    except ValidationError as err:
        return fail_response(err.messages, 422)

    except SQLAlchemyError as e:
        return error_response(str(e))


# UPDATE
@admin_bp.route('/<int:admin_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_admin(admin_id):
    if not request.is_json:
        return fail_response(
            {"content_type": "Header harus application/json"}, 400
        )

    raw_payload = request.get_json(silent=True)

    if raw_payload is None or not isinstance(raw_payload, dict):
        return fail_response(
            {"json": "Sintaksis JSON rusak, kosong, atau bukan objek JSON"},
            400
        )

    try:
        validated_data = admin_update_schema.load(raw_payload)
        res, code = service.update_admin(admin_id, validated_data)

        if code != 200:
            return fail_response(res, code)

        return success_response(
            data={"administrasi": res},
            message="Data administrasi berhasil diperbarui",
            code=code
        )

    except ValidationError as err:
        return fail_response(err.messages, 422)

    except SQLAlchemyError as e:
        return error_response(str(e))


# DELETE
@admin_bp.route('/<int:admin_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_admin(admin_id):
    try:
        res, code = service.delete_admin(admin_id)

        if code != 200:
            return fail_response(res, code)

        return success_response(
            data=res,
            message=res["message"],
            code=code
        )

    except SQLAlchemyError as e:
        return error_response(str(e))
