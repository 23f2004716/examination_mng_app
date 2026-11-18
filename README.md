# examination_mng_app
from pathlib import Path

readme = """# examination_management_system

A Flask-based Examination Management System developed to manage examinations, examiner assignments, student bookings, and evaluation records.

The application provides role-based access for **Admin**, **Examiners**, and **Students**, allowing each user to perform their tasks through separate dashboards.

---

## Features

### Authentication
- Student Registration and Login
- Examiner Registration and Login
- Predefined Admin Login
- Role-Based Access Control
- Session-Based Authentication
- Examiner account approval by Admin

### Admin
- Dashboard with statistics
- Create, edit, and manage courses
- Create and edit examinations
- Set examination start and end dates
- Configure booking start and end dates
- Create and manage examination rubrics
- Approve and manage examiners
- Assign examiners to examinations
- View and search students and examiners
- View and manage examination slots and bookings
- Track examination and booking history

### Examiner
- Register and update profile details
- View assigned examinations
- Create and manage examination slots
- View students booked in slots
- Evaluate students using examination rubrics
- Enter marks and remarks
- Submit evaluations

### Student
- Register and login
- Update student profile
- Browse and search examinations
- View available examination slots
- Book an available slot
- Cancel booking when cancellation is permitted
- View booking status
- View examination and booking history
- View published results and evaluation feedback

---

# Tech Stack

- Python 3
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- SQLAlchemy
- SQLite
- Jinja2
- Bootstrap 5
- Bootstrap Icons
- HTML5
- CSS3
- JavaScript
- Werkzeug

---

# Database Models

The project currently contains the following models:

- User
- StudentProfile
- ExaminerProfile
- Course
- Examination
- Rubric
- Slot
- Booking
- Evaluation
- EvaluationScore
- ExaminerAssignment

---

# User Roles

- Admin
- Examiner
- Student

---

# Database Relationships

- One User → One Student Profile (for student accounts)
- One User → One Examiner Profile (for examiner accounts)
- One Course → Many Examinations
- One Examination → Many Rubrics
- One Examination → Many Slots
- One Examiner → Many Slots
- One Student → Many Bookings
- One Examination → Many Bookings
- One Booking → One Evaluation
- One Evaluation → Many Evaluation Scores
- Examiners and Examinations are connected through Examiner Assignments

---

# Examination Status

- Draft
- Slot Creation
- Booking Open
- Closed
- Completed
- Cancelled

---

# Slot Status

- Available
- Full
- Cancelled
- Completed

---

# Booking Status

- Draft
- Submitted
- Published
- Cancelled

---

# Evaluation Status

- Draft
- Submitted
- Published

---

# Examination Types

- Viva
- Practical
- Project Demo
- Assessment

---

# Database Constraints

The application includes validations and constraints such as:

- Unique email addresses for users
- Unique student and examiner profile identifiers
- One booking per student per examination
- One rubric criterion per examination
- One evaluation per booking
- One examiner assignment per examiner per examination
- Slot capacity must be respected
- Slot end time must be later than slot start time
- Examination end date cannot be before examination start date
- Booking must follow the configured booking window
- Students can book only when booking is open and a suitable slot is available

---

# Admin Account

The Admin account is created/configured separately and is not available through public registration.

If the project uses the seed script to create the initial administrator account, run:

```bash
python3 seed_data.py
```

---

# Installation

Clone or download the repository.

```bash
git clone <repository-url>
```

Move into the project directory.

```bash
cd Examination
```

Create a virtual environment.

```bash
python3 -m venv venv
```

Activate the virtual environment.

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\\\\Scripts\\\\activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

Run database migrations if Flask-Migrate is initialized and migrations are available.

```bash
flask --app app db upgrade
```

Run the application.

```bash
python3 app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000/
```

---

# Current Project Structure

The project is organized into separate modules for models, routes, utilities, templates, and database migrations. The structure below is representative; retain the exact filenames and folders used in your local project.

```text
Examination/
.
├── README.md
├── app.py
├── config
│   └── config.py
├── db.py
├── migrations
│   ├── README
│   ├── alembic.ini
│   ├── env.py
│   ├── script.py.mako
│   └── versions
│       ├── 38ce3946a1cd_add_examination_date_range.py
│       ├── 78af8da702f5_rename_rubric_criterion_column.py
│       ├── 81382d1718d9_add_remarks_to_evaluation.py
│       └── 91e58dc18504_add_is_approved_to_users.py
├── models
│   ├── __init__.py
│   └── models.py
├── requirement.txt
├── routes
│   ├── admin.py
│   ├── auth.py
│   ├── examiner.py
│   └── student.py
├── seed_data.py
├── templates
│   ├── admin
│   │   ├── bookings.html
│   │   ├── course_add.html
│   │   ├── course_edit.html
│   │   ├── courses.html
│   │   ├── examination_add.html
│   │   ├── examination_edit.html
│   │   ├── examinations.html
│   │   ├── examiners.html
│   │   ├── history.html
│   │   ├── pending_examiner.html
│   │   ├── rubric_add.html
│   │   ├── rubric_edit.html
│   │   ├── rubrics.html
│   │   ├── slot_add.html
│   │   ├── slots.html
│   │   ├── student.html
│   │   └── timelines.html
│   ├── dashboards
│   │   ├── admin.html
│   │   ├── examiner.html
│   │   └── student.html
│   ├── examiner
│   │   ├── bookings.html
│   │   ├── evaluate.html
│   │   ├── evaluations.html
│   │   ├── examination_details.html
│   │   ├── examinations.html
│   │   ├── profile.html
│   │   ├── slot_add.html
│   │   ├── slot_bookings.html
│   │   ├── slot_edit.html
│   │   └── slots.html
│   ├── examiner_register.html
│   ├── index.html
│   ├── login.html
│   ├── main.html
│   ├── navbar.html
│   ├── register.html
│   ├── student
│   │   ├── bookings.html
│   │   ├── examination_details.html
│   │   ├── examinations.html
│   │   ├── history.html
│   │   ├── profile.html
│   │   ├── results.html
│   │   ├── schedule.html
│   │   ├── slots.html
│   │   └── upcoming.html
│   └── student_register.html
└── utils
    └── auth_utils.py
```

---

# Project Workflow

1. Admin creates courses and examinations.
2. Admin configures examination dates and evaluation rubrics.
3. Examiners register and wait for Admin approval.
4. Admin approves examiners and assigns them to examinations.
5. Examiners create examination slots.
6. Admin configures the booking period and opens booking.
7. Students browse examinations and book available slots.
8. Students can cancel bookings when permitted by the application.
9. Examiners evaluate students using the configured rubrics.
10. Submitted evaluations are published for students to view.

---

# Project Status

The project includes the main examination management workflow:

- Database schema and relationships
- Authentication and role-based access
- Admin dashboard and management
- Course and examination management
- Examiner approval and assignment
- Slot creation and management
- Student examination booking
- Booking cancellation and history
- Rubric-based evaluation
- Evaluation and result tracking

Run the application and test the complete workflow with separate Admin, Examiner, and Student accounts before deployment.

---

# Future Enhancements

- Email notifications
- Export examination and evaluation reports
- Advanced analytics and dashboard charts
- REST API
- Automated reminders for upcoming examinations
- Additional search and filtering options

---

# License

This project is developed for educational purposes.
"""

output_path = Path("/mnt/data/README.md")
output_path.write_text(readme, encoding="utf-8")
print(f"Created {output_path} ({output_path.stat().st_size} bytes)")
