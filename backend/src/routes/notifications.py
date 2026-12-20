# backend/src/routes/notifications.py
"""Notification routes for the Change Management backend."""

from flask import Blueprint, jsonify, request
from ..extensions import db
from ..models import Notification

notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


def serialize(notification):
    """Serialize a Notification record."""
    return {
        "id": notification.id,
        "title": notification.title,
        "message": notification.message,
        "link": notification.link,
        "is_read": notification.is_read,
        "created_at": notification.created_at.isoformat(),
    }


@notifications_bp.get("")
def list_notifications():
    """List up to 50 recent notifications for a user (or all if omitted)."""
    user_id = request.args.get("user_id", type=int)
    query = Notification.query
    if user_id:
        query = query.filter_by(user_id=user_id)
    rows = query.order_by(Notification.created_at.desc()).limit(50).all()
    return jsonify([serialize(n) for n in rows])


@notifications_bp.post("/mark-read")
def mark_read():
    """Mark a single notification as read for its owning user."""
    data = request.get_json(silent=True) or {}
    notif_id = data.get("notification_id")
    user_id = data.get("user_id")
    if not notif_id or not user_id:
        return jsonify({"error": "notification_id and user_id required"}), 400
    notification = db.session.get(Notification, notif_id)
    if not notification:
        return jsonify({"error": "notification not found"}), 404
    if notification.user_id != user_id:
        return jsonify({"error": "forbidden"}), 403
    notification.is_read = True
    db.session.commit()
    return jsonify({"ok": True})
