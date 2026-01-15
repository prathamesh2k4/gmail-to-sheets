import sys
from .config import SCOPES_GMAIL
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle
import os


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

def get_gmail_service():
    creds = None
    # Load token if exists
    if os.path.exists("token_gmail.pickle"):
        with open("token_gmail.pickle", "rb") as token:
            creds = pickle.load(token)

    # If no valid creds, do OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                os.path.join(os.path.dirname(os.path.dirname(__file__)), "credentials", "credentials.json"),
                SCOPES_GMAIL
            )
            creds = flow.run_local_server(port=0)  # <- this line must align with 'flow = ...'

        # Save token
        with open("token_gmail.pickle", "wb") as token:
            pickle.dump(creds, token)

    service = build("gmail", "v1", credentials=creds)
    return service
