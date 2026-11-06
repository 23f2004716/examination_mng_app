from flask import Blueprint, render_template, request,redirect,url_for,flash,session
from utils.auth_utils import *
from db import db
from models.models import *
auth = Blueprint('auth', __name__, url_prefix = '/auth')


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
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
            return redirect(url_for("student.student_dashboard"))

        elif user.role == UserRole.EXAMINER:
            return redirect(url_for("examiner.dashboard"))

    return render_template("login.html")


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = request.form
        
        name = data.get('name')
        email = data.get('email')
        mobile_number = data.get('mobile_number')
        password = data.get('password')
        check_password = data.get('check_password')
        role = data.get("role", "STUDENT").upper()
        
        if password != check_password:
            flash("Try entering same password", "danger")
            return redirect(url_for("auth.register"))
        
        if role not in ("STUDENT", "EXAMINER"):
            flash("Invalid registration role.", "danger")
            return redirect(url_for("auth.register"))
        
        
        existing_user = User.query.filter_by(email=email).first()
        
        if existing_user:
            flash("User is already register, Try loging", "danger")
            return redirect(url_for("auth.login"))
        
        if role == 'STUDENT':
            user = User(
                name=name,
                email=email,
                mobile_number=mobile_number,
                role=UserRole.STUDENT
            )
        else:
            user = User(
                name = name,
                email = email,
                mobile_number = mobile_number,
                role = UserRole.EXAMINER
            )
        
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        if role == "STUDENT":
            flash("REgistration successful. Try log in.", "success")
        else:
            flash("Registration submitted. Wait for admin approval.", "success")
            
        return redirect(url_for("auth.login"))

    return render_template('register.html')




@auth.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))
    