# Face Recognition Attendance System

A Face Recognition Attendance System available as both a **Flask Web Application** (ready for browser/cloud deployment) and a **Python Tkinter Desktop App**, powered by **OpenCV (LBPH + Haar Cascade)** and **MySQL / SQLite**.

---

## Features

- **Student Management (`/students` | `student.py`)**
  - Register, search, update, and delete students using **USN** (format e.g. `4GW25CS097`) across Departments (`CSE`, `AI-ML`, `AI-DS`, `ISE`, `ECE`, `EEE`) and Semesters (`Semester-1` to `Semester-8`).
  - Interactive **Take Photo Sample** / **Update Photo Sample** preview that waits until you position yourself and click **START** (or press `Space`) before capturing **5 face samples** (`200x200` grayscale) into `data/user.<USN>.<1..5>.jpg`.
- **Dataset Training (`/train` | `train.py`)**
  - Normalizes captured face samples (`200x200` + `cv2.equalizeHist`), trains the OpenCV LBPH recognizer (`classifier.xml`), and saves the integer-label-to-USN map (`labels.json`).
- **Real-Time Face Recognition & Attendance (`/recognize` | `face_recognition.py`)**
  - **Web:** Captures live video in the user's browser via `getUserMedia()`, draws green/red bounding boxes on an overlaid `<canvas>`, and marks daily attendance automatically.
  - **Desktop:** Uses non-blocking `CameraStream` (`CAP_DSHOW` / `CAP_MSMF` / default fallback).
  - Logs attendance once per day to `shreyaaa.csv` (`USN, Name, Department, Time, Date, Status`).
- **Attendance Management (`/attendance` | `attendance.py`)**
  - Import CSV files, edit fields/status (`Present` / `Absent`), delete selected records, and export CSV reports.
- **Photos, Developer & Help Desk (`/photos`, `/developer`, `/help`)**
  - Gallery of captured dataset images, developer info, support contact, and `< Back` navigation on every page.

---

## Project Structure

```text
face/
├── app.py                               # Flask web server (website entry point)
├── web_service.py                       # Shared web DB (MySQL + SQLite fallback), recognition & CSV APIs
├── templates/                           # HTML pages (index, students, train, recognize, attendance, etc.)
├── static/style.css                     # Website styling
├── main.py                              # Tkinter desktop launcher
├── student.py                           # Desktop Student CRUD + interactive photo sample capture
├── train.py                             # Desktop LBPH model trainer
├── face_recognition.py                  # Desktop webcam face recognition + CSV logging
├── attendance.py                        # Desktop Attendance CSV viewer/editor/delete/export
├── face_utils.py                        # Shared paths, USN validation, preprocessing & CameraStream
├── developer.py / help.py               # Desktop info windows
├── haarcascade_frontalface_default.xml  # Haar cascade face detector
├── classifier.xml                       # Trained LBPH model
├── labels.json                          # Label ID -> USN map
├── shreyaaa.csv                         # Attendance log CSV
├── requirements.txt                     # Cloud web dependencies
├── Procfile                             # Gunicorn startup command
├── render.yaml                          # Render deployment blueprint
└── assets/banner.jpg                    # Dashboard top banner image
```

---

## Option 1: Run as a Website Locally

1. Install Flask (already included in `requirements.txt`):
   ```bash
   pip install flask opencv-contrib-python pillow mysql-connector-python numpy
   ```
2. Start the web server:
   ```bash
   python app.py
   ```
3. Open `http://localhost:5000` in your browser (allow webcam permission when using **Take Photo Sample** or **Face Recognition**).

---

## Option 2: Deploy as a Website (Render / Railway)

The web version automatically uses **MySQL** when `DB_HOST` / `DB_USER` / `DB_PASSWORD` / `DB_NAME` are reachable, and automatically falls back to **SQLite** (`face_recognizer.db`, or when `USE_SQLITE=1` is set) so it runs immediately on cloud platforms without requiring an external MySQL database.

### Deploy on Render
1. Push this `face/` repository to GitHub.
2. In [Render](https://render.com), click **New + -> Blueprint** (or **New Web Service**) and connect your GitHub repo.
3. Render automatically picks up `render.yaml` (`pip install -r requirements.txt` and `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`).
4. Once deployed, open the HTTPS URL provided by Render (HTTPS is required by browsers for webcam access).

### Optional MySQL Environment Variables
If connecting to a hosted MySQL server instead of SQLite, set:
- `DB_HOST`
- `DB_PORT` (default `3306`)
- `DB_USER`
- `DB_PASSWORD`
- `DB_NAME` (default `face_recognizer`)

---

## Option 3: Run the Desktop App (Tkinter)

```bash
python main.py
```

Ensure MySQL Server is running on `localhost:3306` with database `face_recognizer` and table `student`:

```sql
CREATE DATABASE IF NOT EXISTS face_recognizer;
USE face_recognizer;

CREATE TABLE IF NOT EXISTS student (
  Dep VARCHAR(45) DEFAULT NULL,
  Course VARCHAR(45) DEFAULT NULL,
  Year VARCHAR(45) DEFAULT NULL,
  Semester VARCHAR(45) DEFAULT NULL,
  USN VARCHAR(45) NOT NULL,
  Name VARCHAR(45) DEFAULT NULL,
  Division VARCHAR(45) DEFAULT NULL,
  Gender VARCHAR(45) DEFAULT NULL,
  Dob VARCHAR(45) DEFAULT NULL,
  Email VARCHAR(45) DEFAULT NULL,
  Phone VARCHAR(45) DEFAULT NULL,
  Address VARCHAR(45) DEFAULT NULL,
  Teacher VARCHAR(45) DEFAULT NULL,
  PhotoSample VARCHAR(45) DEFAULT NULL,
  PRIMARY KEY (USN)
);
```
