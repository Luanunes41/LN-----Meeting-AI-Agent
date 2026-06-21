import json
import os
from datetime import datetime, timezone

DB_PATH = os.getenv("PROCESSED_EVENTS_DB_PATH", "data/processed_events.json")


def load():
    if not os.path.exists(DB_PATH):
        return {}

    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save(state):
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def is_done(event_id, state):
    entry = state.get(event_id)
    return entry is not None and entry["status"] in ("done", "abandoned")


def mark_pending(event_id, state):
    now = _now_iso()
    entry = state.get(event_id)

    if entry is None:
        entry = {
            "status": "pending_transcript",
            "first_seen_at": now,
            "last_attempt_at": now,
            "attempts": 1,
        }
    else:
        entry["status"] = "pending_transcript"
        entry["last_attempt_at"] = now
        entry["attempts"] = entry.get("attempts", 0) + 1

    state[event_id] = entry
    return state


def mark_done(event_id, state):
    now = _now_iso()
    entry = state.get(event_id, {"first_seen_at": now, "attempts": 0})

    entry["status"] = "done"
    entry["last_attempt_at"] = now

    state[event_id] = entry
    return state


def mark_abandoned(event_id, state):
    entry = state.get(event_id, {"first_seen_at": _now_iso(), "attempts": 0})

    entry["status"] = "abandoned"
    entry["last_attempt_at"] = _now_iso()

    state[event_id] = entry
    return state


def should_give_up(event_id, state, max_age_minutes):
    entry = state.get(event_id)
    if entry is None:
        return False

    first_seen = datetime.fromisoformat(entry["first_seen_at"])
    age_minutes = (datetime.now(timezone.utc) - first_seen).total_seconds() / 60

    return age_minutes > max_age_minutes


def _now_iso():
    return datetime.now(timezone.utc).isoformat()
