from engine.face_engine import load_students_from_db
from engine.video_engine import process_video
from engine.face_engine import process_class_image
from flask import Flask, render_template, request, jsonify
from flask import session, redirect, url_for
from database.db import conn, cursor
from datetime import date
from deepface import DeepFace
import json
import os

app = Flask(__name__)

app.secret_key = "secret123"


# 🏠 Home
@app.route("/")
def home():
    return render_template("index.html")


# 👨‍🏫 Teacher Page
@app.route("/teacher")
def teacher_page():

    if "user" not in session:
        return redirect("/")

    username = session["user"]

    # 👤 Fetch teacher details
    cursor.execute(
        """
        SELECT name, username, email, phone, department, division, profile_img 
        FROM users 
        WHERE username=%s
        """,
        (username,)
    )
    user = cursor.fetchone()

    print("TEACHER DATA:", user)

    # 📋 FETCH ATTENDANCE DATA (ALL STUDENTS)
    cursor.execute("""
        SELECT student_name, date, subject, lecture_type, start_time, end_time
        FROM attendance
        ORDER BY date DESC
    """)
    records = cursor.fetchall()

    print("ATTENDANCE RECORDS:", records)

    return render_template(
        "teacher.html",
        user=user,
        records=records   # ✅ VERY IMPORTANT
    )

# Student Page
#vk
@app.route("/student")
def student_page():

    if "user" not in session:
        return redirect("/")

    username = session["user"]   

    print("SESSION USER:", username)
    username = session["user"]
    print("LOGGED USER:", username)   

    # =========================
    # 📊 GRAPH DATA (Subject-wise %)
    # =========================
    all_subjects = [
        "Database Management System",
        "Foundation of Machine Learning",
        "Probability and Statistics",
        "Internet of Things",
        "Digital Marketing and Social Media",
        "E-commerce",
        "Environmental Studies",
        "SE-OE-Business Analytics"
]

    graph_labels = []
    graph_values = []
    for subject in all_subjects:

    # ✅ PRESENT COUNT
        cursor.execute("""
            SELECT COUNT(DISTINCT date, start_time, end_time)
            FROM attendance
            WHERE student_name=%s AND LOWER(subject)=%s
        """, (username, subject.lower()))
        attended = cursor.fetchone()[0]

    # ✅ TOTAL LECTURES
        cursor.execute("""
        SELECT COUNT(DISTINCT date, start_time, end_time)
        FROM lectures
        WHERE LOWER(subject)=%s
        """, (subject.lower(),))
        total_lectures = cursor.fetchone()[0]

    # ✅ PERCENTAGE
        percentage = (attended / total_lectures * 100) if total_lectures > 0 else 0

        graph_labels.append(subject)
        graph_values.append(round(percentage, 2))   # 🔥 show %

    # =========================
    # 📅 CALENDAR DATA (Dates)
    # =========================
    cursor.execute("""
        SELECT DISTINCT date
        FROM attendance
        WHERE student_name=%s
        ORDER BY date DESC
    """, (username,))

    dates = [str(r[0]) for r in cursor.fetchall()]

    # =========================
    # 📌 TOTAL CLASSES
    # =========================
    cursor.execute("""
        SELECT COUNT(*)
        FROM lectures
    """)

    total_classes = cursor.fetchone()[0]

# =========================
# 📌 PRESENT CLASSES
# =========================
    cursor.execute("""
        SELECT COUNT(DISTINCT date, subject, start_time, end_time)
        FROM attendance
        WHERE student_name=%s
    """, (username,))

    present = cursor.fetchone()[0]

# =========================
# ✅ PERCENTAGE
# =========================
    percentage = (present / total_classes * 100) if total_classes > 0 else 0
    # =========================
    # 👤 USER DETAILS
    # =========================
    cursor.execute(
        """
        SELECT name, username, email, phone, department, division, profile_img 
        FROM users 
        WHERE username=%s
        """,
        (username,)
    )
    user = cursor.fetchone()

    print("FETCHED USER:", user)

    # =========================
    # 📢 ADS
    # =========================
    cursor.execute("""
        SELECT image_path 
        FROM ads 
        WHERE status='published'
        AND expiry_date >= CURDATE()
    """)
    ads = cursor.fetchall()
    cursor.execute("""
        SELECT date, subject, lecture_type, start_time, end_time
        FROM attendance
        WHERE student_name=%s
        ORDER BY date DESC
    """, (username,))

    records = cursor.fetchall()

    # =========================
    # 🚀 FINAL RETURN
    # =========================
    return render_template(
    "student.html",
    name=username,
    user=user,
    ads=ads,
    total_classes=total_classes,
    present=present,
    percentage=percentage,
    graph_labels=graph_labels,
    graph_values=graph_values,
    dates=dates,
    records=records   
)
    

#ads/token
@app.route("/ads")
def ads_page():

    if "user" not in session:
        return redirect("/")

    username = session["user"]

    cursor.execute(
        "SELECT * FROM ads WHERE username=%s ORDER BY id DESC",
        (username,)
    )
    my_ads = cursor.fetchall()

    return render_template("ads.html", ads=my_ads)

#raise_token
from datetime import datetime, timedelta
import os

@app.route("/raise_token", methods=["POST"])
def raise_token():

    print("🔥 RAISE TOKEN HIT")

    if "user" not in session:
        return redirect("/")

    username = session["user"]

    # ✅ CHECK FILE EXISTS
    if "image" not in request.files:
        return "No file uploaded"

    file = request.files["image"]

    if file.filename == "":
        return "No selected file"

    duration = request.form.get("duration")

    if not duration:
        return "Duration missing"

    # 📁 CREATE FOLDER
    if not os.path.exists("static/ads"):
        os.makedirs("static/ads")

    # ✅ SAFE FILE NAME
    filename = file.filename.replace(" ", "_")
    path = os.path.join("static/ads", filename)

    file.save(path)

    print("📁 Saved at:", path)

    # 👤 GET USER DETAILS
    cursor.execute(
        "SELECT name, department FROM users WHERE username=%s",
        (username,)
    )
    user = cursor.fetchone()

    print("👤 USER:", user)

    if not user:
        return "User not found"

    # ⏳ EXPIRY CALCULATION
    days = int(duration)
    expiry_date = datetime.now() + timedelta(days=days)

    print("📅 EXPIRY:", expiry_date)

    # 💾 INSERT INTO DB
    cursor.execute(
        """
        INSERT INTO ads 
        (username, name, department, image_path, duration, status, payment_status, expiry_date)
        VALUES (%s, %s, %s, %s, %s, 'pending', 'unpaid', %s)
        """,
        (username, user[0], user[1], path, duration, expiry_date)
    )

    conn.commit()

    print("✅ INSERTED INTO DB")

    return redirect("/ads")

#Admin_panel

# 👉 Redirect /admin → /admin/dashboard
@app.route("/admin")
def admin():
    return redirect("/admin/dashboard")


# 👉 Main Admin Dashboard
@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/")

    cursor.execute("SELECT * FROM ads ORDER BY id DESC")
    ads = cursor.fetchall()
    
    print("ADS DATA:", ads)

    return render_template("admin.html", ads=ads)


# 👉 Accept Ad
@app.route("/accept_ad/<int:id>")
def accept_ad(id):

    qr_path = "static/qr/payment_qr.png"  # your uploaded QR

    cursor.execute(
        "UPDATE ads SET status='accepted', qr_path=%s WHERE id=%s",
        (qr_path, id)
    )
    conn.commit()

    return redirect("/admin/dashboard")

#PAYMENT
@app.route("/upload_payment/<int:id>", methods=["POST"])
def upload_payment(id):

    if "user" not in session:
        return redirect("/")

    file = request.files["payment_ss"]

    if not os.path.exists("static/payments"):
        os.makedirs("static/payments")

    path = "static/payments/" + file.filename
    file.save(path)

    cursor.execute(
        "UPDATE ads SET payment_ss=%s WHERE id=%s",
        (path, id)
    )
    conn.commit()

    return redirect("/ads")


# 👉 Reject Ad
@app.route("/reject_ad/<int:id>")
def reject_ad(id):

    if "admin" not in session:
        return redirect("/")

    cursor.execute(
        "UPDATE ads SET status='rejected', rejection_reason='Rejected by admin' WHERE id=%s",
        (id,)
    )
    conn.commit()

    return redirect("/admin/dashboard")


# 👉 Publish Ad (after payment)
@app.route("/publish_ad/<int:id>")
def publish_ad(id):

    if "admin" not in session:
        return redirect("/")

    cursor.execute(
        "UPDATE ads SET status='published', payment_status='paid' WHERE id=%s",
        (id,)
    )
    conn.commit()

    return redirect("/admin/dashboard")

# Register
@app.route("/register", methods=["POST"])
def register():

    name = request.form["name"]
    username = request.form["username"]
    password = request.form["password"]
    role = request.form["role"].strip().lower()

    email = request.form["email"]
    phone = request.form["phone"]
    department = request.form["department"]
    division = request.form["division"]
    
    cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
    if cursor.fetchone():
        return "Username already exists"

    # 📁 HANDLE IMAGE
    file = request.files.get("profile_img")

    img_path = None

    if file and file.filename != "":
        if not os.path.exists("static/uploads"):
            os.makedirs("static/uploads")

        filename = file.filename.replace(" ", "_")
        img_path = "static/uploads/" + filename
        file.save(img_path)

        # ✅ ADD THIS CODE RIGHT HERE
        embedding_str = None

        if role == "student":
            embedding = DeepFace.represent(
                img_path=img_path,
                model_name="ArcFace",
                enforce_detection=False
            )[0]["embedding"]

            embedding_str = json.dumps(embedding)

    # 💾 INSERT INTO DB
    cursor.execute("""
        INSERT INTO users 
        (name, username, password, role, email, phone, department, division, profile_img, face_encoding)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        name, username, password, role,
        email, phone, department, division,
        img_path, embedding_str
    ))

    conn.commit()

    return redirect("/")
#vk
#login
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    # ADMIN
    if username == "24" and password == "17":
        session["admin"] = True
        return redirect("/admin/dashboard")

    # USER LOGIN
    cursor.execute(
        "SELECT username, role FROM users WHERE username=%s AND password=%s",
        (username, password)
    )

    user = cursor.fetchone()

    if not user:
        return "Invalid username or password"

    username_db = user[0]
    role = user[1].strip().lower()

    session["user"] = username_db
    session["role"] = role

    print("CORRECT ROLE:", role)

    if role == "teacher":
        return redirect("/teacher")
    elif role == "student":
        return redirect("/student")
    else:
        return f"Invalid role: {role}"
#logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
    


# 📸 Mark Attendance
@app.route("/mark_attendance", methods=["POST"])
def mark_attendance():

    file = request.files.get("file")   # 🔥 unified input

    subject = request.form.get("subject").strip().lower()
    lecture_type = request.form.get("lectureType")
    start_time = request.form.get("startTime")
    end_time = request.form.get("endTime")
    

    if not file:
        return "No file uploaded"

    # 📁 create folders
    if not os.path.exists("uploads"):
        os.makedirs("uploads")

    file_path = os.path.join("uploads", file.filename)
    file.save(file_path)

    # 👇 load student DB
    db_path = load_students_from_db(cursor)

    # 🎯 Detect type (image or video)
    ext = file.filename.lower()

    if ext.endswith((".mp4", ".avi", ".mov")):
        present_students = process_video(file_path, db_path)
    else:
        present_students = process_class_image(file_path, db_path)
        

    today = date.today()
    
    cursor.execute("""
        SELECT * FROM lectures 
        WHERE date=%s AND LOWER(subject)=%s 
        AND start_time=%s AND end_time=%s
    """, (today, subject, start_time, end_time))

    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO lectures (date, subject, lecture_type, start_time, end_time)
            VALUES (%s, %s, %s, %s, %s)
        """, (today, subject, lecture_type, start_time, end_time))

    for student in present_students:

        cursor.execute(
            """
            SELECT * FROM attendance 
            WHERE student_name=%s AND date=%s AND subject=%s 
            AND start_time=%s AND end_time=%s
            """,
            (student, today, subject.lower(), start_time, end_time)
        )

        if not cursor.fetchone():
            cursor.execute(
                """
                INSERT INTO attendance 
                (student_name, date, subject, lecture_type, start_time, end_time, video_path) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (student, today, subject.lower(), lecture_type, start_time, end_time, file_path)
            )

    conn.commit()

    return jsonify({
        "present": present_students
    })
#vk
@app.route("/view_attendance/<username>")
def view_attendance(username):

    subject_filter = request.args.get("subject")

    # 🔁 SUBJECT MAPPING
    subject_map = {
    "Database Management System": ["database management system"],
    "Foundation of Machine Learning": ["foundation of machine learning"],
    "Probability and Statistics": ["probability and statistics"],
    "Internet of Things": ["internet of things"],
    "Digital Marketing and Social Media": ["digital marketing and social media"],
    "E-commerce": ["e-commerce"],
    "Environmental Studies": ["environmental studies"],
    "SE-OE-Business Analytics": ["se-oe-business analytics"]
}

    final_data = []
    sr = 1

    for subject, db_names in subject_map.items():

    # 🔍 FILTER LOGIC
        if subject_filter and subject != subject_filter:
            continue

    # ✅ DYNAMIC QUERY
        placeholders = ",".join(["%s"] * len(db_names))

        query = f"""
            SELECT COUNT(DISTINCT date, subject, start_time, end_time)
            FROM attendance
            WHERE student_name=%s
            AND LOWER(subject) IN ({placeholders})
        """

        params = [username] + [s.lower() for s in db_names]

        cursor.execute(query, params)
        present = cursor.fetchone()[0]

        

# TOTAL
        cursor.execute(f"""
            SELECT COUNT(*)
            FROM lectures
            WHERE LOWER(subject) IN ({placeholders})
        """, [s.lower() for s in db_names])

        total = cursor.fetchone()[0]

        percent = round((present / total) * 100, 2) if total > 0 else 0
       
        final_data.append((sr, subject, present, total, percent))
        sr += 1

    return render_template(
        "view_attendance.html",
        data=final_data,
        username=username,
        subjects=list(subject_map.keys())
    )

@app.route("/download_attendance/<username>")
def download_attendance(username):

    import pandas as pd
    from flask import send_file

    cursor.execute("""
        SELECT date, subject, lecture_type, start_time, end_time
        FROM attendance
        WHERE student_name = %s
        ORDER BY date DESC
    """, (username,))
    
    records = cursor.fetchall()

    data = []
    sr = 1

    for r in records:
        date_val, subject, lecture_type, start, end = r

        # TOTAL lectures for subject
        cursor.execute("""
            SELECT COUNT(DISTINCT date, start_time, end_time)
            FROM lectures
            WHERE LOWER(subject)=%s
        """, (subject.lower(),))
        total = cursor.fetchone()[0]

# PRESENT
        cursor.execute("""
            SELECT COUNT(DISTINCT date, start_time, end_time)
            FROM attendance
            WHERE student_name=%s AND LOWER(subject)=%s
        """, (username, subject.lower()))
        present = cursor.fetchone()[0]

        percent = round((present / total) * 100, 2) if total > 0 else 0

        data.append([
            sr, subject, date_val, lecture_type,
            start, end, present, total, percent
        ])
        sr += 1

    df = pd.DataFrame(data, columns=[
        "Sr No", "Subject", "Date", "Type",
        "Start Time", "End Time",
        "Present", "Total", "Percentage"
    ])

    file_path = f"{username}_attendance.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)
if __name__ == "__main__":
    app.run(debug=True)