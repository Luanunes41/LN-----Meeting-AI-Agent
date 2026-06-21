from datetime import datetime, timedelta, timezone

from googleapiclient.discovery import build

from app.services.google_auth import get_credentials
from app.utils.logger import get_logger

logger = get_logger(__name__)


def _get_service():
    return build("calendar", "v3", credentials=get_credentials())


def list_recently_ended_events(window_minutes):
    service = _get_service()

    now = datetime.now(timezone.utc)
    time_min = now - timedelta(minutes=window_minutes)

    response = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=time_min.isoformat(),
            timeMax=now.isoformat(),
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    events = []

    for item in response.get("items", []):
        end_raw = item.get("end", {}).get("dateTime")
        if not end_raw:
            continue

        end_time = datetime.fromisoformat(end_raw)
        if end_time > now:
            continue

        events.append(
            {
                "event_id": item["id"],
                "summary": item.get("summary", ""),
                "attendees": item.get("attendees", []),
                "start": item.get("start", {}).get("dateTime"),
                "end": end_raw,
                "attachments": item.get("attachments", []),
            }
        )

    logger.info("Found %d recently-ended event(s) in the last %d minutes", len(events), window_minutes)

    return events


def get_event_attendee_emails(event):
    return [
        attendee["email"]
        for attendee in event.get("attendees", [])
        if attendee.get("email") and not attendee.get("self")
    ]
