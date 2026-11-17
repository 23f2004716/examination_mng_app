from sqlalchemy import UniqueConstraint
from db import db 
from datetime import datetime
from enum import Enum
from werkzeug.security import generate_password_hash, check_password_hash

class UserRole(str, Enum):
    ADMIN = "admin"
    STUDENT = "student"
    EXAMINER = "examiner"
    
class AccountStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    REJECTED = "rejected"

class ExamType(str, Enum):
    VIVA = "viva"
    PRACTICAL = "practical"
    PROJECT_DEMO = "project_demo"
    ASSESSMENT = "assessment"
    
class ExamStatus(str, Enum):
    DRAFT = "draft"
    SLOT_CREATION = "slot_creation"
    BOOKING_OPEN = "booking_open"
    CLOSED = "closed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Slotstatus(str, Enum):
    AVAILABLE = "available"
    FULL = "full"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class BookingStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PUBLISHED = "published"
    CANCELLED = "cancelled"

class EvaluationStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PUBLISHED = "published"

    
class TimestampMixin:
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default = lambda: datetime.now()
    )
    
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default = lambda: datetime.now(),
        onupdate = lambda: datetime.now()
    )
    

class BaseModel(db.Model, TimestampMixin):
    __abstract__ = True
    
    id = db.Column(
        db.Integer,
        primary_key = True
    )
    
def enum_column(enum_class, name):
    return db.Enum(
        enum_class,
        name = name,
        native_enum = False,
        values_callable = lambda items: [item.value for item in items],
        validate_strings = True,
    )   
    
class User(BaseModel):
    __tablename__ = "users"
    
    name = db.Column(
        db.String(200),
        nullable = False
    )
    
    email = db.Column(
        db.String(200),
        nullable = False,
        unique = True
    )
    
    password_hash = db.Column(
        db.String(200),
        nullable = False
    )
    
    mobile_number = db.Column(
        db.String(12),
        nullable = False
    )
    
    role = db.Column(
        enum_column(UserRole, "user_role"),
        nullable = False,
        default= UserRole.STUDENT,
        index = True
    )
    
    is_active = db.Column(
        db.Boolean,
        nullable = False,
        default = True
    )
    is_approved = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )
    
    student_profile = db.relationship(
        "StudentProfile",
        back_populates = "user",
        uselist = False,
        cascade = "all, delete-orphan",
    )
    
    examiner_profile = db.relationship(
        "ExaminerProfile",
        back_populates = "user",
        uselist = False,
        cascade = "all, delete-orphan",
    )
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f"<User id={self.id} email={self.email} role={self.role.value}>"


class StudentProfile(BaseModel):
    __tablename__ = "student_profiles"
    
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete = "CASCADE"),
        nullable = False,
        unique = True,
    )
    
    student_id = db.Column(
        db.String(50),
        nullable = False,
        unique = True,
        index = True
    )
    
    department = db.Column(
        db.String(150),
        nullable = False
    )
    
    program = db.Column(
        db.String(150),
        nullable = False
    )
    
    semester = db.Column(
        db.Integer,
        nullable = False
    )
    
    enrollment_year = db.Column(
        db.Integer,
        nullable = False
    )
    
    user = db.relationship(
        "User",
        back_populates = "student_profile"
    )
    
    bookings = db.relationship(
        "Booking",
        back_populates = "student",
        cascade = "all, delete-orphan",
    )
    
    __table_args__ = (
        db.CheckConstraint(
            "semester >= 1 AND semester <= 12",
            name = "ck_student_semester_range"
        ),
        db.CheckConstraint(
            "enrollment_year >= 2000 and enrollment_year <= 2100",
            name = "ck_student_enrollment_year_range"
        ),
    )
    
    def __repr__(self):
        return f"<StudentProfile student_id={self.student_id}>"
    
    
class ExaminerProfile(BaseModel):
    __tablename__ = "examiner_profiles"
    
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete = "CASCADE"),
        nullable = False,
        unique = True,
    )
    
    employee_id = db.Column(
        db.String(50),
        nullable = False,
        unique = True,
        index = True
    )
    
    department = db.Column(
        db.String(150),
        nullable = False
    )
    
    designation = db.Column(
        db.String(150),
        nullable = False
    )
    
    status = db.Column(
        enum_column(AccountStatus, "examiner_account_status"),
        nullable=False,
        default=AccountStatus.PENDING,
        index=True,
    )
    
    user = db.relationship(
        "User",
        back_populates = "examiner_profile"
    )
    
    slots = db.relationship(
        "Slot",
        back_populates = "examiner"
    )
    
    evaluations = db.relationship(
        "Evaluation",
        back_populates="examiner",
    )
    
    def __repr__(self):
        return (
            f"<ExaminerProfile employee_id={self.employee_id}"
            f"status={self.status.value}>"   
        )  
        

class Course(BaseModel):
    __tablename__ = "courses"
    
    course_code = db.Column(
        db.String(50),
        nullable = False,
        unique = True,
        index = True
    ) 
    
    name = db.Column(
        db.String(250),
        nullable = False
    )
    
    description = db.Column(
        db.Text,
        nullable = True 
    )
    department = db.Column(
        db.String(150),
        nullable = False
    )
    is_active = db.Column(
        db.Boolean,
        nullable = False,
        default = True
    )

    
    examinations = db.relationship(
        "Examination",
        back_populates = "course"
    ) 
    
    def __repr__(self):
        return f"<Course course_code={self.course_code} name={self.name}>"
    
    
class Examination(BaseModel):
    __tablename__ = "examinations"
    
    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id", ondelete = "RESTRICT"),
        nullable = False,
        index = True
    )
    
    name = db.Column(
        db.String(250),
        nullable = False
    )
    description = db.Column(
        db.Text,
        nullable = True
    )
    exam_type = db.Column(
        enum_column(ExamType, "exam_type"),
        nullable = False
    )
    duration_minutes = db.Column(
        db.Integer,
        nullable = False
    )
    max_marks = db.Column(
        db.Float,
        nullable = False
    )
    exam_start_date = db.Column(
        db.Date,
        nullable=True
    )
    exam_end_date = db.Column(
        db.Date,
        nullable=True
    )
    slot_creation_start = db.Column(
        db.DateTime(timezone = True),
        nullable = True
    )
    slot_creation_end = db.Column(
        db.DateTime(timezone = True),
        nullable = True
    )
    booking_start = db.Column(
        db.DateTime(timezone = True),
        nullable = True
    )
    booking_end = db.Column(
        db.DateTime(timezone = True),
        nullable = True
    )
    results_published_at = db.Column(
        db.DateTime(timezone = True),
        nullable = True
    )
    status = db.Column(
        enum_column(ExamStatus, "exam_status"),
        nullable = False,
        default = ExamStatus.DRAFT,
        index=True
    )
    course = db.relationship("Course", back_populates = "examinations")
    
    rubrics = db.relationship(
        "Rubric",
        back_populates = "examination",
        cascade = "all, delete-orphan",
        order_by = "Rubric.id"
    )
    slots = db.relationship(
        "Slot",
        back_populates = "examination",
    )
    
    __table_args__ = (
        db.CheckConstraint(
            "duration_minutes > 0",
            name = "ck_examination_duration_positive"
        ),
        db.CheckConstraint(
            "max_marks > 0",
            name = "ck_examination_max_marks_positive"
        ),
    )
    
    def __repr__(self):
        return f"<Examination name={self.name} id={self.id}>"
    
    
class Rubric(BaseModel):
    __tablename__ = "rubrics"
    
    examination_id = db.Column(
        db.Integer,
        db.ForeignKey("examinations.id", ondelete = "CASCADE"),
        nullable = False,
        index = True 
    )
    criterion = db.Column(
        db.String(250),
        nullable = False
    )
    description = db.Column(db.Text, nullable = True)
    max_marks = db.Column(db.Float, nullable = False)
    weightage = db.Column(db.Float, nullable = False, default = 1.0)
    display_order = db.Column(db.Integer, nullable = False, default = 1)
    
    examination = db.relationship(
        "Examination",
        back_populates = "rubrics"
    )
    evaluation_scores = db.relationship(
        "EvaluationScore",
        back_populates = "rubric"
    )
    
    __table_args__ = (
        db.CheckConstraint(
            "max_marks > 0",
            name="ck_rubric_max_marks_positive",
        ),
        db.CheckConstraint(
            "weightage > 0",
            name="ck_rubric_weightage_positive",
        ),
        db.CheckConstraint(
            "display_order > 0",
            name="ck_rubric_display_order_positive",
        ),
        db.UniqueConstraint(
            "examination_id",
            "criterion",
            name="uq_exam_rubric_criterion",
        ),
    )

    def __repr__(self):
        return f"<ExaminationRubric criterion={self.criterion!r}>"


class Slot(BaseModel):
    __tablename__ = "slots"
    
    examination_id = db.Column(
      db.Integer,
      db.ForeignKey("examinations.id", ondelete = "RESTRICT"),
      nullable = False,
      index = True
    )
    examiner_id = db.Column(
        db.Integer,
        db.ForeignKey("examiner_profiles.id", ondelete = "RESTRICT"),
        nullable = False,
        index= True
    )
    start_time = db.Column(
        db.DateTime(timezone = True),
        nullable = False
    )
    end_time = db.Column(
        db.DateTime(timezone = True),
        nullable = False
    )
    
    capacity = db.Column(db.Integer, nullable = False, default = 1)
    
    status = db.Column(
        enum_column(Slotstatus, "slot_status"),
        nullable = False,
        default = Slotstatus.AVAILABLE,
        index = True
    )
    examination = db.relationship("Examination", back_populates = "slots")
    examiner = db.relationship("ExaminerProfile", back_populates = "slots")
    
    bookings = db.relationship("Booking", back_populates = "slot")
    
    @property
    def booked_seats(self):
        return sum(
            1 for booking in self.bookings 
            if booking.status == BookingStatus.SUBMITTED
        )
    
    @property
    def available_seats(self):
        return max(0, self.capacity - self.booked_seats)
    
    @property
    def is_full(self):
        return self.available_seats == 0
    
    __table_args__ = (
        db.CheckConstraint(
            "capacity > 0",
            name = "ck_slot_capacity_positive"
        ),
        db.CheckConstraint(
            "end_time > start_time",
            name = "ck_slot_end_time_after_start_time"
        ),
    )
    
    def __repr__(self):
        return f"<ExaminationSlot id={self.id} capacity={self.capacity}>"
    


class Booking(BaseModel):
    __tablename__ = "bookings"
    
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id", ondelete = "RESTRICT"),
        nullable = False,
        index = True 
    )
    
    slot_id = db.Column(
        db.Integer,
        db.ForeignKey("slots.id", ondelete = "RESTRICT"),
        nullable = False,
        index = True
    )
    examination_id = db.Column(
        db.Integer,
        db.ForeignKey("examinations.id", ondelete = "RESTRICT"),
        nullable = False,
        index = True
    )
    booking_date = db.Column(
        db.DateTime(timezone = True),
        nullable = False,
        default = lambda: datetime.now(),
    )
    status = db.Column(
        enum_column(BookingStatus, "booking_status"),
        nullable = False,
        default = BookingStatus.DRAFT,
        index = True
    )
    student = db.relationship(
        "StudentProfile",
        back_populates="bookings",
    )

    slot = db.relationship(
        "Slot",
        back_populates="bookings",
    )

    examination = db.relationship(
        "Examination",
    )

    evaluation = db.relationship(
        "Evaluation",
        back_populates="booking",
        uselist=False,
        cascade="all, delete-orphan",
    )
    
    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "examination_id",
            name="uq_student_examination_booking",
        ),
    )

    def __repr__(self):
        return f"<Booking id={self.id} status={self.status.value}>"
    

class Evaluation(BaseModel):
    __tablename__ = "evaluations"
    
    booking_id = db.Column(
        db.Integer,
        db.ForeignKey("bookings.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    examiner_id = db.Column(
        db.Integer,
        db.ForeignKey("examiner_profiles.id", ondelete = "RESTRICT"),
        nullable = False,
        index = True,
    )
    total_marks = db.Column(db.Float, nullable = True)
    
    status = db.Column(
        enum_column(EvaluationStatus, "evaluation_status"),
        nullable = False,
        default = EvaluationStatus.DRAFT,
        index = True
    )
    
    submitted_at = db.Column(
        db.DateTime(timezone = True),
        nullable = True
    )
    published_at = db.Column(
        db.DateTime(timezone = True),
        nullable = True
    )
    
    remarks = db.Column(
        db.Text, 
        nullable=True
    )
    
    booking = db.relationship(
        "Booking",
        back_populates = "evaluation"
    )
    examiner = db.relationship(
        "ExaminerProfile",
        back_populates = "evaluations"
    )
    
    scores = db.relationship(
        "EvaluationScore",
        back_populates="evaluation",
        cascade="all, delete-orphan",
        order_by="EvaluationScore.id",
    )
    __table_args__ = (
        UniqueConstraint("booking_id", name="uq_evaluation_booking"),
    )
    __table_args__ = (
        db.CheckConstraint(
            "total_marks IS NULL OR total_marks >= 0",
            name="ck_evaluation_total_marks_nonnegative",
        ),
    )

    def calculate_total(self):
        return sum(score.marks_awarded for score in self.scores)

    def __repr__(self):
        return f"<Evaluation id={self.id} status={self.status.value}>"


class EvaluationScore(BaseModel):
    __tablename__ = "evaluation_scores"

    evaluation_id = db.Column(
        db.Integer,
        db.ForeignKey("evaluations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    rubric_id = db.Column(
        db.Integer,
        db.ForeignKey("rubrics.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    marks_awarded = db.Column(db.Float, nullable=False)
    comments = db.Column(db.Text, nullable=True)

    evaluation = db.relationship("Evaluation", back_populates="scores")
    rubric = db.relationship(
        "Rubric",
        back_populates="evaluation_scores",
    )

    __table_args__ = (
        db.CheckConstraint(
            "marks_awarded >= 0",
            name="ck_score_marks_nonnegative",
        ),
        db.UniqueConstraint(
            "evaluation_id",
            "rubric_id",
            name="uq_evaluation_rubric_score",
        ),
    )

    def __repr__(self):
        return (
            f"<EvaluationScore evaluation_id={self.evaluation_id} "
            f"rubric_id={self.rubric_id} marks={self.marks_awarded}>"
        )


class ExaminerAssignment(BaseModel):
    __tablename__ = "examiner_assignments"

    examiner_id = db.Column(
        db.Integer,
        db.ForeignKey("examiner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    examination_id = db.Column(
        db.Integer,
        db.ForeignKey("examinations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    __table_args__ = (
        db.UniqueConstraint(
            "examiner_id",
            "examination_id",
            name="uq_examiner_examination_assignment"
        ),
    )
