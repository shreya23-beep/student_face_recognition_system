import csv
import os
from tkinter import *
from tkinter import filedialog, messagebox, ttk

from face_utils import (
    BASE_DIR,
    create_back_button,
    create_image_label,
    load_photo,
    normalize_usn,
)


class Attendance:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")
        self.mydata = []
        self.current_csv_path = None

        # ==================== Tkinter Variables ====================
        self.var_atten_usn = StringVar()
        self.var_atten_name = StringVar()
        self.var_atten_dep = StringVar()
        self.var_atten_time = StringVar()
        self.var_atten_date = StringVar()
        self.var_atten_attendance = StringVar()

        # Images
        f_lbl1, self.photoimg = create_image_label(
            self.root,
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.32.39 AM.jpeg",
            (800, 200),
            fallback_text="Attendance System",
            bg="white",
        )
        f_lbl1.place(x=0, y=0, width=800, height=200)

        f_lbl2, self.photoimg1 = create_image_label(
            self.root,
            r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\premium_photo-1663099992211-480782c23e08.avif",
            (800, 200),
            fallback_text="Attendance Records",
            bg="white",
        )
        f_lbl2.place(x=800, y=0, width=800, height=200)

        # bg img
        self.photoimg2 = load_photo(
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 10.01.15 AM.jpeg",
            (1530, 710),
        )
        if self.photoimg2 is not None:
            bg_img = Label(self.root, image=self.photoimg2)
        else:
            bg_img = Label(self.root, bg="white")
        bg_img.place(x=0, y=130, width=1530, height=710)

        title_lbl = Label(
            bg_img,
            text="ATTENDANCE MANAGEMENT SYSTEM",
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
            text="Student Attendance Details",
            font=("times new roman", 12, "bold"),
        )
        Left_frame.place(x=10, y=10, width=730, height=580)

        f_lbl_left, self.photoimg_left = create_image_label(
            Left_frame,
            r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\shutterstock_1077839366_(1).jpg",
            (715, 130),
            fallback_text="Attendance Details",
            bg="lightgray",
        )
        f_lbl_left.place(x=5, y=0, width=715, height=130)

        left_inside_frame = Frame(Left_frame, bd=2, relief=RIDGE, bg="white")
        left_inside_frame.place(x=5, y=135, width=715, height=415)

        # Label entries connected to variables
        usn_label = Label(
            left_inside_frame,
            text="USN:",
            font=("times new roman", 13, "bold"),
            bg="white",
        )
        usn_label.grid(row=0, column=0, padx=10, pady=10, sticky=W)

        self.atten_usn_entry = ttk.Entry(
            left_inside_frame,
            width=22,
            textvariable=self.var_atten_usn,
            font=("times new roman", 13, "bold"),
        )
        self.atten_usn_entry.grid(row=0, column=1, padx=10, pady=10, sticky=W)

        nameLabel = Label(
            left_inside_frame, text="Name:", bg="white", font="comicsansns 11 bold"
        )
        nameLabel.grid(row=0, column=2, padx=10, pady=10, sticky=W)

        self.atten_name = ttk.Entry(
            left_inside_frame,
            width=22,
            textvariable=self.var_atten_name,
            font="comicsansns 11 bold",
        )
        self.atten_name.grid(row=0, column=3, padx=10, pady=10, sticky=W)

        depLabel = Label(
            left_inside_frame,
            text="Department:",
            bg="white",
            font="comicsansns 11 bold",
        )
        depLabel.grid(row=1, column=0, padx=10, pady=10, sticky=W)

        self.atten_dep = ttk.Entry(
            left_inside_frame,
            width=22,
            textvariable=self.var_atten_dep,
            font="comicsansns 11 bold",
        )
        self.atten_dep.grid(row=1, column=1, padx=10, pady=10, sticky=W)

        timeLabel = Label(
            left_inside_frame, text="Time:", bg="white", font="comicsansns 11 bold"
        )
        timeLabel.grid(row=1, column=2, padx=10, pady=10, sticky=W)

        self.atten_time = ttk.Entry(
            left_inside_frame,
            width=22,
            textvariable=self.var_atten_time,
            font="comicsansns 11 bold",
        )
        self.atten_time.grid(row=1, column=3, padx=10, pady=10, sticky=W)

        dateLabel = Label(
            left_inside_frame, text="Date:", bg="white", font="comicsansns 11 bold"
        )
        dateLabel.grid(row=2, column=0, padx=10, pady=10, sticky=W)

        self.atten_date = ttk.Entry(
            left_inside_frame,
            width=22,
            textvariable=self.var_atten_date,
            font="comicsansns 11 bold",
        )
        self.atten_date.grid(row=2, column=1, padx=10, pady=10, sticky=W)

        attendanceLabel = Label(
            left_inside_frame,
            text="Attendance Status:",
            bg="white",
            font="comicsansns 11 bold",
        )
        attendanceLabel.grid(row=2, column=2, padx=10, pady=10, sticky=W)

        self.atten_status = ttk.Combobox(
            left_inside_frame,
            width=20,
            textvariable=self.var_atten_attendance,
            font="comicsansns 11 bold",
            state="readonly",
        )
        self.atten_status["values"] = ("Status", "Present", "Absent")
        self.atten_status.grid(row=2, column=3, padx=10, pady=10, sticky=W)
        self.atten_status.current(0)

        # Buttons Frame
        btn_frame = Frame(left_inside_frame, bd=2, relief=RIDGE, bg="white")
        btn_frame.place(x=0, y=300, width=710, height=40)
        for col_idx in range(5):
            btn_frame.columnconfigure(col_idx, weight=1)

        import_btn = Button(
            btn_frame,
            text="Import csv",
            command=self.importCsv,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        import_btn.grid(row=0, column=0, sticky="ew")

        export_btn = Button(
            btn_frame,
            text="Export csv",
            command=self.exportCsv,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        export_btn.grid(row=0, column=1, sticky="ew")

        update_btn = Button(
            btn_frame,
            text="Update",
            command=self.update_data,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        update_btn.grid(row=0, column=2, sticky="ew")

        delete_btn = Button(
            btn_frame,
            text="Delete",
            command=self.delete_data,
            font=("times new roman", 13, "bold"),
            bg="red",
            fg="white",
        )
        delete_btn.grid(row=0, column=3, sticky="ew")

        reset_btn = Button(
            btn_frame,
            text="Reset",
            command=self.reset_data,
            font=("times new roman", 13, "bold"),
            bg="blue",
            fg="white",
        )
        reset_btn.grid(row=0, column=4, sticky="ew")

        # Right label frame
        Right_frame = LabelFrame(
            main_frame,
            bd=2,
            relief=RIDGE,
            text="Attendance Details",
            font=("times new roman", 12, "bold"),
        )
        Right_frame.place(x=750, y=10, width=720, height=580)

        table_frame = Frame(Right_frame, bd=2, relief=RIDGE, bg="white")
        table_frame.place(x=5, y=5, width=705, height=540)

        # ========scroll bar table==========
        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)

        self.AttendanceReportTable = ttk.Treeview(
            table_frame,
            column=("usn", "name", "department", "time", "date", "attendance"),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set,
        )

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)

        scroll_x.config(command=self.AttendanceReportTable.xview)
        scroll_y.config(command=self.AttendanceReportTable.yview)

        self.AttendanceReportTable.heading("usn", text="USN")
        self.AttendanceReportTable.heading("name", text="Name")
        self.AttendanceReportTable.heading("department", text="Department")
        self.AttendanceReportTable.heading("time", text="Time")
        self.AttendanceReportTable.heading("date", text="Date")
        self.AttendanceReportTable.heading("attendance", text="Attendance")

        self.AttendanceReportTable["show"] = "headings"

        self.AttendanceReportTable.column("usn", width=130)
        self.AttendanceReportTable.column("name", width=130)
        self.AttendanceReportTable.column("department", width=110)
        self.AttendanceReportTable.column("time", width=100)
        self.AttendanceReportTable.column("date", width=100)
        self.AttendanceReportTable.column("attendance", width=100)

        self.AttendanceReportTable.pack(fill=BOTH, expand=1)
        self.AttendanceReportTable.bind("<ButtonRelease-1>", self.get_cursor)

    # ================== Fetch & Display Data Dynamically ==================
    def fetchData(self, rows):
        self.AttendanceReportTable.delete(*self.AttendanceReportTable.get_children())
        for row in rows:
            clean_row = [str(item).strip() for item in row]
            if any(clean_row):
                self.AttendanceReportTable.insert("", END, values=clean_row)

    # ================== Import CSV ==================
    def importCsv(self):
        self.mydata.clear()

        fln = filedialog.askopenfilename(
            initialdir=BASE_DIR,
            title="Open CSV",
            filetypes=(("CSV File", "*.csv"), ("All Files", "*.*")),
            parent=self.root,
        )

        if not fln:
            return

        try:
            with open(fln, mode="r", encoding="utf-8-sig", newline="") as myfile:
                csvread = csv.reader(myfile, delimiter=",")
                for row in csvread:
                    if not row or all(x.strip() == "" for x in row):
                        continue

                    first_val = str(row[0]).strip().lower()
                    if first_val in ("id", "usn", "attendanceid", "attendance id"):
                        continue

                    # Support legacy 7-column CSVs (with Roll at index 1) cleanly
                    if len(row) >= 7:
                        row = [row[0], row[2], row[3], row[4], row[5], row[6]]

                    if len(row) >= 6:
                        self.mydata.append(row[:6])

            self.current_csv_path = fln
            self.fetchData(self.mydata)
            if self.mydata:
                messagebox.showinfo(
                    "Success",
                    f"Successfully loaded {len(self.mydata)} records into table!",
                    parent=self.root,
                )
            else:
                messagebox.showwarning(
                    "Empty File",
                    "No record entries found inside this CSV file.",
                    parent=self.root,
                )

        except Exception as e:
            messagebox.showerror(
                "Error", f"Failed to parse CSV file structure:\n{e}", parent=self.root
            )

    # ================== Cursor Selection Function ==================
    def get_cursor(self, event=""):
        cursor_row = self.AttendanceReportTable.focus()
        if not cursor_row:
            return
        content = self.AttendanceReportTable.item(cursor_row)
        rows = content.get("values")

        if rows and len(rows) >= 6:
            self.var_atten_usn.set(rows[0])
            self.var_atten_name.set(rows[1])
            self.var_atten_dep.set(rows[2])
            self.var_atten_time.set(rows[3])
            self.var_atten_date.set(rows[4])

            status_val = str(rows[5]).strip()
            if status_val in ("Present", "Absent"):
                self.var_atten_attendance.set(status_val)
            else:
                self.var_atten_attendance.set("Status")

    def _write_csv(self, file_path):
        """Write current attendance records to a CSV file."""
        with open(file_path, mode="w", newline="", encoding="utf-8") as myfile:
            csvwriter = csv.writer(myfile, delimiter=",")
            csvwriter.writerow(["USN", "Name", "Department", "Time", "Date", "Status"])
            for row in self.mydata:
                csvwriter.writerow(row)

    # ================== Update Data local state tracking ==================
    def update_data(self):
        cursor_row = self.AttendanceReportTable.focus()
        if not cursor_row:
            messagebox.showwarning(
                "Warning",
                "Please select a record from the table to update.",
                parent=self.root,
            )
            return

        updated_row = [
            normalize_usn(self.var_atten_usn.get()),
            self.var_atten_name.get().strip(),
            self.var_atten_dep.get().strip(),
            self.var_atten_time.get().strip(),
            self.var_atten_date.get().strip(),
            self.var_atten_attendance.get().strip(),
        ]

        if not updated_row[0]:
            messagebox.showerror("Error", "USN is required!", parent=self.root)
            return

        row_idx = self.AttendanceReportTable.index(cursor_row)
        if 0 <= row_idx < len(self.mydata):
            self.mydata[row_idx] = updated_row

        self.fetchData(self.mydata)
        if self.current_csv_path:
            try:
                self._write_csv(self.current_csv_path)
            except Exception as e:
                messagebox.showerror(
                    "Save Error", f"Updated table, but could not save CSV:\n{e}", parent=self.root
                )
                return

        messagebox.showinfo(
            "Success", "Record modified and saved!", parent=self.root
        )

    # ================== Delete Selected Attendance Record(s) ==================
    def delete_data(self):
        selected = self.AttendanceReportTable.selection()
        if not selected:
            focused = self.AttendanceReportTable.focus()
            if focused:
                selected = (focused,)

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a record from the table to delete.",
                parent=self.root,
            )
            return

        confirm = messagebox.askyesno(
            "Delete Attendance",
            f"Do you want to delete the selected {len(selected)} record(s)?",
            parent=self.root,
        )
        if not confirm:
            return

        indices = sorted(
            (self.AttendanceReportTable.index(item) for item in selected), reverse=True
        )
        for idx in indices:
            if 0 <= idx < len(self.mydata):
                self.mydata.pop(idx)

        self.fetchData(self.mydata)
        self.reset_data()

        if self.current_csv_path:
            try:
                self._write_csv(self.current_csv_path)
            except Exception as e:
                messagebox.showerror(
                    "Save Error", f"Deleted from table, but could not update CSV:\n{e}", parent=self.root
                )
                return

        messagebox.showinfo(
            "Deleted", "Selected attendance record(s) deleted.", parent=self.root
        )

    # ================== Export CSV ==================
    def exportCsv(self):
        if len(self.mydata) < 1:
            messagebox.showwarning(
                "No Data",
                "There is no runtime table data loaded here to export.",
                parent=self.root,
            )
            return

        fln = filedialog.asksaveasfilename(
            initialdir=BASE_DIR,
            title="Save CSV File",
            filetypes=(("CSV File", "*.csv"), ("All Files", "*.*")),
            defaultextension=".csv",
            parent=self.root,
        )
        if not fln:
            return

        try:
            self._write_csv(fln)
            messagebox.showinfo(
                "Export Successful",
                f"Saved records database to: {os.path.basename(fln)}",
                parent=self.root,
            )
        except Exception as e:
            messagebox.showerror(
                "Error", f"Could not export file dataset due to:\n{e}", parent=self.root
            )

    # ================== Reset Fields ==================
    def reset_data(self):
        self.var_atten_usn.set("")
        self.var_atten_name.set("")
        self.var_atten_dep.set("")
        self.var_atten_time.set("")
        self.var_atten_date.set("")
        self.var_atten_attendance.set("Status")


if __name__ == "__main__":
    root = Tk()
    obj = Attendance(root)
    root.mainloop()
