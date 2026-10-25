from db import db
from models.models import *
from werkzeug.security import generate_password_hash
from datetime import date

def admin_users():
    admin = User.query.filter_by(email="admin@examination.com").first()
    if not admin:
        admin = User(
            name = "Admin Examination",
            email = "admin@examination.com",
            password_hash = generate_password_hash("admin123"),
            role = UserRole.ADMIN,
            mobile_number = "1234567895"
        )
        db.session.add(admin)
    db.session.commit()
    
from app import app

with app.app_context():
    admin_users()
    
print("Admin created successfully")