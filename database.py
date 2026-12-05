"""SQLite setup: connection handling, schema, and sample data seeding."""
import json
import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS internships (
    id               INTEGER PRIMARY KEY,
    title            TEXT NOT NULL,
    company          TEXT NOT NULL,
    location         TEXT NOT NULL,
    domain           TEXT NOT NULL,
    duration_months  INTEGER NOT NULL,
    stipend          INTEGER NOT NULL,
    work_mode        TEXT NOT NULL CHECK (work_mode IN ('Remote', 'Hybrid', 'Onsite')),
    description      TEXT NOT NULL,
    requirements     TEXT NOT NULL,   -- JSON array
    benefits         TEXT NOT NULL,   -- JSON array
    deadline         TEXT NOT NULL    -- ISO date, YYYY-MM-DD
);

CREATE TABLE IF NOT EXISTS applications (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    internship_id  INTEGER NOT NULL REFERENCES internships(id),
    name           TEXT NOT NULL,
    email          TEXT NOT NULL,
    phone          TEXT NOT NULL,
    resume_link    TEXT,
    cover_note     TEXT NOT NULL,
    applied_date   TEXT NOT NULL DEFAULT (date('now')),
    UNIQUE (internship_id, email)   -- blocks duplicate applications
);
"""


def get_db(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_conn():
    """Return one connection per request, stored on Flask's g object."""
    if "db" not in g:
        g.db = get_db(current_app.config["DATABASE_PATH"])
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(path):
    conn = get_db(path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def seed_if_empty(path, json_path):
    conn = get_db(path)
    count = conn.execute("SELECT COUNT(*) FROM internships").fetchone()[0]
    if count == 0:
        with open(json_path, encoding="utf-8") as f:
            items = json.load(f)
        conn.executemany(
            """INSERT INTO internships
               (id, title, company, location, domain, duration_months, stipend,
                work_mode, description, requirements, benefits, deadline)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    i["id"], i["title"], i["company"], i["location"], i["domain"],
                    i["duration_months"], i["stipend"], i["work_mode"], i["description"],
                    json.dumps(i["requirements"]), json.dumps(i["benefits"]), i["deadline"],
                )
                for i in items
            ],
        )
        conn.commit()
    conn.close()