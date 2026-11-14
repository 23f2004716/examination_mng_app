from sqlalchemy.exc import IntegrityError
from flask import Blueprint, render_template, request,redirect,url_for,flash,session
from utils.auth_utils import *
from db import db
from models.models import *
auth = Blueprint('auth', __name__, url_prefix = '/auth')


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Invalid email or password", "danger")
            return redirect(url_for("auth.login"))

        if not user.is_active:
            flash("Your account is inactive.", "danger")
            return redirect(url_for("auth.login"))

        if user.role == UserRole.EXAMINER:

            examiner_profile = ExaminerProfile.query.filter_by(
                user_id=user.id
            ).first()

            if (
                not user.is_approved
                or not examiner_profile
                or examiner_profile.status != AccountStatus.ACTIVE
            ):
                flash(
                    "Your account is awaiting Admin approval.",
                    "warning"
                )
                return redirect(url_for("auth.login"))

        session["user_id"] = user.id
        session["role"] = user.role.value

        if user.role == UserRole.ADMIN:
            return redirect(url_for("admin.admin_dashboard"))

        elif user.role == UserRole.STUDENT:
            return redirect(url_for("student.dashboard"))

        elif user.role == UserRole.EXAMINER:
            return redirect(url_for("examiner.dashboard"))

    return render_template("login.html")




@auth.route('/register', methods=['GET', 'POST'])
def register():

    role = request.values.get('role', '').strip().lower()

    if request.method == 'GET' and not role:
        return render_template('register.html')

    if request.method == 'GET':

        if role == 'student':
            return render_template('student_register.html')

        elif role == 'examiner':
            return render_template('examiner_register.html')

        else:
            flash('Please select a valid role.', 'danger')
            return redirect(url_for('auth.register'))

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    mobile_number = request.form.get('mobile_number', '').strip()
    password = request.form.get('password', '')
    confirm_password = request.form.get('confirm_password', '')

    if not all([name, email, mobile_number, password, confirm_password]):
        flash('Please fill in all required fields.', 'danger')
        return redirect(url_for('auth.register', role=role))

    if password != confirm_password:
        flash('Passwords do not match.', 'danger')
        return redirect(url_for('auth.register', role=role))

    if role not in ['student', 'examiner']:
        flash('Invalid registration role.', 'danger')
        return redirect(url_for('auth.register'))

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        flash('An account with this email already exists.', 'danger')
        return redirect(url_for('auth.register', role=role))

    try:

        if role == 'student':

            student_id = request.form.get('student_id', '').strip()
            department = request.form.get('student_department', '').strip()
            program = request.form.get('program', '').strip()
            semester = request.form.get('semester', '').strip()
            enrollment_year = request.form.get('enrollment_year', '').strip()

            if not all([
                student_id, department, program,
                semester, enrollment_year
            ]):
                flash('Please fill in all student details.', 'danger')
                return redirect(url_for('auth.register', role='student'))

            try:
                semester = int(semester)
                enrollment_year = int(enrollment_year)
            except ValueError:
                flash('Semester and enrollment year must be numbers.', 'danger')
                return redirect(url_for('auth.register', role='student'))

            if not 1 <= semester <= 12:
                flash('Semester must be between 1 and 12.', 'danger')
                return redirect(url_for('auth.register', role='student'))

            if not 2000 <= enrollment_year <= 2100:
                flash('Invalid enrollment year.', 'danger')
                return redirect(url_for('auth.register', role='student'))

            existing_student = StudentProfile.query.filter_by(
                student_id=student_id
            ).first()

            if existing_student:
                flash('This Student ID is already registered.', 'danger')
                return redirect(url_for('auth.register', role='student'))

            user = User(
                name=name,
                email=email,
                mobile_number=mobile_number,
                role=UserRole.STUDENT,
                is_active=True,
                is_approved=True
            )

            user.set_password(password)

            db.session.add(user)
            db.session.flush()

            student_profile = StudentProfile(
                user_id=user.id,
                student_id=student_id,
                department=department,
                program=program,
                semester=semester,
                enrollment_year=enrollment_year
            )

            db.session.add(student_profile)

            success_message = 'Student registration successful! Please login.'

        else:

            employee_id = request.form.get('employee_id', '').strip()
            department = request.form.get('examiner_department', '').strip()
            designation = request.form.get('designation', '').strip()

            if not all([employee_id, department, designation]):
                flash('Please fill in all examiner details.', 'danger')
                return redirect(url_for('auth.register', role='examiner'))

            existing_examiner = ExaminerProfile.query.filter_by(
                employee_id=employee_id
            ).first()

            if existing_examiner:
                flash('This Employee ID is already registered.', 'danger')
                return redirect(url_for('auth.register', role='examiner'))

            user = User(
                name=name,
                email=email,
                mobile_number=mobile_number,
                role=UserRole.EXAMINER,
                is_active=True,
                is_approved=False
            )

            user.set_password(password)

            db.session.add(user)
            db.session.flush()

            examiner_profile = ExaminerProfile(
                user_id=user.id,
                employee_id=employee_id,
                department=department,
                designation=designation,
                status=AccountStatus.PENDING
            )

            db.session.add(examiner_profile)

            success_message = (
                'Examiner registration submitted successfully! '
                'Please wait for Admin approval.'
            )

        db.session.commit()

        flash(success_message, 'success')
        return redirect(url_for('auth.login'))

    except IntegrityError:
        db.session.rollback()
        flash(
            'Registration failed. Email, Student ID, or Employee ID '
            'may already be registered.',
            'danger'
        )
        return redirect(url_for('auth.register', role=role))

    except Exception as e:
        db.session.rollback()
        print('Registration Error:', e)
        flash('Something went wrong during registration.', 'danger')
        return redirect(url_for('auth.register', role=role))




@auth.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))
    