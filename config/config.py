import os

class config:
    SECRET_KEY = "your-secret-key" 

    SQLALCHEMY_DATABASE_URI = "sqlite:///examination.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False