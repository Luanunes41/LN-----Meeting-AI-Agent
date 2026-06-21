import os

from dotenv import load_dotenv

from app.agents.meeting_agent import process_meeting
from app.services import calendar_service, drive_service, hubspot_service, processed_events_store
from app.utils.logger import get_logger

load_dotenv()

logger = get_logger(__name__)

POLL_WINDOW_MINUTES = int(os.getenv("GOOGLE_POLL_WINDOW_MINUTES", "60"))
MAX_RETRY_AGE_MINUTES = int(os.getenv("GOOGLE_TRANSCRIPT_MAX_RETRY_AGE_MINUTES", "180"))


def run_poll_cycle():
    state = processed_events_store.load()

    try:
        events = calendar_service.list_recently_ended_events(POLL_WINDOW_MINUTES)
    except Exception:
        logger.exception("Failed to list calendar events, aborting poll cycle")
        return

    for event in events:
        try:
            _process_event(event, state)
        except Exception:
            logger.exception("Failed to process event %s, continuing with next event", event.get("event_id"))

    processed_events_store.save(state)


def _process_event(event, state):
    event_id = event["event_id"]

    if processed_events_store.is_done(event_id, state):
        return

    if processed_events_store.should_give_up(event_id, state, MAX_RETRY_AGE_MINUTES):
        logger.warning("Giving up on event %s ('%s') - no transcript after %d minutes", event_id, event["summary"], MAX_RETRY_AGE_MINUTES)
        processed_events_store.mark_abandoned(event_id, state)
        return

    doc = drive_service.find_transcript_doc(event, MAX_RETRY_AGE_MINUTES)
    if not doc:
        logger.info("Transcript not ready yet for event %s ('%s')", event_id, event["summary"])
        processed_events_store.mark_pending(event_id, state)
        return

    transcript_text = drive_service.read_doc_text(doc["doc_id"])
    analysis = process_meeting(transcript_text)

    attendee_emails = calendar_service.get_event_attendee_emails(event)
    result = hubspot_service.process_analysis_for_deal(attendee_emails, analysis)

    logger.info("Processed event %s ('%s'): %s", event_id, event["summary"], result)
    processed_events_store.mark_done(event_id, state)


if __name__ == "__main__":
    run_poll_cycle()
