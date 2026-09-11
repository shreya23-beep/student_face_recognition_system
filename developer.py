from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
from tkinter import messagebox
import mysql.connector
import cv2

class Developer:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        # ================== Header Title ==================
        title_lbl = Label(self.root, text="DEVELOPER INFO", font=("times new roman", 35, "bold"), bg="white", fg="darkgreen")
        title_lbl.place(x=0, y=0, width=1530, height=45)

        # ================== Background Image ==================
        img_bg = Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\sofware-developer-thinking-while-touching-beard-while-typing-laptop-sitting-desk-with-multiple-screens-parsing-code-focused-database-admin-working-with-team-coding-background_482257-33556.avif")
        img_bg = img_bg.resize((1530, 720), Image.LANCZOS)
        self.photoimg_bg = ImageTk.PhotoImage(img_bg)

        bg_lbl = Label(self.root, image=self.photoimg_bg)
        bg_lbl.place(x=0, y=45, width=1530, height=720)

        # ================== Maximized Profile Card Frame ==================
        # Shifted left slightly (x=740) to fit a massive 750px wide profile card frame cleanly
        main_frame = Frame(bg_lbl, bd=4, bg="white", relief=RIDGE)
        main_frame.place(x=740, y=10, width=750, height=700)

        # ================== Massive Profile Image ==================
        # Photo upscaled to an ultra-large 450x450 pixel scale
        # Centering Calculation: (750 frame width - 450 photo width) / 2 = 150 offset margin
        img_profile = Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-26 at 9.32.36 PM.jpeg")
        img_profile = img_profile.resize((450, 450), Image.LANCZOS)
        self.photoimg_profile = ImageTk.PhotoImage(img_profile)

        profile_lbl = Label(main_frame, image=self.photoimg_profile, bg="white", bd=3, relief=SOLID)
        profile_lbl.place(x=150, y=20, width=500, height=500)

        # ================== Clear Bold Information Text Layout ==================
        # Repositioned lower (y=490+) to align directly beneath the huge 450px photo footprint
        dev_name = Label(main_frame, text="Hello, I'm Shreya S", font=("times new roman", 26, "bold"), bg="white", fg="black")
        dev_name.place(x=10, y=550, width=730)

        

if __name__ == "__main__":
    root = Tk()
    obj = Developer(root)
    root.mainloop()