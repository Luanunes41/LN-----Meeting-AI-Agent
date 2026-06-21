from datetime import datetime, timedelta

from googleapiclient.discovery import build

from app.services.google_auth import get_credentials
from app.utils.logger import get_logger

logger = get_logger(__name__)

DOC_MIME_TYPE = "application/vnd.google-apps.document"


def _get_service():
    return build("drive", "v3", credentials=get_credentials())


def find_transcript_doc(event, max_retry_age_minutes=180):
    doc = _find_via_attachments(event)
    if doc:
        return doc

    return _find_via_drive_search(event, max_retry_age_minutes)


def _find_via_attachments(event):
    for attachment in event.get("attachments", []):
        if attachment.get("mimeType") == DOC_MIME_TYPE and "transcript" in attachment.get("title", "").lower():
            return {"doc_id": attachment["fileId"], "title": attachment.get("title", "")}

    return None


def _find_via_drive_search(event, max_retry_age_minutes):
    service = _get_service()

    end_time = datetime.fromisoformat(event["end"])
    created_after = end_time
    created_before = end_time + timedelta(minutes=max_retry_age_minutes)

    summary = event.get("summary", "").replace("'", "\\'")

    query = (
        f"mimeType = '{DOC_MIME_TYPE}' "
        "and name contains 'Transcript' "
        f"and name contains '{summary}' "
        f"and createdTime > '{created_after.isoformat()}' "
        f"and createdTime < '{created_before.isoformat()}' "
        "and trashed = false"
    )

    response = (
        service.files()
        .list(q=query, fields="files(id, name, createdTime)", orderBy="createdTime desc")
        .execute()
    )

    files = response.get("files", [])

    if not files:
        return None

    best = files[0]
    return {"doc_id": best["id"], "title": best["name"]}


def read_doc_text(doc_id):
    service = _get_service()

    content = service.files().export(fileId=doc_id, mimeType="text/plain").execute()

    if isinstance(content, bytes):
        return content.decode("utf-8")

    return content
