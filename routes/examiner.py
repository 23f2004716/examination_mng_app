from flask import Blueprint, render_template, request,redirect,url_for,flash,session
from utils.auth_utils import *
from db import db
from models.models import *
examiner = Blueprint('examiner', __name__, url_prefix = '/examiner')

@examiner.route("/examiner/dashboard")
@examiner_required
def examiner_dashboard():
    user = db.session.get(User, session.get("user_id"))
    
    if user is None:
        session.clear()
        flash("Examiner is not registered.", "warning")
        return redirect(url_for('auth.login'))
    
    examiner = ExaminerProfile.query.filter_by(
        user_id = user.id
    ).first()
    
    slots = []
    total_slots = 0
    total_evaluations = 0
    pending_evaluations = 0
    
    if examiner:
        total_slots = Slot.query.filter_by(
            examiner_id = examiner.id
        ).count()
        
        slots = (
            Slot.query.filter_by(examiner_id = examiner.id).order_by(
                Slot.start_time.asc()
            ).limit(10).all()
        )
        
        total_evaluations = Evaluation.query.filter_by(
            examiner_id=examiner.id
        ).count()

        pending_evaluations = Evaluation.query.filter_by(
            examiner_id=examiner.id,
            status=EvaluationStatus.DRAFT
        ).count()

    return render_template(
        "dashboard/examiner.html",
        user=user,
        examiner=examiner,
        slots=slots,
        total_slots=total_slots,
        total_evaluations=total_evaluations,
        pending_evaluations=pending_evaluations,
    )