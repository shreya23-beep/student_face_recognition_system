import os
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
from time import strftime
from datetime import datetime
import cv2
import mysql.connector
import numpy as np
from PIL import Image, ImageTk


class Face_Recognition:

    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        # Top Banner Title
        title_lbl = Label(
            self.root,
            text="FACE RECOGNITION",
            font=("times new roman", 35, "bold"),
            bg="white",
            fg="darkgreen",
        )
        title_lbl.place(x=0, y=0, width=1530, height=45)

        # 1st Image Panel (Left Side)
        left_path = r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.59.43 AM.jpeg"
        if os.path.exists(left_path):
            try:
                img_top = Image.open(left_path)
                img_top = img_top.resize((650, 700), Image.LANCZOS)
                self.photoimg_top = ImageTk.PhotoImage(img_top)
                f_lbl = Label(self.root, image=self.photoimg_top)
            except Exception as e:
                f_lbl = Label(
                    self.root,
                    text="Left Image Render Error",
                    bg="lightgray",
                    fg="black",
                    font=("Arial", 14),
                )
        else:
            f_lbl = Label(
                self.root,
                text="Left Panel (Image Not Found)",
                bg="darkgray",
                fg="white",
                font=("Arial", 14),
            )
        f_lbl.place(x=0, y=45, width=650, height=700)

        # 2nd Image Panel (Right Side)
        right_path = r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\Screenshot 2026-05-27 213039.png"
        if os.path.exists(right_path):
            try:
                img_bottom = Image.open(right_path)
                img_bottom = img_bottom.resize((950, 700), Image.LANCZOS)
                self.photoimg_bottom = ImageTk.PhotoImage(img_bottom)
                f_lbl_bottom = Label(self.root, image=self.photoimg_bottom)
            except Exception as e:
                f_lbl_bottom = Label(
                    self.root,
                    text="Right Image Render Error",
                    bg="lightgray",
                    fg="black",
                    font=("Arial", 14),
                )
        else:
            f_lbl_bottom = Label(
                self.root,
                text="Right Panel (Image Not Found)",
                bg="gray",
                fg="white",
                font=("Arial", 14),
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

    # ================attendance=========================
    def mark_attendance(self, i, r, n, d):
        file_name = "shreyaaa.csv"
        
        # Create CSV file with header if it doesn't exist
        if not os.path.exists(file_name):
            with open(file_name, "w", newline="\n") as f:
                f.write("ID,Roll,Name,Department,Time,Date,Status\n")

        with open(file_name, "a+", newline="\n") as f:
            f.seek(0)
            myDataList = f.readlines()
            id_list = []
            
            for line in myDataList:
                entry = line.strip().split(",")
                if entry and entry[0]:
                    id_list.append(entry[0])

            # Check if student ID is already marked present today
            if str(i) not in id_list:
                now = datetime.now()
                d1 = now.strftime("%d/%m/%Y")
                dtString = now.strftime("%H:%M:%S")
                f.write(f"{i},{r},{n},{d},{dtString},{d1},Present\n")

    # ======== Face Recognition Function Loop ===================
    def face_recog(self):
        try:
            if not os.path.exists("haarcascade_frontalface_default.xml"):
                messagebox.showerror(
                    "Error",
                    "Missing file: haarcascade_frontalface_default.xml\nPlace it in your project folder.",
                )
                return
            if not os.path.exists("classifier.xml"):
                messagebox.showerror(
                    "Error",
                    "Missing file: classifier.xml\nPlease train the model dataset first.",
                )
                return

            try:
                faceCascade = cv2.CascadeClassifier(
                    "haarcascade_frontalface_default.xml"
                )
                clf = cv2.face.LBPHFaceRecognizer_create()
                clf.read("classifier.xml")
            except AttributeError:
                messagebox.showerror(
                    "OpenCV Module Error",
                    "Your OpenCV installation is missing the 'face' modules!",
                )
                return
            except Exception as ex:
                messagebox.showerror(
                    "Model Load Error", f"Error reading xml files:\n{ex}"
                )
                return

            try:
                conn = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="plmqaz999",
                    database="face_recognizer",
                )
                my_cursor = conn.cursor()
            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    f"Could not connect to MySQL Database Server:\n{e}",
                )
                return

            # Inner Processing Helper
            def draw_boundary(img, classifier, scaleFactor, minNeighbors, clf):
                gray_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                features = classifier.detectMultiScale(
                    gray_image, scaleFactor, minNeighbors
                )

                for x, y, w, h in features:
                    # Predict ID and confidence distance rating
                    lbl_id, distance = clf.predict(
                        gray_image[y : y + h, x : x + w]
                    )

                    print(
                        f"[Diagnostic] Predicted ID: {lbl_id} | Distance Value: {distance:.2f}"
                    )

                    # Lower distance = better match confidence
                    if distance < 110:
                        try:
                            query = "SELECT Name, Roll, Dep FROM student WHERE Student_id=%s"
                            my_cursor.execute(query, (str(lbl_id),))
                            row = my_cursor.fetchone()

                            if row:
                                n = str(row[0])  # Name
                                r = str(row[1])  # Roll
                                d = str(row[2])  # Dep
                            else:
                                n = f"ID {lbl_id} Missing"
                                r = "Check MySQL"
                                d = "SQL Mismatch"
                        except Exception as db_err:
                            print(f"Database query error: {db_err}")
                            n, r, d = "DB Error", "DB Error", "DB Error"

                        # Draw green bounding box
                        cv2.rectangle(
                            img, (x, y), (x + w, y + h), (0, 255, 0), 3
                        )

                        cv2.putText(
                            img,
                            f"ID:{lbl_id}",
                            (x, y - 80),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.8,
                            (255, 255, 255),
                            2,
                        )
                        cv2.putText(
                            img,
                            f"Roll:{r}",
                            (x, y - 55),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.8,
                            (255, 255, 255),
                            2,
                        )
                        cv2.putText(
                            img,
                            f"Name:{n}",
                            (x, y - 30),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.8,
                            (255, 255, 255),
                            2,
                        )
                        cv2.putText(
                            img,
                            f"Department:{d}",
                            (x, y - 5),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.8,
                            (255, 255, 255),
                            2,
                        )

                        # Write record to CSV if found
                        if "Missing" not in n and "Error" not in n:
                            self.mark_attendance(lbl_id, r, n, d)

                    else:
                        # Draw red bounding box for unrecognized faces
                        cv2.rectangle(
                            img, (x, y), (x + w, y + h), (0, 0, 255), 3
                        )
                        cv2.putText(
                            img,
                            "Unknown Face",
                            (x, y - 30),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.8,
                            (0, 0, 255),
                            2,
                        )
                        cv2.putText(
                            img,
                            f"Dist: {int(distance)}",
                            (x, y - 5),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.8,
                            (0, 0, 255),
                            2,
                        )

                return img

            # Open Video Stream
            video_cap = cv2.VideoCapture(0)
            if not video_cap.isOpened():
                conn.close()
                messagebox.showerror("Hardware Error", "Webcam access failed!")
                return

            while True:
                ret, img = video_cap.read()
                if not ret:
                    break

                img = draw_boundary(img, faceCascade, 1.1, 10, clf)
                cv2.imshow("Welcome to face recognition", img)

                if (
                    cv2.waitKey(1) & 0xFF == ord("q")
                    or cv2.getWindowProperty(
                        "Welcome to face recognition", cv2.WND_PROP_VISIBLE
                    )
                    < 1
                ):
                    break

            video_cap.release()
            cv2.destroyAllWindows()
            conn.close()

        except Exception as absolute_error:
            messagebox.showerror(
                "Execution Crash",
                f"An unexpected error occurred:\n\n{absolute_error}",
            )


if __name__ == "__main__":
    root = Tk()
    obj = Face_Recognition(root)
    root.mainloop()