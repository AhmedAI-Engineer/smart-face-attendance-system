import os
import cv2
from deepface import DeepFace
from utils import mark_attendance

KNOWN_FACES_DIR = "database/faces"
SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png")

os.makedirs(KNOWN_FACES_DIR, exist_ok=True)

known_faces = []
names = []

for filename in os.listdir(KNOWN_FACES_DIR):
    if filename.lower().endswith(SUPPORTED_EXTENSIONS):
        path = os.path.join(KNOWN_FACES_DIR, filename)
        known_faces.append(path)
        names.append(os.path.splitext(filename)[0])

if not known_faces:
    print("Warning: No registered face images found in database/faces.")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print(
        "Warning: Could not open webcam (index 0). "
        "Ensure a camera is connected and not running in a headless environment."
    )
    cap.release()
else:
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Warning: Failed to read frame from webcam.")
                break

            try:
                for i, face_path in enumerate(known_faces):
                    try:
                        result = DeepFace.verify(
                            frame, face_path, enforce_detection=True
                        )
                    except ValueError:
                        continue

                    if result.get("verified"):
                        name = names[i]
                        mark_attendance(name)
                        cv2.putText(
                            frame,
                            name,
                            (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (0, 255, 0),
                            2,
                        )
                        break
            except Exception as e:
                print("Detection error:", e)

            cv2.imshow("Smart Attendance - DeepFace", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
