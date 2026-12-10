import glob
import os
from tkinter import *
from tkinter import messagebox, ttk
import cv2

from face_utils import (
    DATA_DIR,
    FACE_SIZE,
    HAARCASCADE_PATH,
    CameraStream,
    create_back_button,
    create_image_label,
    get_db_connection,
    is_valid_usn,
    load_photo,
    normalize_usn,
)


class Student:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        # ============variables==================
        self.var_dep = StringVar()
        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_semester = StringVar()
        self.var_usn = StringVar()
        self.var_std_name = StringVar()
        self.var_div = StringVar()
        self.var_gender = StringVar()
        self.var_dob = StringVar()
        self.var_email = StringVar()
        self.var_phone = StringVar()
        self.var_address = StringVar()
        self.var_teacher = StringVar()
        self.var_radio1 = StringVar(value="No")
        self.var_search_by = StringVar()
        self.var_search_txt = StringVar()

        top_frame = Frame(self.root, bg="white")
        top_frame.place(x=0, y=0, relwidth=1, height=130)

        f_lbl, self.photoimg = create_image_label(
            top_frame,
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.32.39 AM.jpeg",
            (500, 130),
            fallback_text="Student Management",
            bg="white",
        )
        f_lbl.place(relx=0.5, rely=0.5, anchor="center", width=500, height=130)

        # bg img
        self.photoimg1 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.01.15 AM.jpeg",
            (1530, 710),
        )
        if self.photoimg1 is not None:
            bg_img = Label(self.root, image=self.photoimg1)
        else:
            bg_img = Label(self.root, bg="white")
        bg_img.place(x=0, y=130, width=1530, height=710)

        title_lbl = Label(
            bg_img,
            text="STUDENT MANAGEMENT SYSTEM",
            font=("times new roman", 35, "bold"),
            bg="white",
            fg="darkgreen",
        )
        title_lbl.place(x=0, y=0, width=1530, height=45)
        create_back_button(title_lbl, self.root)

        main_frame = Frame(bg_img, bd=2, bg="white")
        main_frame.place(x=20, y=50, width=1480, height=600)

        # Left label frame
        Left_frame = LabelFrame(
            main_frame,
            bd=2,
            relief=RIDGE,
            text="Student Details",
            font=("times new roman", 12, "bold"),
        )
        Left_frame.place(x=10, y=10, width=730, height=580)

        f_lbl_left, self.photoimg_left = create_image_label(
            Left_frame,
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 12.16.52 PM.jpeg",
            (715, 115),
            fallback_text="Student Registration",
            bg="lightgray",
        )
        f_lbl_left.place(x=5, y=0, width=715, height=115)

        # current course
        current_course_frame = LabelFrame(
            Left_frame,
            bd=2,
            relief=RIDGE,
            text="Current course information",
            font=("times new roman", 12, "bold"),
        )
        current_course_frame.place(x=5, y=120, width=715, height=115)

        # department
        dep_label = Label(
            current_course_frame, text="Department", font=("times new roman", 12, "bold")
        )
        dep_label.grid(row=0, column=0, padx=10, sticky=W)

        dep_combo = ttk.Combobox(
            current_course_frame,
            textvariable=self.var_dep,
            font=("times new roman", 12, "bold"),
            state="readonly",
        )
        dep_combo["values"] = (
            "Select Department",
            "CSE",
            "AI-ML",
            "AI-DS",
            "ISE",
            "ECE",
            "EEE",
        )
        dep_combo.current(0)
        dep_combo.grid(row=0, column=1, padx=2, pady=6)

        # course
        course_label = Label(
            current_course_frame,
            text="Course",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        course_label.grid(row=0, column=2, padx=10, sticky=W)

        course_combo = ttk.Combobox(
            current_course_frame,
            textvariable=self.var_course,
            font=("times new roman", 13, "bold"),
            state="readonly",
        )
        course_combo["values"] = ("Select Course", "BE")
        course_combo.current(0)
        course_combo.grid(row=0, column=3, padx=2, pady=6, sticky=W)

        # Year
        year_label = Label(
            current_course_frame,
            text="Year",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        year_label.grid(row=1, column=0, padx=10, sticky=W)

        year_combo = ttk.Combobox(
            current_course_frame,
            textvariable=self.var_year,
            font=("times new roman", 13, "bold"),
            state="readonly",
            width=18,
        )
        year_combo["values"] = (
            "Select Year",
            "2022-23",
            "2023-24",
            "2024-25",
            "2025-26",
            "2026-27",
        )
        year_combo.current(0)
        year_combo.grid(row=1, column=1, padx=2, pady=6, sticky=W)

        # Semester
        semester_label = Label(
            current_course_frame,
            text="Semester",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        semester_label.grid(row=1, column=2, padx=10, sticky=W)

        semester_combo = ttk.Combobox(
            current_course_frame,
            textvariable=self.var_semester,
            font=("times new roman", 13, "bold"),
            state="readonly",
            width=20,
        )
        semester_combo["values"] = (
            "Select Semester",
            "Semester-1",
            "Semester-2",
            "Semester-3",
            "Semester-4",
            "Semester-5",
            "Semester-6",
            "Semester-7",
            "Semester-8",
        )
        semester_combo.current(0)
        semester_combo.grid(row=1, column=3, padx=2, pady=6, sticky=W)

        # Class student information
        class_student_frame = LabelFrame(
            Left_frame,
            bd=2,
            relief=RIDGE,
            text="Class student information",
            font=("times new roman", 12, "bold"),
        )
        class_student_frame.place(x=5, y=240, width=715, height=310)

        # USN
        usn_label = Label(
            class_student_frame,
            text="USN:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        usn_label.grid(row=0, column=0, padx=10, pady=5, sticky=W)

        usn_entry = ttk.Entry(
            class_student_frame,
            textvariable=self.var_usn,
            width=20,
            font=("times new roman", 13, "bold"),
        )
        usn_entry.grid(row=0, column=1, padx=10, pady=5, sticky=W)

        # student name
        studenName_label = Label(
            class_student_frame,
            text="Student Name:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        studenName_label.grid(row=0, column=2, padx=10, pady=5, sticky=W)

        studentName_entry = ttk.Entry(
            class_student_frame,
            textvariable=self.var_std_name,
            width=20,
            font=("times new roman", 13, "bold"),
        )
        studentName_entry.grid(row=0, column=3, padx=10, pady=5, sticky=W)

        # class division
        class_div_label = Label(
            class_student_frame,
            text="Class Division:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        class_div_label.grid(row=1, column=0, padx=10, pady=5, sticky=W)

        div_combo = ttk.Combobox(
            class_student_frame,
            textvariable=self.var_div,
            font=("times new roman", 13, "bold"),
            state="readonly",
            width=18,
        )
        div_combo["values"] = ("Select", "A", "B", "C", "D", "E", "F", "G", "H", "I")
        div_combo.current(0)
        div_combo.grid(row=1, column=1, padx=10, pady=5, sticky=W)

        # Gender
        gender_label = Label(
            class_student_frame,
            text="Gender:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        gender_label.grid(row=1, column=2, padx=10, pady=5, sticky=W)

        gender_combo = ttk.Combobox(
            class_student_frame,
            textvariable=self.var_gender,
            font=("times new roman", 13, "bold"),
            state="readonly",
            width=18,
        )
        gender_combo["values"] = ("Select", "Male", "Female", "Other")
        gender_combo.current(0)
        gender_combo.grid(row=1, column=3, padx=10, pady=5, sticky=W)

        # DOB
        dob_label = Label(
            class_student_frame,
            text="DOB:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        dob_label.grid(row=2, column=0, padx=10, pady=5, sticky=W)

        dob_entry = ttk.Entry(
            class_student_frame,
            textvariable=self.var_dob,
            width=20,
            font=("times new roman", 13, "bold"),
        )
        dob_entry.grid(row=2, column=1, padx=10, pady=5, sticky=W)

        # Email
        email_label = Label(
            class_student_frame,
            text="Email:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        email_label.grid(row=2, column=2, padx=10, pady=5, sticky=W)

        email_entry = ttk.Entry(
            class_student_frame,
            textvariable=self.var_email,
            width=20,
            font=("times new roman", 13, "bold"),
        )
        email_entry.grid(row=2, column=3, padx=10, pady=5, sticky=W)

        # phone no
        phone_label = Label(
            class_student_frame,
            text="Phone No:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        phone_label.grid(row=3, column=0, padx=10, pady=5, sticky=W)

        phone_entry = ttk.Entry(
            class_student_frame,
            textvariable=self.var_phone,
            width=20,
            font=("times new roman", 13, "bold"),
        )
        phone_entry.grid(row=3, column=1, padx=10, pady=5, sticky=W)

        # Address
        address_label = Label(
            class_student_frame,
            text="Address:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        address_label.grid(row=3, column=2, padx=10, pady=5, sticky=W)

        address_entry = ttk.Entry(
            class_student_frame,
            textvariable=self.var_address,
            width=20,
            font=("times new roman", 13, "bold"),
        )
        address_entry.grid(row=3, column=3, padx=10, pady=5, sticky=W)

        # Teacher name
        teacher_label = Label(
            class_student_frame,
            text="Teacher Name:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        teacher_label.grid(row=4, column=0, padx=10, pady=5, sticky=W)

        teacher_entry = ttk.Entry(
            class_student_frame,
            textvariable=self.var_teacher,
            width=20,
            font=("times new roman", 13, "bold"),
        )
        teacher_entry.grid(row=4, column=1, padx=10, pady=5, sticky=W)

        # Radio Buttons
        radionbtn1 = ttk.Radiobutton(
            class_student_frame,
            variable=self.var_radio1,
            text="Take Photo Sample",
            value="Yes",
        )
        radionbtn1.grid(row=4, column=2, padx=10, pady=5, sticky=W)

        radionbtn2 = ttk.Radiobutton(
            class_student_frame,
            variable=self.var_radio1,
            text="No Photo Sample",
            value="No",
        )
        radionbtn2.grid(row=4, column=3, padx=10, pady=5, sticky=W)

        # Buttons Frame
        btn_frame = Frame(class_student_frame, bd=2, relief=RIDGE, bg="white")
        btn_frame.place(x=0, y=205, width=710, height=38)

        save_btn = Button(
            btn_frame,
            text="Save",
            command=self.add_data,
            width=17,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        save_btn.grid(row=0, column=0)

        update_btn = Button(
            btn_frame,
            text="Update",
            command=self.update_data,
            width=17,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        update_btn.grid(row=0, column=1)

        delete_btn = Button(
            btn_frame,
            text="Delete",
            command=self.delete_data,
            width=17,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        delete_btn.grid(row=0, column=2)

        reset_btn = Button(
            btn_frame,
            text="Reset",
            command=self.reset_data,
            width=17,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        reset_btn.grid(row=0, column=3)

        btn_frame1 = Frame(class_student_frame, bd=2, relief=RIDGE, bg="white")
        btn_frame1.place(x=0, y=245, width=710, height=38)

        take_photo_btn = Button(
            btn_frame1,
            text="Take Photo Sample",
            command=self.generate_dataset,
            width=35,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        take_photo_btn.grid(row=0, column=0)

        update_photo_btn = Button(
            btn_frame1,
            text="Update Photo Sample",
            command=self.generate_dataset,
            width=35,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        update_photo_btn.grid(row=0, column=1)

        # Right label frame
        Right_frame = LabelFrame(
            main_frame,
            bd=2,
            relief=RIDGE,
            text="Student Details",
            font=("times new roman", 12, "bold"),
        )
        Right_frame.place(x=750, y=10, width=720, height=580)

        f_lbl_right, self.photoimg_right = create_image_label(
            Right_frame,
            r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\Screenshot 2026-05-13 233341.png",
            (705, 120),
            fallback_text="Student Records",
            bg="lightgray",
        )
        f_lbl_right.place(x=5, y=0, width=705, height=120)

        # ======= Search System =======
        Search_frame = LabelFrame(
            Right_frame,
            bd=2,
            bg="white",
            relief="ridge",
            text="Search System",
            font=("times new roman", 12, "bold"),
        )
        Search_frame.place(x=5, y=125, width=705, height=70)

        search_label = Label(
            Search_frame,
            text="Search By:",
            font=("times new roman", 14, "bold"),
            bg="red",
            fg="white",
        )
        search_label.grid(row=0, column=0, padx=8, pady=5, sticky="w")

        search_combo = ttk.Combobox(
            Search_frame,
            textvariable=self.var_search_by,
            font=("times new roman", 12, "bold"),
            state="readonly",
            width=11,
        )
        search_combo["values"] = ("Select", "USN", "Name", "Phone_No")
        search_combo.current(0)
        search_combo.grid(row=0, column=1, padx=4, pady=8, sticky="w")

        search_entry = ttk.Entry(
            Search_frame,
            textvariable=self.var_search_txt,
            width=15,
            font=("times new roman", 12, "bold"),
        )
        search_entry.grid(row=0, column=2, padx=6, pady=5, sticky="w")

        search_btn = Button(
            Search_frame,
            text="Search",
            command=self.search_data,
            width=11,
            font=("times new roman", 12, "bold"),
            bg="blue",
            fg="white",
        )
        search_btn.grid(row=0, column=3, padx=4)

        showAll_btn = Button(
            Search_frame,
            text="Show All",
            command=self.fetch_data,
            width=11,
            font=("times new roman", 12, "bold"),
            bg="blue",
            fg="white",
        )
        showAll_btn.grid(row=0, column=4, padx=4)

        # ==================table frame==================
        table_frame = Frame(Right_frame, bd=2, bg="white", relief=RIDGE)
        table_frame.place(x=5, y=200, width=705, height=350)

        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)

        # Order must match MySQL student table columns:
        # Dep, Course, Year, Semester, USN, Name, Division, Gender, Dob, Email, Phone, Address, Teacher, PhotoSample
        self.student_table = ttk.Treeview(
            table_frame,
            columns=(
                "dep",
                "course",
                "year",
                "sem",
                "usn",
                "name",
                "div",
                "gender",
                "dob",
                "email",
                "phone",
                "address",
                "teacher",
                "photo",
            ),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set,
            height=10,
        )

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)

        scroll_x.config(command=self.student_table.xview)
        scroll_y.config(command=self.student_table.yview)

        self.student_table.heading("dep", text="Department")
        self.student_table.heading("course", text="Course")
        self.student_table.heading("year", text="Year")
        self.student_table.heading("sem", text="Semester")
        self.student_table.heading("usn", text="USN")
        self.student_table.heading("name", text="Name")
        self.student_table.heading("div", text="Division")
        self.student_table.heading("gender", text="Gender")
        self.student_table.heading("dob", text="DOB")
        self.student_table.heading("email", text="Email")
        self.student_table.heading("phone", text="Phone")
        self.student_table.heading("address", text="Address")
        self.student_table.heading("teacher", text="Teacher")
        self.student_table.heading("photo", text="PhotoSampleStatus")
        self.student_table["show"] = "headings"

        for col in (
            "dep",
            "course",
            "year",
            "sem",
            "usn",
            "name",
            "div",
            "gender",
            "dob",
            "email",
            "phone",
            "address",
            "teacher",
        ):
            self.student_table.column(col, width=110)
        self.student_table.column("photo", width=150)

        self.student_table.pack(fill=BOTH, expand=1)
        self.student_table.bind("<ButtonRelease-1>", self.get_cursor)
        self.fetch_data()

    def _validate_inputs(self):
        """Validate required fields and USN format (e.g. 4GW25CS097)."""
        dep = self.var_dep.get().strip()
        name = self.var_std_name.get().strip()
        usn = normalize_usn(self.var_usn.get())

        if dep == "Select Department" or not name or not usn:
            messagebox.showerror(
                "Error",
                "Department, USN, and Student Name are required.",
                parent=self.root,
            )
            return None

        if not is_valid_usn(usn):
            messagebox.showerror(
                "Invalid USN",
                "USN must follow the format like 4GW25CS097.",
                parent=self.root,
            )
            return None

        self.var_usn.set(usn)
        return usn

    def _student_tuple(self, usn, photo_status=None):
        """Build ordered student record tuple matching the MySQL table columns."""
        photo = (
            photo_status
            if photo_status is not None
            else (self.var_radio1.get().strip() or "No")
        )
        return (
            self.var_dep.get().strip(),
            self.var_course.get().strip(),
            self.var_year.get().strip(),
            self.var_semester.get().strip(),
            usn,
            self.var_std_name.get().strip(),
            self.var_div.get().strip(),
            self.var_gender.get().strip(),
            self.var_dob.get().strip(),
            self.var_email.get().strip(),
            self.var_phone.get().strip(),
            self.var_address.get().strip(),
            self.var_teacher.get().strip(),
            photo,
        )

    # =================function declaration==================
    def add_data(self):
        usn = self._validate_inputs()
        if usn is None:
            return

        try:
            conn = get_db_connection()
            my_cursor = conn.cursor()
            my_cursor.execute(
                "INSERT INTO student VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                self._student_tuple(usn),
            )
            conn.commit()
            conn.close()
            self.fetch_data()
            messagebox.showinfo(
                "Success",
                "Student details have been added successfully.",
                parent=self.root,
            )
        except Exception as es:
            messagebox.showerror("Error", f"Due to: {es}", parent=self.root)

    # ======================Fetch Data==========================
    def fetch_data(self):
        try:
            conn = get_db_connection()
            my_cursor = conn.cursor()
            my_cursor.execute("SELECT * FROM student")
            data = my_cursor.fetchall()
            conn.close()

            self.student_table.delete(*self.student_table.get_children())
            for row in data:
                self.student_table.insert("", END, values=row)
        except Exception as es:
            messagebox.showerror(
                "Database Error", f"Could not load students:\n{es}", parent=self.root
            )

    def search_data(self):
        column_map = {
            "USN": "USN",
            "Name": "Name",
            "Phone_No": "Phone",
        }
        col = column_map.get(self.var_search_by.get())
        term = self.var_search_txt.get().strip()
        if not col:
            messagebox.showwarning(
                "Warning", "Please select a search field.", parent=self.root
            )
            return
        if not term:
            self.fetch_data()
            return

        try:
            conn = get_db_connection()
            my_cursor = conn.cursor()
            my_cursor.execute(f"SELECT * FROM student WHERE {col} LIKE %s", (f"%{term}%",))
            data = my_cursor.fetchall()
            conn.close()

            self.student_table.delete(*self.student_table.get_children())
            for row in data:
                self.student_table.insert("", END, values=row)
        except Exception as es:
            messagebox.showerror("Search Error", f"Due to: {es}", parent=self.root)

    # =================get cursor===============
    def get_cursor(self, event=""):
        cursor_focus = self.student_table.focus()
        if not cursor_focus:
            return
        content = self.student_table.item(cursor_focus)
        data = content.get("values")
        if not data or len(data) < 14:
            return

        self.var_dep.set(data[0])
        self.var_course.set(data[1])
        self.var_year.set(data[2])
        self.var_semester.set(data[3])
        self.var_usn.set(data[4])
        self.var_std_name.set(data[5])
        self.var_div.set(data[6])
        self.var_gender.set(data[7])
        self.var_dob.set(data[8])
        self.var_email.set(data[9])
        self.var_phone.set(data[10])
        self.var_address.set(data[11])
        self.var_teacher.set(data[12])
        self.var_radio1.set(data[13] if data[13] in ("Yes", "No") else "No")

    # ====Update function=======
    def update_data(self):
        usn = self._validate_inputs()
        if usn is None:
            return

        try:
            update_confirm = messagebox.askyesno(
                "Update", "Do you want to update this student's details?", parent=self.root
            )
            if not update_confirm:
                return

            conn = get_db_connection()
            my_cursor = conn.cursor()
            rec = self._student_tuple(usn)
            my_cursor.execute(
                """UPDATE student SET
                   Dep=%s, Course=%s, Year=%s, Semester=%s, Name=%s, Division=%s,
                   Gender=%s, Dob=%s, Email=%s, Phone=%s, Address=%s,
                   Teacher=%s, PhotoSample=%s
                   WHERE USN=%s""",
                (
                    rec[0],
                    rec[1],
                    rec[2],
                    rec[3],
                    rec[5],
                    rec[6],
                    rec[7],
                    rec[8],
                    rec[9],
                    rec[10],
                    rec[11],
                    rec[12],
                    rec[13],
                    rec[4],
                ),
            )
            affected = my_cursor.rowcount
            conn.commit()
            conn.close()
            self.fetch_data()
            if affected == 0:
                messagebox.showwarning(
                    "Not Found",
                    f"No student found with USN {usn}. Click Save to add a new student.",
                    parent=self.root,
                )
            else:
                messagebox.showinfo(
                    "Success", "Student details successfully updated.", parent=self.root
                )
        except Exception as es:
            messagebox.showerror("Error", f"Due to: {es}", parent=self.root)

    def _remove_student_photos(self, usn):
        """Delete dataset photo files belonging to a specific student USN."""
        if not os.path.isdir(DATA_DIR):
            return
        pattern = os.path.join(DATA_DIR, f"user.{usn}.*.jpg")
        for img_path in glob.glob(pattern):
            try:
                os.remove(img_path)
            except OSError:
                pass

    # delete function
    def delete_data(self):
        usn = normalize_usn(self.var_usn.get())
        if not usn:
            messagebox.showerror("Error", "USN is required.", parent=self.root)
            return

        try:
            delete_confirm = messagebox.askyesno(
                "Student Delete",
                f"Do you want to delete student {usn} and their photo samples?",
                parent=self.root,
            )
            if not delete_confirm:
                return

            conn = get_db_connection()
            my_cursor = conn.cursor()
            my_cursor.execute("DELETE FROM student WHERE USN=%s", (usn,))
            conn.commit()
            conn.close()

            self._remove_student_photos(usn)
            self.fetch_data()
            self.reset_data()
            messagebox.showinfo(
                "Delete",
                "Successfully deleted student details. Please click Train Data if needed.",
                parent=self.root,
            )
        except Exception as es:
            messagebox.showerror("Error", f"Due to: {es}", parent=self.root)

    # reset
    def reset_data(self):
        self.var_dep.set("Select Department")
        self.var_course.set("Select Course")
        self.var_year.set("Select Year")
        self.var_semester.set("Select Semester")
        self.var_usn.set("")
        self.var_std_name.set("")
        self.var_div.set("Select")
        self.var_gender.set("Select")
        self.var_dob.set("")
        self.var_email.set("")
        self.var_phone.set("")
        self.var_address.set("")
        self.var_teacher.set("")
        self.var_radio1.set("No")

    # ==================Generate data set or Take photo samples===============
    def generate_dataset(self):
        usn = self._validate_inputs()
        if usn is None:
            return

        if not os.path.exists(HAARCASCADE_PATH):
            messagebox.showerror(
                "Error",
                f"Missing Haar Cascade file:\n{HAARCASCADE_PATH}",
                parent=self.root,
            )
            return

        face_classifier = cv2.CascadeClassifier(HAARCASCADE_PATH)
        if face_classifier.empty():
            messagebox.showerror(
                "Error",
                "Failed to load haarcascade_frontalface_default.xml.",
                parent=self.root,
            )
            return

        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            cap = CameraStream(0)
            if not cap.is_opened():
                messagebox.showerror(
                    "Hardware Error",
                    "Could not access webcam. Please check that no other app is using it.",
                    parent=self.root,
                )
                return

            window_name = "Take Photo Sample - Position Face & Click START"
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(window_name, 760, 560)
            cv2.moveWindow(window_name, 385, 110)
            cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)

            state = {"capturing": False, "cancel": False, "start_rect": None, "cancel_rect": None}

            def _on_mouse(event, mx, my, flags, param):
                if event != cv2.EVENT_LBUTTONDOWN:
                    return
                sr = state["start_rect"]
                cr = state["cancel_rect"]
                if not state["capturing"] and sr and sr[0] <= mx <= sr[2] and sr[1] <= my <= sr[3]:
                    state["capturing"] = True
                elif cr and cr[0] <= mx <= cr[2] and cr[1] <= my <= cr[3]:
                    state["cancel"] = True

            cv2.setMouseCallback(window_name, _on_mouse)

            img_id = 0
            target_samples = 5
            cleared_old = False
            try:
                while True:
                    ret, my_frame = cap.read()
                    if not ret or my_frame is None:
                        continue

                    gray = cv2.cvtColor(my_frame, cv2.COLOR_BGR2GRAY)
                    detect_gray = cv2.equalizeHist(gray)
                    faces = face_classifier.detectMultiScale(
                        detect_gray, scaleFactor=1.15, minNeighbors=4, minSize=(50, 50)
                    )

                    preview = my_frame.copy()
                    fh, fw = preview.shape[:2]
                    start_rect = (fw // 2 - 190, fh - 60, fw // 2 - 15, fh - 15)
                    cancel_rect = (fw // 2 + 15, fh - 60, fw // 2 + 190, fh - 15)
                    state["start_rect"] = start_rect
                    state["cancel_rect"] = cancel_rect

                    if not state["capturing"]:
                        if len(faces) > 0:
                            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
                            cv2.rectangle(preview, (x, y), (x + w, y + h), (0, 255, 0), 2)
                            status_text = "Face Ready! Click START or press SPACE"
                            status_color = (0, 255, 0)
                        else:
                            status_text = "Adjust yourself in front of the camera"
                            status_color = (0, 165, 255)

                        cv2.putText(
                            preview,
                            status_text,
                            (20, 35),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.7,
                            status_color,
                            2,
                        )

                        # Draw clickable START and CANCEL buttons
                        cv2.rectangle(preview, (start_rect[0], start_rect[1]), (start_rect[2], start_rect[3]), (0, 160, 0), -1)
                        cv2.rectangle(preview, (start_rect[0], start_rect[1]), (start_rect[2], start_rect[3]), (255, 255, 255), 2)
                        cv2.putText(preview, "START", (start_rect[0] + 42, start_rect[1] + 31), cv2.FONT_HERSHEY_COMPLEX, 0.75, (255, 255, 255), 2)

                        cv2.rectangle(preview, (cancel_rect[0], cancel_rect[1]), (cancel_rect[2], cancel_rect[3]), (0, 0, 190), -1)
                        cv2.rectangle(preview, (cancel_rect[0], cancel_rect[1]), (cancel_rect[2], cancel_rect[3]), (255, 255, 255), 2)
                        cv2.putText(preview, "CANCEL", (cancel_rect[0] + 34, cancel_rect[1] + 31), cv2.FONT_HERSHEY_COMPLEX, 0.75, (255, 255, 255), 2)
                    else:
                        if not cleared_old:
                            self._remove_student_photos(usn)
                            cleared_old = True

                        if len(faces) > 0:
                            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
                            cropped_gray = gray[y : y + h, x : x + w]
                            face_resized = cv2.resize(
                                cropped_gray, FACE_SIZE, interpolation=cv2.INTER_AREA
                            )

                            img_id += 1
                            file_name_path = os.path.join(
                                DATA_DIR, f"user.{usn}.{img_id}.jpg"
                            )
                            cv2.imwrite(file_name_path, face_resized)

                            cv2.rectangle(preview, (x, y), (x + w, y + h), (0, 255, 0), 2)
                            cv2.putText(
                                preview,
                                f"Capturing {usn}: {img_id}/{target_samples}",
                                (x, max(30, y - 10)),
                                cv2.FONT_HERSHEY_COMPLEX,
                                0.8,
                                (0, 255, 0),
                                2,
                            )
                        else:
                            cv2.putText(
                                preview,
                                "No face detected - look at camera",
                                (20, 40),
                                cv2.FONT_HERSHEY_COMPLEX,
                                0.8,
                                (0, 0, 255),
                                2,
                            )

                    cv2.imshow(window_name, preview)
                    try:
                        self.root.update()
                    except TclError:
                        break

                    wait_ms = 200 if state["capturing"] else 20
                    key = cv2.waitKey(wait_ms) & 0xFF
                    if not state["capturing"] and key in (32, 13, ord("s"), ord("S")):
                        state["capturing"] = True

                    try:
                        visible = cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE)
                    except cv2.error:
                        visible = 0
                    if (
                        state["cancel"]
                        or key in (ord("q"), 27)
                        or visible < 1
                        or img_id >= target_samples
                    ):
                        break
            finally:
                cap.release()
                cv2.destroyAllWindows()

            if img_id == 0:
                if state["cancel"]:
                    messagebox.showinfo("Cancelled", "Photo sample capture was cancelled.", parent=self.root)
                else:
                    messagebox.showwarning(
                        "Warning",
                        "No face samples were captured. Please ensure good lighting and face the camera.",
                        parent=self.root,
                    )
                return

            conn = get_db_connection()
            my_cursor = conn.cursor()
            my_cursor.execute("SELECT USN FROM student WHERE USN=%s", (usn,))
            exists = my_cursor.fetchone() is not None
            rec = self._student_tuple(usn, photo_status="Yes")

            if exists:
                my_cursor.execute(
                    """UPDATE student SET
                       Dep=%s, Course=%s, Year=%s, Semester=%s, Name=%s, Division=%s,
                       Gender=%s, Dob=%s, Email=%s, Phone=%s, Address=%s,
                       Teacher=%s, PhotoSample=%s
                       WHERE USN=%s""",
                    (
                        rec[0],
                        rec[1],
                        rec[2],
                        rec[3],
                        rec[5],
                        rec[6],
                        rec[7],
                        rec[8],
                        rec[9],
                        rec[10],
                        rec[11],
                        rec[12],
                        "Yes",
                        usn,
                    ),
                )
            else:
                my_cursor.execute(
                    "INSERT INTO student VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    rec,
                )

            conn.commit()
            conn.close()
            self.var_radio1.set("Yes")
            self.fetch_data()

            messagebox.showinfo(
                "Result",
                f"Captured {img_id} photo samples for USN {usn}!\nPlease click 'Train Data' next to update the recognizer.",
                parent=self.root,
            )
        except Exception as es:
            messagebox.showerror("Error", f"Due to: {es}", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = Student(root)
    root.mainloop()
