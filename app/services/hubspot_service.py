import os
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv

from app.utils.logger import get_logger

load_dotenv()

logger = get_logger(__name__)

HUBSPOT_ACCESS_TOKEN = os.getenv("HUBSPOT_ACCESS_TOKEN")
DEFAULT_TASK_DUE_DAYS = int(os.getenv("HUBSPOT_DEFAULT_TASK_DUE_DAYS", "3"))

BASE_URL = "https://api.hubapi.com"

HEADERS = {
    "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
    "Content-Type": "application/json",
}


def search_contact_by_email(email):
    response = requests.post(
        f"{BASE_URL}/crm/v3/objects/contacts/search",
        headers=HEADERS,
        json={
            "filterGroups": [
                {"filters": [{"propertyName": "email", "operator": "EQ", "value": email}]}
            ],
            "limit": 1,
        },
    )
    response.raise_for_status()

    results = response.json().get("results", [])
    return results[0]["id"] if results else None


def get_associated_deal_ids(contact_id):
    response = requests.get(
        f"{BASE_URL}/crm/v4/objects/contacts/{contact_id}/associations/deals",
        headers=HEADERS,
    )
    response.raise_for_status()

    return [result["toObjectId"] for result in response.json().get("results", [])]


def get_deal(deal_id):
    response = requests.get(
        f"{BASE_URL}/crm/v3/objects/deals/{deal_id}",
        headers=HEADERS,
        params={"properties": "dealname,dealstage,createdate,hs_is_closed"},
    )
    response.raise_for_status()

    return response.json()


def find_best_matching_deal(attendee_emails):
    candidate_deal_ids = set()

    for email in attendee_emails:
        contact_id = search_contact_by_email(email)
        if not contact_id:
            continue

        candidate_deal_ids.update(get_associated_deal_ids(contact_id))

    if not candidate_deal_ids:
        logger.info("No HubSpot deal candidates found for attendees: %s", attendee_emails)
        return None

    if len(candidate_deal_ids) == 1:
        return next(iter(candidate_deal_ids))

    deals = [get_deal(deal_id) for deal_id in candidate_deal_ids]
    open_deals = [d for d in deals if d["properties"].get("hs_is_closed") != "true"]
    pool = open_deals or deals

    pool.sort(key=lambda d: d["properties"].get("createdate") or "", reverse=True)
    best = pool[0]

    logger.warning(
        "Multiple deal candidates found for attendees %s: %s. Picked most recent open deal: %s (%s)",
        attendee_emails,
        [(d["id"], d["properties"].get("dealname")) for d in deals],
        best["id"],
        best["properties"].get("dealname"),
    )

    return best["id"]


def _associate_to_deal(object_type, object_id, deal_id):
    response = requests.put(
        f"{BASE_URL}/crm/v4/objects/{object_type}/{object_id}/associations/default/deals/{deal_id}",
        headers=HEADERS,
    )
    response.raise_for_status()


def create_note_for_deal(deal_id, note_body):
    response = requests.post(
        f"{BASE_URL}/crm/v3/objects/notes",
        headers=HEADERS,
        json={
            "properties": {
                "hs_note_body": note_body,
                "hs_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        },
    )
    response.raise_for_status()
    note_id = response.json()["id"]

    _associate_to_deal("notes", note_id, deal_id)

    return note_id


def create_task_for_deal(deal_id, task_subject, due_in_days=None):
    due_in_days = DEFAULT_TASK_DUE_DAYS if due_in_days is None else due_in_days
    due_date = datetime.now(timezone.utc) + timedelta(days=due_in_days)

    response = requests.post(
        f"{BASE_URL}/crm/v3/objects/tasks",
        headers=HEADERS,
        json={
            "properties": {
                "hs_task_subject": task_subject,
                "hs_task_status": "NOT_STARTED",
                "hs_timestamp": due_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        },
    )
    response.raise_for_status()
    task_id = response.json()["id"]

    _associate_to_deal("tasks", task_id, deal_id)

    return task_id


def process_analysis_for_deal(attendee_emails, analysis):
    deal_id = find_best_matching_deal(attendee_emails)

    if not deal_id:
        return {"status": "skipped", "reason": "no_deal_match"}

    note_body = (
        f"<strong>Summary:</strong> {analysis.summary}<br><br>"
        f"<strong>Sentiment:</strong> {analysis.sentiment}<br><br>"
        f"<strong>Risks:</strong><br>{'<br>'.join(analysis.risks) or 'None identified'}"
    )
    note_id = create_note_for_deal(deal_id, note_body)

    task_ids = []
    for item in analysis.next_steps + analysis.tasks:
        task_ids.append(create_task_for_deal(deal_id, item))

    logger.info("Wrote note %s and %d task(s) to deal %s", note_id, len(task_ids), deal_id)

    return {
        "status": "written",
        "deal_id": deal_id,
        "note_id": note_id,
        "task_ids": task_ids,
    }
