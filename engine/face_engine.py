from deepface import DeepFace
import os
import shutil

def load_students_from_db(cursor):
#vk
    import time

    db_folder = "temp_students"

# create folder if not exists
    os.makedirs(db_folder, exist_ok=True)

# 🔥 CLEAR ONLY CONTENTS (NOT FOLDER)
    for item in os.listdir(db_folder):
        item_path = os.path.join(db_folder, item)

        try:
            if os.path.isfile(item_path):
                os.remove(item_path)
            else:
                shutil.rmtree(item_path)
        except Exception as e:
            print("Skip delete:", e)

    

    cursor.execute("SELECT username, profile_img FROM users WHERE role='student'")
    students = cursor.fetchall()

    for student in students:
        username = student[0]
        img_path = student[1]

        student_folder = os.path.join(db_folder, username)
        os.makedirs(student_folder, exist_ok=True)

        if img_path and os.path.exists(img_path):
            new_path = os.path.join(student_folder, "img.jpg")
            shutil.copy(img_path, new_path)

    return db_folder




def process_class_image(image_path, db_path):

    print("Processing image...")

    results = DeepFace.find(
        img_path=image_path,
        db_path=db_path,
        model_name="ArcFace",
        detector_backend="retinaface",
        enforce_detection=False
    )

    present_students = set()

    for face_matches in results:

        if face_matches.empty:
            continue

        best_match = face_matches.iloc[0]["identity"]

        student_name = os.path.basename(os.path.dirname(best_match))

        present_students.add(student_name)

    return list(present_students)