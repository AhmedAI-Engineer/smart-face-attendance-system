# Smart Face Attendance System

🌐 **Live Web App:** [ahmedai-engineer.github.io/smart-face-attendance-system](https://ahmedai-engineer.github.io/smart-face-attendance-system/)

A real-time computer vision attendance application built with **DeepFace**, **OpenCV**, **FastAPI**, **Pandas**, and **Streamlit** that enrolls users from webcam captures or photo uploads, verifies faces against stored reference images, logs timestamped attendance records with daily deduplication to CSV, and includes a live browser-ready web demo.

---

## Architecture & Features

- **Webcam User Enrollment (`Add User`):** Sanitizes entered names (`[a-zA-Z0-9 _-]`) to prevent invalid paths, captures a reference face frame via OpenCV (`cv2.VideoCapture(0)`), and saves it under `database/faces/<name>.jpg`.
- **Real-Time Face Verification (`Mark Attendance`):** Loads `.jpg`, `.jpeg`, and `.png` reference images (`os.path.splitext`), captures live webcam frames (`320x240` resized with frame-skipping), and runs `DeepFace.verify(..., enforce_detection=True)` inside `try ... except ValueError` so frames without a detected face do not produce false matches.
- **Automated CSV Logging & Deduplication (`utils.py`):** Ensures `database/` exists and appends `Name` and `Timestamp` (`%Y-%m-%d %H:%M:%S`) via `mark_attendance(name)` to `database/attendance.csv` with **daily deduplication** (each person is logged at most once per calendar day, alongside active-session tracking in the UI).
- **Safe Webcam Handling:** Wraps `cv2.VideoCapture(0)` in `try ... finally` (`cap.release()` and `cv2.destroyAllWindows()`) and displays clear warnings when no camera is available or when running in a headless environment.
- **Attendance Viewer & Export (`Download CSV` & `Registered Users`):** Displays records from `database/attendance.csv` in Pandas, enables one-click `attendance.csv` download, and lists enrolled users.
- **Standalone Verification Script (`init_data.py`):** Runs OpenCV webcam recognition (`enforce_detection=True`) and daily-deduplicated attendance logging directly from the terminal without the Streamlit UI.

---

## Tech Stack

- **Face Recognition:** DeepFace (`DeepFace.verify`), `tf-keras`
- **Computer Vision:** OpenCV (`cv2`)
- **Web Interface:** Streamlit
- **Data Handling:** Pandas, CSV

---

## Repository Structure

```text
smart-face-attendance-system/
├── docs/
│   └── index.html       # Live interactive web app (webcam/photo face check-in, enrollment, CSV export)
├── backend/
│   ├── main.py          # FastAPI DeepFace server (/health, /enroll, /verify, /attendance)
│   └── requirements.txt # FastAPI + DeepFace server dependencies
├── app.py               # Streamlit control panel (Home, Add User, Mark Attendance, Download CSV, Registered Users)
├── utils.py             # CSV attendance logging with daily deduplication (database/attendance.csv)
├── init_data.py         # Standalone OpenCV + DeepFace webcam verification script
├── render.yaml          # Render Web Service config for FastAPI backend
├── vercel.json          # Vercel static config for docs/index.html
├── requirements.txt     # Python package dependencies
├── .gitignore           # Excludes __pycache__/, *.pyc, *.pkl, and .env
├── database/
│   ├── faces/           # Stored user reference images (.jpg/.jpeg/.png)
│   └── attendance.csv   # Generated timestamped attendance log
└── assets_images/       # UI banner assets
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
   pip install -r requirements.txt
   ```

3. **Run the Streamlit application**
   ```bash
   streamlit run app.py
   ```

4. **(Optional) Run the standalone webcam verification script**
   ```bash
   python init_data.py
   ```
