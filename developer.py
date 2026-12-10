from tkinter import *

from face_utils import create_back_button, create_image_label, load_photo


class Developer:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        # ================== Header Title ==================
        title_lbl = Label(
            self.root,
            text="DEVELOPER INFO",
            font=("times new roman", 35, "bold"),
            bg="white",
            fg="darkgreen",
        )
        title_lbl.place(x=0, y=0, width=1530, height=45)
        create_back_button(title_lbl, self.root)

        # ================== Background Image ==================
        self.photoimg_bg = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\sofware-developer-thinking-while-touching-beard-while-typing-laptop-sitting-desk-with-multiple-screens-parsing-code-focused-database-admin-working-with-team-coding-background_482257-33556.avif",
            (1530, 720),
        )
        if self.photoimg_bg is not None:
            bg_lbl = Label(self.root, image=self.photoimg_bg)
        else:
            bg_lbl = Label(self.root, bg="white")
        bg_lbl.place(x=0, y=45, width=1530, height=720)

        # ================== Maximized Profile Card Frame ==================
        main_frame = Frame(bg_lbl, bd=4, bg="white", relief=RIDGE)
        main_frame.place(x=740, y=10, width=750, height=700)

        profile_lbl, self.photoimg_profile = create_image_label(
            main_frame,
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-26 at 9.32.36 PM.jpeg",
            (450, 450),
            fallback_text="Developer Profile",
            bg="lightgray",
        )
        profile_lbl.config(bd=3, relief=SOLID)
        profile_lbl.place(x=150, y=20, width=500, height=500)

        dev_name = Label(
            main_frame,
            text="Hello, I'm Shreya S",
            font=("times new roman", 26, "bold"),
            bg="white",
            fg="black",
        )
        dev_name.place(x=10, y=550, width=730)


if __name__ == "__main__":
    root = Tk()
    obj = Developer(root)
    root.mainloop()
