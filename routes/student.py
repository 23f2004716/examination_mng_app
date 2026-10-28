from flask import Blueprint, render_template, request,redirect,url_for,flash,session
from utils.auth_utils import *
from db import db
from models.models import *
student = Blueprint('student', __name__, url_prefix = '/student')

@student.route('/student/dashboard')
@student_required
def student_dashboard():
    user = db.session.get(User, session.get("user_id"))
    
    if user is None:
        session.clear()
        flash("Student not registered.", "warning")
        return redirect(url_for("auth.login"))
     
    student = StudentProfile.query.filter_by(
        user_id=user.id
    ).first()

    bookings = []
    total_bookings = 0

    if student:
        total_bookings = Booking.query.filter_by(
            student_id=student.id
        ).count()

        bookings = (
            Booking.query
            .filter_by(student_id=student.id)
            .order_by(Booking.id.desc())
            .limit(10)
            .all()
        )

    return render_template(
        "dashboard/student.html",
        user=user,
        student=student,
        bookings=bookings,
        total_bookings=total_bookings,
        total_examinations=Examination.query.count(),
    )
    

