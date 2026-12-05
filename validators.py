"""Server-side validation. The browser checks too, but the server is the final check."""
import re

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
PHONE_RE = re.compile(r"^[6-9]\d{9}$")  # 10-digit Indian mobile number
RESUME_RE = re.compile(r"^https://\S+$")


def validate_application(data):
    """Return (cleaned_data, errors). errors maps field name to a message."""
    cleaned = {
        "name": str(data.get("name", "")).strip(),
        "email": str(data.get("email", "")).strip().lower(),
        "phone": re.sub(r"[\s-]", "", str(data.get("phone", ""))),
        "resume": str(data.get("resume", "")).strip(),
        "note": str(data.get("note", "")).strip(),
    }

    errors = {}

    if not 2 <= len(cleaned["name"]) <= 100:
        errors["name"] = "Enter your full name, 2 to 100 characters."

    if len(cleaned["email"]) > 254 or not EMAIL_RE.match(cleaned["email"]):
        errors["email"] = "Enter an email like name@example.com."

    if not PHONE_RE.match(cleaned["phone"]):
        errors["phone"] = "Enter a 10-digit mobile number starting with 6 to 9."

    if cleaned["resume"] and (len(cleaned["resume"]) > 500 or not RESUME_RE.match(cleaned["resume"])):
        errors["resume"] = "Resume link must start with https:// and be under 500 characters."

    if not 10 <= len(cleaned["note"]) <= 300:
        errors["note"] = "Write 10 to 300 characters so the team knows your interest."

    return cleaned, errors