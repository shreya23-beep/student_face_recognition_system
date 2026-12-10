import os
from time import strftime
from tkinter import *
from tkinter import messagebox

from attendance import Attendance
from developer import Developer
from face_recognition import Face_Recognition
from face_utils import BANNER_IMAGE_PATH, DATA_DIR, create_image_label, load_photo
from help import Help
from student import Student
from train import Train


class Face_Recognition_System:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        # Centered top banner frame
        top_frame = Frame(self.root, bg="#031b4e")
        top_frame.place(x=0, y=0, relwidth=1, height=200)

        f_lbl, self.photoimg = create_image_label(
            top_frame,
            BANNER_IMAGE_PATH,
            (710, 200),
            fallback_text="Face Recognition System",
            bg="#031b4e",
            fg="white",
        )
        f_lbl.place(relx=0.5, rely=0.5, anchor="center", width=710, height=200)

        # bg img
        self.photoimg1 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.01.15 AM.jpeg",
            (1530, 714),
        )
        if self.photoimg1 is not None:
            bg_img = Label(self.root, image=self.photoimg1)
        else:
            bg_img = Label(self.root, bg="white")
        bg_img.place(x=0, y=200, width=1530, height=714)

        header_frame = Frame(bg_img, bg="blue")
        header_frame.place(x=0, y=0, width=1530, height=50)

        title_lbl = Label(
            header_frame,
            text="FACE RECOGNITION ATTENDANCE SYSTEM SOFTWARE",
            font=("times new roman", 28, "bold"),
            bg="blue",
            fg="white",
        )
        title_lbl.place(x=160, y=0, width=1360, height=50)

        # ==========Time============
        def time():
            string = strftime("%I:%M:%S %p")
            lbl.config(text=string)
            lbl.after(1000, time)

        lbl = Label(
            header_frame,
            font=("times new roman", 14, "bold"),
            background="white",
            foreground="blue",
        )
        lbl.place(x=10, y=5, width=140, height=40)
        time()

        # student button
        self.photoimg2 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 12.16.52 PM.jpeg",
            (220, 220),
        )
        b1 = Button(
            bg_img,
            image=self.photoimg2,
            text="" if self.photoimg2 else "Students",
            command=self.student_details,
            cursor="hand2",
        )
        b1.place(x=200, y=50, width=220, height=220)

        b1_1 = Button(
            bg_img,
            text="Student Details",
            command=self.student_details,
            cursor="hand2",
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b1_1.place(x=200, y=250, width=220, height=40)

        # Detect Face Button
        self.photoimg3 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.28.45 AM.jpeg",
            (220, 220),
        )
        b2 = Button(
            bg_img,
            image=self.photoimg3,
            text="" if self.photoimg3 else "Recognize",
            cursor="hand2",
            command=self.face_data,
        )
        b2.place(x=500, y=50, width=220, height=220)

        b2_1 = Button(
            bg_img,
            text="Face Recognition",
            command=self.face_data,
            cursor="hand2",
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b2_1.place(x=500, y=250, width=220, height=40)

        # Attendance Face Button
        self.photoimg4 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.28.21 AM.jpeg",
            (220, 220),
        )
        b3 = Button(
            bg_img,
            image=self.photoimg4,
            text="" if self.photoimg4 else "Attendance",
            cursor="hand2",
            command=self.attendance_data,
        )
        b3.place(x=800, y=50, width=220, height=220)

        b3_1 = Button(
            bg_img,
            text="Attendance",
            cursor="hand2",
            command=self.attendance_data,
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b3_1.place(x=800, y=250, width=220, height=40)

        # Help Face Button
        self.photoimg5 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.34.48 AM.jpeg",
            (220, 220),
        )
        b4 = Button(
            bg_img,
            image=self.photoimg5,
            text="" if self.photoimg5 else "Help",
            cursor="hand2",
            command=self.help_data,
        )
        b4.place(x=1100, y=50, width=220, height=220)

        b4_1 = Button(
            bg_img,
            text="Help Desk",
            cursor="hand2",
            command=self.help_data,
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b4_1.place(x=1100, y=250, width=220, height=40)

        # Train Face Button
        self.photoimg6 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.29.05 AM.jpeg",
            (220, 220),
        )
        b5 = Button(
            bg_img,
            image=self.photoimg6,
            text="" if self.photoimg6 else "Train",
            cursor="hand2",
            command=self.train_data,
        )
        b5.place(x=200, y=300, width=220, height=220)

        b5_1 = Button(
            bg_img,
            text="Train Data",
            cursor="hand2",
            command=self.train_data,
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b5_1.place(x=200, y=500, width=220, height=40)

        # Photos Face Button
        self.photoimg7 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.36.11 AM.jpeg",
            (220, 220),
        )
        b6 = Button(
            bg_img,
            image=self.photoimg7,
            text="" if self.photoimg7 else "Photos",
            cursor="hand2",
            command=self.open_img,
        )
        b6.place(x=500, y=300, width=220, height=220)

        b6_1 = Button(
            bg_img,
            text="Photos",
            cursor="hand2",
            command=self.open_img,
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b6_1.place(x=500, y=500, width=220, height=40)

        # Developer Face Button
        self.photoimg8 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.32.51 AM.jpeg",
            (220, 220),
        )
        b7 = Button(
            bg_img,
            image=self.photoimg8,
            text="" if self.photoimg8 else "Developer",
            cursor="hand2",
            command=self.developer_data,
        )
        b7.place(x=800, y=300, width=220, height=220)

        b7_1 = Button(
            bg_img,
            text="Developer",
            cursor="hand2",
            command=self.developer_data,
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b7_1.place(x=800, y=500, width=220, height=40)

        # Exit Face Button
        self.photoimg9 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.34.18 AM.jpeg",
            (220, 220),
        )
        b8 = Button(
            bg_img,
            image=self.photoimg9,
            text="" if self.photoimg9 else "Exit",
            cursor="hand2",
            command=self.iExit,
        )
        b8.place(x=1100, y=300, width=220, height=220)

        b8_1 = Button(
            bg_img,
            text="Exit",
            cursor="hand2",
            command=self.iExit,
            font=("times new roman", 15, "bold"),
            bg="white",
            fg="blue",
        )
        b8_1.place(x=1100, y=500, width=220, height=40)

    def open_img(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        os.startfile(DATA_DIR)

    def iExit(self):
        confirm = messagebox.askyesno(
            "Face Recognition", "Are you sure you want to exit?", parent=self.root
        )
        if confirm:
            self.root.destroy()

    # ===================Function Buttons=====================
    def student_details(self):
        self.new_window = Toplevel(self.root)
        self.app = Student(self.new_window)

    def train_data(self):
        self.new_window = Toplevel(self.root)
        self.app = Train(self.new_window)

    def face_data(self):
        self.new_window = Toplevel(self.root)
        self.app = Face_Recognition(self.new_window)

    def attendance_data(self):
        self.new_window = Toplevel(self.root)
        self.app = Attendance(self.new_window)

    def developer_data(self):
        self.new_window = Toplevel(self.root)
        self.app = Developer(self.new_window)

    def help_data(self):
        self.new_window = Toplevel(self.root)
        self.app = Help(self.new_window)


if __name__ == "__main__":
    root = Tk()
    obj = Face_Recognition_System(root)
    root.mainloop()
