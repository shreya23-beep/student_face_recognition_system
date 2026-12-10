# Face Recognition Attendance System

<p align="center">
  <img src="assets/banner.jpg" alt="Face Recognition Attendance System Banner" width="720" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Flask-Web%20App-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/OpenCV-LBPH%20%2B%20Haar-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/MySQL-SQLite%20Fallback-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL" />
  <img src="https://img.shields.io/badge/Tkinter-Desktop%20GUI-1446C8?style=for-the-badge" alt="Tkinter" />
</p>

A dual-mode **Face Recognition Attendance System** engineered to run both as a **deployable Flask Web Application** (with browser-based webcam capture & live canvas overlays) and a **Tkinter Desktop Application**. It handles end-to-end student registration by **USN**, interactive face sample collection, LBPH model training, real-time face recognition, and automated daily attendance logging.

---

## Key Highlights

- **Dual Interface (Web + Desktop):** Access the full system from any modern browser (`app.py`) or run it natively as a Windows/desktop application (`main.py`), sharing a unified preprocessing, training, and validation core (`face_utils.py`).
- **USN-First Student Management:** Enforces standardized University Seat Number validation (`4GW25CS097` format via regex), supports Semesters 1–8 across departments (`CSE`, `AI-ML`, `AI-DS`, `ISE`, `ECE`, `EEE`), and provides full CRUD + live search.
- **Interactive "Adjust & Start" Photo Capture:** Opens a live camera preview with real-time face detection and waits until you position yourself and click **START** (or press `Space`) before capturing **5 normalized `200×200` grayscale samples** per student.
- **Consistent LBPH Recognition Pipeline:** Applies identical `200×200` resizing and `cv2.equalizeHist` normalization during both training (`train.py` / `web_service.py`) and live inference, paired with a strict distance threshold (`< 60.0`), multi-frame confirmation streaks, and an alphanumeric USN label map (`labels.json`).
- **Automated Daily Attendance & CSV Manager:** Prevents duplicate same-day entries, logs attendance to `shreyaaa.csv` (`USN, Name, Department, Time, Date, Status`), and includes a full **Import / Edit / Delete / Export** manager.
- **Cloud-Ready Hybrid Persistence:** Connects automatically to **MySQL** when configured/available and seamlessly falls back to **SQLite** (`face_recognizer.db`) for zero-config cloud hosting on Render or Railway.

---

## Complete Technical Stack

| Layer | Technology / Library | Purpose in This Project |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core application runtime, image processing, and backend logic |
| **Web Framework** | Flask 3.x & Jinja2 | HTTP routing, REST JSON APIs, and server-rendered HTML templates |
| **WSGI Production Server** | Gunicorn (multi-threaded) | Production web server for cloud deployment (`render.yaml`) |
| **Frontend UI** | HTML5, CSS3, Vanilla JavaScript | Responsive dashboard, modals, search tables, and async `fetch()` APIs |
| **Browser Camera & Overlay** | WebRTC (`getUserMedia`) & HTML5 `<canvas>` | Captures live browser video frames and renders real-time bounding boxes |
| **Desktop GUI** | Tkinter & `ttk` | Native multi-window desktop interface with `< Back` navigation |
| **Computer Vision** | OpenCV (`opencv-contrib-python` / `-headless`) | Haar Cascade (`haarcascade_frontalface_default.xml`) face detection & LBPH (`LBPHFaceRecognizer`) recognition |
| **Image & Array Processing** | Pillow (`PIL`) & NumPy | Image decoding, resizing (`LANCZOS` / `INTER_AREA`), and `uint8` / `int32` matrix operations |
| **Windows Camera Driver** | `CameraStream` (`CAP_DSHOW`, `CAP_MSMF`, `CAP_ANY`) | Non-blocking threaded webcam capture with timeout & backend fallback |
| **Primary Database** | MySQL (`mysql-connector-python`) | Relational storage for registered student profiles (`face_recognizer.student`) |
| **Fallback / Cloud Database** | SQLite 3 (`sqlite3`) | Automatic zero-setup persistence (`face_recognizer.db`) when MySQL is unavailable |
| **Model & Label Storage** | XML (`classifier.xml`) & JSON (`labels.json`) | Persists trained LBPH histograms and integer-to-USN mappings |
| **Attendance Storage** | CSV (`csv` module -> `shreyaaa.csv`) | Portable daily attendance logs compatible with Excel and the built-in viewer |
| **Cloud Deployment** | Render Blueprint (`render.yaml`) | Automated build, health check (`/health`), and production startup |

---

## System Architecture

```text
┌──────────────────────────────┐        ┌──────────────────────────────────┐
│     Web Client (Browser)     │        │     Desktop Client (Tkinter)     │
│  HTML5 / CSS3 / getUserMedia │        │  main.py / student.py / train.py │
└──────────────┬───────────────┘        └────────────────┬─────────────────┘
               │ HTTPS / JSON + Base64 Frames            │ Direct Calls
               ▼                                         ▼
┌──────────────────────────────┐        ┌──────────────────────────────────┐
│     Flask API (app.py)       │        │   CameraStream (CAP_DSHOW/ANY)   │
│   web_service.py (Services)  │        │       face_recognition.py        │
└──────────────┬───────────────┘        └────────────────┬─────────────────┘
               │                                         │
               └────────────────────┬────────────────────┘
                                    ▼
              ┌───────────────────────────────────────────┐
              │       Shared Core (face_utils.py)         │
              │  • USN Validation (4GW25CS097)            │
              │  • 200x200 + equalizeHist Preprocessing   │
              │  • Haar Cascade + LBPH (classifier.xml)   │
              │  • Label Map (labels.json)                │
              └──────────┬─────────────────────┬──────────┘
                         ▼                     ▼
          ┌──────────────────────────┐  ┌──────────────────────┐
          │   MySQL / SQLite DB      │  │   Attendance CSV     │
          │  (Student Profiles)      │  │   (shreyaaa.csv)     │
          └──────────────────────────┘  └──────────────────────┘
```

---

## Project Structure

```text
face/
├── app.py                               # Flask web server & REST API endpoints
├── web_service.py                       # Web recognition, training, CSV & MySQL/SQLite repository
├── templates/                           # Jinja2 HTML pages (index, students, train, recognize, attendance, photos, developer, help)
├── static/
│   └── style.css                        # Responsive UI theme & camera overlay styling
├── main.py                              # Tkinter desktop dashboard launcher
├── student.py                           # Desktop student CRUD & interactive START/CANCEL capture
├── train.py                             # Desktop LBPH trainer & USN label map generator
├── face_recognition.py                  # Desktop real-time face recognition & daily attendance logger
├── attendance.py                        # Desktop CSV attendance viewer, editor, delete & export
├── face_utils.py                        # Shared config, USN regex, preprocessing, UI helpers & CameraStream
├── developer.py / help.py               # Desktop Developer Info & Help Desk windows
├── haarcascade_frontalface_default.xml  # Pre-trained OpenCV Haar Cascade frontal face model
├── classifier.xml                       # Trained LBPH face recognizer model
├── labels.json                          # JSON mapping of LBPH integer labels to student USNs
├── shreyaaa.csv                         # Daily attendance records CSV
├── requirements.txt                     # Python dependencies for web/cloud deployment
├── render.yaml                          # Render.com Blueprint deployment configuration
├── assets/
│   └── banner.jpg                       # Centered header banner image
└── data/                                # Captured face samples (user.<USN>.<1..5>.jpg)
```

---

## End-to-End Workflow

1. **Register Student:** Open **Student Details**, fill in Department, Semester (`Semester-1`–`Semester-8`), Name, and a valid **USN** (e.g. `4GW25CS097`), then click **Save**.
2. **Capture 5 Face Samples:** Click **Take Photo Sample**, adjust your position in the live preview until your face is detected, and click **START** (or press `Space`).
3. **Train Model:** Open **Train Data** and click **TRAIN DATA** to build `classifier.xml` and `labels.json`.
4. **Recognize & Log Attendance:** Open **Face Recognition** to start live detection. Recognized students display a green box (`USN`, `Name`, `Dept`, `Confidence %`) and are marked **Present** once per day in `shreyaaa.csv`.
5. **Manage Reports:** Open **Attendance** to import CSV files, edit statuses, delete selected rows, or export clean CSV reports.

---

## Getting Started Locally

### 1. Run as a Website

```bash
# Install dependencies
pip install flask opencv-contrib-python pillow mysql-connector-python numpy

# Start the Flask web app
python app.py
```

Open **`http://localhost:5000`** in your browser and grant webcam permissions when prompted.

### 2. Run as a Desktop Application

```bash
python main.py
```

### 3. MySQL Database Setup (Optional for Web, Required for Desktop)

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

---

## Cloud Deployment (Render)

1. Push this repository to GitHub.
2. In **[Render](https://render.com)**, select **New + → Blueprint** and connect your repository.
3. Render automatically reads `render.yaml`:
   - **Build:** `pip install -r requirements.txt`
   - **Start:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`
   - **Health Check:** `/health`
   - **Database:** Uses SQLite (`USE_SQLITE=1`) out of the box, or configure `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` for an external MySQL server.
4. Open the generated **HTTPS** URL (HTTPS is required by browsers for webcam `getUserMedia()` access).

---

## Contact

- **Developer:** Shreya S
- **Email:** `sshreyaa23@gmail.com`
