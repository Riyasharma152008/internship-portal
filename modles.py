"""Queries and row serialization. Routes call these; SQL lives only here."""
import json
from datetime import date

APPLICATION_NUMBER_OFFSET = 2044  # first application shows as #2045

DURATION_FILTERS = {
    "short": "duration_months <= 3",
    "mid": "duration_months BETWEEN 4 AND 6",
    "long": "duration_months >= 7",
}


def application_number(row_id):
    return row_id + APPLICATION_NUMBER_OFFSET


def is_closed(deadline_iso):
    return date.today() > date.fromisoformat(deadline_iso)


def _serialize(row):
    item = dict(row)
    item["requirements"] = json.loads(item["requirements"])
    item["benefits"] = json.loads(item["benefits"])
    item["is_open"] = not is_closed(item["deadline"])
    return item


def list_internships(conn, filters):
    clauses, params = [], []

    q = filters.get("q", "").lower()
    if q:
        like = f"%{q}%"
        clauses.append(
            "(LOWER(title) LIKE ? OR LOWER(company) LIKE ? "
            "OR LOWER(domain) LIKE ? OR LOWER(description) LIKE ?)"
        )
        params.extend([like] * 4)

    if filters.get("location"):
        clauses.append("location = ?")
        params.append(filters["location"])

    if filters.get("domain"):
        clauses.append("domain = ?")
        params.append(filters["domain"])

    if filters.get("mode"):
        clauses.append("work_mode = ?")
        params.append(filters["mode"])

    if filters.get("duration") in DURATION_FILTERS:
        clauses.append(DURATION_FILTERS[filters["duration"]])

    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(
        f"SELECT * FROM internships{where} ORDER BY deadline, id", params
    ).fetchall()
    return [_serialize(r) for r in rows]


def get_internship(conn, internship_id):
    row = conn.execute(
        "SELECT * FROM internships WHERE id = ?", (internship_id,)
    ).fetchone()
    return _serialize(row) if row else None


def create_application(conn, internship_id, data):
    cur = conn.execute(
        """INSERT INTO applications
           (internship_id, name, email, phone, resume_link, cover_note)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (internship_id, data["name"], data["email"], data["phone"],
         data["resume"], data["note"]),
    )
    conn.commit()
    return cur.lastrowid


def list_applications(conn):
    rows = conn.execute(
        """SELECT a.id, a.name, a.email, a.phone, a.resume_link, a.cover_note,
                  a.applied_date, i.title, i.company
           FROM applications a
           JOIN internships i ON i.id = a.internship_id
           ORDER BY a.id DESC"""
    ).fetchall()
    return [{**dict(r), "application_number": application_number(r["id"])} for r in rows]