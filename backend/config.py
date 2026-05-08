# backend/config.py

DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '0795438822',
    'database': 'kibao_db',
    'autocommit': True,
    'connection_timeout': 30
}

SECRET_KEY = 'your-secret-key'

UPLOAD_FOLDER = 'uploads'
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB