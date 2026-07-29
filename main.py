"""
main.py
School Management App - CustomTkinter GUI + SQLite backend.

Run with:  python main.py
Requires:  pip install customtkinter
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import date

import database as db

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


def style_treeview():
    """Make the ttk.Treeview readable alongside CustomTkinter widgets."""
    style = ttk.Style()
    style.theme_use("default")
    style.configure(
        "Custom.Treeview",
        background="#ffffff",
        foreground="#1a1a1a",
        rowheight=28,
        fieldbackground="#ffffff",
        borderwidth=0,
        font=("Segoe UI", 11),
    )
    style.configure(
        "Custom.Treeview.Heading",
        background="#2b6cb0",
        foreground="white",
        font=("Segoe UI", 11, "bold"),
    )
    style.map("Custom.Treeview", background=[("selected", "#3b82f6")])


class BaseTab(ctk.CTkFrame):
    """Shared scaffolding for a form + list tab."""

    def __init__(self, master, title):
        super().__init__(master, fg_color="transparent")
        self.selected_id = None

        self.form_frame = ctk.CTkFrame(self, corner_radius=12)
        self.form_frame.pack(fill="x", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            self.form_frame, text=title, font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=10, pady=(10, 5))

        list_frame = ctk.CTkFrame(self, corner_radius=12)
        list_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.tree = ttk.Treeview(list_frame, style="Custom.Treeview", show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10, side="left")

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def clear_selection(self):
        self.selected_id = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def on_row_select(self, event):
        raise NotImplementedError


# ---------------------------------------------------------------- TEACHERS
class TeachersTab(BaseTab):
    def __init__(self, master):
        super().__init__(master, "Teachers")

        f = self.form_frame
        self.name_entry = ctk.CTkEntry(f, placeholder_text="Full name", width=180)
        self.subject_entry = ctk.CTkEntry(f, placeholder_text="Subject", width=150)
        self.phone_entry = ctk.CTkEntry(f, placeholder_text="Phone", width=140)
        self.email_entry = ctk.CTkEntry(f, placeholder_text="Email", width=180)

        self.name_entry.grid(row=1, column=0, padx=10, pady=10)
        self.subject_entry.grid(row=1, column=1, padx=10, pady=10)
        self.phone_entry.grid(row=1, column=2, padx=10, pady=10)
        self.email_entry.grid(row=1, column=3, padx=10, pady=10)

        ctk.CTkButton(f, text="Add", command=self.add_teacher, width=90).grid(
            row=1, column=4, padx=5
        )
        ctk.CTkButton(f, text="Update", command=self.update_teacher, width=90).grid(
            row=1, column=5, padx=5
        )
        ctk.CTkButton(
            f, text="Delete", fg_color="#dc2626", hover_color="#b91c1c",
            command=self.delete_teacher, width=90
        ).grid(row=1, column=6, padx=5)
        ctk.CTkButton(f, text="Clear", fg_color="gray", command=self.clear_form, width=90).grid(
            row=1, column=7, padx=(5, 10)
        )

        self.tree["columns"] = ("id", "name", "subject", "phone", "email")
        for col, w in zip(self.tree["columns"], (50, 180, 150, 130, 200)):
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=w, anchor="w")

        self.refresh()

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for t in db.get_teachers():
            self.tree.insert("", "end", values=(t["id"], t["name"], t["subject"], t["phone"], t["email"]))

    def clear_form(self):
        self.clear_selection()
        for e in (self.name_entry, self.subject_entry, self.phone_entry, self.email_entry):
            e.delete(0, "end")

    def on_row_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        self.selected_id = values[0]
        self.name_entry.delete(0, "end"); self.name_entry.insert(0, values[1])
        self.subject_entry.delete(0, "end"); self.subject_entry.insert(0, values[2] or "")
        self.phone_entry.delete(0, "end"); self.phone_entry.insert(0, values[3] or "")
        self.email_entry.delete(0, "end"); self.email_entry.insert(0, values[4] or "")

    def add_teacher(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Missing data", "Teacher name is required.")
            return
        db.add_teacher(name, self.subject_entry.get().strip(),
                        self.phone_entry.get().strip(), self.email_entry.get().strip())
        self.clear_form()
        self.refresh()

    def update_teacher(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select a teacher from the list first.")
            return
        db.update_teacher(self.selected_id, self.name_entry.get().strip(),
                           self.subject_entry.get().strip(), self.phone_entry.get().strip(),
                           self.email_entry.get().strip())
        self.clear_form()
        self.refresh()

    def delete_teacher(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select a teacher from the list first.")
            return
        if messagebox.askyesno("Confirm", "Delete this teacher?"):
            db.delete_teacher(self.selected_id)
            self.clear_form()
            self.refresh()


# ----------------------------------------------------------------- COURSES
class CoursesTab(BaseTab):
    def __init__(self, master):
        super().__init__(master, "Courses")

        f = self.form_frame
        self.name_entry = ctk.CTkEntry(f, placeholder_text="Course name", width=180)
        self.teacher_menu_var = ctk.StringVar(value="None")
        self.teacher_menu = ctk.CTkOptionMenu(f, variable=self.teacher_menu_var, values=["None"], width=180)
        self.fee_entry = ctk.CTkEntry(f, placeholder_text="Fee", width=120)

        self.name_entry.grid(row=1, column=0, padx=10, pady=10)
        self.teacher_menu.grid(row=1, column=1, padx=10, pady=10)
        self.fee_entry.grid(row=1, column=2, padx=10, pady=10)

        ctk.CTkButton(f, text="Add", command=self.add_course, width=90).grid(row=1, column=3, padx=5)
        ctk.CTkButton(f, text="Update", command=self.update_course, width=90).grid(row=1, column=4, padx=5)
        ctk.CTkButton(
            f, text="Delete", fg_color="#dc2626", hover_color="#b91c1c",
            command=self.delete_course, width=90
        ).grid(row=1, column=5, padx=5)
        ctk.CTkButton(f, text="Clear", fg_color="gray", command=self.clear_form, width=90).grid(
            row=1, column=6, padx=(5, 10)
        )

        self.tree["columns"] = ("id", "name", "teacher", "fee")
        for col, w in zip(self.tree["columns"], (50, 200, 180, 100)):
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=w, anchor="w")

        self.teacher_lookup = {}
        self.refresh()

    def refresh_teacher_menu(self):
        teachers = db.get_teachers()
        self.teacher_lookup = {f"{t['id']} - {t['name']}": t["id"] for t in teachers}
        values = ["None"] + list(self.teacher_lookup.keys())
        self.teacher_menu.configure(values=values)
        if self.teacher_menu_var.get() not in values:
            self.teacher_menu_var.set("None")

    def refresh(self):
        self.refresh_teacher_menu()
        for row in self.tree.get_children():
            self.tree.delete(row)
        for c in db.get_courses():
            teacher_display = c["teacher_name"] if c["teacher_name"] else "—"
            self.tree.insert("", "end", values=(c["id"], c["name"], teacher_display, c["fee"]))

    def clear_form(self):
        self.clear_selection()
        self.name_entry.delete(0, "end")
        self.fee_entry.delete(0, "end")
        self.teacher_menu_var.set("None")

    def on_row_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        self.selected_id = values[0]
        self.name_entry.delete(0, "end"); self.name_entry.insert(0, values[1])
        self.fee_entry.delete(0, "end"); self.fee_entry.insert(0, values[3])
        match = next((k for k, v in self.teacher_lookup.items() if k.split(" - ")[1] == values[2]), "None")
        self.teacher_menu_var.set(match)

    def _selected_teacher_id(self):
        key = self.teacher_menu_var.get()
        return self.teacher_lookup.get(key)

    def add_course(self):
        name = self.name_entry.get().strip()
        fee_text = self.fee_entry.get().strip()
        if not name or not fee_text:
            messagebox.showwarning("Missing data", "Course name and fee are required.")
            return
        try:
            fee = float(fee_text)
        except ValueError:
            messagebox.showerror("Invalid fee", "Fee must be a number.")
            return
        db.add_course(name, self._selected_teacher_id(), fee)
        self.clear_form()
        self.refresh()

    def update_course(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select a course from the list first.")
            return
        try:
            fee = float(self.fee_entry.get().strip())
        except ValueError:
            messagebox.showerror("Invalid fee", "Fee must be a number.")
            return
        db.update_course(self.selected_id, self.name_entry.get().strip(),
                          self._selected_teacher_id(), fee)
        self.clear_form()
        self.refresh()

    def delete_course(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select a course from the list first.")
            return
        if messagebox.askyesno("Confirm", "Delete this course? Related enrollments/payments links may be affected."):
            db.delete_course(self.selected_id)
            self.clear_form()
            self.refresh()


# ---------------------------------------------------------------- STUDENTS
class StudentsTab(BaseTab):
    def __init__(self, master):
        super().__init__(master, "Students")

        f = self.form_frame
        self.name_entry = ctk.CTkEntry(f, placeholder_text="Full name", width=170)
        self.phone_entry = ctk.CTkEntry(f, placeholder_text="Phone", width=130)
        self.email_entry = ctk.CTkEntry(f, placeholder_text="Email", width=170)
        self.address_entry = ctk.CTkEntry(f, placeholder_text="Address", width=180)

        self.name_entry.grid(row=1, column=0, padx=10, pady=10)
        self.phone_entry.grid(row=1, column=1, padx=10, pady=10)
        self.email_entry.grid(row=1, column=2, padx=10, pady=10)
        self.address_entry.grid(row=1, column=3, padx=10, pady=10)

        ctk.CTkButton(f, text="Add", command=self.add_student, width=90).grid(row=1, column=4, padx=5)
        ctk.CTkButton(f, text="Update", command=self.update_student, width=90).grid(row=1, column=5, padx=5)
        ctk.CTkButton(
            f, text="Delete", fg_color="#dc2626", hover_color="#b91c1c",
            command=self.delete_student, width=90
        ).grid(row=1, column=6, padx=5)
        ctk.CTkButton(f, text="Clear", fg_color="gray", command=self.clear_form, width=90).grid(
            row=1, column=7, padx=(5, 10)
        )

        self.tree["columns"] = ("id", "name", "phone", "email", "address")
        for col, w in zip(self.tree["columns"], (50, 170, 130, 180, 200)):
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=w, anchor="w")

        self.refresh()

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for s in db.get_students():
            self.tree.insert("", "end", values=(s["id"], s["name"], s["phone"], s["email"], s["address"]))

    def clear_form(self):
        self.clear_selection()
        for e in (self.name_entry, self.phone_entry, self.email_entry, self.address_entry):
            e.delete(0, "end")

    def on_row_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        self.selected_id = values[0]
        self.name_entry.delete(0, "end"); self.name_entry.insert(0, values[1])
        self.phone_entry.delete(0, "end"); self.phone_entry.insert(0, values[2] or "")
        self.email_entry.delete(0, "end"); self.email_entry.insert(0, values[3] or "")
        self.address_entry.delete(0, "end"); self.address_entry.insert(0, values[4] or "")

    def add_student(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Missing data", "Student name is required.")
            return
        db.add_student(name, self.phone_entry.get().strip(),
                        self.email_entry.get().strip(), self.address_entry.get().strip())
        self.clear_form()
        self.refresh()

    def update_student(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select a student from the list first.")
            return
        db.update_student(self.selected_id, self.name_entry.get().strip(),
                           self.phone_entry.get().strip(), self.email_entry.get().strip(),
                           self.address_entry.get().strip())
        self.clear_form()
        self.refresh()

    def delete_student(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select a student from the list first.")
            return
        if messagebox.askyesno("Confirm", "Delete this student? Their enrollments/payments will also be removed."):
            db.delete_student(self.selected_id)
            self.clear_form()
            self.refresh()


# ------------------------------------------------------------- ENROLLMENT
class EnrollmentTab(BaseTab):
    def __init__(self, master):
        super().__init__(master, "Enrollment")

        f = self.form_frame
        self.student_var = ctk.StringVar()
        self.course_var = ctk.StringVar()
        self.student_menu = ctk.CTkOptionMenu(f, variable=self.student_var, values=["—"], width=200)
        self.course_menu = ctk.CTkOptionMenu(f, variable=self.course_var, values=["—"], width=200)
        self.date_entry = ctk.CTkEntry(f, placeholder_text="YYYY-MM-DD", width=130)
        self.date_entry.insert(0, date.today().isoformat())

        self.student_menu.grid(row=1, column=0, padx=10, pady=10)
        self.course_menu.grid(row=1, column=1, padx=10, pady=10)
        self.date_entry.grid(row=1, column=2, padx=10, pady=10)

        ctk.CTkButton(f, text="Enroll", command=self.add_enrollment, width=110).grid(
            row=1, column=3, padx=5
        )
        ctk.CTkButton(
            f, text="Remove", fg_color="#dc2626", hover_color="#b91c1c",
            command=self.delete_enrollment, width=110
        ).grid(row=1, column=4, padx=5)

        self.tree["columns"] = ("id", "student", "course", "date")
        for col, w in zip(self.tree["columns"], (50, 200, 200, 130)):
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=w, anchor="w")

        self.student_lookup = {}
        self.course_lookup = {}
        self.refresh()

    def refresh_menus(self):
        students = db.get_students()
        courses = db.get_courses()
        self.student_lookup = {f"{s['id']} - {s['name']}": s["id"] for s in students}
        self.course_lookup = {f"{c['id']} - {c['name']}": c["id"] for c in courses}

        s_values = list(self.student_lookup.keys()) or ["—"]
        c_values = list(self.course_lookup.keys()) or ["—"]
        self.student_menu.configure(values=s_values)
        self.course_menu.configure(values=c_values)
        if self.student_var.get() not in s_values:
            self.student_var.set(s_values[0])
        if self.course_var.get() not in c_values:
            self.course_var.set(c_values[0])

    def refresh(self):
        self.refresh_menus()
        for row in self.tree.get_children():
            self.tree.delete(row)
        for e in db.get_enrollments():
            self.tree.insert("", "end", values=(e["id"], e["student_name"], e["course_name"], e["enrollment_date"]))

    def on_row_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = self.tree.item(sel[0], "values")[0]

    def add_enrollment(self):
        student_id = self.student_lookup.get(self.student_var.get())
        course_id = self.course_lookup.get(self.course_var.get())
        edate = self.date_entry.get().strip()
        if not student_id or not course_id:
            messagebox.showwarning("Missing data", "Add at least one student and one course first.")
            return
        if not edate:
            messagebox.showwarning("Missing data", "Enrollment date is required.")
            return
        db.add_enrollment(student_id, course_id, edate)
        self.refresh()

    def delete_enrollment(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select an enrollment row from the list first.")
            return
        if messagebox.askyesno("Confirm", "Remove this enrollment?"):
            db.delete_enrollment(self.selected_id)
            self.selected_id = None
            self.refresh()


# --------------------------------------------------------------- PAYMENTS
class PaymentsTab(BaseTab):
    def __init__(self, master):
        super().__init__(master, "Payments")

        f = self.form_frame
        self.student_var = ctk.StringVar()
        self.course_var = ctk.StringVar()
        self.student_menu = ctk.CTkOptionMenu(f, variable=self.student_var, values=["—"], width=190)
        self.course_menu = ctk.CTkOptionMenu(f, variable=self.course_var, values=["—"], width=190)
        self.amount_entry = ctk.CTkEntry(f, placeholder_text="Amount", width=110)
        self.method_entry = ctk.CTkEntry(f, placeholder_text="Method (cash/card)", width=150)
        self.date_entry = ctk.CTkEntry(f, placeholder_text="YYYY-MM-DD", width=120)
        self.date_entry.insert(0, date.today().isoformat())

        self.student_menu.grid(row=1, column=0, padx=8, pady=10)
        self.course_menu.grid(row=1, column=1, padx=8, pady=10)
        self.amount_entry.grid(row=1, column=2, padx=8, pady=10)
        self.method_entry.grid(row=1, column=3, padx=8, pady=10)
        self.date_entry.grid(row=1, column=4, padx=8, pady=10)

        ctk.CTkButton(f, text="Record", command=self.add_payment, width=100).grid(
            row=1, column=5, padx=5
        )
        ctk.CTkButton(
            f, text="Delete", fg_color="#dc2626", hover_color="#b91c1c",
            command=self.delete_payment, width=100
        ).grid(row=1, column=6, padx=(5, 10))

        self.tree["columns"] = ("id", "student", "course", "amount", "date", "method")
        for col, w in zip(self.tree["columns"], (50, 160, 160, 90, 110, 130)):
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=w, anchor="w")

        self.student_lookup = {}
        self.course_lookup = {}
        self.refresh()

    def refresh_menus(self):
        students = db.get_students()
        courses = db.get_courses()
        self.student_lookup = {f"{s['id']} - {s['name']}": s["id"] for s in students}
        self.course_lookup = {f"{c['id']} - {c['name']}": c["id"] for c in courses}

        s_values = list(self.student_lookup.keys()) or ["—"]
        c_values = ["None"] + list(self.course_lookup.keys())
        self.student_menu.configure(values=s_values)
        self.course_menu.configure(values=c_values)
        if self.student_var.get() not in s_values:
            self.student_var.set(s_values[0])
        if self.course_var.get() not in c_values:
            self.course_var.set("None")

    def refresh(self):
        self.refresh_menus()
        for row in self.tree.get_children():
            self.tree.delete(row)
        for p in db.get_payments():
            course_display = p["course_name"] if p["course_name"] else "—"
            self.tree.insert("", "end", values=(
                p["id"], p["student_name"], course_display, p["amount"], p["payment_date"], p["method"]
            ))

    def on_row_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = self.tree.item(sel[0], "values")[0]

    def add_payment(self):
        student_id = self.student_lookup.get(self.student_var.get())
        course_key = self.course_var.get()
        course_id = self.course_lookup.get(course_key) if course_key != "None" else None
        amount_text = self.amount_entry.get().strip()
        pdate = self.date_entry.get().strip()
        method = self.method_entry.get().strip()

        if not student_id:
            messagebox.showwarning("Missing data", "Add a student first.")
            return
        try:
            amount = float(amount_text)
        except ValueError:
            messagebox.showerror("Invalid amount", "Amount must be a number.")
            return
        if not pdate:
            messagebox.showwarning("Missing data", "Payment date is required.")
            return

        db.add_payment(student_id, course_id, amount, pdate, method)
        self.amount_entry.delete(0, "end")
        self.method_entry.delete(0, "end")
        self.refresh()

    def delete_payment(self):
        if not self.selected_id:
            messagebox.showwarning("No selection", "Select a payment row from the list first.")
            return
        if messagebox.askyesno("Confirm", "Delete this payment record?"):
            db.delete_payment(self.selected_id)
            self.selected_id = None
            self.refresh()


# -------------------------------------------------------------------- APP
class SchoolApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("School Management System")
        self.geometry("1100x650")
        self.minsize(950, 550)

        style_treeview()

        header = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color="#1e3a8a")
        header.pack(fill="x")
        ctk.CTkLabel(
            header, text="🏫  School Management System",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="white"
        ).pack(side="left", padx=20, pady=12)

        self.tabview = ctk.CTkTabview(self, corner_radius=12)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

        tab_names = ["Students", "Teachers", "Courses", "Enrollment", "Payments"]
        for name in tab_names:
            self.tabview.add(name)

        self.students_tab = StudentsTab(self.tabview.tab("Students"))
        self.students_tab.pack(fill="both", expand=True)

        self.teachers_tab = TeachersTab(self.tabview.tab("Teachers"))
        self.teachers_tab.pack(fill="both", expand=True)

        self.courses_tab = CoursesTab(self.tabview.tab("Courses"))
        self.courses_tab.pack(fill="both", expand=True)

        self.enrollment_tab = EnrollmentTab(self.tabview.tab("Enrollment"))
        self.enrollment_tab.pack(fill="both", expand=True)

        self.payments_tab = PaymentsTab(self.tabview.tab("Payments"))
        self.payments_tab.pack(fill="both", expand=True)

        # Refresh dependent dropdowns whenever the user switches tabs,
        # so newly added students/courses show up everywhere.
        self.tabview.configure(command=self.on_tab_change)

    def on_tab_change(self):
        current = self.tabview.get()
        if current == "Courses":
            self.courses_tab.refresh()
        elif current == "Enrollment":
            self.enrollment_tab.refresh()
        elif current == "Payments":
            self.payments_tab.refresh()


def main():
    db.init_db()
    app = SchoolApp()
    app.mainloop()


if __name__ == "__main__":
    main()
