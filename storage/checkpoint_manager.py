import json
import os
from typing import Optional

STATE_FILE = "data/state/progress.json"


def load_state() -> dict:
    """
    Load checkpoint state safely.
    Returns empty dict if file does not exist, is empty, or is corrupted.
    """
    if not os.path.exists(STATE_FILE):
        return {}

    try:
        if os.path.getsize(STATE_FILE) == 0:
            # Empty file
            return {}

        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    except (json.JSONDecodeError, OSError) as e:
        print(f"[WARN] Corrupted or unreadable state file. Resetting state. ({e})")
        return {}


def save_state(state: dict) -> None:
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def get_last_timestamp(hashtag: str) -> Optional[str]:
    state = load_state()
    hashtag_state = state.get(hashtag)

    if not isinstance(hashtag_state, dict):
        return None

    return hashtag_state.get("last_timestamp")


def update_last_timestamp(hashtag: str, timestamp_utc: str) -> None:
    state = load_state()
    state.setdefault(hashtag, {})
    state[hashtag]["last_timestamp"] = timestamp_utc
    save_state(state)
