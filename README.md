# School Management App

A small desktop app for managing **Students, Teachers, Courses, Enrollment, and Payments**,
built with **CustomTkinter** (GUI) and **SQLite** (database).

## Features
- **Students** — add/edit/delete student records (name, phone, email, address)
- **Teachers** — add/edit/delete teacher records (name, subject, phone, email)
- **Courses** — create courses, assign a teacher, set a fee
- **Enrollment** — enroll a student into a course with a date
- **Payments** — record payments made by a student (optionally linked to a course)

All data is stored locally in `school.db` (created automatically on first run).

## Setup

1. Make sure you have **Python 3.9+** installed.
2. Install the one dependency:
   ```
   pip install -r requirements.txt
   ```
   (`tkinter` itself ships with most Python installs; on Linux you may need
   `sudo apt install python3-tk` if it's missing.)

## Run

```
python main.py
```

The database file `school.db` will be created automatically in the same folder
the first time you run the app.

## Project structure

```
school_app/
├── main.py         # CustomTkinter GUI (all 5 tabs)
├── database.py      # SQLite schema + CRUD functions
├── requirements.txt
└── README.md
```

## Notes / possible extensions
- Deleting a **student** also removes their enrollments and payments (cascade).
- Deleting a **course** removes related enrollments too — you'll be warned before this happens.
- Deleting a **teacher** just unassigns them from any of their courses (courses aren't deleted).
- Easy next steps if you want to extend it: attendance tracking, printable fee receipts,
  search/filter boxes on each tab, or exporting reports to Excel/PDF.
