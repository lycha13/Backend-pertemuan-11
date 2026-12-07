import datetime

from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request
from marshmallow import ValidationError
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.config import Config
from app.schemas.agrimanage_schema import MongoLogSchema

mongo_bp = Blueprint(
    'mongo_logs',
    __name__,
    url_prefix='/api/v1/logs'
)

client = MongoClient(
    Config.MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client[Config.MONGO_DB_NAME]
log_collection = db['pertemuan-9']

log_create_schema = MongoLogSchema()
log_update_schema = MongoLogSchema(partial=True)


@mongo_bp.route('', methods=['GET'])
def get_all_logs():
    try:
        logs = list(
            log_collection.find()
            .sort("timestamp", -1)
            .limit(20)
        )

        for log in logs:
            log['_id'] = str(log['_id'])

        return jsonify({
            "status": "success",
            "total": len(logs),
            "data": logs
        }), 200

    except PyMongoError as e:
        return jsonify({
            "status": "error",
            "message": f"Gagal mengakses MongoDB: {e!s}"
        }), 500


@mongo_bp.route('/<string:log_id>', methods=['GET'])
def get_log_by_id(log_id):
    try:
        log = log_collection.find_one({
            "_id": ObjectId(log_id)
        })

        if not log:
            return jsonify({
                "status": "fail",
                "message": "Dokumen log tidak ditemukan"
            }), 404

        log['_id'] = str(log['_id'])

        return jsonify({
            "status": "success",
            "data": log
        }), 200

    except InvalidId:
        return jsonify({
            "status": "fail",
            "message": "Format ObjectId tidak valid (harus 24 karakter hex)"
        }), 400

    except PyMongoError as e:
        return jsonify({
            "status": "error",
            "message": f"Gagal mengakses MongoDB: {e!s}"
        }), 500


@mongo_bp.route('', methods=['POST'])
def create_log():
    if not request.is_json:
        return jsonify({
            "status": "fail",
            "message": "Header Content-Type wajib application/json"
        }), 400

    raw_data = request.get_json(silent=True)
    if raw_data is None:
        return jsonify({
            "status": "fail",
            "message": "Sintaksis JSON pada request body rusak atau kosong"
        }), 400

    try:
        data = log_create_schema.load(raw_data)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "message": "Validasi data log gagal",
            "errors": err.messages
        }), 422

    log_document = {
        "user_id": data["user_id"],
        "action": data["action"],
        "metadata": raw_data.get("metadata", {}) if isinstance(raw_data, dict) else {},
        "timestamp": datetime.datetime.now(
            datetime.UTC
        ).isoformat()
    }

    try:
        result = log_collection.insert_one(log_document)

        log_document['_id'] = str(result.inserted_id)

        return jsonify({
            "status": "success",
            "message": "Log aktivitas tersimpan",
            "data": log_document
        }), 201

    except PyMongoError as e:
        return jsonify({
            "status": "error",
            "message": f"Gagal menyimpan dokumen: {e!s}"
        }), 500


# 4. UPDATE: Memperbarui field tertentu menggunakan operator $set
@mongo_bp.route('/<string:log_id>', methods=['PUT'])
def update_log(log_id):
    if not request.is_json:
        return jsonify({
            "status": "fail",
            "message": "Header Content-Type wajib application/json"
        }), 400

    raw_data = request.get_json(silent=True)
    if raw_data is None:
        return jsonify({
            "status": "fail",
            "message": "Sintaksis JSON pada request body rusak atau kosong"
        }), 400

    try:
        validated = log_update_schema.load(raw_data)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "message": "Validasi pembaruan log gagal",
            "errors": err.messages
        }), 422

    update_fields = {}

    if "user_id" in validated:
        update_fields["user_id"] = validated["user_id"]

    if "action" in validated:
        update_fields["action"] = validated["action"]

    if not update_fields:
        return jsonify({
            "status": "fail",
            "message": "Tidak ada field valid untuk diperbarui"
        }), 400

    update_fields["updated_at"] = datetime.datetime.now(
        datetime.UTC
    ).isoformat()

    try:
        res = log_collection.update_one(
            {"_id": ObjectId(log_id)},
            {"$set": update_fields}
        )

        if res.matched_count == 0:
            return jsonify({
                "status": "fail",
                "message": "Dokumen log tidak ditemukan"
            }), 404

        return jsonify({
            "status": "success",
            "message": "Dokumen log berhasil diperbarui"
        }), 200

    except InvalidId:
        return jsonify({
            "status": "fail",
            "message": "Format ObjectId tidak valid"
        }), 400

    except PyMongoError as e:
        return jsonify({
            "status": "error",
            "message": f"Gagal memperbarui dokumen: {e!s}"
        }), 500


# 5. DELETE: Menghapus dokumen berdasarkan ObjectId
@mongo_bp.route('/<string:log_id>', methods=['DELETE'])
def delete_log(log_id):
    try:
        res = log_collection.delete_one({
            "_id": ObjectId(log_id)
        })

        if res.deleted_count == 0:
            return jsonify({
                "status": "fail",
                "message": "Dokumen log tidak ditemukan"
            }), 404

        return jsonify({
            "status": "success",
            "message": "Dokumen log berhasil dihapus"
        }), 200

    except InvalidId:
        return jsonify({
            "status": "fail",
            "message": "Format ObjectId tidak valid"
        }), 400

    except PyMongoError as e:
        return jsonify({
            "status": "error",
            "message": f"Gagal menghapus dokumen: {e!s}"
        }), 500