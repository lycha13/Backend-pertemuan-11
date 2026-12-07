
import os
from datetime import timedelta

class Config:
    # Konfigurasi MySQL
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:@localhost/db_backend_stikom'
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi MongoDB
    MONGO_URI = os.getenv(
        'MONGO_URI',
        'mongodb://localhost:27017/'
    )

    MONGO_DB_NAME = os.getenv(
        'MONGO_DB_NAME',
        'db_backend_stikom'
    )

    # Konfigurasi Keamanan JWT
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')

    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)
