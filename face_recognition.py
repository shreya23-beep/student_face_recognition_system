import csv
import os
from collections import Counter
from datetime import datetime
from tkinter import *
from tkinter import messagebox
import cv2

from face_utils import (
    ATTENDANCE_CSV_PATH,
    CLASSIFIER_PATH,
    HAARCASCADE_PATH,
    RECOGNITION_DISTANCE_THRESHOLD,
    CameraStream,
    create_back_button,
    create_image_label,
    get_db_connection,
    load_label_map,
    normalize_usn,
    preprocess_face,
)


class Face_Recognition:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")
        self._marked_today = set()
        self._recognizing = False

        # Top Banner Title
        title_lbl = Label(
            self.root,
            text="FACE RECOGNITION",
            font=("times new roman", 35, "bold"),
            bg="white",
            fg="darkgreen",
        )
        title_lbl.place(x=0, y=0, width=1530, height=45)
        create_back_button(title_lbl, self.root)

        # 1st Image Panel (Left Side)
        f_lbl, self.photoimg_top = create_image_label(
            self.root,
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.59.43 AM.jpeg",
            (650, 700),
            fallback_text="Left Panel (Image Not Found)",
            bg="darkgray",
            fg="white",
        )
        f_lbl.place(x=0, y=45, width=650, height=700)

        # 2nd Image Panel (Right Side)
        f_lbl_bottom, self.photoimg_bottom = create_image_label(
            self.root,
            r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\Screenshot 2026-05-27 213039.png",
            (950, 700),
            fallback_text="Right Panel (Image Not Found)",
            bg="gray",
            fg="white",
        )
        f_lbl_bottom.place(x=650, y=45, width=950, height=700)

        # Action Button
        b1_1 = Button(
            self.root,
            text="Face Recognition",
            command=self.face_recog,
            cursor="hand2",
            font=("times new roman", 18, "bold"),
            bg="blue",
            fg="white",
            activebackground="darkblue",
            activeforeground="white",
        )
        b1_1.place(x=1025, y=685, width=200, height=40)
        b1_1.lift()

    def _load_marked_today(self, today_str):
        """Read today's marked (usn, date) pairs from the attendance CSV."""
        marked = set()
        if not os.path.exists(ATTENDANCE_CSV_PATH):
            return marked

        with open(ATTENDANCE_CSV_PATH, mode="r", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 6:
                    usn = normalize_usn(row[0])
                    # Date is column index 4 in 6-col format, or index 5 in legacy 7-col format
                    date_val = str(row[-2]).strip()
                    if usn and usn.lower() not in ("id", "usn", "attendanceid"):
                        if date_val == today_str:
                            marked.add((usn, today_str))
        return marked

    # ================attendance=========================
    def mark_attendance(self, usn, name, dep):
        now = datetime.now()
        today_str = now.strftime("%d/%m/%Y")
        time_str = now.strftime("%H:%M:%S")
        usn_str = normalize_usn(usn)

        if not self._marked_today:
            self._marked_today = self._load_marked_today(today_str)

        key = (usn_str, today_str)
        if key in self._marked_today:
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

        self._marked_today.add(key)
        return True

    def _load_students_map(self):
        """Fetch all students once into a dict keyed by normalized USN."""
        conn = get_db_connection()
        try:
            my_cursor = conn.cursor()
            my_cursor.execute("SELECT USN, Name, Dep FROM student")
            rows = my_cursor.fetchall()
        finally:
            conn.close()

        students = {}
        for usn, name, dep in rows:
            students[normalize_usn(usn)] = (
                str(name).strip(),
                str(dep).strip(),
            )
        return students

    # ======== Face Recognition Function Loop ===================
    def face_recog(self):
        if self._recognizing:
            return
        self._recognizing = True
        try:
            if not os.path.exists(HAARCASCADE_PATH):
                messagebox.showerror(
                    "Error",
                    f"Missing file: {HAARCASCADE_PATH}\nPlace it in your project folder.",
                    parent=self.root,
                )
                return
            if not os.path.exists(CLASSIFIER_PATH):
                messagebox.showerror(
                    "Error",
                    f"Missing file: {CLASSIFIER_PATH}\nPlease train the model dataset first.",
                    parent=self.root,
                )
                return

            label_map = load_label_map()
            if not label_map:
                messagebox.showerror(
                    "Error",
                    "Missing or empty USN label map (labels.json).\nPlease click 'Train Data' first.",
                    parent=self.root,
                )
                return

            try:
                faceCascade = cv2.CascadeClassifier(HAARCASCADE_PATH)
                if faceCascade.empty():
                    raise ValueError("Haar cascade XML is empty or invalid.")
                clf = cv2.face.LBPHFaceRecognizer_create()
                clf.read(CLASSIFIER_PATH)
            except AttributeError:
                messagebox.showerror(
                    "OpenCV Module Error",
                    "Your OpenCV installation is missing the 'face' modules!",
                    parent=self.root,
                )
                return
            except Exception as ex:
                messagebox.showerror(
                    "Model Load Error", f"Error reading xml files:\n{ex}", parent=self.root
                )
                return

            try:
                students_by_usn = self._load_students_map()
            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    f"Could not connect to MySQL Database Server:\n{e}",
                    parent=self.root,
                )
                return

            self._marked_today = self._load_marked_today(datetime.now().strftime("%d/%m/%Y"))
            frame_streaks = Counter()
            required_streak = 5

            def draw_boundary(img):
                gray_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                detect_gray = cv2.equalizeHist(gray_image)
                features = faceCascade.detectMultiScale(
                    detect_gray, scaleFactor=1.1, minNeighbors=4, minSize=(50, 50)
                )

                seen_this_frame = set()
                for x, y, w, h in features:
                    roi = gray_image[y : y + h, x : x + w]
                    face_input = preprocess_face(roi)
                    if face_input is None:
                        continue

                    lbl_id, distance = clf.predict(face_input)
                    usn = label_map.get(lbl_id)

                    if distance < RECOGNITION_DISTANCE_THRESHOLD and usn:
                        student_info = students_by_usn.get(usn)
                        conf_pct = max(0, min(100, int(round(100 * (1 - distance / 100.0)))))

                        if student_info:
                            n, d = student_info
                            seen_this_frame.add(usn)
                            frame_streaks[usn] += 1

                            if frame_streaks[usn] >= required_streak:
                                self.mark_attendance(usn, n, d)

                            color = (0, 255, 0)
                            lines = [
                                f"USN:{usn} ({conf_pct}%)",
                                f"Name:{n}",
                                f"Dept:{d}",
                            ]
                            if (usn, datetime.now().strftime("%d/%m/%Y")) in self._marked_today:
                                lines.append("Attendance: Marked")
                        else:
                            color = (0, 165, 255)
                            lines = [
                                f"USN {usn} Not in DB",
                                "Retrain Model",
                            ]

                        cv2.rectangle(img, (x, y), (x + w, y + h), color, 3)
                        if y >= 25 * len(lines) + 10:
                            start_y = y - 25 * (len(lines) - 1) - 8
                        else:
                            start_y = y + h + 24

                        for idx, text in enumerate(lines):
                            cv2.putText(
                                img,
                                text,
                                (x, start_y + idx * 25),
                                cv2.FONT_HERSHEY_COMPLEX,
                                0.7,
                                (255, 255, 255),
                                2,
                            )
                    else:
                        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 3)
                        text_y = y - 30 if y >= 40 else y + h + 25
                        cv2.putText(
                            img,
                            "Unknown Face",
                            (x, text_y),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.8,
                            (0, 0, 255),
                            2,
                        )
                        cv2.putText(
                            img,
                            f"Dist: {distance:.1f}",
                            (x, text_y + 25),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.7,
                            (0, 0, 255),
                            2,
                        )

                for u in list(frame_streaks.keys()):
                    if u not in seen_this_frame:
                        frame_streaks[u] = 0

                return img

            video_cap = CameraStream(0)
            if not video_cap.is_opened():
                messagebox.showerror(
                    "Hardware Error",
                    "Webcam access failed! Please make sure no other app is using the camera.",
                    parent=self.root,
                )
                return

            window_name = "Welcome to face recognition (Press Q or Esc to exit)"
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(window_name, 800, 600)
            cv2.moveWindow(window_name, 365, 95)
            cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)

            try:
                while True:
                    ret, img = video_cap.read()
                    if not ret or img is None:
                        break

                    img = draw_boundary(img)
                    cv2.imshow(window_name, img)

                    try:
                        self.root.update()
                    except TclError:
                        break

                    key = cv2.waitKey(15) & 0xFF
                    try:
                        visible = cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE)
                    except cv2.error:
                        visible = 0
                    if key in (ord("q"), 13, 27) or visible < 1:
                        break
            finally:
                video_cap.release()
                cv2.destroyAllWindows()

        except Exception as absolute_error:
            messagebox.showerror(
                "Execution Crash",
                f"An unexpected error occurred:\n\n{absolute_error}",
                parent=self.root,
            )
        finally:
            self._recognizing = False


if __name__ == "__main__":
    root = Tk()
    obj = Face_Recognition(root)
    root.mainloop()
