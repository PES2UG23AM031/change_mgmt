# backend/src/routes/reports.py
"""Routes for analytics and CSV export in the Change Management backend."""

import csv
from io import StringIO
from flask import Blueprint, Response, jsonify
from ..models import Issue

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


@reports_bp.get("/priority")
def report_priority():
    """Return issue counts grouped by priority."""
    issues = Issue.query.all()
    result = {}
    for issue in issues:
        priority = (issue.priority or "MEDIUM").upper()
        result[priority] = result.get(priority, 0) + 1
    return jsonify(result)


@reports_bp.get("/status")
def report_status():
    """Return issue counts grouped by workflow status."""
    issues = Issue.query.all()
    result = {}
    for issue in issues:
        status = (issue.status or "OPEN").upper()
        result[status] = result.get(status, 0) + 1
    return jsonify(result)


@reports_bp.get("/sla")
def report_sla():
    """Return issue counts grouped by SLA state."""
    issues = Issue.query.all()
    result = {
        "ON_TRACK": 0,
        "AT_RISK": 0,
        "BREACHED": 0,
    }
    for issue in issues:
        state = (issue.sla_state or "ON_TRACK").upper()
        if state in result:
            result[state] += 1
    return jsonify(result)


@reports_bp.get("/export")
def export_report():
    """Export all change management issues as a downloadable CSV file."""
    issues = Issue.query.order_by(Issue.id.asc()).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["ID", "Title", "Status", "Priority", "SLA State", "Reporter ID", "Assignee ID"]
    )
    for issue in issues:
        writer.writerow(
            [
                issue.id,
                issue.title,
                issue.status,
                issue.priority,
                issue.sla_state,
                issue.reporter_id,
                issue.assignee_id,
            ]
        )

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=cms_report.csv"},
    )
