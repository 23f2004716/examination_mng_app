from flask import Blueprint, render_template, request,redirect,url_for,flash,session
from sqlalchemy import or_
from utils.auth_utils import *
from db import db
from models.models import *
admin = Blueprint('admin', __name__, url_prefix = '/admin')


def search_users(query=None, role=None):
    users = User.query
    if role is not None:
        users = users.filter_by(role=role)

    if query:
        pattern = f"%{query}%"

        conditions = [
            User.name.ilike(pattern),
            User.email.ilike(pattern),
            StudentProfile.student_id.ilike(pattern),
            ExaminerProfile.employee_id.ilike(pattern)
        ]

        
        if query.isdigit():
            conditions.append(User.id == int(query))

        users = users.filter(or_(*conditions))

    return users.order_by(User.id.desc()).all()

def save_changes(success_message):
    try:
        db.session.commit()
        flash(success_message, "success")
        return True
    except Exception as error:
        db.session.rollback()
        print("ADMIN DATABASE ERROR:", error)
        flash("The operation could not be completed. Check the server terminal.", "danger")
        return False
    
def parse_datetime(datetime_str):
    from datetime import datetime
    try:
        return datetime.strptime(datetime_str, "%Y-%m-%dT%H:%M")
    except ValueError:
        return None

@admin.route('/dashboard')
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
    total_slots = Slot.query.count()
    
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
        total_slots = total_slots,
        total_examinations=total_examinations,
        total_bookings=total_bookings,
        recent_examiners=recent_examiners,
        recent_examinations=recent_examinations,
    )
    

@admin.route('/examiner/pending')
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

@admin.route("/examiners/<int:examiner_id>/approve", methods=["POST"])
@login_required
@admin_required
def approve_examiner(examiner_id):

    examiner = User.query.filter_by(
        id=examiner_id,
        role=UserRole.EXAMINER
    ).first_or_404()

    if not examiner.examiner_profile:
        flash("Examiner profile not found.", "danger")
        return redirect(url_for("admin.pending_examiner"))

    examiner.is_approved = True
    examiner.is_active = True

    examiner.examiner_profile.status = AccountStatus.ACTIVE

    if save_changes("Examiner approved successfully."):
        return redirect(url_for("admin.pending_examiner"))

    return redirect(url_for("admin.pending_examiner"))


@admin.route("/examiners/<int:examiner_id>/deactivate", methods=["POST"])
@login_required
@admin_required
def deactivate_examiner(examiner_id):
    examiner = User.query.filter_by(
        id = examiner_id,
        role = UserRole.EXAMINER,
    ).first_or_404()
    
    examiner.is_active = False
    examiner.examiner_profile.status = AccountStatus.INACTIVE
    if not examiner.examiner_profile:
        flash("Examiner profile not found.", "danger")
        return redirect(url_for("admin.examiners"))
    save_changes("Examiner deactivated successfully")
    return redirect(url_for('admin.examiners'))

@admin.route("/examiners/<int:examiner_id>/activate", methods=["POST"])
@login_required
@admin_required
def activate_examiner(examiner_id):
    examiner = User.query.filter_by(
        id=examiner_id,
        role=UserRole.EXAMINER,
    ).first_or_404()

    if not examiner.is_approved:
        flash("Approve examiner before activation.", "warning")
    else:
        examiner.is_active = True
        examiner.examiner_profile.status = AccountStatus.ACTIVE
        save_changes("Examiner activated successfully.")
        
    return redirect(url_for("admin.examiners"))


@admin.route("/examiners")
@login_required
@admin_required
def examiners():
    query = request.args.get("q", "").strip()
    
    users = search_users(query, UserRole.EXAMINER)
    
    return render_template(
       "admin/examiners.html",
       examiners=users,
       query=query 
    )


@admin.route("/students")
@login_required
@admin_required
def students():
    query = request.args.get("q", "").strip()
    users = search_users(query, UserRole.STUDENT)
    
    return render_template("admin/student.html", students=users, query = query)



@admin.route("/courses")
@login_required
@admin_required
def courses():

    query = request.args.get("q", "").strip()

    course_query = Course.query

    if query:
        pattern = f"%{query}%"

        course_query = course_query.filter(
            or_(
                Course.course_code.ilike(pattern),
                Course.name.ilike(pattern),
                Course.department.ilike(pattern)
            )
        )

    course_list = course_query.order_by(
        Course.id.desc()
    ).all()

    return render_template(
        "admin/courses.html",
        courses=course_list,
        query=query
    )



@admin.route("/courses/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_course():

    if request.method == "POST":

        course_code = request.form.get(
            "course_code", ""
        ).strip().upper()

        name = request.form.get("name", "").strip()

        department = request.form.get(
            "department", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if not all([course_code, name, department]):

            flash("Course code, name and department are required.", "danger")

        elif Course.query.filter_by(
            course_code=course_code
        ).first():

            flash("Course code already exists.", "warning")

        elif Course.query.filter(
            Course.name.ilike(name)
        ).first():

            flash("Course name already exists.", "warning")

        else:

            course = Course(
                course_code=course_code,
                name=name,
                department=department,
                description=description,
                is_active=True
            )

            db.session.add(course)

            if save_changes("Course added successfully."):
                return redirect(url_for("admin.courses"))

    return render_template(
        "admin/course_add.html",
        course=None
    )



@admin.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_course(course_id):

    course = Course.query.get_or_404(course_id)

    if request.method == "POST":

        course_code = request.form.get(
            "course_code", ""
        ).strip().upper()

        name = request.form.get("name", "").strip()

        department = request.form.get(
            "department", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if not all([course_code, name, department]):

            flash("All required fields must be filled.", "danger")

        elif Course.query.filter(
            Course.course_code == course_code,
            Course.id != course.id
        ).first():

            flash("Course code already exists.", "warning")

        elif Course.query.filter(
            Course.name.ilike(name),
            Course.id != course.id
        ).first():

            flash("Course name already exists.", "warning")

        else:

            course.course_code = course_code
            course.name = name
            course.department = department
            course.description = description

            if save_changes("Course updated successfully."):
                return redirect(url_for("admin.courses"))

    return render_template(
        "admin/course_edit.html",
        course=course
    )



@admin.route("/courses/<int:course_id>/delete", methods =["POST"])
@login_required
@admin_required
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    
    if Examination.query.filter_by(course_id=course_id).first():
        flash("Cannot delete this course examinations are linked.",
              "warning")
        return redirect(url_for("admin.courses"))
    
    db.session.delete(course)
    save_changes("Course deleted successfully.")
    return redirect(url_for("admin.courses"))

@admin.route("/examinations")
@login_required
@admin_required
def examinations():
    query = request.args.get("q", "").strip()
    
    exam_query = Examination.query
    
    if query:
        exam_query = exam_query.filter(
            Examination.name.ilike(f"%{query}%")
        )
    exam_list = exam_query.order_by(Examination.id.desc()).all()
    
    return render_template(
        "admin/examinations.html", examinations = exam_list, query=query, ExamStatus=ExamStatus
    )
    


@admin.route("/examinations/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_examination():

    courses_list = Course.query.filter_by(
        is_active=True
    ).order_by(Course.name).all()

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        course_id = request.form.get(
            "course_id", type=int
        )

        description = request.form.get(
            "description", ""
        ).strip()

        exam_type_value = request.form.get("exam_type", "")

        duration = request.form.get(
            "duration_minutes", type=int
        )

        max_marks = request.form.get(
            "max_marks", type=float
        )

        exam_start_raw = request.form.get(
            "exam_start_date", ""
        )

        exam_end_raw = request.form.get(
            "exam_end_date", ""
        )

        exam_start_date = None
        exam_end_date = None

        try:
            if exam_start_raw:
                exam_start_date = datetime.strptime(
                    exam_start_raw, "%Y-%m-%d"
                ).date()

            if exam_end_raw:
                exam_end_date = datetime.strptime(
                    exam_end_raw, "%Y-%m-%d"
                ).date()

        except ValueError:
            flash("Enter valid examination dates.", "danger")

        exam_type = next(
            (
                item for item in ExamType
                if item.value == exam_type_value
            ),
            None
        )

        if not exam_start_date or not exam_end_date:
            flash(
                "Examination start and end dates are required.",
                "danger"
            )

        elif exam_end_date < exam_start_date:
            flash(
                "Examination end date must be after or equal to start date.",
                "danger"
            )

        elif not all([name, course_id, exam_type]):
            flash(
                "Complete all required examination fields.",
                "danger"
            )

        elif not Course.query.filter_by(
            id=course_id,
            is_active=True
        ).first():
            flash(
                "Please select a valid active course.",
                "danger"
            )

        elif duration is None or duration <= 0:
            flash(
                "Duration must be greater than zero.",
                "danger"
            )

        elif max_marks is None or max_marks <= 0:
            flash(
                "Maximum marks must be greater than zero.",
                "danger"
            )

        else:

            examination = Examination(
                name=name,
                course_id=course_id,
                description=description,
                exam_type=exam_type,
                duration_minutes=duration,
                max_marks=max_marks,
                exam_start_date=exam_start_date,
                exam_end_date=exam_end_date,
                status=ExamStatus.DRAFT
            )

            db.session.add(examination)

            if save_changes("Examination added successfully."):
                return redirect(url_for("admin.examinations"))

    return render_template(
        "admin/examination_add.html",
        examination=None,
        courses=courses_list,
        exam_types=ExamType
    )


@admin.route("/examinations/<int:examination_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_examination(examination_id):

    examination = Examination.query.get_or_404(examination_id)

    course_list = Course.query.order_by(Course.name).all()

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        course_id = request.form.get("course_id", type=int)
        description = request.form.get("description", "").strip()
        exam_type_value = request.form.get("exam_type", "")
        duration = request.form.get("duration_minutes", type=int)
        max_marks = request.form.get("max_marks", type=float)

        exam_start_raw = request.form.get("exam_start_date", "").strip()
        exam_end_raw = request.form.get("exam_end_date", "").strip()

        try:
            exam_start_date = (
                datetime.strptime(exam_start_raw, "%Y-%m-%d").date()
                if exam_start_raw else None
            )
            exam_end_date = (
                datetime.strptime(exam_end_raw, "%Y-%m-%d").date()
                if exam_end_raw else None
            )
        except ValueError:
            exam_start_date = None
            exam_end_date = None

        booking_start_raw = request.form.get("booking_start", "").strip()
        booking_end_raw = request.form.get("booking_end", "").strip()

        booking_start = parse_datetime(booking_start_raw) if booking_start_raw else None
        booking_end = parse_datetime(booking_end_raw) if booking_end_raw else None

        exam_type = next(
            (item for item in ExamType if item.value == exam_type_value),
            None
        )

        if not all([name, course_id, exam_type]):
            flash("Complete all required fields.", "danger")

        elif not Course.query.filter_by(
            id=course_id, is_active=True
        ).first():
            flash("Select a valid active course.", "danger")

        elif duration is None or duration <= 0:
            flash("Invalid examination duration.", "danger")

        elif max_marks is None or max_marks <= 0:
            flash("Invalid maximum marks.", "danger")

        elif not exam_start_date or not exam_end_date:
            flash("Enter both examination start and end dates.", "danger")

        elif exam_end_date < exam_start_date:
            flash("Examination end date must be after or equal to start date.", "danger")

        elif (booking_start_raw and not booking_start) or (
            booking_end_raw and not booking_end
        ):
            flash("Enter valid booking dates.", "danger")

        elif bool(booking_start_raw) != bool(booking_end_raw):
            flash("Enter both booking start and end dates.", "danger")

        elif booking_start and booking_end and booking_end <= booking_start:
            flash("Booking end must be after booking start.", "danger")

        else:
            examination.name = name
            examination.course_id = course_id
            examination.description = description
            examination.exam_type = exam_type
            examination.duration_minutes = duration
            examination.max_marks = max_marks

            examination.exam_start_date = exam_start_date
            examination.exam_end_date = exam_end_date

            examination.booking_start = booking_start
            examination.booking_end = booking_end

            if save_changes("Examination updated successfully."):
                return redirect(url_for("admin.examinations"))

    return render_template(
        "admin/examination_edit.html",
        examination=examination,
        courses=course_list,
        exam_types=ExamType
    )


@admin.route(
    "/examinations/<int:examination_id>/open-booking",
    methods=["POST"]
)
@login_required
@admin_required
def open_examination_booking(examination_id):

    examination = Examination.query.get_or_404(examination_id)

    if examination.status not in (
        ExamStatus.DRAFT,
        ExamStatus.SLOT_CREATION
    ):
        flash("This examination cannot be opened for booking.", "warning")
        return redirect(url_for("admin.examinations"))

    if not examination.booking_start or not examination.booking_end:
        flash("Set booking start and end dates before opening booking.", "warning")
        return redirect(url_for("admin.examinations"))

    if examination.booking_end <= examination.booking_start:
        flash("Booking end must be after booking start.", "danger")
        return redirect(url_for("admin.examinations"))

    available_slots = Slot.query.filter_by(
        examination_id=examination.id,
        status=Slotstatus.AVAILABLE
    ).count()

    if available_slots == 0:
        flash("Create at least one available slot before opening booking.", "warning")
        return redirect(url_for("admin.examinations"))

    examination.status = ExamStatus.BOOKING_OPEN

    if save_changes("Student booking opened successfully."):
        return redirect(url_for("admin.examinations"))

    return redirect(url_for("admin.examinations"))

@admin.route("/examinations/<int:examination_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_examination(examination_id):
    examination = Examination.query.get_or_404(examination_id)
    if Booking.query.filter_by(examination_id=examination.id).first():
        flash("Cannot delete this examination because student bookings exists. Cancel it instead.", "warning")
        return redirect(url_for("admin.examinations"))
    
    if Slot.query.filter_by(examination_id=examination.id).first():
        flash(
            "Cannot delete this examination while slots are linked to it.",
            "warning",
        )
        return redirect(url_for("admin.examinations"))

    if Rubric.query.filter_by(examination_id=examination.id).first():
        flash(
            "Delete the examination's rubrics before deleting the examination.",
            "warning",
        )
        return redirect(url_for("admin.examinations"))
    
    Slot.query.filter_by(
        examination_id=examination.id
    ).delete(synchronize_session=False)

    Rubric.query.filter_by(
        examination_id=examination.id
    ).delete(synchronize_session=False)

    db.session.delete(examination)
    if save_changes("Examination deleted successfully."):
        return redirect(url_for("admin.examinations"))
    
    return redirect(url_for("admin.examinations"))


@admin.route("/examinations/<int:examination_id>/cancel", methods=["POST"])
@login_required
@admin_required
def cancel_examination(examination_id):
    examination = Examination.query.get_or_404(examination_id)

    if examination.status == ExamStatus.COMPLETED:
        flash("Completed examinations cannot be cancelled.", "warning")
        return redirect(url_for("admin.examinations"))

    if examination.status == ExamStatus.CANCELLED:
        flash("Examination is already cancelled.", "info")
        return redirect(url_for("admin.examinations"))

    examination.status = ExamStatus.CANCELLED

    if save_changes("Examination cancelled successfully."):
        return redirect(url_for("admin.examinations"))

    return redirect(url_for("admin.examinations"))


@admin.route("/rubrics")
@login_required
@admin_required
def rubrics():
    rubric_list = Rubric.query.order_by(Rubric.id.desc()).all()

    return render_template(
        "admin/rubrics.html",
        rubrics=rubric_list,
    )     
    

@admin.route("/rubrics/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_rubric():

    examinations_list = Examination.query.order_by(
        Examination.name
    ).all()

    if request.method == "POST":

        examination_id = request.form.get(
            "examination_id", type=int
        )

        criterion = request.form.get(
            "criterion", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        max_marks = request.form.get(
            "max_marks", type=float
        )

        weightage = request.form.get(
            "weightage", default=1.0, type=float
        )

        display_order = request.form.get(
            "display_order", default=1, type=int
        )

        if not examination_id or not criterion:
            flash("Examination and criterion are required.", "danger")

        elif max_marks is None or max_marks <= 0:
            flash("Maximum marks must be positive.", "danger")

        elif weightage is None or weightage <= 0:
            flash("Weightage must be positive.", "danger")

        elif display_order is None or display_order <= 0:
            flash("Display order must be positive.", "danger")

        elif not db.session.get(Examination, examination_id):
            flash("Select a valid examination.", "danger")

        else:

            rubric = Rubric(
                examination_id=examination_id,
                criterion=criterion,
                description=description,
                max_marks=max_marks,
                weightage=weightage,
                display_order=display_order
            )

            db.session.add(rubric)

            if save_changes("Rubric added successfully."):
                return redirect(url_for("admin.rubrics"))

    return render_template(
        "admin/rubric_add.html",
        rubric=None,
        examinations=examinations_list
    )

  

@admin.route("/rubrics/<int:rubric_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_rubric(rubric_id):

    rubric = Rubric.query.get_or_404(rubric_id)

    examinations_list = Examination.query.order_by(
        Examination.name
    ).all()

    if request.method == "POST":

        criterion = request.form.get(
            "criterion", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        examination_id = request.form.get(
            "examination_id",
            default=rubric.examination_id,
            type=int
        )

        max_marks = request.form.get(
            "max_marks",
            default=rubric.max_marks,
            type=float
        )

        weightage = request.form.get(
            "weightage",
            default=rubric.weightage,
            type=float
        )

        display_order = request.form.get(
            "display_order",
            default=rubric.display_order,
            type=int
        )

        if (
            not criterion
            or not examination_id
            or max_marks is None
            or max_marks <= 0
            or weightage is None
            or weightage <= 0
            or display_order is None
            or display_order <= 0
        ):
            flash("Enter valid rubric details.", "danger")

        elif not db.session.get(Examination, examination_id):
            flash("Select a valid examination.", "danger")

        elif Rubric.query.filter(
            Rubric.examination_id == examination_id,
            Rubric.criterion.ilike(criterion),
            Rubric.id != rubric.id
        ).first():
            flash(
                "This criterion already exists for this examination.",
                "warning"
            )

        else:

            rubric.criterion = criterion
            rubric.description = description
            rubric.examination_id = examination_id
            rubric.max_marks = max_marks
            rubric.weightage = weightage
            rubric.display_order = display_order

            if save_changes("Rubric updated successfully."):
                return redirect(url_for("admin.rubrics"))

    return render_template(
        "admin/rubric_edit.html",
        rubric=rubric,
        examinations=examinations_list
    )

@admin.route("/rubrics/<int:rubric_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_rubric(rubric_id):
    rubric = Rubric.query.get_or_404(rubric_id)
    db.session.delete(rubric)
    save_changes("Rubric deleted successfully.")
    return redirect(url_for("admin.rubrics"))


@admin.route("/slots")
@login_required
@admin_required
def slots():
    slot_list = Slot.query.order_by(Slot.start_time.desc()).all()
    
    return render_template("admin/slots.html", slots=slot_list, Slotstatus=Slotstatus)




@admin.route("/slots/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_slot():

    examinations_list = Examination.query.order_by(
        Examination.name
    ).all()

    approved_examiners = (
        ExaminerProfile.query
        .join(User)
        .filter(
            ExaminerProfile.status == AccountStatus.ACTIVE,
            User.is_approved == True,
            User.is_active == True
        )
        .order_by(User.name)
        .all()
    )

    selected_exam = None

    if request.method == "GET":

        examination_id = request.args.get(
            "examination_id", type=int
        )

        if examination_id:
            selected_exam = db.session.get(
                Examination, examination_id
            )

            if not selected_exam:
                flash("Invalid examination selected.", "danger")

            elif not selected_exam.exam_start_date or not selected_exam.exam_end_date:
                flash(
                    "Set examination start and end dates first.",
                    "warning"
                )
                selected_exam = None

    if request.method == "POST":

        examination_id = request.form.get(
            "examination_id", type=int
        )

        examiner_id = request.form.get(
            "examiner_id", type=int
        )

        start_time = parse_datetime(
            request.form.get("start_time", "")
        )

        end_time = parse_datetime(
            request.form.get("end_time", "")
        )

        capacity = request.form.get(
            "capacity", type=int
        )

        examination = db.session.get(
            Examination, examination_id
        ) if examination_id else None

        if not all([
            examination_id,
            examiner_id,
            start_time,
            end_time,
            capacity
        ]):
            flash(
                "Complete all slot fields with valid values.",
                "danger"
            )

        elif not examination:
            flash("Select a valid examination.", "danger")

        elif not examination.exam_start_date or not examination.exam_end_date:
            flash(
                "Set examination start and end dates first.",
                "warning"
            )

        elif end_time <= start_time:
            flash(
                "End time must be after start time.",
                "danger"
            )

        elif start_time.date() < examination.exam_start_date:
            flash(
                "Slot cannot start before the examination start date.",
                "danger"
            )

        elif end_time.date() > examination.exam_end_date:
            flash(
                "Slot cannot end after the examination end date.",
                "danger"
            )

        elif capacity <= 0:
            flash(
                "Slot capacity must be greater than zero.",
                "danger"
            )

        else:

            examiner = (
                ExaminerProfile.query
                .join(User)
                .filter(
                    ExaminerProfile.id == examiner_id,
                    ExaminerProfile.status == AccountStatus.ACTIVE,
                    User.role == UserRole.EXAMINER,
                    User.is_approved == True,
                    User.is_active == True
                )
                .first()
            )

            if not examiner:

                flash(
                    "Select an approved, active examiner.",
                    "danger"
                )

            else:

                slot = Slot(
                    examination_id=examination_id,
                    examiner_id=examiner_id,
                    start_time=start_time,
                    end_time=end_time,
                    capacity=capacity,
                    status=Slotstatus.AVAILABLE
                )

                db.session.add(slot)

                if save_changes("Slot added successfully."):
                    return redirect(url_for("admin.slots"))

        selected_exam = examination

    return render_template(
        "admin/slot_add.html",
        slot=None,
        examinations=examinations_list,
        examiners=approved_examiners,
        selected_exam=selected_exam
    )


@admin.route("/slots/<int:slot_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_slot(slot_id):
    slot = Slot.query.get_or_404(slot_id)

    if Booking.query.filter_by(slot_id=slot.id).first():
        flash("Cannot delete a slot that has bookings.", "warning")
        return redirect(url_for("admin.slots"))

    db.session.delete(slot)
    save_changes("Slot deleted successfully.")
    return redirect(url_for("admin.slots"))       


@admin.route("/slots/<int:slot_id>/cancel", methods=["POST"])
@login_required
@admin_required
def cancel_slot(slot_id):

    slot = Slot.query.get_or_404(slot_id)

    if slot.status == Slotstatus.COMPLETED:
        flash("A completed slot cannot be cancelled.", "warning")
        return redirect(url_for("admin.slots"))

    if slot.status == Slotstatus.CANCELLED:
        flash("This slot is already cancelled.", "info")
        return redirect(url_for("admin.slots"))

    slot.status = Slotstatus.CANCELLED

    if save_changes("Slot cancelled successfully. Booking history has been preserved."):
        return redirect(url_for("admin.slots"))

    return redirect(url_for("admin.slots"))


@admin.route("/bookings")
@login_required
@admin_required
def bookings():
    booking_list = Booking.query.order_by(Booking.id.desc()).all()
    available_slots = Slot.query.order_by(Slot.start_time).all()

    approved_examiners = (
        ExaminerProfile.query
        .join(User)
        .filter(
            ExaminerProfile.status == AccountStatus.ACTIVE,
            User.is_approved == True,
            User.is_active == True
        )
        .order_by(User.name)
        .all()
    )
    return render_template(
        "admin/bookings.html",
        bookings=booking_list,
        available_slots=available_slots,
        approved_examiners=approved_examiners,
        BookingStatus=BookingStatus
    )

@admin.route(
    "/bookings/<int:booking_id>/reschedule",
    methods=["POST"],
)
@login_required
@admin_required
def reschedule_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    slot_id = request.form.get("slot_id", type=int)

    if not slot_id:
        flash("Select a slot.", "danger")
        return redirect(url_for("admin.bookings"))

    new_slot = Slot.query.get(slot_id)

    if not new_slot:
        flash("Selected slot does not exist.", "danger")
        return redirect(url_for("admin.bookings"))

    # Prevent two bookings from occupying the same slot.
    existing_bookings = Booking.query.filter(
        Booking.slot_id == slot_id,
        Booking.id != booking.id,
        Booking.status == BookingStatus.SUBMITTED
    ).count()

    if existing_bookings >= new_slot.capacity:
        flash("The selected slot is full.", "warning")
        return redirect(url_for("admin.bookings"))

    booking.slot_id = new_slot.id
    save_changes("Booking rescheduled successfully.")
    return redirect(url_for("admin.bookings"))


@admin.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
@admin_required
def cancel_booking(booking_id):

    booking = Booking.query.get_or_404(booking_id)

    if booking.status == BookingStatus.CANCELLED:
        flash("This booking is already cancelled.", "info")
        return redirect(url_for("admin.bookings"))

    if booking.status == BookingStatus.PUBLISHED:
        flash("A published booking cannot be cancelled.", "warning")
        return redirect(url_for("admin.bookings"))

    booking.status = BookingStatus.CANCELLED

    if save_changes("Booking cancelled successfully."):
        return redirect(url_for("admin.bookings"))

    return redirect(url_for("admin.bookings"))


@admin.route(
    "/bookings/<int:booking_id>/reassign",
    methods=["POST"],
)
@login_required
@admin_required
def reassign_examiner(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    examiner_id = request.form.get("examiner_id", type=int)

    examiner = User.query.filter_by(
        id=examiner_id,
        role=UserRole.EXAMINER,
        is_approved=True,
        is_active=True,
    ).first() if examiner_id else None

    if not examiner:
        flash("Select a valid approved and active examiner.", "danger")
        return redirect(url_for("admin.bookings"))

    booking.slot.examiner_id = examiner.id
    save_changes("Examiner reassigned successfully.")
    return redirect(url_for("admin.bookings"))


@admin.route("/timelines", methods=["GET", "POST"])
@login_required
@admin_required
def timelines():
    if request.method == "POST":
        flash(
            "Timeline settings are not saved yet. Add a settings model "
            "before enabling timeline changes.",
            "warning",
        )

    return render_template("admin/timelines.html")

    
@admin.route("/history")
@login_required
@admin_required 
def history():
    booking_history = Booking.query.order_by(Booking.id.desc()).all()
    
    return render_template(
        "admin/history.html",
        bookings=booking_history
    )
    
