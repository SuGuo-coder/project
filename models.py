# models.py
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(255), nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Camera(db.Model):
    __tablename__ = 'cameras'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    stream_url = db.Column(db.String(500), nullable=True)
    group = db.Column(db.String(100), nullable=True)
    status = db.Column(db.Enum('online', 'offline'), default='offline')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())


class FireRecord(db.Model):  # ✅ 正确：独立于 Camera
    __tablename__ = 'fire_records'
    id = db.Column(db.Integer, primary_key=True)
    image_url = db.Column(db.String(500), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    severity = db.Column(db.Enum('low', 'medium', 'high'), nullable=False)
    occurred_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())