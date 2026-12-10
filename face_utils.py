import json
import os
import re
import threading
import time
import cv2
import mysql.connector
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
HAARCASCADE_PATH = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
CLASSIFIER_PATH = os.path.join(BASE_DIR, "classifier.xml")
LABELS_PATH = os.path.join(BASE_DIR, "labels.json")
ATTENDANCE_CSV_PATH = os.path.join(BASE_DIR, "shreyaaa.csv")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BANNER_IMAGE_PATH = os.path.join(ASSETS_DIR, "banner.jpg")


def asset_path(filename):
    """Return absolute path to a bundled asset image inside assets/."""
    return os.path.join(ASSETS_DIR, filename)

FACE_SIZE = (200, 200)
# Upper bound for LBPH distance on 200x200 histogram-equalized grayscale faces.
# Lower distance = closer match; values >= 60 are treated as unknown.
RECOGNITION_DISTANCE_THRESHOLD = 60.0

# Example USN format: 4GW25CS097
USN_PATTERN = re.compile(r"^[0-9][A-Z]{2}[0-9]{2}[A-Z]{2,3}[0-9]{3}$")

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", "plmqaz999"),
    "database": os.environ.get("DB_NAME", "face_recognizer"),
    "connection_timeout": 3,
}


def get_db_connection():
    """Return a new MySQL connection using project configuration."""
    return mysql.connector.connect(**DB_CONFIG)


def normalize_usn(raw_usn):
    """Strip whitespace and uppercase a USN string."""
    return str(raw_usn).strip().upper()


def is_valid_usn(raw_usn):
    """Validate USN format such as 4GW25CS097."""
    return bool(USN_PATTERN.fullmatch(normalize_usn(raw_usn)))


def save_label_map(label_map):
    """Persist integer-label-to-USN mapping as JSON for LBPH recognition."""
    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in label_map.items()}, f, indent=2)


def load_label_map():
    """Load integer-label-to-USN mapping from JSON, returning {} if unavailable."""
    if not os.path.exists(LABELS_PATH):
        return {}
    try:
        with open(LABELS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {int(k): normalize_usn(v) for k, v in data.items()}
    except Exception:
        return {}


def preprocess_face(face_img):
    """Normalize a cropped face ROI to a 200x200 histogram-equalized grayscale array."""
    if face_img is None or face_img.size == 0:
        return None
    if len(face_img.shape) == 3:
        gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
    else:
        gray = face_img
    resized = cv2.resize(gray, FACE_SIZE, interpolation=cv2.INTER_AREA)
    return cv2.equalizeHist(resized)


def load_photo(path, size):
    """Load and resize an image for Tkinter, returning None if missing or unreadable."""
    if not path or not os.path.exists(path):
        return None
    try:
        from PIL import ImageTk

        img = Image.open(path)
        img = img.resize(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None


def create_image_label(
    parent, path, size, fallback_text="Image Unavailable", bg="lightgray", fg="black"
):
    """Create a Tkinter Label with an image if available, or a safe fallback label."""
    from tkinter import Label

    photo = load_photo(path, size)
    if photo is not None:
        lbl = Label(parent, image=photo, bd=0)
        lbl.image = photo  # keep reference so Tk does not garbage-collect it
        return lbl, photo
    lbl = Label(parent, text=fallback_text, bg=bg, fg=fg, font=("Arial", 12))
    return lbl, None


def create_back_button(parent, window):
    """Place a consistent Back button on a sub-window header to return to the main menu."""
    from tkinter import Button

    btn = Button(
        parent,
        text="< Back",
        command=window.destroy,
        cursor="hand2",
        font=("times new roman", 13, "bold"),
        bg="darkblue",
        fg="white",
        activebackground="blue",
        activeforeground="white",
    )
    btn.place(x=15, y=5, width=100, height=35)
    return btn


class CameraStream:
    """Non-blocking camera reader with backend fallback so Windows read() never hangs."""

    def __init__(self, index=0, timeout=4.0):
        self.cap = None
        self._lock = threading.Lock()
        self._frame = None
        self._ret = False
        self._running = False
        self._thread = None
        self._open(index, timeout)

    def _open(self, index, timeout):
        for backend in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
            cap = cv2.VideoCapture(index, backend)
            if not cap.isOpened():
                cap.release()
                continue
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            result = {}

            def _probe():
                result["val"] = cap.read()

            t = threading.Thread(target=_probe, daemon=True)
            t.start()
            t.join(timeout=timeout)
            if t.is_alive():
                # Avoid blocking UI if a driver backend hung inside read()
                threading.Thread(target=cap.release, daemon=True).start()
                continue

            ret, frame = result.get("val", (False, None))
            if ret and frame is not None:
                self.cap = cap
                self._ret = True
                self._frame = frame
                self._running = True
                self._thread = threading.Thread(target=self._reader_loop, daemon=True)
                self._thread.start()
                return
            cap.release()

    def _reader_loop(self):
        while self._running and self.cap is not None:
            ret, frame = self.cap.read()
            with self._lock:
                self._ret = ret
                if ret and frame is not None:
                    self._frame = frame
            if not ret:
                time.sleep(0.02)

    def is_opened(self):
        return self.cap is not None and self._running

    def read(self):
        with self._lock:
            if self._frame is None:
                return False, None
            return self._ret, self._frame.copy()

    def release(self):
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=1.0)
        if self.cap is not None:
            self.cap.release()
            self.cap = None
