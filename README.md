# Face Recognition Attendance System

<p align="center">
  <img src="assets/banner.jpg" alt="Face Recognition Attendance System Banner" width="760" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Flask-Web%20App-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/Render-Deployed-46E3B7?style=for-the-badge&logo=render&logoColor=000000" alt="Render" />
  <img src="https://img.shields.io/badge/OpenCV-LBPH%20%2B%20Haar-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/MySQL-SQLite%20Fallback-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL & SQLite" />
  <img src="https://img.shields.io/badge/Tkinter-Desktop%20GUI-1446C8?style=for-the-badge" alt="Tkinter" />
</p>

A full-stack, dual-mode **Face Recognition Attendance System** deployed as a **Flask Web Application on Render** (with real-time browser webcam capture & HTML5 `<canvas>` bounding-box overlays) and also runnable as a **Tkinter Desktop Application**. Designed for end-to-end student registration by **USN**, interactive photo sample collection, LBPH model training, live face recognition, and automated daily attendance logging.

---

## Core Features

- **Cloud-Deployed Web App + Desktop App:** Run seamlessly in any browser via Flask + Gunicorn (`app.py`) or locally as a multi-window Tkinter desktop suite (`main.py`), sharing a unified vision and validation core (`face_utils.py`).
- **USN-Based Student Management:** Enforces standardized University Seat Number formatting (`4GW25CS097` pattern), supports **Semesters 1–8** across departments (`CSE`, `AI-ML`, `AI-DS`, `ISE`, `ECE`, `EEE`), and provides full CRUD + search by `USN`, `Name`, or `Phone_No`.
- **Interactive "Adjust & Start" Sample Capture:** Opens a live camera preview with real-time face detection and waits until the user adjusts their position and clicks **START** (or presses `Space`) before capturing **5 normalized `200×200` grayscale samples** (`data/user.<USN>.<1..5>.jpg`).
- **Consistent LBPH Recognition Pipeline:** Applies identical `200×200` resizing and `cv2.equalizeHist` normalization during both training (`train.py` / `web_service.py`) and live inference, with a strict match threshold (`< 60.0`), multi-frame confirmation streaks, and an alphanumeric USN mapping (`labels.json`).
- **Automated Daily Attendance & CSV Suite:** Prevents duplicate same-day entries, logs attendance to `shreyaaa.csv` (`USN, Name, Department, Time, Date, Status`), and includes **Import CSV**, **Edit**, **Delete** (single or multi-row), and **Export CSV** controls.
- **Hybrid MySQL + SQLite Persistence:** Connects to **MySQL** locally or via environment variables, and automatically falls back to **SQLite** (`face_recognizer.db`, or `USE_SQLITE=1`) for zero-configuration cloud hosting on Render.
- **Bundled Visual Assets & Navigation:** All dashboard cards, page banners, and developer portrait (`assets/dev_profile.jpg`) are bundled in `assets/`, with `< Back` navigation and a live 12-hour clock across every screen.

---

## Complete Technical Stack

| Layer | Technology / Library | Role in the System |
| :--- | :--- | :--- |
| **Runtime** | Python 3.11+ | Core backend execution, image pipelines, and business logic |
| **Web Framework** | Flask 3.x & Jinja2 | Page routing, REST JSON APIs, CSV upload/download, and HTML rendering |
| **Production WSGI Server** | Gunicorn (`--workers 1 --threads 4`) | Serves the Flask application in production on Render |
| **Frontend UI** | HTML5, CSS3, Vanilla JavaScript | Responsive cards, modals, dynamic tables, and async `fetch()` calls |
| **Browser Camera & Overlay** | WebRTC (`getUserMedia`) & HTML5 `<canvas>` | Streams webcam frames over HTTPS and renders live green/red bounding boxes |
| **Desktop GUI** | Tkinter & `ttk` | Native multi-window desktop interface with `< Back` navigation |
| **Computer Vision** | OpenCV (`opencv-contrib-python-headless` / `opencv-contrib-python`) | Haar Cascade (`haarcascade_frontalface_default.xml`) detection & LBPH (`LBPHFaceRecognizer`) recognition |
| **Image & Matrix Processing** | Pillow (`PIL`) & NumPy | Image decoding, resizing (`INTER_AREA` / `LANCZOS`), and `uint8` / `int32` arrays |
| **Desktop Camera Driver** | `CameraStream` (`CAP_DSHOW`, `CAP_MSMF`, `CAP_ANY`) | Non-blocking threaded webcam capture with timeout and backend fallback |
| **Cloud / Fallback Database** | SQLite 3 (`sqlite3`) | Zero-setup cloud persistence (`face_recognizer.db`) via `USE_SQLITE=1` |
| **Local / External Database** | MySQL (`mysql-connector-python`) | Relational storage (`face_recognizer.student`) configurable via env vars |
| **Model & Label Persistence** | XML (`classifier.xml`) & JSON (`labels.json`) | Stores trained LBPH histograms and integer-to-USN mappings |
| **Attendance Log Storage** | CSV (`csv` module → `shreyaaa.csv`) | Portable attendance records with Import, Update, Delete, and Export |
| **Cloud Hosting** | Render (`render.yaml`) | Automated pip build, Gunicorn startup, HTTPS, and `/health` monitoring |

---

## System Architecture

```text
┌────────────────────────────────────┐      ┌─────────────────────────────────────┐
│       Web Browser (HTTPS)          │      │      Desktop Client (Tkinter)       │
│  HTML5 / CSS3 / WebRTC getUserMedia│      │  main.py / student.py / train.py    │
└──────────────────┬─────────────────┘      └──────────────────┬──────────────────┘
                   │ JSON + Base64 Frames                      │ Direct Python Calls
                   ▼                                           ▼
┌────────────────────────────────────┐      ┌─────────────────────────────────────┐
│        Flask Server (app.py)       │      │    CameraStream (CAP_DSHOW/ANY)     │
│      web_service.py (Services)     │      │         face_recognition.py         │
└──────────────────┬─────────────────┘      └──────────────────┬──────────────────┘
                   │                                           │
                   └─────────────────────┬─────────────────────┘
                                         ▼
              ┌─────────────────────────────────────────────────────┐
              │            Shared Core (face_utils.py)              │
              │  • USN Regex Validation (e.g. 4GW25CS097)           │
              │  • 200x200 + equalizeHist Face Normalization        │
              │  • Haar Cascade + LBPH Model (classifier.xml)       │
              │  • Label ID ↔ USN Mapping (labels.json)             │
              └───────────────┬───────────────────────┬─────────────┘
                              ▼                       ▼
              ┌───────────────────────────┐   ┌──────────────────────────┐
              │    SQLite / MySQL DB      │   │    Attendance CSV        │
              │   (Student Profiles)      │   │    (shreyaaa.csv)        │
              └───────────────────────────┘   └──────────────────────────┘
```

---

## Repository Structure

```text
.
├── app.py                               # Flask web entry point & REST API endpoints
├── web_service.py                       # Web recognition, training, CSV & MySQL/SQLite service layer
├── templates/                           # Jinja2 HTML pages (index, students, train, recognize, attendance, photos, developer, help)
├── static/
│   └── style.css                        # Responsive UI styling, camera stage & overlays
├── assets/                              # Bundled UI banners, card thumbnails & developer portrait
├── main.py                              # Tkinter desktop launcher
├── student.py                           # Desktop Student CRUD & interactive START/CANCEL capture
├── train.py                             # Desktop LBPH model trainer & USN label map generator
├── face_recognition.py                  # Desktop real-time face recognition & daily attendance logger
├── attendance.py                        # Desktop CSV attendance viewer, editor, delete & export
├── face_utils.py                        # Shared config, USN validation, preprocessing, asset_path & CameraStream
├── developer.py / help.py               # Desktop Developer Info & Help Desk windows
├── haarcascade_frontalface_default.xml  # Haar Cascade frontal face detector
├── classifier.xml                       # Trained LBPH model
├── labels.json                          # LBPH label ID -> USN mapping
├── shreyaaa.csv                         # Daily attendance records CSV
├── requirements.txt                     # Production dependencies for Render
├── render.yaml                          # Render.com Blueprint configuration
└── data/                                # Captured student face images (user.<USN>.<1..5>.jpg)
```

---

## Usage Workflow

1. **Register Student:** Open **Student Details**, fill in Department, Semester (`Semester-1`–`Semester-8`), Name, and **USN** (e.g. `4GW25CS097`), then click **Save**.
2. **Capture Face Samples:** Click **Take Photo Sample**, adjust your face inside the live preview box, and click **START** (or press `Space`) to capture 5 samples.
3. **Train Model:** Open **Train Data** and click **TRAIN DATA** to generate `classifier.xml` and `labels.json`.
4. **Recognize & Mark Attendance:** Open **Face Recognition**, start the camera, and let the system recognize your face and mark **Present** once per day in `shreyaaa.csv`.
5. **Manage Attendance:** Open **Attendance** to import CSV files, update entries, delete selected records, or export clean CSV reports.

---

## Running Locally

### Website Mode (Flask)
```bash
pip install flask opencv-contrib-python pillow mysql-connector-python numpy
python app.py
```
Visit **`http://localhost:5000`** in your browser and allow webcam permission.

### Desktop Mode (Tkinter)
```bash
python main.py
```

---

## Render Deployment Configuration

| Setting | Value |
| :--- | :--- |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120` |
| **Health Check Path** | `/health` |
| **Environment Variables** | `PYTHON_VERSION=3.11.9`, `USE_SQLITE=1` |

> **Note on Camera & Storage:** Browsers require **HTTPS** (provided automatically by Render) for webcam access via `getUserMedia()`. On Render's Free tier, ephemeral storage resets on redeploy/restart unless paired with a Render Persistent Disk or an external MySQL database (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`).

---

## Developer

<p align="left">
  <strong>Shreya S</strong><br/>
  Email: <a href="mailto:sshreyaa23@gmail.com">sshreyaa23@gmail.com</a>
</p>
