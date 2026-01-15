import sys
import os
import json
from .gmail_service import get_gmail_service
from .sheets_service import get_sheets_service
from .email_parser import parse_email
from .config import SPREADSHEET_ID, SHEET_RANGE, STATE_FILE

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return set(json.load(f))
    return set()


def save_state(processed_ids):
    with open(STATE_FILE, "w") as f:
        json.dump(list(processed_ids), f)


def main():
    gmail = get_gmail_service()
    sheets = get_sheets_service()

    processed_ids = load_state()

    results = gmail.users().messages().list(
        userId="me",
        labelIds=["INBOX", "UNREAD"],
        maxResults=5
    ).execute()

    messages = results.get("messages", [])
    rows = []

    for msg in messages:
        msg_id = msg["id"]

        if msg_id in processed_ids:
            continue

        # Fetch full message
        message = gmail.users().messages().get(
            userId="me",
            id=msg_id,
            format="full"
        ).execute()

        # Parse email
        row = parse_email(message)
        if not row:
            continue

        rows.append(row)
        processed_ids.add(msg_id)

        # Mark as read
        gmail.users().messages().modify(
            userId="me",
            id=msg_id,
            body={"removeLabelIds": ["UNREAD"]}
        ).execute()

    if rows:
        sheets.spreadsheets().values().append(
            spreadsheetId=SPREADSHEET_ID,
            range=SHEET_RANGE,
            valueInputOption="RAW",
            body={"values": rows}
        ).execute()

        print(f"{len(rows)} emails added to Google Sheet.")
    else:
        print("No new unread emails.")

    save_state(processed_ids)


if __name__ == "__main__":
    main()
