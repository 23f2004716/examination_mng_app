from datetime import datetime
from flask import (Blueprint, render_template, request, redirect, url_for, flash, session)
from sqlalchemy import or_
from db import db
from models.models import *
from utils.auth_utils import examiner_required

examiner = Blueprint("examiner", __name__, url_prefix="/examiner")

def get_current_examiner():
    user = db.session.get(User, session.get("user_id"))
    if not user:
        return None, None
    examiner_profile = ExaminerProfile.query.filter_by(
        user_id=user.id
    ).first()
    return user, examiner_profile


def get_assigned_examinations(examiner_id):
    return (
        Examination.query
        .join(Slot, Slot.examination_id == Examination.id)
        .filter(Slot.examiner_id == examiner_id)
        .distinct()
        .order_by(Examination.id.desc())
        .all()
    )


def is_assigned(examiner_profile, examination_id):
    return Slot.query.filter_by(
        examiner_id=examiner_profile.id,
        examination_id=examination_id
    ).first() is not None


def get_examiner_slot(examiner_profile, slot_id):
    return Slot.query.filter_by(
        id=slot_id,
        examiner_id=examiner_profile.id
    ).first_or_404()


def slot_creation_is_open(examination):
    now = datetime.now()
    if examination.status != ExamStatus.SLOT_CREATION:
        return False
    if not examination.slot_creation_start:
        return False
    if not examination.slot_creation_end:
        return False
    return (
        examination.slot_creation_start
        <= now
        <= examination.slot_creation_end
    )



def can_modify_slot(slot):

    examination = slot.examination
    now = datetime.now()
    if not examination.booking_start:
        return False
    if now >= examination.booking_start:
        return False
    if Booking.query.filter_by(slot_id=slot.id).first():
        return False
    if slot.status != Slotstatus.AVAILABLE:
        return False
    if slot.start_time <= now:
        return False

    return True



def has_overlapping_slot(
    examiner_profile,
    start_time,
    end_time,
    exclude_slot_id=None
):
    query = Slot.query.filter(
        Slot.examiner_id == examiner_profile.id,
        Slot.start_time < end_time,
        Slot.end_time > start_time,
        Slot.status != Slotstatus.CANCELLED
    )

    if exclude_slot_id:
        query = query.filter(Slot.id != exclude_slot_id)

    return query.first() is not None


def parse_slot_datetime(value):
    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M")
    except (ValueError, TypeError):
        return None


def commit_examiner_changes(message):
    try:
        db.session.commit()
        flash(message, "success")
        return True

    except Exception as error:
        db.session.rollback()

        print("EXAMINER DATABASE ERROR:", error)

        flash(
            "Operation failed. Check the server terminal.",
            "danger"
        )

        return False


def get_valid_examiner():
    user, examiner_profile = get_current_examiner()

    if not user or not examiner_profile:
        flash("Examiner profile not found.", "danger")
        return None, None

    return user, examiner_profile


@examiner.route("/dashboard")
@examiner_required
def dashboard():

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    assigned_examinations = get_assigned_examinations(
        examiner_profile.id
    )

    total_examinations = len(assigned_examinations)

    total_slots = Slot.query.filter_by(
        examiner_id=examiner_profile.id
    ).count()

    total_booked_students = (
        Booking.query
        .join(Slot, Booking.slot_id == Slot.id)
        .filter(
            Slot.examiner_id == examiner_profile.id,
            Booking.status == BookingStatus.SUBMITTED
        )
        .count()
    )

    pending_evaluations = (
        Booking.query
        .join(Slot, Booking.slot_id == Slot.id)
        .outerjoin(
            Evaluation,
            Evaluation.booking_id == Booking.id
        )
        .filter(
            Slot.examiner_id == examiner_profile.id,
            Booking.status == BookingStatus.SUBMITTED,
            or_(
                Evaluation.id.is_(None),
                Evaluation.status == EvaluationStatus.DRAFT
            )
        )
        .count()
    )

    recent_slots = (
        Slot.query
        .filter_by(examiner_id=examiner_profile.id)
        .order_by(Slot.start_time.desc())
        .limit(5)
        .all()
    )

    recent_bookings = (
        Booking.query
        .join(Slot, Booking.slot_id == Slot.id)
        .filter(
            Slot.examiner_id == examiner_profile.id,
            Booking.status == BookingStatus.SUBMITTED
        )
        .order_by(Booking.id.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "dashboards/examiner.html",
        user=user,
        profile=examiner_profile,
        assigned_examinations=assigned_examinations,
        total_examinations=total_examinations,
        total_slots=total_slots,
        total_booked_students=total_booked_students,
        pending_evaluations=pending_evaluations,
        recent_slots=recent_slots,
        recent_bookings=recent_bookings
    )


@examiner.route("/examinations")
@examiner_required
def examinations():

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    examination_list = get_assigned_examinations(
        examiner_profile.id
    )

    return render_template(
        "examiner/examinations.html",
        examinations=examination_list
    )


@examiner.route("/examinations/<int:examination_id>")
@examiner_required
def examination_details(examination_id):

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    if not is_assigned(examiner_profile, examination_id):
        flash(
            "You are not assigned to this assessment.",
            "danger"
        )
        return redirect(url_for("examiner.examinations"))

    examination = Examination.query.get_or_404(
        examination_id
    )

    slots = (
        Slot.query
        .filter_by(
            examination_id=examination.id,
            examiner_id=examiner_profile.id
        )
        .order_by(Slot.start_time)
        .all()
    )

    return render_template(
        "examiner/examination_details.html",
        examination=examination,
        slots=slots
    )

@examiner.route("/slots")
@examiner_required
def slots():

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    slot_list = (
        Slot.query
        .filter_by(examiner_id=examiner_profile.id)
        .order_by(Slot.start_time.desc())
        .all()
    )

    return render_template(
        "examiner/slots.html",
        slots=slot_list
    )


@examiner.route(
    "/slots/add/<int:examination_id>",
    methods=["GET", "POST"]
)
@examiner_required
def add_slot(examination_id):

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    if not is_assigned(examiner_profile, examination_id):
        flash(
            "You are not assigned to this assessment.",
            "danger"
        )
        return redirect(url_for("examiner.examinations"))

    examination = Examination.query.get_or_404(
        examination_id
    )

    if not slot_creation_is_open(examination):
        flash(
            "Slot creation is not open for this assessment.",
            "danger"
        )

        return redirect(
            url_for(
                "examiner.examination_details",
                examination_id=examination.id
            )
        )

    if request.method == "POST":

        start_time = parse_slot_datetime(
            request.form.get("start_time")
        )

        end_time = parse_slot_datetime(
            request.form.get("end_time")
        )

        capacity = request.form.get(
            "capacity",
            type=int
        )

        if not start_time or not end_time or not capacity:
            flash("Enter valid slot details.", "danger")

        elif end_time <= start_time:
            flash(
                "End time must be after start time.",
                "danger"
            )

        elif capacity <= 0:
            flash(
                "Capacity must be greater than zero.",
                "danger"
            )

        elif start_time < datetime.now():
            flash(
                "You cannot create a slot in the past.",
                "danger"
            )

        elif (
            end_time - start_time
        ).total_seconds() != examination.duration_minutes * 60:

            flash(
                f"Slot duration must be exactly "
                f"{examination.duration_minutes} minutes.",
                "danger"
            )

        elif has_overlapping_slot(
            examiner_profile,
            start_time,
            end_time
        ):
            flash(
                "This slot overlaps with another one of your slots.",
                "danger"
            )

        else:

            slot = Slot(
                examination_id=examination.id,
                examiner_id=examiner_profile.id,
                start_time=start_time,
                end_time=end_time,
                capacity=capacity,
                status=Slotstatus.AVAILABLE
            )

            db.session.add(slot)

            if commit_examiner_changes(
                "Examination slot created successfully."
            ):
                return redirect(
                    url_for("examiner.slots")
                )

    return render_template(
        "examiner/slot_add.html",
        examination=examination
    )


@examiner.route(
    "/slots/<int:slot_id>/edit",
    methods=["GET", "POST"]
)
@examiner_required
def edit_slot(slot_id):

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    slot = get_examiner_slot(
        examiner_profile,
        slot_id
    )

    if not can_modify_slot(slot):
        flash(
            "You cannot modify this slot.",
            "danger"
        )
        return redirect(url_for("examiner.slots"))

    examination = slot.examination

    if request.method == "POST":

        start_time = parse_slot_datetime(
            request.form.get("start_time")
        )

        end_time = parse_slot_datetime(
            request.form.get("end_time")
        )

        capacity = request.form.get(
            "capacity",
            type=int
        )

        if not start_time or not end_time or not capacity:
            flash("Enter valid slot details.", "danger")

        elif end_time <= start_time:
            flash(
                "End time must be after start time.",
                "danger"
            )

        elif capacity <= 0:
            flash(
                "Capacity must be greater than zero.",
                "danger"
            )

        elif start_time < datetime.now():
            flash(
                "You cannot set a slot in the past.",
                "danger"
            )

        elif (
            end_time - start_time
        ).total_seconds() != examination.duration_minutes * 60:

            flash(
                f"Slot duration must be exactly "
                f"{examination.duration_minutes} minutes.",
                "danger"
            )

        elif has_overlapping_slot(
            examiner_profile,
            start_time,
            end_time,
            exclude_slot_id=slot.id
        ):
            flash(
                "This slot overlaps with another one of your slots.",
                "danger"
            )

        else:

            slot.start_time = start_time
            slot.end_time = end_time
            slot.capacity = capacity

            if commit_examiner_changes(
                "Examination slot updated successfully."
            ):
                return redirect(
                    url_for("examiner.slots")
                )

    return render_template(
        "examiner/slot_edit.html",
        slot=slot
    )


@examiner.route(
    "/slots/<int:slot_id>/delete",
    methods=["POST"]
)
@examiner_required
def delete_slot(slot_id):

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    slot = get_examiner_slot(
        examiner_profile,
        slot_id
    )

    if not can_modify_slot(slot):
        flash(
            "You cannot delete this slot.",
            "danger"
        )
        return redirect(url_for("examiner.slots"))

    db.session.delete(slot)

    if commit_examiner_changes(
        "Slot deleted successfully."
    ):
        return redirect(url_for("examiner.slots"))

    return redirect(url_for("examiner.slots"))


@examiner.route("/bookings")
@examiner_required
def bookings():

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    booking_list = (
        Booking.query
        .join(Slot, Booking.slot_id == Slot.id)
        .filter(
            Slot.examiner_id == examiner_profile.id,
            Booking.status == BookingStatus.SUBMITTED
        )
        .order_by(Booking.id.desc())
        .all()
    )

    return render_template(
        "examiner/bookings.html",
        bookings=booking_list
    )


@examiner.route("/slots/<int:slot_id>/bookings")
@examiner_required
def slot_bookings(slot_id):

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    slot = get_examiner_slot(
        examiner_profile,
        slot_id
    )

    booking_list = (
        Booking.query
        .filter_by(
            slot_id=slot.id,
            status=BookingStatus.SUBMITTED
        )
        .order_by(Booking.id.desc())
        .all()
    )

    return render_template(
        "examiner/slot_bookings.html",
        slot=slot,
        bookings=booking_list
    )


@examiner.route("/evaluations")
@examiner_required
def evaluations():

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    booking_list = (
        Booking.query
        .join(Slot, Booking.slot_id == Slot.id)
        .outerjoin(
            Evaluation,
            Evaluation.booking_id == Booking.id
        )
        .filter(
            Slot.examiner_id == examiner_profile.id,
            Booking.status == BookingStatus.SUBMITTED
        )
        .order_by(Booking.id.desc())
        .all()
    )

    return render_template(
        "examiner/evaluations.html",
        bookings=booking_list
    )


@examiner.route(
    "/evaluations/<int:booking_id>",
    methods=["GET", "POST"]
)
@examiner_required
def evaluate_booking(booking_id):

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    booking = (
        Booking.query
        .join(Slot, Booking.slot_id == Slot.id)
        .filter(
            Booking.id == booking_id,
            Slot.examiner_id == examiner_profile.id,
            Booking.status == BookingStatus.SUBMITTED
        )
        .first_or_404()
    )

    examination = booking.examination

    rubrics = (
        Rubric.query
        .filter_by(examination_id=examination.id)
        .order_by(
            Rubric.display_order,
            Rubric.id
        )
        .all()
    )

    if not rubrics:
        flash(
            "No rubrics defined for this assessment.",
            "danger"
        )
        return redirect(url_for("examiner.evaluations"))

    evaluation = Evaluation.query.filter_by(
        booking_id=booking.id
    ).first()

    if evaluation and evaluation.status in (
        EvaluationStatus.SUBMITTED,
        EvaluationStatus.PUBLISHED
    ):
        flash(
            "This booking has already been submitted.",
            "danger"
        )
        return redirect(url_for("examiner.evaluations"))

    if request.method == "POST":

        action = request.form.get("action", "submit")

        if action not in ("save", "submit"):
            flash("Invalid action.", "danger")
            return redirect(
                url_for(
                    "examiner.evaluate_booking",
                    booking_id=booking.id
                )
            )

        score_data = []
        total_marks = 0

        for rubric in rubrics:

            raw_marks = request.form.get(
                f"marks_{rubric.id}",
                ""
            ).strip()

            comments = request.form.get(
                f"comments_{rubric.id}",
                ""
            ).strip()

            if raw_marks == "":
                flash(
                    f"Enter marks for {rubric.criterion}.",
                    "danger"
                )

                return render_template(
                    "examiner/evaluate.html",
                    booking=booking,
                    examination=examination,
                    rubrics=rubrics,
                    evaluation=evaluation
                )

            try:
                marks = float(raw_marks)

            except (ValueError, TypeError):
                flash(
                    f"Enter valid marks for {rubric.criterion}.",
                    "danger"
                )

                return render_template(
                    "examiner/evaluate.html",
                    booking=booking,
                    examination=examination,
                    rubrics=rubrics,
                    evaluation=evaluation
                )

            if marks < 0 or marks > rubric.max_marks:
                flash(
                    f"Marks for {rubric.criterion} must be "
                    f"between 0 and {rubric.max_marks}.",
                    "danger"
                )

                return render_template(
                    "examiner/evaluate.html",
                    booking=booking,
                    examination=examination,
                    rubrics=rubrics,
                    evaluation=evaluation,
                    
                )

            score_data.append(
                (rubric, marks, comments)
            )

            total_marks += marks

        if total_marks > examination.max_marks:
            flash(
                "Total marks cannot exceed the examination maximum marks.",
                "danger"
            )

            return render_template(
                "examiner/evaluate.html",
                booking=booking,
                examination=examination,
                rubrics=rubrics,
                evaluation=evaluation
            )

        if evaluation is None:

            evaluation = Evaluation(
                booking_id=booking.id,
                examiner_id=examiner_profile.id,
                total_marks=0,
                status=EvaluationStatus.DRAFT
            )

            db.session.add(evaluation)
            db.session.flush()

        evaluation.examiner_id = examiner_profile.id
        evaluation.total_marks = total_marks

        evaluation.remarks = request.form.get(
            "remarks",
            ""
        ).strip()

        EvaluationScore.query.filter_by(
            evaluation_id=evaluation.id
        ).delete(synchronize_session=False)

        for rubric, marks, comments in score_data:

            score = EvaluationScore(
                evaluation_id=evaluation.id,
                rubric_id=rubric.id,
                marks_awarded=marks,
                comments=comments
            )

            db.session.add(score)

        if action == "submit":

            evaluation.status = EvaluationStatus.SUBMITTED
            evaluation.submitted_at = datetime.now()

            message = "Evaluation submitted successfully."

        else:

            evaluation.status = EvaluationStatus.DRAFT

            message = "Evaluation saved as draft."

        if commit_examiner_changes(message):
            return redirect(
                url_for("examiner.evaluations")
            )
    
    return render_template(
        "examiner/evaluate.html",
        booking=booking,
        examination=examination,
        rubrics=rubrics,
        evaluation=evaluation
    )


@examiner.route(
    "/profile",
    methods=["GET", "POST"]
)
@examiner_required
def profile():

    user, examiner_profile = get_valid_examiner()

    if not user:
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        mobile_number = request.form.get(
            "mobile_number",
            ""
        ).strip()

        department = request.form.get(
            "department",
            ""
        ).strip()

        designation = request.form.get(
            "designation",
            ""
        ).strip()

        if not all([
            name,
            mobile_number,
            department,
            designation
        ]):
            flash(
                "All profile fields are required.",
                "danger"
            )

        else:

            user.name = name
            user.mobile_number = mobile_number

            examiner_profile.department = department
            examiner_profile.designation = designation

            if commit_examiner_changes(
                "Profile updated successfully."
            ):
                return redirect(
                    url_for("examiner.profile")
                )

    return render_template(
        "examiner/profile.html",
        user=user,
        profile=examiner_profile
    )
