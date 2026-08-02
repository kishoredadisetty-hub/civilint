from datetime import datetime
import os
import time

from flask import Blueprint, current_app, jsonify, request, session
from werkzeug.utils import secure_filename

from app import db
from models import Complaint, Notification, User

complaints_bp = Blueprint("complaints", __name__)


def get_current_user_id():
    return session.get("user_id") or request.headers.get("X-User-Id")


def get_current_user_role():
    return session.get("user_role") or request.headers.get("X-User-Role")


def current_user():
    user_id = get_current_user_id()
    try:
        return db.session.get(User, int(user_id)) if user_id else None
    except (TypeError, ValueError):
        return None


def calculate_priority(category, description):
    text = f"{category} {description}".lower()
    critical_words = ["emergency", "dangerous", "accident", "live wire", "cave", "urgent"]
    high_words = ["broken", "blocked", "damaged", "flooding"]

    if category == "manhole" or any(word in text for word in critical_words):
        return "critical", 90
    if category in ("pothole", "streetlight") or any(word in text for word in high_words):
        return "high", 70
    if category in ("drainage", "garbage"):
        return "medium", 50
    return "low", 30


def save_uploaded_photo(file_storage):
    if not file_storage or not file_storage.filename:
        return None

    filename = secure_filename(file_storage.filename)
    stamped_name = f"{int(time.time())}_{filename}"
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], stamped_name)
    file_storage.save(path)
    return stamped_name


@complaints_bp.post("/api/complaints")
def create_complaint():
    user = current_user()
    if not user:
        return jsonify({"error": "Login required"}), 401

    form = request.form
    required = ["title", "description", "category", "address", "latitude", "longitude"]
    for field in required:
        if not str(form.get(field, "")).strip():
            return jsonify({"error": f"{field.replace('_', ' ').title()} is required"}), 400

    try:
        latitude = float(form.get("latitude"))
        longitude = float(form.get("longitude"))
    except (TypeError, ValueError):
        return jsonify({"error": "Please pin a valid location on the map"}), 400

    category = form.get("category", "").strip().lower()
    duplicate = (
        Complaint.query.filter_by(category=category, ward_id=user.ward_id, status="raised")
        .filter(Complaint.latitude.between(latitude - 0.001, latitude + 0.001))
        .filter(Complaint.longitude.between(longitude - 0.001, longitude + 0.001))
        .first()
    )

    if duplicate:
        duplicate.upvote_count += 1
        db.session.commit()
        return jsonify(
            {
                "duplicate": True,
                "message": "Similar complaint exists! Upvote added.",
                "complaint": duplicate.to_dict(),
            }
        )

    priority, score = calculate_priority(category, form.get("description", ""))
    before_photo = save_uploaded_photo(request.files.get("photo"))

    complaint = Complaint(
        citizen_id=user.id,
        title=form.get("title", "").strip(),
        description=form.get("description", "").strip(),
        category=category,
        address=form.get("address", "").strip(),
        landmark=form.get("landmark", "").strip(),
        latitude=latitude,
        longitude=longitude,
        ward_id=user.ward_id,
        before_photo=before_photo,
        is_anonymous=form.get("is_anonymous") == "true",
        priority=priority,
        priority_score=score,
    )
    user.points += 10
    db.session.add(complaint)
    db.session.commit()

    return (
        jsonify(
            {
                "duplicate": False,
                "message": "Complaint raised successfully",
                "complaint": complaint.to_dict(),
                "points_earned": 10,
            }
        ),
        201,
    )


@complaints_bp.get("/api/complaints")
def list_complaints():
    user = current_user()
    if not user:
        return jsonify({"error": "Login required"}), 401

    role = get_current_user_role() or user.role
    query = Complaint.query
    if role == "citizen":
        query = query.filter_by(citizen_id=user.id).order_by(Complaint.created_at.desc())
    elif role == "ward_admin":
        query = query.filter_by(ward_id=user.ward_id).order_by(
            Complaint.priority_score.desc(), Complaint.created_at.desc()
        )
    else:
        query = query.order_by(Complaint.priority_score.desc(), Complaint.created_at.desc())

    complaints = [complaint.to_dict() for complaint in query.all()]
    return jsonify({"complaints": complaints, "total": len(complaints)})


@complaints_bp.get("/api/complaints/<int:complaint_id>")
def get_complaint(complaint_id):
    user = current_user()
    if not user:
        return jsonify({"error": "Login required"}), 401

    complaint = Complaint.query.get_or_404(complaint_id)
    role = get_current_user_role() or user.role
    if role == "citizen" and complaint.citizen_id != user.id:
        return jsonify({"error": "Forbidden"}), 403
    if role == "ward_admin" and complaint.ward_id != user.ward_id:
        return jsonify({"error": "Forbidden"}), 403

    return jsonify({"complaint": complaint.to_dict()})


@complaints_bp.put("/api/complaints/<int:complaint_id>/status")
def update_status(complaint_id):
    user = current_user()
    if not user:
        return jsonify({"error": "Login required"}), 401
    role = get_current_user_role() or user.role
    if role not in ("ward_admin", "super_admin", "field_worker"):
        return jsonify({"error": "Only staff can update complaint status"}), 403

    complaint = Complaint.query.get_or_404(complaint_id)
    if role == "ward_admin" and complaint.ward_id != user.ward_id:
        return jsonify({"error": "You can only manage complaints in your ward"}), 403

    data = request.get_json(silent=True) or {}
    status = data.get("status")
    allowed = ("raised", "acknowledged", "in_progress", "resolved", "rejected")
    if status not in allowed:
        return jsonify({"error": "Invalid status"}), 400

    complaint.status = status
    if status == "acknowledged" and not complaint.acknowledged_at:
        complaint.acknowledged_at = datetime.utcnow()
    if status == "resolved":
        complaint.resolved_at = datetime.utcnow()
        db.session.add(
            Notification(
                user_id=complaint.citizen_id,
                message=f"Your complaint '{complaint.title}' has been resolved.",
            )
        )

    db.session.commit()
    return jsonify({"message": "Status updated successfully", "complaint": complaint.to_dict()})


@complaints_bp.post("/api/complaints/<int:complaint_id>/rate")
def rate_complaint(complaint_id):
    user = current_user()
    if not user:
        return jsonify({"error": "Login required"}), 401

    complaint = Complaint.query.get_or_404(complaint_id)
    if complaint.citizen_id != user.id:
        return jsonify({"error": "Only the complaint owner can rate this resolution"}), 403
    if complaint.status != "resolved":
        return jsonify({"error": "Only resolved complaints can be rated"}), 400

    data = request.get_json(silent=True) or {}
    try:
        rating = int(data.get("rating"))
    except (TypeError, ValueError):
        return jsonify({"error": "Rating must be a number from 1 to 5"}), 400

    if rating < 1 or rating > 5:
        return jsonify({"error": "Rating must be between 1 and 5"}), 400

    complaint.citizen_rating = rating
    db.session.commit()
    return jsonify({"message": "Thanks for rating the resolution"})


@complaints_bp.get("/api/statistics")
def statistics():
    total = Complaint.query.count()
    return jsonify(
        {
            "total": total,
            "raised": Complaint.query.filter_by(status="raised").count(),
            "in_progress": Complaint.query.filter_by(status="in_progress").count(),
            "resolved": Complaint.query.filter_by(status="resolved").count(),
            "critical": Complaint.query.filter_by(priority="critical").count(),
        }
    )
