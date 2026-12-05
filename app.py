"""Flask entry point: serves the frontend and the JSON API."""
import os
from sqlite3 import IntegrityError

from flask import Flask, jsonify, request, send_from_directory

from database import close_db, get_conn, init_db, seed_if_empty
from models import (
    application_number,
    create_application,
    get_internship,
    list_applications,
    list_internships,
)
from validators import validate_application

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")
SEED_FILE = os.path.join(BASE_DIR, "data", "sample_internships.json")


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        DATABASE_PATH=os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "portal.db")),
        ADMIN_TOKEN=os.environ.get("ADMIN_TOKEN", ""),
    )
    if test_config:
        app.config.update(test_config)

    init_db(app.config["DATABASE_PATH"])
    seed_if_empty(app.config["DATABASE_PATH"], SEED_FILE)
    app.teardown_appcontext(close_db)

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/api/internships")
    def api_list_internships():
        filters = {
            key: request.args.get(key, "").strip()
            for key in ("q", "location", "domain", "mode", "duration")
        }
        return jsonify(list_internships(get_conn(), filters))

    @app.get("/api/internships/<int:internship_id>")
    def api_get_internship(internship_id):
        job = get_internship(get_conn(), internship_id)
        if job is None:
            return jsonify(error="Internship not found."), 404
        return jsonify(job)

    @app.post("/api/applications")
    def api_create_application():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Send the form as a JSON object."), 400

        try:
            internship_id = int(data.get("internship_id"))
        except (TypeError, ValueError):
            return jsonify(error="internship_id is required."), 400

        conn = get_conn()
        job = get_internship(conn, internship_id)
        if job is None:
            return jsonify(error="Internship not found."), 404
        if not job["is_open"]:
            return jsonify(error="Applications for this internship are closed."), 400

        cleaned, errors = validate_application(data)
        if errors:
            return jsonify(error="Please fix the highlighted fields.", fields=errors), 400

        try:
            row_id = create_application(conn, internship_id, cleaned)
        except IntegrityError:
            return jsonify(error="You already applied to this internship with this email."), 409

        return jsonify(
            application_number=application_number(row_id),
            internship_id=internship_id,
            email=cleaned["email"],
        ), 201

    @app.get("/api/applications")
    def api_list_applications():
        token = app.config["ADMIN_TOKEN"]
        if not token or request.headers.get("X-Admin-Token") != token:
            return jsonify(error="Admin access required."), 403
        return jsonify(list_applications(get_conn()))

    @app.get("/<path:filename>")
    def frontend_files(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)