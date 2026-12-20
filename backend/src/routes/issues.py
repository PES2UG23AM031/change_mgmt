# backend/src/routes/issues.py
"""CRUD, status workflow, and comment routes for Change Management issues."""

from datetime import datetime, timedelta
from flask import Blueprint, jsonify, request
from ..extensions import db
from ..models import AuditLog, Comment, Issue, IssueStatus, Notification, SLAState, User

issues_bp = Blueprint("issues", __name__, url_prefix="/api/issues")

SLA_HOURS_BY_PRIORITY = {
    "LOW": 24,
    "MEDIUM": 12,
    "HIGH": 4,
    "CRITICAL": 1,
}

VALID_STATUSES = {status.value for status in IssueStatus}


def serialize_issue(issue):
    """Serialize an Issue model instance into JSON-safe dict."""
    return {
        "id": issue.id,
        "title": issue.title,
        "description": issue.description,
        "status": issue.status,
        "priority": issue.priority,
        "reporter_id": issue.reporter_id,
        "assignee_id": issue.assignee_id,
        "sla_state": issue.sla_state,
        "due_at": issue.due_at.isoformat() if issue.due_at else None,
        "created_at": issue.created_at.isoformat() if issue.created_at else None,
        "updated_at": issue.updated_at.isoformat() if issue.updated_at else None,
    }


def _ensure_default_user(user_id):
    """Return an existing user or create a lightweight fallback demo user."""
    if user_id:
        existing = db.session.get(User, user_id)
        if existing:
            return existing
    user = User.query.first()
    if not user:
        user = User(name="Demo Engineer", email="engineer@example.com")
        db.session.add(user)
        db.session.flush()
    return user


@issues_bp.get("")
def list_issues():
    """List all issues ordered newest first, with optional status/priority filters."""
    query = Issue.query
    status = request.args.get("status")
    priority = request.args.get("priority")
    if status:
        query = query.filter_by(status=status.upper())
    if priority:
        query = query.filter_by(priority=priority.upper())
    rows = query.order_by(Issue.created_at.desc()).all()
    return jsonify([serialize_issue(issue) for issue in rows])


@issues_bp.get("/<int:issue_id>")
def get_issue(issue_id):
    """Retrieve a single issue along with its comments."""
    issue = db.session.get(Issue, issue_id)
    if not issue:
        return jsonify({"error": "Issue not found"}), 404
    comments = (
        Comment.query.filter_by(issue_id=issue.id)
        .order_by(Comment.created_at.asc())
        .all()
    )
    payload = serialize_issue(issue)
    payload["comments"] = [
        {
            "id": comment.id,
            "author_id": comment.author_id,
            "body": comment.body,
            "created_at": comment.created_at.isoformat(),
        }
        for comment in comments
    ]
    return jsonify(payload)


@issues_bp.post("")
def create_issue():
    """Create a new change request / issue with automatic SLA due timestamp."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    priority = (data.get("priority") or "MEDIUM").upper()
    if priority not in SLA_HOURS_BY_PRIORITY:
        priority = "MEDIUM"

    reporter = _ensure_default_user(data.get("reporter_id"))
    assignee_id = data.get("assignee_id")
    if assignee_id and not db.session.get(User, assignee_id):
        assignee_id = None

    now = datetime.utcnow()
    issue = Issue(
        title=title,
        description=(data.get("description") or "").strip(),
        status=IssueStatus.OPEN.value,
        priority=priority,
        reporter_id=reporter.id,
        assignee_id=assignee_id,
        sla_state=SLAState.ON_TRACK.value,
        due_at=now + timedelta(hours=SLA_HOURS_BY_PRIORITY[priority]),
    )
    db.session.add(issue)
    db.session.flush()

    db.session.add(
        AuditLog(
            event="ISSUE_CREATED",
            actor_id=reporter.id,
            issue_id=issue.id,
            details=f"Created issue '{issue.title}' ({issue.priority})",
        )
    )
    db.session.add(
        Notification(
            user_id=reporter.id,
            title=f"Issue #{issue.id} Created",
            message=f"{issue.title} is open with {priority} priority.",
            link=f"/issues/{issue.id}",
        )
    )
    db.session.commit()
    return jsonify(serialize_issue(issue)), 201


@issues_bp.patch("/<int:issue_id>/status")
def update_issue_status(issue_id):
    """Transition an issue's workflow status and record an audit log entry."""
    issue = db.session.get(Issue, issue_id)
    if not issue:
        return jsonify({"error": "Issue not found"}), 404

    data = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "").upper()
    if new_status == "DONE":
        new_status = IssueStatus.CLOSED.value
    if new_status not in VALID_STATUSES:
        return jsonify({"error": f"Invalid status: {new_status}"}), 400

    old_status = issue.status
    issue.status = new_status
    if new_status in (IssueStatus.RESOLVED.value, IssueStatus.CLOSED.value):
        issue.sla_state = SLAState.ON_TRACK.value

    db.session.add(
        AuditLog(
            event="STATUS_UPDATED",
            actor_id=data.get("actor_id") or issue.reporter_id,
            issue_id=issue.id,
            details=f"{old_status} -> {new_status}",
        )
    )
    db.session.commit()
    return jsonify(serialize_issue(issue))


@issues_bp.post("/<int:issue_id>/comments")
def add_comment(issue_id):
    """Attach a comment to an existing issue."""
    issue = db.session.get(Issue, issue_id)
    if not issue:
        return jsonify({"error": "Issue not found"}), 404

    data = request.get_json(silent=True) or {}
    body = (data.get("text") or data.get("body") or "").strip()
    if not body:
        return jsonify({"error": "comment text is required"}), 400

    author = _ensure_default_user(data.get("author_id") or issue.reporter_id)
    comment = Comment(issue_id=issue.id, author_id=author.id, body=body)
    db.session.add(comment)
    db.session.commit()
    return (
        jsonify(
            {
                "id": comment.id,
                "issue_id": comment.issue_id,
                "author_id": comment.author_id,
                "body": comment.body,
                "created_at": comment.created_at.isoformat(),
            }
        ),
        201,
    )


@issues_bp.delete("/<int:issue_id>")
def delete_issue(issue_id):
    """Delete an issue and its dependent comments."""
    issue = db.session.get(Issue, issue_id)
    if not issue:
        return jsonify({"error": "Issue not found"}), 404
    Comment.query.filter_by(issue_id=issue.id).delete()
    db.session.delete(issue)
    db.session.commit()
    return "", 204
