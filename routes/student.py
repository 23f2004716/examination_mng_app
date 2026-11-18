from flask import Blueprint, abort, render_template, request,redirect,url_for,flash,session
from utils.auth_utils import *
from db import db
from datetime import datetime
from models.models import *
student = Blueprint('student', __name__, url_prefix = '/student')

@student.route('/student/dashboard')
@student_required

def get_current_student():

    user_id = session.get("user_id")

    user = db.session.get(User, user_id)

    if not user:
        session.clear()
        flash("User not found. Please log in again.", "danger")
        return None, None

    if user.role != UserRole.STUDENT:
        flash("You are not authorised as a student.", "danger")
        return None, None

    profile = StudentProfile.query.filter_by(
        user_id=user.id
    ).first()

    if not profile:
        flash("Student profile not found. Please complete your registration.", "danger")
        return None, None

    return user, profile

def active_booking(student_id, exam_id):
    return Booking.query.filter_by(
        student_id = student_id,examination_id = exam_id
    ).filter(
        Booking.status.in_([BookingStatus.SUBMITTED, BookingStatus.PUBLISHED])    
    ).first()
    
def booking_is_open(exam):
    now = datetime.now()
    if exam.status != ExamStatus.BOOKING_OPEN:
        return False
    if not exam.booking_start or not exam.booking_end:
        return False
    if now < exam.booking_start:
        return False
    if now > exam.booking_end:
        return False

    return True
    
@student.route('/dashboard')
@login_required
@student_required
def dashboard():
    user, profile = get_current_student()
    if not user:
        return redirect(url_for('auth.login'))
    now = datetime.now()
    total_bookings = Booking.query.filter_by(
        student_id = profile.id
    ).count()
    
    upcoming_count = Booking.query.join(
        Slot
    ).filter(
        Booking.student_id == profile.id,
        Booking.status.in_([BookingStatus.SUBMITTED, BookingStatus.PUBLISHED]),
        Slot.start_time > now
    ).count()
    
    available_count = Examination.query.join(
        Course
    ).filter(
        Examination.status == ExamStatus.BOOKING_OPEN,
        Course.is_active.is_(True)
    ).count()
    
    result_count = Evaluation.query.join(
        Booking
    ).filter(
        Booking.student_id == profile.id,
        Evaluation.status == EvaluationStatus.PUBLISHED
    ).count()

    return render_template(
        "dashboards/student.html",
        user=user,
        profile=profile,
        total_bookings=total_bookings,
        upcoming_count=upcoming_count,
        available_count=available_count,
        result_count=result_count
    )
    

@student.route('/profile', methods=["GET", "POST"])
@login_required
@student_required
def profile():
    user, profile = get_current_student()
    if not user:
        return redirect(url_for('auth.login'))
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        mobile = request.form.get("mobile_number", "").strip()
        department = request.form.get("department", "").strip()
        program = request.form.get("program", "").strip()
        semester = request.form.get("semester", type=int)

        try:
            if not all([name, mobile, department, program]):
                raise ValueError("All fields are required.")

            if not semester or not 1 <= semester <= 12:
                raise ValueError("Invalid semester.")

            user.name = name
            user.mobile_number = mobile
            profile.department = department
            profile.program = program
            profile.semester = semester

            db.session.commit()

            flash("Profile updated successfully.", "success")
        except ValueError as e:
            db.session.rollback()
            flash(str(e), "danger")
        except Exception:
            db.session.rollback()
            flash("Unable to update profile.", "danger")
        
        return redirect(url_for('student.dashboard'))   
    
    return render_template("student/profile.html", user=user, profile=profile)

@student.route('/examinations')
@login_required
@student_required
def examinations():
    user, profile = get_current_student()

    if not user:
        return redirect(url_for("auth.login"))
    
    search = request.args.get("search", "").strip()
    exam_type = request.args.get("exam_type", "").strip()
    department = request.args.get("department", "").strip()
    
    query = Examination.query.join(Course).filter(
        Examination.status == ExamStatus.BOOKING_OPEN,
        Course.is_active.is_(True)
    )
    
    if search:
        query = query.filter(
            db.or_(
                Examination.name.ilike(f"%{search}%"),
                Course.name.ilike(f"%{search}%"),
                Course.course_code.ilike(f"%{search}%")
            )
        )

    if exam_type:
        try:
            selected_type = ExamType(exam_type)
            query = query.filter(
                Examination.exam_type == selected_type
            )
        except ValueError:
            flash("Invalid examination type.", "warning")

    if department:
        query = query.filter(
            Course.department.ilike(f"%{department}%")
        )

    exams = query.order_by(Examination.booking_start).all()

    return render_template(
        "student/examinations.html",
        exams=exams,
        search=search,
        exam_type=exam_type,
        department=department
    )

@student.route("/examination/<int:exam_id>")
@login_required
@student_required
def examination_details(exam_id):
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))
    exam = db.session.get(Examination, exam_id)
    if not exam:
        abort(404)
    existing_booking = active_booking(profile.id, exam.id)

    return render_template(
        "student/examination_details.html",
        exam=exam,
        existing_booking=existing_booking,
        is_booking_open=booking_is_open(exam)
    )
    
@student.route("/examination/<int:exam_id>/slots")
@login_required
@student_required
def slots(exam_id):
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))
    exam = db.session.get(Examination, exam_id)
    if not exam:
        abort(404)
    
    now = datetime.now()
    
    available_slots = Slot.query.filter(
        Slot.examination_id == exam.id,
        Slot.status == Slotstatus.AVAILABLE,
        Slot.start_time > now,
        Slot.capacity > 0
    ).order_by(Slot.start_time.asc()).all()
    
    existing_booking = active_booking(profile.id, exam.id)

    return render_template(
        "student/slots.html",
        exam=exam,
        slots=available_slots,
        existing_booking=existing_booking,
        is_booking_open=booking_is_open(exam)
    )

@student.route("/book/<int:slot_id>", methods=["POST"])
@login_required
@student_required
def book_slot(slot_id):
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))
    slot = db.session.get(Slot, slot_id)
    if not slot:
        abort(404)
    exam = slot.examination

    try:
        if not booking_is_open(exam):
            raise ValueError("Examination booking is closed.")

        if slot.start_time <= datetime.now():
            raise ValueError("You cannot book a slot that has already started.")
        
        if slot.status != Slotstatus.AVAILABLE:
            raise ValueError("This slot is not available.")

        existing = Booking.query.filter_by(
            student_id=profile.id,
            examination_id=exam.id
        ).first()

        if existing and existing.status in (
            BookingStatus.SUBMITTED,
            BookingStatus.PUBLISHED
        ):
            raise ValueError(
                "You have already booked this examination."
            )

        if slot.booked_seats >= slot.capacity:
            slot.status = Slotstatus.FULL
            db.session.commit()
            raise ValueError("This slot is full.")

        if existing:

            existing.slot_id = slot.id
            existing.booking_date = datetime.now()
            existing.status = BookingStatus.SUBMITTED

            booking = existing

        else:

            booking = Booking(
                student_id=profile.id,
                examination_id=exam.id,
                slot_id=slot.id,
                booking_date=datetime.now(),
                status=BookingStatus.SUBMITTED
            )

            db.session.add(booking)

        db.session.flush()

        if slot.booked_seats >= slot.capacity:
            slot.status = Slotstatus.FULL

        db.session.commit()

        flash("Examination booked successfully.", "success")

    except ValueError as e:
        db.session.rollback()
        flash(str(e), "danger")

    except Exception:
        db.session.rollback()
        flash("Booking failed. Please try again.", "danger")

    return redirect(url_for("student.bookings"))


@student.route("/bookings")
@login_required
@student_required
def bookings():
    user, profile = get_current_student()
    if not user or not profile:
        return redirect(url_for("student.dashboard"))

    bookings = Booking.query.filter_by(
        student_id=profile.id
    ).order_by(
        Booking.booking_date.desc()
    ).all()

    return render_template(
        "student/bookings.html",
        bookings=bookings,
        now=datetime.now(),
        BookingStatus=BookingStatus
    )

@student.route("/cancel/<int:booking_id>", methods=["POST"])
@login_required
@student_required
def cancel_booking(booking_id):
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))

    booking = Booking.query.filter_by(
        id=booking_id,
        student_id=profile.id
    ).first_or_404()

    try:
        if booking.status != BookingStatus.SUBMITTED:
            raise ValueError("This booking cannot be cancelled.")
        exam = booking.examination

        if booking.slot.start_time <= datetime.now():
            raise ValueError("This examination slot has already started.")

        if not exam.booking_end or datetime.now() > exam.booking_end:
            raise ValueError("Cancellation deadline has passed.")

        if booking.evaluation:
            raise ValueError(
                "This booking already has an evaluation."
            )

        old_slot = booking.slot

        booking.status = BookingStatus.CANCELLED

        if old_slot.status == Slotstatus.FULL:
            old_slot.status = Slotstatus.AVAILABLE
        db.session.commit()
        flash("Booking cancelled successfully.", "success")

    except ValueError as e:
        db.session.rollback()
        flash(str(e), "danger")

    except Exception:
        db.session.rollback()
        flash("Unable to cancel booking.", "danger")

    return redirect(url_for("student.bookings"))

@student.route("/upcoming")
@login_required
@student_required
def upcoming():
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))

    bookings = Booking.query.join(Slot).filter(
        Booking.student_id == profile.id,
        Booking.status == BookingStatus.SUBMITTED,
        Slot.start_time >= datetime.now()
    ).order_by(Slot.start_time).all()

    return render_template(
        "student/upcoming.html",
        bookings=bookings
    )
    
@student.route("/schedule")
@login_required
@student_required
def schedule():
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))

    bookings = Booking.query.join(Slot).filter(
        Booking.student_id == profile.id,
        Booking.status == BookingStatus.SUBMITTED
    ).order_by(Slot.start_time).all()

    return render_template(
        "student/schedule.html",
        bookings=bookings
    )

@student.route("/history")
@login_required
@student_required
def history():
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))

    bookings = Booking.query.join(Slot).filter(
        Booking.student_id == profile.id,
        db.or_(
            Booking.status == BookingStatus.CANCELLED,
            Slot.end_time < datetime.now()
        )
    ).order_by(Slot.start_time.desc()).all()

    return render_template(
        "student/history.html",
        bookings=bookings
    )

@student.route("/results")
@login_required
@student_required
def results():
    user, profile = get_current_student()
    if not user:
        return redirect(url_for("auth.login"))

    results = Evaluation.query.join(Booking).filter(
        Booking.student_id == profile.id,
        Evaluation.status == EvaluationStatus.PUBLISHED
    ).order_by(Evaluation.published_at.desc()).all()

    return render_template(
        "student/results.html",
        results=results
    )

