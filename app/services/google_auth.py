import os

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from app.utils.logger import get_logger

load_dotenv()

logger = get_logger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
]

CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
TOKEN_PATH = os.getenv("GOOGLE_TOKEN_PATH", "token.json")


def get_credentials():
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        logger.info("Refreshing expired Google OAuth token")
        creds.refresh(Request())
        _save_token(creds)
        return creds

    if not os.path.exists(CREDENTIALS_PATH):
        raise FileNotFoundError(
            f"Google OAuth client secret not found at '{CREDENTIALS_PATH}'. "
            "Create an OAuth Desktop app client in Google Cloud Console, enable the "
            "Calendar and Drive APIs, and download it as credentials.json "
            "(see README 'Google Setup')."
        )

    logger.info("Starting interactive Google OAuth consent flow")
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
    creds = flow.run_local_server(port=0)
    _save_token(creds)

    return creds


def _save_token(creds):
    with open(TOKEN_PATH, "w") as token_file:
        token_file.write(creds.to_json())
    logger.info("Cached Google OAuth token at '%s'", TOKEN_PATH)
