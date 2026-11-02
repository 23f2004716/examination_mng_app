
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from app import app
from db import db

from models.models import (
    User,
    UserRole,
    AccountStatus,
    StudentProfile,
    ExaminerProfile,
    Course,
    Examination,
    ExamType,
    ExamStatus,
    Rubric,
    Slot,
    Slotstatus,
    Booking,
    BookingStatus,
)


# --------------------------------------------------
# 1. CREATE ADMIN
# --------------------------------------------------

def create_admin():

    admin = User.query.filter_by(
        email="admin@examination.com"
    ).first()

    if not admin:
        admin = User(
            name="Admin Examination",
            email="admin@examination.com",
            password_hash=generate_password_hash("admin123"),
            mobile_number="1234567895",
            role=UserRole.ADMIN,
            is_active=True,
            is_approved=True
        )

        db.session.add(admin)

    else:
        admin.role = UserRole.ADMIN
        admin.is_active = True
        admin.is_approved = True

    print("Admin created/verified.")


# --------------------------------------------------
# 2. CREATE EXAMINERS
# --------------------------------------------------

def create_examiners():

    examiner_data = [
        {
            "name": "Rahul Sharma",
            "email": "rahul@examination.com",
            "mobile": "9876543210",
            "password": "Rahul@123",
            "employee_id": "EMP001",
            "department": "Computer Science",
            "designation": "Assistant Professor"
        },
        {
            "name": "Priya Verma",
            "email": "priya@examination.com",
            "mobile": "9876543211",
            "password": "Priya@123",
            "employee_id": "EMP002",
            "department": "Information Technology",
            "designation": "Associate Professor"
        },
        {
            "name": "Amit Patel",
            "email": "amit@examination.com",
            "mobile": "9876543212",
            "password": "Amit@123",
            "employee_id": "EMP003",
            "department": "Computer Science",
            "designation": "Senior Lecturer"
        }
    ]

    examiners = []

    for data in examiner_data:

        user = User.query.filter_by(
            email=data["email"]
        ).first()

        if not user:
            user = User(
                name=data["name"],
                email=data["email"],
                password_hash=generate_password_hash(
                    data["password"]
                ),
                mobile_number=data["mobile"],
                role=UserRole.EXAMINER,
                is_active=True,
                is_approved=True
            )

            db.session.add(user)
            db.session.flush()

        else:
            user.is_active = True
            user.is_approved = True

        profile = ExaminerProfile.query.filter_by(
            user_id=user.id
        ).first()

        if not profile:
            profile = ExaminerProfile(
                user_id=user.id,
                employee_id=data["employee_id"],
                department=data["department"],
                designation=data["designation"],
                status=AccountStatus.ACTIVE
            )

            db.session.add(profile)

        else:
            profile.status = AccountStatus.ACTIVE

        examiners.append(profile)

    db.session.flush()

    print("3 Examiners created/verified.")

    return examiners


# --------------------------------------------------
# 3. CREATE STUDENTS
# --------------------------------------------------

def create_students():

    student_data = [
        {
            "name": "Arjun Kumar",
            "email": "arjun@student.com",
            "mobile": "9000000001",
            "password": "Arjun@123",
            "student_id": "STU001",
            "department": "Computer Science",
            "program": "B.Sc. Computer Science",
            "semester": 5,
            "year": 2023
        },
        {
            "name": "Sneha Gupta",
            "email": "sneha@student.com",
            "mobile": "9000000002",
            "password": "Sneha@123",
            "student_id": "STU002",
            "department": "Computer Science",
            "program": "B.Sc. Computer Science",
            "semester": 4,
            "year": 2023
        },
        {
            "name": "Rohit Singh",
            "email": "rohit@student.com",
            "mobile": "9000000003",
            "password": "Rohit@123",
            "student_id": "STU003",
            "department": "Information Technology",
            "program": "B.Sc. Information Technology",
            "semester": 6,
            "year": 2022
        },
        {
            "name": "Neha Sharma",
            "email": "neha@student.com",
            "mobile": "9000000004",
            "password": "Neha@123",
            "student_id": "STU004",
            "department": "Computer Science",
            "program": "B.Sc. Computer Science",
            "semester": 3,
            "year": 2024
        },
        {
            "name": "Vikram Patel",
            "email": "vikram@student.com",
            "mobile": "9000000005",
            "password": "Vikram@123",
            "student_id": "STU005",
            "department": "Information Technology",
            "program": "B.Sc. Information Technology",
            "semester": 5,
            "year": 2023
        }
    ]

    students = []

    for data in student_data:

        user = User.query.filter_by(
            email=data["email"]
        ).first()

        if not user:
            user = User(
                name=data["name"],
                email=data["email"],
                password_hash=generate_password_hash(
                    data["password"]
                ),
                mobile_number=data["mobile"],
                role=UserRole.STUDENT,
                is_active=True,
                is_approved=True
            )

            db.session.add(user)
            db.session.flush()

        else:
            user.is_active = True
            user.is_approved = True

        profile = StudentProfile.query.filter_by(
            user_id=user.id
        ).first()

        if not profile:
            profile = StudentProfile(
                user_id=user.id,
                student_id=data["student_id"],
                department=data["department"],
                program=data["program"],
                semester=data["semester"],
                enrollment_year=data["year"]
            )

            db.session.add(profile)

        students.append(profile)

    db.session.flush()

    print("5 Students created/verified.")

    return students


# --------------------------------------------------
# 4. CREATE COURSES
# --------------------------------------------------

def create_courses():

    course_data = [
        {
            "code": "CS101",
            "name": "Computer Science Fundamentals",
            "department": "Computer Science",
            "description": "Introduction to computer science."
        },
        {
            "code": "CS102",
            "name": "Data Structures and Algorithms",
            "department": "Computer Science",
            "description": "Arrays, linked lists, trees and algorithms."
        },
        {
            "code": "CS103",
            "name": "Database Management Systems",
            "department": "Computer Science",
            "description": "SQL, database design and normalization."
        },
        {
            "code": "CS104",
            "name": "Python Programming",
            "department": "Computer Science",
            "description": "Python programming and practical applications."
        },
        {
            "code": "CS105",
            "name": "Web Development",
            "department": "Information Technology",
            "description": "HTML, CSS, Bootstrap, Flask and web development."
        }
    ]

    courses = []

    for data in course_data:

        course = Course.query.filter_by(
            course_code=data["code"]
        ).first()

        if not course:
            course = Course(
                course_code=data["code"],
                name=data["name"],
                department=data["department"],
                description=data["description"],
                is_active=True
            )

            db.session.add(course)

        else:
            course.is_active = True

        courses.append(course)

    db.session.flush()

    print("5 Courses created/verified.")

    return courses


# --------------------------------------------------
# 5. CREATE EXAMINATIONS
# --------------------------------------------------

def create_examinations(courses):

    exam_data = [
        {
            "course_code": "CS101",
            "name": "Computer Science Viva",
            "type": ExamType.VIVA,
            "duration": 30,
            "marks": 50,
            "description": "Oral examination of computer science fundamentals."
        },
        {
            "course_code": "CS102",
            "name": "DSA Practical Examination",
            "type": ExamType.PRACTICAL,
            "duration": 90,
            "marks": 100,
            "description": "Practical assessment of data structures and algorithms."
        },
        {
            "course_code": "CS103",
            "name": "DBMS Viva",
            "type": ExamType.VIVA,
            "duration": 30,
            "marks": 50,
            "description": "Oral examination of database management."
        },
        {
            "course_code": "CS104",
            "name": "Python Practical Examination",
            "type": ExamType.PRACTICAL,
            "duration": 60,
            "marks": 100,
            "description": "Python programming practical examination."
        },
        {
            "course_code": "CS105",
            "name": "Web Development Project Demo",
            "type": ExamType.PROJECT_DEMO,
            "duration": 60,
            "marks": 100,
            "description": "Demonstration and evaluation of web development projects."
        }
    ]

    courses_by_code = {
        course.course_code: course
        for course in courses
    }

    examinations = []

    now = datetime.now()

    for data in exam_data:

        course = courses_by_code[data["course_code"]]

        exam = Examination.query.filter_by(
            course_id=course.id,
            name=data["name"]
        ).first()

        if not exam:

            exam = Examination(
                course_id=course.id,
                name=data["name"],
                description=data["description"],
                exam_type=data["type"],
                duration_minutes=data["duration"],
                max_marks=data["marks"],
                slot_creation_start=now - timedelta(days=1),
                slot_creation_end=now + timedelta(days=2),
                booking_start=now - timedelta(days=1),
                booking_end=now + timedelta(days=7),
                status=ExamStatus.BOOKING_OPEN
            )

            db.session.add(exam)

        examinations.append(exam)

    db.session.flush()

    print("5 Examinations created/verified.")

    return examinations


# --------------------------------------------------
# 6. CREATE EXAMINATION RUBRICS
# --------------------------------------------------

def create_rubrics(examinations):

    for exam in examinations:

        if Rubric.query.filter_by(
            examination_id=exam.id
        ).first():
            continue

        if exam.max_marks == 100:
            criteria = [
                ("Technical Knowledge", 40),
                ("Practical Implementation", 30),
                ("Presentation and Explanation", 30)
            ]

        else:
            criteria = [
                ("Subject Knowledge", 20),
                ("Conceptual Understanding", 15),
                ("Communication Skills", 15)
            ]

        for order, (name, marks) in enumerate(criteria, start=1):

            rubric = Rubric(
                examination_id=exam.id,
                criterion_name=name,
                description=f"Assessment of {name.lower()}.",
                max_marks=marks,
                weightage=1.0,
                display_order=order
            )

            db.session.add(rubric)

    db.session.flush()

    print("Examination rubrics created/verified.")


# --------------------------------------------------
# 7. CREATE EXAMINATION SLOTS
# --------------------------------------------------

def create_slots(examinations, examiners):

    now = datetime.now()

    slots_by_exam = {}

    for index, exam in enumerate(examinations):

        examiner = examiners[index % len(examiners)]

        exam_slots = []

        for day in range(10, 12):

            start_time = (
                now.replace(
                    hour=10,
                    minute=0,
                    second=0,
                    microsecond=0
                ) + timedelta(days=day)
            )

            end_time = start_time + timedelta(
                minutes=exam.duration_minutes
            )

            slot = Slot.query.filter_by(
                examination_id=exam.id,
                examiner_id=examiner.id,
                start_time=start_time
            ).first()

            if not slot:

                slot = Slot(
                    examination_id=exam.id,
                    examiner_id=examiner.id,
                    start_time=start_time,
                    end_time=end_time,
                    capacity=3,
                    status=Slotstatus.AVAILABLE
                )

                db.session.add(slot)

            exam_slots.append(slot)

        slots_by_exam[exam.id] = exam_slots

    db.session.flush()

    print("Examination slots created/verified.")

    return slots_by_exam


# --------------------------------------------------
# 8. CREATE STUDENT BOOKINGS
# --------------------------------------------------

def create_bookings(examinations, students, slots_by_exam):

    for exam in examinations:

        exam_slots = slots_by_exam[exam.id]

        for index, student in enumerate(students):

            existing_booking = Booking.query.filter_by(
                student_id=student.id,
                examination_id=exam.id
            ).first()

            if existing_booking:
                continue

            # First 3 students -> first slot
            # Remaining 2 students -> second slot
            slot_index = index // 3

            slot = exam_slots[slot_index]

            booking = Booking(
                student_id=student.id,
                slot_id=slot.id,
                examination_id=exam.id,
                booking_date=datetime.now(),
                status=BookingStatus.SUBMITTED
            )

            db.session.add(booking)

    db.session.flush()

    # Update slot availability
    for exam in examinations:

        for slot in slots_by_exam[exam.id]:

            booked_count = Booking.query.filter_by(
                slot_id=slot.id,
                status=BookingStatus.SUBMITTED
            ).count()

            if booked_count >= slot.capacity:
                slot.status = Slotstatus.FULL
            else:
                slot.status = Slotstatus.AVAILABLE

    print("Student bookings created/verified.")


# --------------------------------------------------
# 9. MAIN SEED FUNCTION
# --------------------------------------------------

def seed_database():

    try:

        create_admin()

        examiners = create_examiners()

        students = create_students()

        courses = create_courses()

        examinations = create_examinations(courses)

        create_rubrics(examinations)

        slots_by_exam = create_slots(
            examinations,
            examiners
        )

        create_bookings(
            examinations,
            students,
            slots_by_exam
        )

        db.session.commit()

        print("\n================================")
        print("DATABASE SEEDED SUCCESSFULLY!")
        print("================================")

        print("Admin: 1")
        print("Examiners: 3")
        print("Students: 5")
        print("Courses: 5")
        print("Examinations: 5")
        print("Rubrics: 15")
        print("Slots: 10")
        print("Bookings: 25")

    except Exception as e:

        db.session.rollback()

        print("Error while seeding database:", e)

        raise


if __name__ == "__main__":

    with app.app_context():

        seed_database()
