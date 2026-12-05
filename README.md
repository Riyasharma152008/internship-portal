# Internship Listing Portal

A full-stack student internship portal: browse listings, search and filter, view details, and apply through a validated form. Applications are stored in SQLite.

## Project structure

```
internship-portal/
├── README.md
├── backend/
│   ├── app.py                 Flask server and API routes
│   ├── database.py            SQLite connection, schema, seeding
│   ├── models.py              Queries and row serialization
│   ├── validators.py          Application form validation
│   ├── requirements.txt       Python packages
│   ├── data/
│   │   └── sample_internships.json   Fake sample internships (loaded once)
│   └── tests/
│       └── test_api.py        API tests (pytest)
└── frontend/
    ├── index.html             Internship list with search and filters
    ├── internship.html        Internship detail page
    ├── apply.html             Application form
    ├── success.html           Confirmation page
    ├── style.css              Shared styles
    └── script.js              Page logic (calls the API)
```

## Setup

Requires Python 3.10 or newer.

```bash
cd internship-portal/backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser. Flask serves the frontend, so no separate server is needed and CORS is not required.

The database file `backend/portal.db` is created on first run and seeded with the sample internships.

## Configuration (optional environment variables)

| Variable        | Default              | Purpose                                              |
|-----------------|----------------------|------------------------------------------------------|
| `DATABASE_PATH` | `backend/portal.db`  | Where the SQLite file lives                          |
| `ADMIN_TOKEN`   | empty (admin off)    | Enables `GET /api/applications` when set             |

Example:

```bash
export ADMIN_TOKEN="choose-a-long-random-string"
python app.py
curl -H "X-Admin-Token: choose-a-long-random-string" http://127.0.0.1:5000/api/applications
```

## API

| Method | Path                         | Description                                                     | Status codes            |
|--------|------------------------------|-----------------------------------------------------------------|-------------------------|
| GET    | `/api/internships`           | List internships. Query: `q`, `location`, `domain`, `mode`, `duration` (`short`, `mid`, `long`) | 200                     |
| GET    | `/api/internships/<id>`      | One internship with details                                     | 200, 404                |
| POST   | `/api/applications`          | Submit an application (JSON body, see below)                    | 201, 400, 404, 409      |
| GET    | `/api/applications`          | All applications (admin only, needs `X-Admin-Token`)            | 200, 403                |

POST body example:

```json
{
  "internship_id": 1,
  "name": "Asha Verma",
  "email": "asha@example.com",
  "phone": "9876543210",
  "resume": "https://example.com/resume.pdf",
  "note": "I want to learn front-end development."
}
```

## Tests

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

## Manual test checklist

Run through these by hand in the browser:

1. Search "design" with work mode "Remote" shows only matching remote listings.
2. Each filter works alone, filters combine, and "Clear filters" resets everything.
3. Open a listing, then apply. Empty and invalid fields show messages next to each field.
4. Apply twice with the same email. The second attempt shows a clear message.
5. Open an internship that is closed. The apply button is disabled.
6. Open `internship.html?id=999`. A "not found" message appears and the app does not crash.
7. Restart the server. Applications are still in the database.
8. Check layouts at desktop and phone widths.

## Notes

- All internships and companies are fake sample data. Do not store real student details in the sample file.
- The frontend has no build step. Edit the files and refresh the browser.# internship-portal