"""Smoke and API tests for the Change Management backend."""

from datetime import datetime, timedelta
from src.extensions import db
from src.models import Issue, IssueStatus, SLAState


def test_app_imports():
    """Application package exposes a Flask app instance."""
    from src.app import app

    assert app is not None


def test_health_endpoints(client):
    """Health check endpoints respond with ok=True."""
    for path in ("/health", "/api/health"):
        res = client.get(path)
        assert res.status_code == 200
        assert res.get_json() == {"ok": True}


def test_issue_lifecycle_and_comments(client):
    """Create, list, update status, comment on, and delete an issue."""
    create_res = client.post(
        "/api/issues",
        json={
            "title": "Upgrade MySQL connection pool",
            "description": "Tune pool size for peak traffic",
            "priority": "HIGH",
        },
    )
    assert create_res.status_code == 201
    issue = create_res.get_json()
    issue_id = issue["id"]
    assert issue["status"] == IssueStatus.OPEN.value
    assert issue["priority"] == "HIGH"
    assert issue["sla_state"] == SLAState.ON_TRACK.value

    list_res = client.get("/api/issues")
    assert list_res.status_code == 200
    assert len(list_res.get_json()) == 1

    patch_res = client.patch(
        f"/api/issues/{issue_id}/status",
        json={"status": "IN_PROGRESS"},
    )
    assert patch_res.status_code == 200
    assert patch_res.get_json()["status"] == "IN_PROGRESS"

    comment_res = client.post(
        f"/api/issues/{issue_id}/comments",
        json={"text": "Benchmarked in staging."},
    )
    assert comment_res.status_code == 201

    detail_res = client.get(f"/api/issues/{issue_id}")
    assert detail_res.status_code == 200
    assert len(detail_res.get_json()["comments"]) == 1

    delete_res = client.delete(f"/api/issues/{issue_id}")
    assert delete_res.status_code == 204


def test_sla_scan_classifies_states(client):
    """SLA scan marks overdue issues BREACHED, near-due AT_RISK, and others ON_TRACK."""
    r1 = client.post("/api/issues", json={"title": "Breached", "priority": "CRITICAL"}).get_json()
    r2 = client.post("/api/issues", json={"title": "At Risk", "priority": "HIGH"}).get_json()
    r3 = client.post("/api/issues", json={"title": "On Track", "priority": "LOW"}).get_json()

    now = datetime.utcnow()
    with client.application.app_context():
        i1 = db.session.get(Issue, r1["id"])
        i2 = db.session.get(Issue, r2["id"])
        i3 = db.session.get(Issue, r3["id"])
        i1.due_at = now - timedelta(hours=2)
        i2.due_at = now + timedelta(hours=4)
        i3.due_at = now + timedelta(hours=24)
        db.session.commit()

    scan_res = client.post("/api/sla/scan")
    assert scan_res.status_code == 200
    assert scan_res.get_json()["updated"] == 3

    sla_report = client.get("/api/reports/sla").get_json()
    assert sla_report == {"ON_TRACK": 1, "AT_RISK": 1, "BREACHED": 1}


def test_reports_and_csv_export(client):
    """Analytics and CSV export endpoints return valid JSON and CSV."""
    client.post("/api/issues", json={"title": "Deploy API v2", "priority": "HIGH"})
    client.post("/api/issues", json={"title": "Rotate certs", "priority": "LOW"})

    assert client.get("/api/reports/priority").get_json() == {"HIGH": 1, "LOW": 1}
    assert client.get("/api/reports/status").get_json() == {"OPEN": 2}

    export_res = client.get("/api/reports/export")
    assert export_res.status_code == 200
    assert "text/csv" in export_res.content_type
    body = export_res.get_data(as_text=True)
    assert "ID,Title,Status,Priority,SLA State,Reporter ID,Assignee ID" in body
    assert "Deploy API v2" in body


def test_notifications_flow(client):
    """Creating an issue emits a notification that can be marked read."""
    client.post("/api/issues", json={"title": "Patch Nginx", "priority": "MEDIUM"})
    notifs = client.get("/api/notifications").get_json()
    assert len(notifs) == 1
    assert notifs[0]["is_read"] is False

    mark_res = client.post(
        "/api/notifications/mark-read",
        json={"notification_id": notifs[0]["id"], "user_id": 1},
    )
    assert mark_res.status_code == 200
    assert mark_res.get_json() == {"ok": True}
