from flask import Flask, g, send_from_directory
import mysql.connector
from config import DB_CONFIG, SECRET_KEY, UPLOAD_FOLDER
import os


def create_app():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    app = Flask(
        __name__,
        template_folder=os.path.join(BASE_DIR, "../frontend"),
        static_folder=os.path.join(BASE_DIR, "../frontend/assets"),
        static_url_path="/assets"
    )

    app.config['SECRET_KEY'] = SECRET_KEY
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

    # ✅ SERVE UPLOADED IMAGES
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory('uploads', filename)

    init_db(app)

    from routes.main import main_bp
    from routes.engagement import engagement_bp
    from routes.admin import admin_bp
    from routes.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(engagement_bp, url_prefix="/engagement")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(api_bp, url_prefix="/api")

    return app


# ---------------- DB CONNECTION ---------------- #
def init_db(app):

    def get_db():
        if 'db' not in g:
            g.db = mysql.connector.connect(**DB_CONFIG)
        return g.db

    def get_cursor(dictionary=True):
        db = get_db()
        return db.cursor(dictionary=dictionary)

    app.get_db = get_db
    app.get_cursor = get_cursor

    @app.teardown_appcontext
    def close_db(exception=None):
        db = g.pop('db', None)
        if db and db.is_connected():
            db.close()