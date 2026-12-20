# backend/src/app.py
"""Application factory and entrypoint for the Change Management backend."""

import os
from flask import Flask, jsonify
from flask_cors import CORS
from .extensions import db
from .routes.issues import issues_bp
from .routes.notifications import notifications_bp
from .routes.reports import reports_bp
from .routes.sla import sla_bp


def create_app(test_config=None):
    """Create and configure the Flask application instance."""
    flask_app = Flask(__name__)

    default_db_uri = os.getenv("DATABASE_URL", "sqlite:///change_mgmt.db")
    flask_app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=default_db_uri,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    if test_config:
        flask_app.config.update(test_config)

    CORS(flask_app)
    db.init_app(flask_app)

    flask_app.register_blueprint(issues_bp)
    flask_app.register_blueprint(sla_bp)
    flask_app.register_blueprint(reports_bp)
    flask_app.register_blueprint(notifications_bp)

    @flask_app.get("/health")
    @flask_app.get("/api/health")
    def health():
        return jsonify({"ok": True})

    with flask_app.app_context():
        db.create_all()

    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "8000")))
