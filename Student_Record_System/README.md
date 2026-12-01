# Student Record Management System

A beginner-friendly **B.Tech 3rd Year Mini Project** built with **Python Flask**, **SQLite**, **HTML/CSS/JavaScript**, and **Bootstrap 5**.

## Features

- **Academic Dashboard**: View total students, active enrollments, average CGPA, branch-wise breakdown, and recently added students.
- **Student Directory**: Search students by Roll Number, Name, or Email, and filter by Department, Semester, and Status.
- **Full CRUD Operations**:
  - **Add** new student records with client-side (Bootstrap/JS) and server-side (Flask) validation.
  - **View** individual student profiles with a print-friendly layout.
  - **Edit** existing student records with duplicate Roll Number/Email protection.
  - **Delete** records safely using a Bootstrap confirmation modal (`POST` request).
- **Sample Data Loader**: Populate sample B.Tech student records via `seed_data.py` or a one-click dashboard button.
- **CSV Export**: Download all or filtered student records as `students_export.csv`.
- **JSON API**: Query student records programmatically via `/api/students`.

## Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6), Bootstrap 5.3, Bootstrap Icons
- **Backend**: Python 3, Flask 3
- **Database**: SQLite 3 (`instance/students.db`)

## Project Structure

```text
Student_Record_System/
├── app.py                     # Main Flask app & routes
├── config.py                  # App & database configuration
├── database.py                # SQLite connection, schema & CRUD functions
├── seed_data.py               # Script to insert sample B.Tech records
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── instance/                  # Auto-created folder storing students.db
├── static/
│   ├── css/
│   │   └── style.css          # Custom styles
│   └── js/
│       └── main.js            # Validation, delete modal & UI helpers
├── templates/
│   ├── base.html              # Base layout (navbar, flash messages, modal)
│   ├── index.html             # Dashboard page
│   ├── students.html          # Student list, search & filter page
│   ├── add_student.html       # Add student page
│   ├── edit_student.html      # Edit student page
│   ├── view_student.html      # Student profile detail page
│   ├── 404.html               # Custom 404 error page
│   └── partials/
│       └── _student_form.html # Reusable student form partial
└── tests/
    └── test_app.py            # Automated tests for routes & database
```

## Database Schema (`students` table)

| Column       | Type      | Constraints / Notes                    |
|--------------|-----------|----------------------------------------|
| `id`         | INTEGER   | Primary Key, Auto-increment            |
| `roll_number`| TEXT      | Not Null, Unique (e.g., `BT24CS001`)   |
| `full_name`  | TEXT      | Not Null                               |
| `email`      | TEXT      | Not Null, Unique                       |
| `phone`      | TEXT      | Not Null                               |
| `dob`        | TEXT      | Not Null (`YYYY-MM-DD`)                |
| `gender`     | TEXT      | Not Null (`Male`, `Female`, `Other`)   |
| `department` | TEXT      | Not Null (`CSE`, `IT`, `ECE`, etc.)    |
| `semester`   | INTEGER   | Not Null (`1` to `8`)                  |
| `cgpa`       | REAL      | Not Null (`0.0` to `10.0`)             |
| `address`    | TEXT      | Optional                               |
| `status`     | TEXT      | `Active`, `Inactive`, or `Graduated`   |
| `created_at` | TIMESTAMP | Auto-set on insert                     |
| `updated_at` | TIMESTAMP | Auto-updated on edit                   |

## How to Run the Application

### 1. Open Terminal in the Project Folder
```powershell
cd Student_Record_System
```

### 2. (Recommended) Create and Activate a Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(On macOS/Linux use `source venv/bin/activate`)*

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Initialize Database & Load Sample Data (Optional)
The SQLite database (`instance/students.db`) is created automatically when the app starts. To pre-load 7 sample B.Tech student records, run:
```powershell
python seed_data.py
```

### 5. Run the Flask Development Server
```powershell
python app.py
```

### 6. Open in Browser
Visit: **http://127.0.0.1:5000**

## Running Tests
```powershell
python -m unittest discover -s tests -v
```
