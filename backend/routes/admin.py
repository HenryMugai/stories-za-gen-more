from flask import Blueprint, render_template, request, redirect, session, current_app
from werkzeug.security import check_password_hash

admin_bp = Blueprint('admin', __name__, url_prefix="/admin")


# ================= LOGIN ================= #
@admin_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        cursor = current_app.get_cursor()

        cursor.execute("""
            SELECT * FROM admin_users
            WHERE email = %s AND is_active = TRUE
        """, (email,))

        admin = cursor.fetchone()

        if admin and check_password_hash(admin["password_hash"], password):
            session["admin_id"] = admin["id"]
            session["admin_name"] = admin["username"]

            return redirect("/admin")

        return render_template("admin/login.html", error="Invalid credentials")

    return render_template("admin/login.html")


# ================= LOGOUT ================= #
@admin_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/admin/login")


# ================= AUTH CHECK ================= #
def is_logged_in():
    return "admin_id" in session


# ================= DASHBOARD ================= #
@admin_bp.route("/")
def dashboard():

    if "admin_id" not in session:
        return redirect("/admin/login")

    cursor = current_app.get_cursor()

    # TOTAL SESSIONS
    cursor.execute("SELECT COUNT(*) as total FROM user_sessions")
    sessions = cursor.fetchone()["total"]

    # TOTAL SUBMISSIONS
    cursor.execute("SELECT COUNT(*) as total FROM submissions")
    submissions = cursor.fetchone()["total"]

    # TOTAL PHOTOS
    cursor.execute("SELECT COUNT(*) as total FROM photos")
    photos = cursor.fetchone()["total"]

    # CONVERSION RATE
    conversion = 0
    if sessions > 0:
        conversion = round((submissions / sessions) * 100, 1)

    # RECENT SUBMISSIONS
    cursor.execute("""
        SELECT s.story_text, sub.display_name, p.file_path
        FROM submissions sub
        JOIN stories s ON s.submission_id = sub.id
        LEFT JOIN photos p ON p.submission_id = sub.id
        ORDER BY sub.id DESC
        LIMIT 6
    """)

    recent = cursor.fetchall()

    return render_template(
        "admin/index.html",
        sessions=sessions,
        submissions=submissions,
        photos=photos,
        conversion=conversion,
        recent=recent
    )




# ================= SUBMISSIONS PAGE ================= #
@admin_bp.route("/submissions")
def submissions():

    if "admin_id" not in session:
        return redirect("/admin/login")

    cursor = current_app.get_cursor()

    cursor.execute("""
        SELECT 
            sub.id,
            sub.display_name,
            s.story_text,
            p.file_path,
            sub.created_at
        FROM submissions sub
        JOIN stories s ON s.submission_id = sub.id
        LEFT JOIN photos p ON p.submission_id = sub.id
        ORDER BY sub.id DESC
    """)

    data = cursor.fetchall()

    return render_template("admin/submissions.html", submissions=data)



@admin_bp.route("/delete-submission/<int:id>", methods=["POST"])
def delete_submission(id):

    if "admin_id" not in session:
        return redirect("/admin/login")

    cursor = current_app.get_cursor()
    conn = current_app.get_db()

    try:
        # DELETE PHOTO FILE
        cursor.execute("SELECT file_path FROM photos WHERE submission_id=%s", (id,))
        photo = cursor.fetchone()

        if photo and photo["file_path"]:
            import os
            if os.path.exists(photo["file_path"]):
                os.remove(photo["file_path"])

        # DELETE CASCADE (DB handles relations)
        cursor.execute("DELETE FROM submissions WHERE id=%s", (id,))
        conn.commit()

    except Exception as e:
        print("DELETE ERROR:", e)

    return redirect("/admin/submissions")



# ================= ANALYTICS PAGE ================= #
@admin_bp.route("/analytics")
def analytics():

    if "admin_id" not in session:
        return redirect("/admin/login")

    cursor = current_app.get_cursor()

    # ================= KPI ================= #

    # Total Sessions
    cursor.execute("SELECT COUNT(*) as total FROM user_sessions")
    sessions = cursor.fetchone()["total"] or 0

    # Completed submissions
    cursor.execute("SELECT COUNT(*) as total FROM submissions")
    submissions = cursor.fetchone()["total"] or 0

    # Conversion
    conversion = round((submissions / sessions) * 100, 1) if sessions > 0 else 0

    # Total events
    cursor.execute("SELECT COUNT(*) as total FROM analytics_events")
    events = cursor.fetchone()["total"] or 0


    # ================= STEP DATA ================= #

    # Step 1: All sessions
    step1 = sessions

    # Step 2: Started (any interaction)
    cursor.execute("""
        SELECT COUNT(DISTINCT session_id) as total
        FROM analytics_events
        WHERE session_id IS NOT NULL
    """)
    step2 = cursor.fetchone()["total"] or 0

    # Step 3: Story created
    cursor.execute("""
        SELECT COUNT(DISTINCT sub.session_id) as total
        FROM stories st
        JOIN submissions sub ON st.submission_id = sub.id
    """)
    step3 = cursor.fetchone()["total"] or 0

    # Step 4: Completed
    step4 = submissions

    # ================= BUILD STRUCTURE ================= #

    steps = [
        {"label": "Scanned Campaign", "users": step1},
        {"label": "Started Journey", "users": step2},
        {"label": "Story Created", "users": step3},
        {"label": "Completed Submission", "users": step4},
    ]

    # Add percentages + conversion between steps
    for i, step in enumerate(steps):
        step["percent_total"] = round((step["users"] / step1) * 100, 1) if step1 else 0

        if i == 0:
            step["conversion"] = None
        else:
            prev = steps[i - 1]["users"]
            step["conversion"] = round((step["users"] / prev) * 100, 1) if prev else 0

    return render_template(
        "admin/analytics.html",
        sessions=sessions,
        submissions=submissions,
        conversion=conversion,
        events=events,
        steps=steps
    )