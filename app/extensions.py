
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from pymongo import MongoClient

db = SQLAlchemy()
jwt = JWTManager()

mongo_client = None
mongo_db = None
login_logs = None


def init_mongo(app):
    global mongo_client, mongo_db, login_logs

    mongo_client = MongoClient(app.config['MONGO_URI'])
    mongo_db = mongo_client[app.config['MONGO_DB_NAME']]
    login_logs = mongo_db['pertemuan-11']

    # Memastikan koneksi MongoDB dapat diakses
    mongo_client.admin.command('ping')
    print("MongoDB berhasil terhubung!")
