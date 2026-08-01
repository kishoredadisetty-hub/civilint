from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="citizen")
    ward_id = db.Column(db.Integer, nullable=False, default=1)
    points = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    complaints = db.relationship(
        "Complaint",
        backref="citizen",
        lazy=True,
        foreign_keys="Complaint.citizen_id",
    )
    notifications = db.relationship("Notification", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "role": self.role,
            "ward_id": self.ward_id,
            "points": self.points,
            "created_at": self.created_at.isoformat(),
        }


class Complaint(db.Model):
    __tablename__ = "complaints"

    id = db.Column(db.Integer, primary_key=True)
    citizen_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(40), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    landmark = db.Column(db.String(180))
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    ward_id = db.Column(db.Integer, nullable=False)
    before_photo = db.Column(db.String(255))
    after_photo = db.Column(db.String(255))
    status = db.Column(db.String(30), nullable=False, default="raised")
    priority = db.Column(db.String(30), nullable=False, default="low")
    priority_score = db.Column(db.Integer, nullable=False, default=30)
    assigned_to = db.Column(db.Integer, db.ForeignKey("users.id"))
    upvote_count = db.Column(db.Integer, nullable=False, default=1)
    is_anonymous = db.Column(db.Boolean, nullable=False, default=False)
    citizen_rating = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    acknowledged_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)

    assignee = db.relationship("User", foreign_keys=[assigned_to], lazy=True)

    def to_dict(self):
        citizen_name = "Anonymous" if self.is_anonymous else self.citizen.name
        return {
            "id": self.id,
            "citizen_id": self.citizen_id,
            "citizen_name": citizen_name,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "address": self.address,
            "landmark": self.landmark,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "ward_id": self.ward_id,
            "before_photo": self.before_photo,
            "after_photo": self.after_photo,
            "status": self.status,
            "priority": self.priority,
            "priority_score": self.priority_score,
            "assigned_to": self.assigned_to,
            "assigned_to_name": self.assignee.name if self.assignee else None,
            "upvote_count": self.upvote_count,
            "is_anonymous": self.is_anonymous,
            "citizen_rating": self.citizen_rating,
            "created_at": self.created_at.isoformat(),
            "acknowledged_at": self.acknowledged_at.isoformat()
            if self.acknowledged_at
            else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "message": self.message,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat(),
        }
