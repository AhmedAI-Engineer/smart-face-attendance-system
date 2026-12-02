# Smart Face Attendance System

A real-time computer vision attendance application built with **DeepFace**, **OpenCV**, **Pandas**, and **Streamlit** that enrolls users from webcam captures, verifies faces against stored reference images, and logs timestamped attendance records to CSV.

---

## Architecture & Features

- **Webcam User Enrollment (`Add User`):** Captures a reference face frame via OpenCV (`cv2.VideoCapture(0)`) and saves it under `database/faces/<name>.jpg`.
- **Real-Time Face Verification (`Mark Attendance`):** Captures live webcam frames, resizes frames (`320x240`) with frame-skipping for responsive inference, and verifies faces against registered users via `DeepFace.verify(..., enforce_detection=False)`.
- **Automated CSV Logging (`utils.py`):** Records `Name` and `Timestamp` (`%Y-%m-%d %H:%M:%S`) via `mark_attendance(name)` into `database/attendence.csv`, preventing duplicate marks during the same active session.
- **Attendance Viewer & Export (`Download CSV` & `Registered Users`):** Displays the attendance log table in Pandas, enables one-click `attendance.csv` download, and lists enrolled users.
- **Standalone Verification Script (`init_data.py`):** Runs OpenCV webcam recognition and attendance logging directly from the terminal without the Streamlit UI.

---

## Tech Stack

- **Face Recognition:** DeepFace (`DeepFace.verify`)
- **Computer Vision:** OpenCV (`cv2`)
- **Web Interface:** Streamlit
- **Data Handling:** Pandas, CSV

---

## Repository Structure

```text
smart-face-attendance-system/
├── app.py               # Streamlit multi-view control panel (Home, Add User, Mark Attendance, Download CSV, Registered Users)
├── utils.py             # CSV attendance logging helper (mark_attendance)
├── init_data.py         # Standalone OpenCV + DeepFace webcam verification script
├── database/
│   ├── faces/           # Stored user reference images (.jpg/.png)
│   └── attendence.csv   # Timestamped attendance log
├── assets_images/       # UI banner assets
└── README.md
```

---

## Setup & Local Run

1. **Clone the repository**
   ```bash
   git clone https://github.com/AhmedAI-Engineer/smart-face-attendance-system.git
   cd smart-face-attendance-system
   ```

2. **Install dependencies**
   ```bash
   pip install streamlit opencv-python pandas deepface tf-keras
   ```

3. **Run the Streamlit application**
   ```bash
   streamlit run app.py
   ```

4. *(Optional)* Run the standalone webcam verification script:
   ```bash
   python init_data.py
   ```
