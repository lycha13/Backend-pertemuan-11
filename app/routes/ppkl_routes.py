from flask import Blueprint, request
from marshmallow import ValidationError
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import BadRequest

from app.repositories.ppkl_repo import LahanRepository
from app.schemas.agrimanage_schema import LahanSchema
from app.services.ppkl_services import LahanService
from app.utils.response_helper import error_response, fail_response, success_response

ppkl_bp = Blueprint(
    'ppkl_v1',
    __name__,
    url_prefix='/api/v1/lahans'
)

service = LahanService(LahanRepository())
lahan_create_schema = LahanSchema()
lahan_update_schema = LahanSchema(partial=True)


# READ semua data
@ppkl_bp.route('', methods=['GET'])
def get_lahans():
    try:
        data, code = service.fetch_all()
        return success_response(data={"lahans": data}, code=code)
    except SQLAlchemyError as e:
        return error_response(str(e))


# READ berdasarkan ID
@ppkl_bp.route('/<int:lahan_id>', methods=['GET'])
def get_lahan_by_id(lahan_id):
    try:
        data, code = service.get_lahan_by_id(lahan_id)

        if code != 200:
            return fail_response(data, code)

        return success_response(data={"lahan": data}, code=code)
    except SQLAlchemyError as e:
        return error_response(str(e))



# CREATE
@ppkl_bp.route('', methods=['POST'])
def create_lahan():
    if not request.is_json:
        return fail_response(
            {"content_type": "Header harus application/json"}, 400
        )

    try:
        raw_payload = request.get_json(silent=False)

    except BadRequest:
        return fail_response(
            {"json": "Sintaksis JSON rusak atau tidak valid"}, 400
        )

    if not isinstance(raw_payload, dict):
        return fail_response(
            {"json": "Body harus berupa objek JSON"}, 400
        )

    try:
        validated_data = lahan_create_schema.load(raw_payload)
        res, code = service.add_lahan(validated_data)

        if code == 400:
            return fail_response(res, code)

        return success_response(
            data={"lahan": res},
            message="Lahan berhasil disimpan",
            code=code
        )

    except ValidationError as err:
        return fail_response(err.messages, 422)

    except SQLAlchemyError as e:
        return error_response(str(e))

# UPDATE
@ppkl_bp.route('/<int:lahan_id>', methods=['PUT'])
def update_lahan(lahan_id):
    if not request.is_json:
        return fail_response(
            {"content_type": "Header harus application/json"}, 400
        )

    raw_payload = request.get_json(silent=True)
    if raw_payload is None:
        return fail_response(
            {"json": "Sintaksis JSON rusak atau kosong"}, 400
        )

    try:
        validated_data = lahan_update_schema.load(raw_payload)
        res, code = service.update_lahan(lahan_id, validated_data)

        if code != 200:
            return fail_response(res, code)

        return success_response(
            data={"lahan": res},
            message="Data lahan berhasil diperbarui",
            code=code
        )
    except ValidationError as err:
        return fail_response(err.messages, 422)
    except SQLAlchemyError as e:
        return error_response(str(e))


# DELETE
@ppkl_bp.route('/<int:lahan_id>', methods=['DELETE'])
def delete_lahan(lahan_id):
    try:
        res, code = service.delete_lahan(lahan_id)

        if code != 200:
            return fail_response(res, code)

        return success_response(data=res, message=res["message"], code=code)
    except SQLAlchemyError as e:
        return error_response(str(e))

# TEST SIMULASI ERROR 500
@ppkl_bp.route('/test-error-500', methods=['GET'])
def test_error_500():
    raise RuntimeError("Simulasi kesalahan internal server")