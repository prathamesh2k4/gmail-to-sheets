import base64
import re
from email.utils import parsedate_to_datetime


MAX_CELL_CHARS = 45000  # safe limit below Google Sheets 50k


def clean_text(text):
    if not text:
        return ""

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)

    # Trim to Google Sheets safe limit
    return text[:MAX_CELL_CHARS]


def get_header(headers, name):
    for h in headers:
        if h["name"].lower() == name.lower():
            return h["value"]
    return ""


def extract_body(payload):
    """
    Extract plain text first, fallback to HTML stripped text
    """
    if "parts" in payload:
        for part in payload["parts"]:
            mime = part.get("mimeType", "")

            if mime == "text/plain":
                data = part["body"].get("data")
                if data:
                    return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")

            if mime == "text/html":
                data = part["body"].get("data")
                if data:
                    html = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
                    return re.sub("<[^<]+?>", "", html)

    # Single-part message
    body = payload.get("body", {}).get("data")
    if body:
        return base64.urlsafe_b64decode(body).decode("utf-8", errors="ignore")

    return ""


def parse_email(message):
    payload = message.get("payload", {})
    headers = payload.get("headers", [])

    subject = get_header(headers, "Subject")
    sender = get_header(headers, "From")
    date_raw = get_header(headers, "Date")

    try:
        date = parsedate_to_datetime(date_raw).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        date = date_raw

    body = extract_body(payload)
    body = clean_text(body)

    return [
        date,
        sender,
        subject,
        body
    ]
