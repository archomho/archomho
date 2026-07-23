"""Persist scheduling state (today's schedule, sent flags, seen news) across restarts."""
import json
import os
from datetime import date

STATE_FILE = os.path.join(os.path.dirname(__file__), "state.json")


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"date": None, "schedule": [], "seen_news_urls": []}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def reset_if_new_day(state):
    today = date.today().isoformat()
    if state.get("date") != today:
        state["date"] = today
        state["schedule"] = []
        # keep dedup history bounded so the file doesn't grow forever
        state["seen_news_urls"] = state.get("seen_news_urls", [])[-500:]
    return state
