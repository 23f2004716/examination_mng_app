from flask import Blueprint, render_template, request,redirect,url_for,flash,session
from utils.auth_utils import *
from db import db
from models.models import *
admin = Blueprint('admin', __name__, url_prefix = '/admin')

@admin.route('admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    total_students = StudentProfile.query.count()
    total_examiners = ExaminerProfile.query.count()
    pending_examiners = ExaminerProfile.query.filter_by(
        status = AccountStatus.PENDING
    ).count()
    total_courses = Course.query.count()
    total_examinations = Examination.query.count()
    total_bookings = Booking.query.count()
    
    recent_examiners = (
        ExaminerProfile.query
        .filter_by(status = AccountStatus.PENDING)
        .limit(5)
        .all()
    )
    
    recent_examinations = (
        Examination.query.order_by(Examination.id.desc()).limit(5).all()
    )
    
    return render_template(
        "dashboards/admin.html",
        total_students=total_students,
        total_examiners=total_examiners,
        pending_examiners=pending_examiners,
        total_courses=total_courses,
        total_examinations=total_examinations,
        total_bookings=total_bookings,
        recent_examiners=recent_examiners,
        recent_examinations=recent_examinations,
    )
    

@admin.route('/admin/examiner/pending')
@login_required
@admin_required
def pending_examiner():
    examiners = User.query.filter_by(
        role = UserRole.EXAMINER,
        is_approved = False
    ).all()
    
    return render_template(
        "admin/pending_examiner.html",
        examiners=examiners
    )

@admin.route('admin/examiners/<int:examiner_id>/approve', methods=["POST"])
@login_required
@admin_required
def approve_examiner(examiner_id):
    examiner = User.query.filter_by(
        id = examiner_id,
        role = UserRole.EXAMINER
    ).first_or_404()
    
    if examiner.is_approved:
        flash("Examiner is already approved.", "info")
    else:
        examiner.is_approved = True
        
        db.session.commit()
        flash("Examiner approved successfully", "success")
    return redirect(url_for("auth.pending_examiner"))




