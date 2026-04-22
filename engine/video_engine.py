import cv2
import os
<<<<<<< HEAD
import shutil
from engine.face_engine import process_class_image


def extract_frames(video_path, output_folder="frames", frame_interval=30, max_frames=12):

    # delete old frames first
    if os.path.exists(output_folder):
        shutil.rmtree(output_folder)

    os.makedirs(output_folder)
=======
from engine.face_engine import process_class_image

def extract_frames(video_path, output_folder="frames", frame_interval=30, max_frames=12):

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
>>>>>>> da90f34e7442bd37bdc94e71911d2ee68645c3ba

    cap = cv2.VideoCapture(video_path)

    count = 0
    saved_frames = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

<<<<<<< HEAD
        if count % frame_interval == 0:
            frame = cv2.resize(frame, (640, 480))
=======
        # Save every Nth frame
        if count % frame_interval == 0:
            frame = cv2.resize(frame, (640, 480))  # ⚡ speed boost
>>>>>>> da90f34e7442bd37bdc94e71911d2ee68645c3ba

            frame_path = f"{output_folder}/frame_{count}.jpg"
            cv2.imwrite(frame_path, frame)

            saved_frames.append(frame_path)

<<<<<<< HEAD
=======
            # limit frames (IMPORTANT)
>>>>>>> da90f34e7442bd37bdc94e71911d2ee68645c3ba
            if len(saved_frames) >= max_frames:
                break

        count += 1

    cap.release()
    return saved_frames


<<<<<<< HEAD
def process_video(video_path, db_path):

    frame_folder = "frames"

    frame_paths = extract_frames(video_path, frame_folder)
=======
def process_video(video_path):

    frame_paths = extract_frames(video_path)
>>>>>>> da90f34e7442bd37bdc94e71911d2ee68645c3ba

    all_students = set()

    for frame in frame_paths:
<<<<<<< HEAD
        students = process_class_image(frame, db_path)
        all_students.update(students)

    #  DELETE frames only (NOT video)
    if os.path.exists(frame_folder):
        shutil.rmtree(frame_folder)

    print("Frames deleted after processing")

=======
        students = process_class_image(frame)
        all_students.update(students)

>>>>>>> da90f34e7442bd37bdc94e71911d2ee68645c3ba
    return list(all_students)