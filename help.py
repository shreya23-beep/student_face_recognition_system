from tkinter import *

from face_utils import create_back_button, load_photo


class Help:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        # ================== Header Title ==================
        title_lbl = Label(
            self.root,
            text="HELP DESK",
            font=("times new roman", 35, "bold"),
            bg="white",
            fg="darkgreen",
        )
        title_lbl.place(x=0, y=0, width=1530, height=45)
        create_back_button(title_lbl, self.root)

        # ================== Background Image ==================
        self.photoimg_bg = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\Screenshot 2026-05-27 205841.png",
            (1530, 720),
        )
        if self.photoimg_bg is not None:
            bg_lbl = Label(self.root, image=self.photoimg_bg)
        else:
            bg_lbl = Label(self.root, bg="white")
        bg_lbl.place(x=0, y=45, width=1530, height=720)

        dev_name = Label(
            bg_lbl,
            text="Email:sshreyaa23@gmail.com",
            font=("times new roman", 26, "bold"),
            bg="white",
            fg="black",
        )
        dev_name.place(x=550, y=300)


if __name__ == "__main__":
    root = Tk()
    obj = Help(root)
    root.mainloop()
