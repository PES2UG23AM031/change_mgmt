# Automated Change Management & SLA Tracking System

![CI](https://github.com/PES2UG23AM031/change_mgmt/actions/workflows/backend-ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=0f172a)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00)

Full-stack issue & change-request tracking web application built with **React**, **Python (Flask)**, **SQLAlchemy (SQLite/MySQL)**, and automated **GitHub Actions CI/CD**. Developed for **UE23CS341A (Software Engineering)** at **PES University**, where I served as **Scrum Master** for a 4-person engineering team.

## Key Features

- **Issue Lifecycle & Collaboration** — Create change requests with priority levels (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), update workflow statuses (`OPEN`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`, `REOPENED`), post comments, and track every change in an `AuditLog`.
- **Automated SLA Breach Scanning** — Evaluates open issues against due deadlines and classifies each ticket as `ON_TRACK`, `AT_RISK`, or `BREACHED` via `POST /api/sla/scan`.
- **Notifications** — Automatic event notifications with per-user read tracking (`/api/notifications`).
- **Analytics & CSV Export** — Priority, status, and SLA breakdown endpoints plus downloadable CSV report generation (`/api/reports/export`).
- **CI/CD Pipeline** — GitHub Actions workflow running `pytest` with coverage, `pylint` static analysis, `bandit` security checks, and frontend login verification (`vitest`) + production build (`vite build`).

## REST API Overview

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Service health check |
| `GET` | `/api/issues` | List issues (supports `?status=` and `?priority=` filters) |
| `POST` | `/api/issues` | Create a new issue with automatic SLA due timestamp |
| `GET` | `/api/issues/<id>` | Fetch issue details and comments |
| `PATCH` | `/api/issues/<id>/status` | Transition workflow status and record audit log |
| `POST` | `/api/issues/<id>/comments` | Add a comment to an issue |
| `DELETE` | `/api/issues/<id>` | Delete an issue and dependent comments |
| `POST` | `/api/sla/scan` | Recalculate SLA states (`ON_TRACK`, `AT_RISK`, `BREACHED`) |
| `GET` | `/api/reports/priority` | Issue counts grouped by priority |
| `GET` | `/api/reports/status` | Issue counts grouped by status |
| `GET` | `/api/reports/sla` | Issue counts grouped by SLA state |
| `GET` | `/api/reports/export` | Export all issues as CSV (`cms_report.csv`) |
| `GET` | `/api/notifications` | Fetch recent notifications (optional `?user_id=`) |
| `POST` | `/api/notifications/mark-read` | Mark a notification as read |

## Project Structure

```text
change_mgmt/
├── .github/workflows/backend-ci.yml   # pytest, pylint, bandit, Vitest & build CI
├── backend/
│   ├── requirements.txt
│   ├── src/
│   │   ├── app.py                     # Flask app factory & blueprint registration
│   │   ├── extensions.py              # Shared SQLAlchemy instance
│   │   ├── models.py                  # User, Issue, Comment, Attachment, Notification, AuditLog
│   │   └── routes/                    # issues, sla, reports, notifications
│   └── tests/                         # pytest smoke & API lifecycle tests
└── frontend/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── api/api.js                 # Unified REST API client
        ├── auth/                      # AuthContext, ProtectedRoute, useAuth
        ├── components/                # LoginPage, IssueForm, IssueList, charts, notifications
        ├── pages/                     # Dashboard, SLA, Reports, Home
        └── tests/LoginPage.test.jsx   # Login form rendering & validation tests
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.app
```

Runs on `http://127.0.0.1:8000` using SQLite by default. Set `DATABASE_URL` to connect to MySQL or PostgreSQL.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Run Tests & Quality Checks

```bash
# Backend
cd backend
pytest -v --cov=src
pylint src
bandit -r src -ll

# Frontend
cd frontend
npm test
npm run build
```

## Team (UE23CS341A — PES University)

- **[@PES2UG23AM031](https://github.com/PES2UG23AM031)** — Scrum Master & Full-Stack Developer
- **[@PES2UG23AM033](https://github.com/PES2UG23AM033)** — Developer
- **[@pes2ug23am039](https://github.com/pes2ug23am039)** — Developer
- **[@pes2ug23am022](https://github.com/pes2ug23am022)** — Developer
