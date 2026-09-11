from tkinter import*
from tkinter import ttk
from PIL import Image,ImageTk
import tkinter
import os
from time import strftime
from datetime import datetime
from student import Student
from train import Train
from face_recognition import Face_Recognition
from attendance import Attendance
from developer import Developer
from help import Help


class Face_Recognition_System:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        img=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\102023-lead-image-facial-recognition-gt (1).jpg")
        img=img.resize((720,200),Image.LANCZOS)
        self.photoimg=ImageTk.PhotoImage(img)

        f_lbl=Label(self.root,image=self.photoimg)
        f_lbl.place(relx=0.5,rely=0.1,anchor="center")
        f_lbl.place(x=0,y=0,width=720,height=200)
        
        #bg img
        img1=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.01.15 AM.jpeg")
        img1=img1.resize((1530,714),Image.LANCZOS)
        self.photoimg1=ImageTk.PhotoImage(img1)

        bg_img=Label(self.root,image=self.photoimg1)
        bg_img.place(x=0,y=200,width=1530,height=714)

        title_lbl=Label(bg_img,text="FACE RECOGNITION ATTENDANCE SYSTEM SOFTWARE",font=("times new roman",35,"bold"),bg="blue",fg="white")
        title_lbl.place(x=0,y=0,width=1530,height=50)

     #==========Time============
        def time():
            string = strftime('%H:%M:%S %p')
            lbl.config(text = string)
            lbl.after(1000, time)

        lbl = Label(title_lbl, font = ('times new roman',14, 'bold'),background = 'white',foreground = 'blue')
        lbl.place(x=0,y=(-15),width=110,height=50)
        time()


        #student button
        img2=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 12.16.52 PM.jpeg")
        img2=img2.resize((220,220),Image.LANCZOS)
        self.photoimg2=ImageTk.PhotoImage(img2)

        b1=Button(bg_img,image=self.photoimg2,command=self.student_details,cursor="hand2")
        b1.place(x=200,y=50,width=220,height=220)

        b1_1=Button(bg_img,text="Student Details",command=self.student_details,cursor="hand2",font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=200,y=250,width=220,height=40)

        #Detect Face Button
        img3=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.28.45 AM.jpeg")
        img3=img3.resize((220,220),Image.LANCZOS)
        self.photoimg3=ImageTk.PhotoImage(img3)

        b1=Button(bg_img,image=self.photoimg3,cursor="hand2",command=self.face_data)
        b1.place(x=500,y=50,width=220,height=220)

        b1_1=Button(bg_img,text="Face Recognition",command=self.face_data,cursor="hand2",font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=500,y=250,width=220,height=40)

        #Attedance Face Button
        img4=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.28.21 AM.jpeg")
        img4=img4.resize((220,220),Image.LANCZOS)
        self.photoimg4=ImageTk.PhotoImage(img4)

        b1=Button(bg_img,image=self.photoimg4,cursor="hand2",command=self.attendance_data)
        b1.place(x=800,y=50,width=220,height=220)

        b1_1=Button(bg_img,text="Attendance",cursor="hand2",command=self.attendance_data,font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=800,y=250,width=220,height=40)

        #Help Face Button
        img5=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.34.48 AM.jpeg")
        img5=img5.resize((220,220),Image.LANCZOS)
        self.photoimg5=ImageTk.PhotoImage(img5)

        b1=Button(bg_img,image=self.photoimg5,cursor="hand2",command=self.help_data)
        b1.place(x=1100,y=50,width=220,height=220)

        b1_1=Button(bg_img,text="Help Desk",cursor="hand2",command=self.help_data,font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=1100,y=250,width=220,height=40)

        #Train Face Button
        img6=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.29.05 AM.jpeg")
        img6=img6.resize((220,220),Image.LANCZOS)
        self.photoimg6=ImageTk.PhotoImage(img6)

        b1=Button(bg_img,image=self.photoimg6,cursor="hand2",command=self.train_data)
        b1.place(x=200,y=300,width=220,height=220)

        b1_1=Button(bg_img,text="Train Data",cursor="hand2",command=self.train_data,font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=200,y=500,width=220,height=40)


        #Photos Face Button
        img7=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.36.11 AM.jpeg")
        img7=img7.resize((220,220),Image.LANCZOS)
        self.photoimg7=ImageTk.PhotoImage(img7)

        b1=Button(bg_img,image=self.photoimg7,cursor="hand2",command=self.open_img)
        b1.place(x=500,y=300,width=220,height=220)

        b1_1=Button(bg_img,text="Photos",cursor="hand2",command=self.open_img,font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=500,y=500,width=220,height=40)


        #Developer Face Button
        img8=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.32.51 AM.jpeg")
        img8=img8.resize((220,220),Image.LANCZOS)
        self.photoimg8=ImageTk.PhotoImage(img8)

        b1=Button(bg_img,image=self.photoimg8,cursor="hand2",command=self.developer_data)
        b1.place(x=800,y=300,width=220,height=220)

        b1_1=Button(bg_img,text="Developer",cursor="hand2",command=self.developer_data,font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=800,y=500,width=220,height=40) 

        #Exit Face Button
        img9=Image.open(r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.34.18 AM.jpeg")
        img9=img9.resize((220,220),Image.LANCZOS)
        self.photoimg9=ImageTk.PhotoImage(img9)

        b1=Button(bg_img,image=self.photoimg9,cursor="hand2",command=self.iExit)
        b1.place(x=1100,y=300,width=220,height=220)

        b1_1=Button(bg_img,text="Exit",cursor="hand2",command=self.iExit,font=("times new roman",15,"bold"),bg="white",fg="blue")
        b1_1.place(x=1100,y=500,width=220,height=40) 

    def open_img(self):
        os.startfile("data")


    def iExit(self):
        self.iExit=tkinter.messagebox.askyesno("Face Recognition","Are you sure exit this project",parent=self.root)
        if self.iExit>0:
            self.root.destroy()
        else:
            return


    
#===================Function Buttons=====================

    def student_details (self):
        self.new_window=Toplevel(self.root)
        self.app=Student(self.new_window)


    def train_data (self):
        self.new_window=Toplevel(self.root)
        self.app=Train(self.new_window)

   
    def face_data (self):
        self.new_window=Toplevel(self.root)
        self.app=Face_Recognition(self.new_window)


    def attendance_data (self):
        self.new_window=Toplevel(self.root)
        self.app=Attendance(self.new_window)


    def developer_data (self):
        self.new_window=Toplevel(self.root)
        self.app=Developer(self.new_window)


    def help_data (self):
        self.new_window=Toplevel(self.root)
        self.app=Help(self.new_window)



if __name__== "__main__":
    root=Tk()
    obj=Face_Recognition_System(root)
    root.mainloop()