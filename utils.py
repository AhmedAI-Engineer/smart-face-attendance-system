import csv
import os
from datetime import datetime

ATTENDANCE_FILE = "database/attendance.csv"


def mark_attendance(name: str, attendance_file: str = ATTENDANCE_FILE) -> bool:
    """Append a timestamped attendance entry for `name` once per calendar day.

    Returns True if a new entry was written, or False if `name` was already
    marked today.
    """
    os.makedirs(os.path.dirname(attendance_file) or "database", exist_ok=True)

    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    normalized_name = name.strip().lower()

    if os.path.exists(attendance_file):
        with open(attendance_file, "r", newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 2:
                    existing_name = row[0].strip().lower()
                    existing_ts = row[1].strip()
                    if existing_name == normalized_name and existing_ts.startswith(today_str):
                        return False

    with open(attendance_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([name, timestamp])

    print(f"✅ Marked attendance for {name}")
    return True
