from flask import Flask, render_template
from config.config import config as Config
from db import db
from flask_migrate import Migrate

from routes.auth import auth
from routes.admin import admin
from routes.student import student
from routes.examiner import examiner
app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)

app.register_blueprint(auth)
app.register_blueprint(admin)
app.register_blueprint(student)
app.register_blueprint(examiner)

with app.app_context():
    from models import *
    db.create_all()
    
@app.route("/")
def home():
    return render_template("main.html")

if __name__ == "__main__":
    app.run(debug=True)