import base64
import csv
import glob
import io
import os
import sqlite3
import threading
from collections import Counter
from datetime import datetime
import cv2
import numpy as np
from PIL import Image

from face_utils import (
    ATTENDANCE_CSV_PATH,
    BASE_DIR,
    CLASSIFIER_PATH,
    DATA_DIR,
    FACE_SIZE,
    HAARCASCADE_PATH,
    LABELS_PATH,
    RECOGNITION_DISTANCE_THRESHOLD,
    get_db_connection,
    is_valid_usn,
    load_label_map,
    normalize_usn,
    preprocess_face,
    save_label_map,
)

SQLITE_DB_PATH = os.path.join(BASE_DIR, "face_recognizer.db")

STUDENT_COLUMNS = (
    "Dep",
    "Course",
    "Year",
    "Semester",
    "USN",
    "Name",
    "Division",
    "Gender",
    "Dob",
    "Email",
    "Phone",
    "Address",
    "Teacher",
    "PhotoSample",
)

_LOCK = threading.Lock()
_CASCADE = None
_MODEL_CACHE = {"mtime": None, "clf": None, "labels": {}}
_STREAKS = Counter()


def _get_cascade():
    global _CASCADE
    if _CASCADE is None:
        if not os.path.exists(HAARCASCADE_PATH):
            raise FileNotFoundError(f"Missing {HAARCASCADE_PATH}")
        cascade = cv2.CascadeClassifier(HAARCASCADE_PATH)
        if cascade.empty():
            raise RuntimeError("Failed to load haarcascade_frontalface_default.xml")
        _CASCADE = cascade
    return _CASCADE


class StudentRepository:
    """Data access layer using MySQL when reachable, with automatic SQLite fallback for cloud hosting."""

    def __init__(self):
        self.backend = "mysql"
        self._init_sqlite_schema()

    def _init_sqlite_schema(self):
        conn = sqlite3.connect(SQLITE_DB_PATH)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS student (
                    Dep TEXT,
                    Course TEXT,
                    Year TEXT,
                    Semester TEXT,
                    USN TEXT PRIMARY KEY,
                    Name TEXT,
                    Division TEXT,
                    Gender TEXT,
                    Dob TEXT,
                    Email TEXT,
                    Phone TEXT,
                    Address TEXT,
                    Teacher TEXT,
                    PhotoSample TEXT
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def _connect(self):
        if os.environ.get("USE_SQLITE") == "1":
            self.backend = "sqlite"
            return sqlite3.connect(SQLITE_DB_PATH), "sqlite"
        try:
            conn = get_db_connection()
            self.backend = "mysql"
            return conn, "mysql"
        except Exception:
            self.backend = "sqlite"
            return sqlite3.connect(SQLITE_DB_PATH), "sqlite"

    def _placeholder(self, kind):
        return "%s" if kind == "mysql" else "?"

    def list_students(self):
        conn, kind = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(f"SELECT {', '.join(STUDENT_COLUMNS)} FROM student ORDER BY USN")
            rows = cur.fetchall()
            return [dict(zip(STUDENT_COLUMNS, [str(v or "").strip() for v in r])) for r in rows]
        finally:
            conn.close()

    def search_students(self, field, term):
        col_map = {"USN": "USN", "Name": "Name", "Phone_No": "Phone"}
        col = col_map.get(field)
        term = str(term or "").strip()
        if not col or not term:
            return self.list_students()
        conn, kind = self._connect()
        ph = self._placeholder(kind)
        try:
            cur = conn.cursor()
            cur.execute(
                f"SELECT {', '.join(STUDENT_COLUMNS)} FROM student WHERE {col} LIKE {ph} ORDER BY USN",
                (f"%{term}%",),
            )
            rows = cur.fetchall()
            return [dict(zip(STUDENT_COLUMNS, [str(v or "").strip() for v in r])) for r in rows]
        finally:
            conn.close()

    def _build_tuple(self, data):
        usn = normalize_usn(data.get("USN", ""))
        return (
            str(data.get("Dep", "")).strip(),
            str(data.get("Course", "")).strip(),
            str(data.get("Year", "")).strip(),
            str(data.get("Semester", "")).strip(),
            usn,
            str(data.get("Name", "")).strip(),
            str(data.get("Division", "")).strip(),
            str(data.get("Gender", "")).strip(),
            str(data.get("Dob", "")).strip(),
            str(data.get("Email", "")).strip(),
            str(data.get("Phone", "")).strip(),
            str(data.get("Address", "")).strip(),
            str(data.get("Teacher", "")).strip(),
            str(data.get("PhotoSample", "No")).strip() or "No",
        )

    def add_student(self, data):
        rec = self._build_tuple(data)
        conn, kind = self._connect()
        ph = self._placeholder(kind)
        placeholders = ", ".join([ph] * len(STUDENT_COLUMNS))
        try:
            cur = conn.cursor()
            cur.execute(f"INSERT INTO student VALUES ({placeholders})", rec)
            conn.commit()
        finally:
            conn.close()

    def update_student(self, data):
        rec = self._build_tuple(data)
        usn = rec[4]
        conn, kind = self._connect()
        ph = self._placeholder(kind)
        try:
            cur = conn.cursor()
            cur.execute(
                f"""UPDATE student SET
                    Dep={ph}, Course={ph}, Year={ph}, Semester={ph}, Name={ph},
                    Division={ph}, Gender={ph}, Dob={ph}, Email={ph}, Phone={ph},
                    Address={ph}, Teacher={ph}, PhotoSample={ph}
                    WHERE USN={ph}""",
                (
                    rec[0], rec[1], rec[2], rec[3], rec[5],
                    rec[6], rec[7], rec[8], rec[9], rec[10],
                    rec[11], rec[12], rec[13], usn,
                ),
            )
            affected = cur.rowcount
            conn.commit()
            return affected
        finally:
            conn.close()

    def upsert_photo_sample(self, data):
        rec = list(self._build_tuple(data))
        rec[13] = "Yes"
        usn = rec[4]
        conn, kind = self._connect()
        ph = self._placeholder(kind)
        try:
            cur = conn.cursor()
            cur.execute(f"SELECT USN FROM student WHERE USN={ph}", (usn,))
            exists = cur.fetchone() is not None
            if exists:
                cur.execute(
                    f"""UPDATE student SET
                        Dep={ph}, Course={ph}, Year={ph}, Semester={ph}, Name={ph},
                        Division={ph}, Gender={ph}, Dob={ph}, Email={ph}, Phone={ph},
                        Address={ph}, Teacher={ph}, PhotoSample={ph}
                        WHERE USN={ph}""",
                    (
                        rec[0], rec[1], rec[2], rec[3], rec[5],
                        rec[6], rec[7], rec[8], rec[9], rec[10],
                        rec[11], rec[12], "Yes", usn,
                    ),
                )
            else:
                placeholders = ", ".join([ph] * len(STUDENT_COLUMNS))
                cur.execute(f"INSERT INTO student VALUES ({placeholders})", tuple(rec))
            conn.commit()
        finally:
            conn.close()

    def delete_student(self, usn):
        usn = normalize_usn(usn)
        conn, kind = self._connect()
        ph = self._placeholder(kind)
        try:
            cur = conn.cursor()
            cur.execute(f"DELETE FROM student WHERE USN={ph}", (usn,))
            affected = cur.rowcount
            conn.commit()
        finally:
            conn.close()
        remove_student_photos(usn)
        return affected

    def get_students_map(self):
        return {
            normalize_usn(s["USN"]): (s["Name"], s["Dep"])
            for s in self.list_students()
            if s.get("USN")
        }


repo = StudentRepository()


def remove_student_photos(usn):
    usn = normalize_usn(usn)
    if not os.path.isdir(DATA_DIR):
        return
    for p in glob.glob(os.path.join(DATA_DIR, f"user.{usn}.*.jpg")):
        try:
            os.remove(p)
        except OSError:
            pass


def decode_base64_image(data_url):
    """Decode a browser canvas data URL (JPEG/PNG) into an OpenCV BGR image."""
    if not data_url:
        return None
    if "," in data_url:
        _, encoded = data_url.split(",", 1)
    else:
        encoded = data_url
    raw = base64.b64decode(encoded)
    arr = np.frombuffer(raw, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def detect_largest_face(img_bgr):
    """Return (box_dict_or_None, gray_image) for the largest face in a frame."""
    cascade = _get_cascade()
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    detect_gray = cv2.equalizeHist(gray)
    faces = cascade.detectMultiScale(
        detect_gray, scaleFactor=1.15, minNeighbors=4, minSize=(50, 50)
    )
    if len(faces) == 0:
        return None, gray
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return (int(x), int(y), int(w), int(h)), gray


def save_face_sample(usn, img_bgr, sample_index, clear_existing=False):
    """Crop, resize, and save one training sample image for a student USN."""
    usn = normalize_usn(usn)
    if not is_valid_usn(usn):
        return {"saved": False, "error": "USN must follow format like 4GW25CS097."}

    box, gray = detect_largest_face(img_bgr)
    if box is None:
        return {"saved": False, "error": "No face detected. Please face the camera."}

    x, y, w, h = box
    os.makedirs(DATA_DIR, exist_ok=True)
    if clear_existing:
        remove_student_photos(usn)

    cropped = gray[y : y + h, x : x + w]
    resized = cv2.resize(cropped, FACE_SIZE, interpolation=cv2.INTER_AREA)
    out_path = os.path.join(DATA_DIR, f"user.{usn}.{int(sample_index)}.jpg")
    cv2.imwrite(out_path, resized)
    return {
        "saved": True,
        "usn": usn,
        "sample_index": int(sample_index),
        "box": {"x": x, "y": y, "w": w, "h": h},
    }


def get_dataset_summary():
    """Return per-USN sample counts and filenames from data/."""
    if not os.path.isdir(DATA_DIR):
        return {}
    summary = {}
    for file in sorted(os.listdir(DATA_DIR)):
        if not file.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        parts = file.split(".")
        if len(parts) >= 4 and parts[0].lower() == "user":
            usn = normalize_usn(parts[1])
            summary.setdefault(usn, []).append(file)
    return summary


def train_lbph_model():
    """Train LBPH classifier on registered dataset images and save classifier.xml + labels.json."""
    if not os.path.isdir(DATA_DIR):
        raise ValueError("Dataset directory 'data/' not found. Capture student photos first.")

    registered_usns = set(repo.get_students_map().keys())
    faces = []
    sample_usns = []
    skipped = set()

    for file in sorted(os.listdir(DATA_DIR)):
        if not file.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        parts = file.split(".")
        if len(parts) < 4 or parts[0].lower() != "user":
            continue
        usn = normalize_usn(parts[1])
        if not usn:
            continue
        if registered_usns and usn not in registered_usns:
            skipped.add(usn)
            continue

        img_path = os.path.join(DATA_DIR, file)
        try:
            img = Image.open(img_path).convert("L")
            arr = np.array(img, "uint8")
        except Exception:
            continue

        processed = preprocess_face(arr)
        if processed is not None:
            faces.append(processed)
            sample_usns.append(usn)

    if not faces:
        if skipped:
            raise ValueError(
                f"Photos exist only for unregistered USN(s): {sorted(skipped)}. Register them in Student Details first."
            )
        raise ValueError("No valid training photos found in 'data/'. Capture photo samples first.")

    unique_usns = sorted(set(sample_usns))
    usn_to_label = {usn: idx for idx, usn in enumerate(unique_usns, start=1)}
    label_to_usn = {idx: usn for usn, idx in usn_to_label.items()}
    ids_np = np.array([usn_to_label[u] for u in sample_usns], dtype=np.int32)

    with _LOCK:
        clf = cv2.face.LBPHFaceRecognizer_create()
        clf.train(faces, ids_np)
        clf.write(CLASSIFIER_PATH)
        save_label_map(label_to_usn)
        _MODEL_CACHE["mtime"] = None

    return {
        "samples_trained": len(faces),
        "usns": unique_usns,
        "skipped_usns": sorted(skipped),
    }


def _load_model_cached():
    if not os.path.exists(CLASSIFIER_PATH):
        raise FileNotFoundError("Missing classifier.xml. Please train the dataset first.")
    labels = load_label_map()
    if not labels:
        raise FileNotFoundError("Missing labels.json. Please train the dataset first.")

    mtime = os.path.getmtime(CLASSIFIER_PATH)
    with _LOCK:
        if _MODEL_CACHE["clf"] is None or _MODEL_CACHE["mtime"] != mtime:
            clf = cv2.face.LBPHFaceRecognizer_create()
            clf.read(CLASSIFIER_PATH)
            _MODEL_CACHE["clf"] = clf
            _MODEL_CACHE["labels"] = labels
            _MODEL_CACHE["mtime"] = mtime
        return _MODEL_CACHE["clf"], _MODEL_CACHE["labels"]


def read_attendance_csv():
    """Return list of 6-element attendance rows from shreyaaa.csv."""
    rows = []
    if not os.path.exists(ATTENDANCE_CSV_PATH):
        return rows
    with open(ATTENDANCE_CSV_PATH, mode="r", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            if not row or all(x.strip() == "" for x in row):
                continue
            first = str(row[0]).strip().lower()
            if first in ("id", "usn", "attendanceid", "attendance id"):
                continue
            if len(row) >= 7:
                row = [row[0], row[2], row[3], row[4], row[5], row[6]]
            if len(row) >= 6:
                rows.append([str(c).strip() for c in row[:6]])
    return rows


def write_attendance_csv(rows):
    """Overwrite shreyaaa.csv with standard 6-column header and rows."""
    with _LOCK:
        with open(ATTENDANCE_CSV_PATH, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["USN", "Name", "Department", "Time", "Date", "Status"])
            for row in rows:
                writer.writerow([str(c).strip() for c in row[:6]])


def parse_uploaded_csv(file_bytes):
    """Parse an uploaded CSV file (6-col or legacy 7-col) into clean 6-col rows."""
    text = file_bytes.decode("utf-8-sig", errors="replace")
    rows = []
    for row in csv.reader(io.StringIO(text)):
        if not row or all(x.strip() == "" for x in row):
            continue
        first = str(row[0]).strip().lower()
        if first in ("id", "usn", "attendanceid", "attendance id"):
            continue
        if len(row) >= 7:
            row = [row[0], row[2], row[3], row[4], row[5], row[6]]
        if len(row) >= 6:
            rows.append([str(c).strip() for c in row[:6]])
    return rows


def mark_attendance_csv(usn, name, dep):
    """Mark a student Present once per calendar day in shreyaaa.csv."""
    now = datetime.now()
    today_str = now.strftime("%d/%m/%Y")
    time_str = now.strftime("%H:%M:%S")
    usn_str = normalize_usn(usn)

    with _LOCK:
        existing = read_attendance_csv()
        for r in existing:
            if normalize_usn(r[0]) == usn_str and str(r[4]).strip() == today_str:
                return False

        file_exists = (
            os.path.exists(ATTENDANCE_CSV_PATH)
            and os.path.getsize(ATTENDANCE_CSV_PATH) > 0
        )
        if file_exists:
            with open(ATTENDANCE_CSV_PATH, "rb+") as fb:
                fb.seek(-1, os.SEEK_END)
                if fb.read(1) not in (b"\n", b"\r"):
                    fb.write(b"\r\n")

        with open(ATTENDANCE_CSV_PATH, mode="a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["USN", "Name", "Department", "Time", "Date", "Status"])
            writer.writerow([usn_str, name, dep, time_str, today_str, "Present"])
        return True


def recognize_faces_in_frame(img_bgr):
    """Detect and recognize faces in a browser frame, returning overlays and marking attendance."""
    cascade = _get_cascade()
    clf, labels = _load_model_cached()
    students = repo.get_students_map()

    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    detect_gray = cv2.equalizeHist(gray)
    features = cascade.detectMultiScale(
        detect_gray, scaleFactor=1.1, minNeighbors=4, minSize=(50, 50)
    )

    today_str = datetime.now().strftime("%d/%m/%Y")
    existing_today = {
        normalize_usn(r[0])
        for r in read_attendance_csv()
        if str(r[4]).strip() == today_str
    }

    detections = []
    seen_usns = set()

    for x, y, w, h in features:
        roi = gray[y : y + h, x : x + w]
        face_input = preprocess_face(roi)
        if face_input is None:
            continue

        with _LOCK:
            lbl_id, distance = clf.predict(face_input)

        usn = labels.get(lbl_id)
        if distance < RECOGNITION_DISTANCE_THRESHOLD and usn:
            info = students.get(usn)
            conf_pct = max(0, min(100, int(round(100 * (1 - distance / 100.0)))))
            if info:
                name, dep = info
                seen_usns.add(usn)
                _STREAKS[usn] += 1
                marked_now = False
                if _STREAKS[usn] >= 2:
                    marked_now = mark_attendance_csv(usn, name, dep)
                    if marked_now:
                        existing_today.add(usn)

                detections.append(
                    {
                        "x": int(x),
                        "y": int(y),
                        "w": int(w),
                        "h": int(h),
                        "recognized": True,
                        "in_db": True,
                        "usn": usn,
                        "name": name,
                        "dep": dep,
                        "confidence": conf_pct,
                        "distance": round(float(distance), 2),
                        "attendance_marked": usn in existing_today,
                        "marked_now": marked_now,
                    }
                )
            else:
                detections.append(
                    {
                        "x": int(x),
                        "y": int(y),
                        "w": int(w),
                        "h": int(h),
                        "recognized": True,
                        "in_db": False,
                        "usn": usn,
                        "name": "Not in DB",
                        "dep": "Retrain Model",
                        "confidence": conf_pct,
                        "distance": round(float(distance), 2),
                        "attendance_marked": False,
                        "marked_now": False,
                    }
                )
        else:
            detections.append(
                {
                    "x": int(x),
                    "y": int(y),
                    "w": int(w),
                    "h": int(h),
                    "recognized": False,
                    "in_db": False,
                    "usn": "Unknown",
                    "name": "Unknown Face",
                    "dep": "",
                    "confidence": 0,
                    "distance": round(float(distance), 2),
                    "attendance_marked": False,
                    "marked_now": False,
                }
            )

    for u in list(_STREAKS.keys()):
        if u not in seen_usns:
            _STREAKS[u] = 0

    return {
        "frame_width": int(img_bgr.shape[1]),
        "frame_height": int(img_bgr.shape[0]),
        "faces": detections,
    }
