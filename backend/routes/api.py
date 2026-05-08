from flask import Blueprint, request, jsonify, current_app
import uuid
import os
import base64
import json

api_bp = Blueprint('api', __name__)


# ================= START SESSION (CRITICAL) ================= #
@api_bp.route("/start-session", methods=["POST"])
def start_session():
    conn = current_app.get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        session_token = str(uuid.uuid4())

        cursor.execute("""
            INSERT INTO user_sessions (session_token, status)
            VALUES (%s, 'started')
        """, (session_token,))

        conn.commit()

        return jsonify({
            "session_token": session_token
        })

    finally:
        cursor.close()


# ================= SUBMIT ================= #
@api_bp.route("/submit", methods=["POST"])
def submit():
    data = request.json

    conn = current_app.get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        session_token = data.get("session_token")

        # ---------------- GET SESSION ---------------- #
        cursor.execute(
            "SELECT id FROM user_sessions WHERE session_token=%s",
            (session_token,)
        )
        session = cursor.fetchone()

        if not session:
            return jsonify({"error": "Invalid session"}), 400

        session_id = session["id"]

        # ---------------- SUBMISSION ---------------- #
        cursor.execute("""
            INSERT INTO submissions (session_id, display_name)
            VALUES (%s, %s)
        """, (session_id, data.get("name")))

        submission_id = cursor.lastrowid

        # ---------------- ANSWERS ---------------- #
        for step, value in data.get("answers", {}).items():
            try:
                question_id = int(step)
            except:
                continue

            cursor.execute("""
                INSERT INTO answers (submission_id, question_id, answer_text)
                VALUES (%s, %s, %s)
            """, (submission_id, question_id, value))

        # ---------------- STORY ---------------- #
        cursor.execute("""
            INSERT INTO stories (submission_id, story_text)
            VALUES (%s, %s)
        """, (submission_id, data.get("story")))

        # ---------------- PHOTO ---------------- #
        image_data = data.get("image")

        if image_data and image_data.startswith("data:image"):
            try:
                BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                upload_folder = os.path.join(BASE_DIR, "uploads", "photos")

                os.makedirs(upload_folder, exist_ok=True)

                image_data = image_data.split(",")[1]
                file_bytes = base64.b64decode(image_data)

                filename = f"{uuid.uuid4()}.png"
                filepath = os.path.join(upload_folder, filename)

                with open(filepath, "wb") as f:
                    f.write(file_bytes)

                # SAVE RELATIVE PATH TO DB
                db_path = f"uploads/photos/{filename}"

                cursor.execute("""
                    INSERT INTO photos (submission_id, file_path)
                    VALUES (%s, %s)
                """, (submission_id, db_path))

            except Exception as e:
                print("IMAGE SAVE ERROR:", e)

        conn.commit()

        return jsonify({
            "status": "success",
            "submission_id": submission_id
        })

    except Exception as e:
        print("SUBMIT ERROR:", e)
        return jsonify({"error": "Submission failed"}), 500

    finally:
        cursor.close()


# ================= TRACK ================= #
@api_bp.route("/track", methods=["POST"])
def track():
    data = request.json

    conn = current_app.get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        session_token = data.get("session_token")
        event_type = data.get("event_type")
        page = data.get("page")
        event_data = data.get("event_data", {})

        session_id = None

        if session_token:
            cursor.execute(
                "SELECT id FROM user_sessions WHERE session_token = %s",
                (session_token,)
            )
            session = cursor.fetchone()

            if session:
                session_id = session["id"]

        cursor.execute("""
            INSERT INTO analytics_events (session_id, event_type, page, event_data)
            VALUES (%s, %s, %s, %s)
        """, (
            session_id,
            event_type,
            page,
            json.dumps(event_data)
        ))

        conn.commit()

        return jsonify({"status": "success"})

    except Exception as e:
        print("TRACK ERROR:", e)
        return jsonify({"status": "error"}), 200

    finally:
        cursor.close()


# ================= RESULT ================= #
@api_bp.route("/result/<session_token>", methods=["GET"])
def get_result(session_token):
    conn = current_app.get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT s.story_text, sub.display_name, p.file_path
            FROM user_sessions us
            JOIN submissions sub ON sub.session_id = us.id
            JOIN stories s ON s.submission_id = sub.id
            LEFT JOIN photos p ON p.submission_id = sub.id
            WHERE us.session_token = %s
            ORDER BY sub.id DESC
            LIMIT 1
        """, (session_token,))

        result = cursor.fetchone()

        if not result:
            return jsonify({"error": "Not found"}), 404

        return jsonify(result)

    finally:
        cursor.close()