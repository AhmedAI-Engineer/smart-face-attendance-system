import os
import re
import time
import cv2
import pandas as pd
import streamlit as st
from deepface import DeepFace
from utils import ATTENDANCE_FILE, mark_attendance

st.set_page_config(page_title="Smart Attendance", layout="wide")

FACES_DIR = "database/faces"
SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png")

# --- Ensure directories ---
os.makedirs(FACES_DIR, exist_ok=True)

# --- Sidebar ---
st.sidebar.title("📊 Control Panel")
choice = st.sidebar.selectbox(
    "Select Action",
    ["🏠 Home", "➕ Add User", "🧑‍🤝‍🧑 Mark Attendance", "📁 Download CSV", "👤 Registered Users"],
)

# --- Main Title ---
st.title("📸 Smart Attendance System")

# --- Home Page ---
if choice == "🏠 Home":
    if os.path.exists("assets_images/banner.png"):
        st.image("assets_images/banner.png", use_container_width=True)
    st.markdown(
        """
    ## 👋 Welcome!
    This is an AI-based Smart Attendance System using **DeepFace**.

    ### Features:
    - ➕ Add new users via webcam
    - 🧑‍🤝‍🧑 Mark attendance in real-time
    - 📁 Download attendance reports
    - 👤 View registered users
    """
    )
    st.info("Use the sidebar to navigate.")

# --- Add User ---
elif choice == "➕ Add User":
    st.subheader("Add a New User")
    name = st.text_input("Enter full name")

    if st.button("📸 Capture Face"):
        sanitized_name = re.sub(r"[^a-zA-Z0-9 _-]", "", name).strip().lower()
        if not sanitized_name:
            st.warning("Please enter a valid name using letters, numbers, spaces, '-' or '_'.")
        else:
            cap = cv2.VideoCapture(0)
            try:
                if not cap.isOpened():
                    st.warning(
                        "⚠️ Could not open webcam. Ensure a camera is connected and you are not running in a headless environment."
                    )
                else:
                    st.info("Press 's' to capture, 'q' to quit.")
                    while True:
                        ret, frame = cap.read()
                        if not ret:
                            st.error("Webcam not working.")
                            break

                        cv2.imshow("Capture Face - Press 's'", frame)
                        key = cv2.waitKey(1) & 0xFF

                        if key == ord("s"):
                            filename = os.path.join(FACES_DIR, f"{sanitized_name}.jpg")
                            cv2.imwrite(filename, frame)
                            st.success(f"✅ Face saved for {sanitized_name}")
                            break
                        elif key == ord("q"):
                            break
            except cv2.error as e:
                st.warning(f"⚠️ OpenCV display/camera unavailable (possibly headless environment): {e}")
            finally:
                cap.release()
                cv2.destroyAllWindows()

# --- Mark Attendance ---
elif choice == "🧑‍🤝‍🧑 Mark Attendance":
    st.subheader("Mark Attendance with Webcam")
    if st.button("Start Attendance"):
        known_faces = []
        names = []

        for file in os.listdir(FACES_DIR):
            if file.lower().endswith(SUPPORTED_EXTENSIONS):
                known_faces.append(os.path.join(FACES_DIR, file))
                names.append(os.path.splitext(file)[0])

        if not known_faces:
            st.warning("No registered users found. Please add a user first.")
        else:
            cap = cv2.VideoCapture(0)
            marked = set()
            frame_count = 0
            skip_frames = 10

            try:
                if not cap.isOpened():
                    st.warning(
                        "⚠️ Could not open webcam. Ensure a camera is connected and you are not running in a headless environment."
                    )
                else:
                    st.info("Webcam started. Press 'q' to stop window.")
                    while True:
                        ret, frame = cap.read()
                        if not ret:
                            st.error("Webcam error.")
                            break

                        small_frame = cv2.resize(frame, (320, 240))
                        frame_count += 1

                        if frame_count % skip_frames == 0:
                            for i, face_path in enumerate(known_faces):
                                try:
                                    result = DeepFace.verify(
                                        small_frame, face_path, enforce_detection=True
                                    )
                                except ValueError:
                                    continue

                                if result.get("verified"):
                                    person = names[i]
                                    if person not in marked:
                                        newly_marked = mark_attendance(person)
                                        marked.add(person)
                                        if newly_marked:
                                            st.success(f"✅ Marked: {person}")
                                        else:
                                            st.info(f"ℹ️ Already marked today: {person}")
                                        time.sleep(1)

                        cv2.imshow("Marking Attendance - Press 'q' to exit", frame)
                        if cv2.waitKey(1) & 0xFF == ord("q"):
                            break
            except cv2.error as e:
                st.warning(f"⚠️ OpenCV display/camera unavailable (possibly headless environment): {e}")
            finally:
                cap.release()
                cv2.destroyAllWindows()

# --- Download CSV ---
elif choice == "📁 Download CSV":
    st.subheader("Download Attendance Record")
    try:
        df = pd.read_csv(ATTENDANCE_FILE, names=["Name", "Timestamp"])
        st.dataframe(df)
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Download CSV", csv_data, "attendance.csv", "text/csv")
    except (FileNotFoundError, pd.errors.EmptyDataError):
        st.warning("Attendance file not found or empty.")

# --- Show Registered Users ---
elif choice == "👤 Registered Users":
    st.subheader("Registered Users")
    users = [
        os.path.splitext(f)[0]
        for f in os.listdir(FACES_DIR)
        if f.lower().endswith(SUPPORTED_EXTENSIONS)
    ]
    if users:
        st.write("**Total Users:**", len(users))
        st.write(users)
    else:
        st.info("No registered users found.")
