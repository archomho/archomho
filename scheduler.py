"""Builds the day's posting schedule: POSTS_PER_DAY slots per group, spread across
the active window, at least POST_INTERVAL_MINUTES apart *within the same group*.

Telegram's flood limits are per-chat (roughly 20 msgs/min to the same group), not
global, so posts to different groups are never throttled against each other here -
only main.py adds a small fixed delay between sends to avoid bursting the API."""
import random
from datetime import datetime, date, time, timedelta

from config import (
    GROUP_IDS, POSTS_PER_DAY, POST_INTERVAL_MINUTES,
    ACTIVE_START_HOUR, ACTIVE_START_MINUTE,
    ACTIVE_END_HOUR, ACTIVE_END_MINUTE,
    FIRST_DAY, FIRST_DAY_START_HOUR, FIRST_DAY_START_MINUTE,
)


def _active_window_for(day: date):
    if day.isoformat() == FIRST_DAY:
        start = datetime.combine(day, time(FIRST_DAY_START_HOUR, FIRST_DAY_START_MINUTE))
    else:
        start = datetime.combine(day, time(ACTIVE_START_HOUR, ACTIVE_START_MINUTE))
    end = datetime.combine(day, time(ACTIVE_END_HOUR, ACTIVE_END_MINUTE))
    return start, end


def _spaced_offsets(window_minutes, n, min_gap):
    """n offsets within [0, window_minutes), each at least min_gap apart."""
    max_fit = max(1, window_minutes // min_gap)
    n = min(n, max_fit)
    reduced_max = window_minutes - (n - 1) * min_gap
    if reduced_max <= 0:
        step = window_minutes // n
        return [i * step for i in range(n)]
    base = sorted(random.sample(range(reduced_max), n))
    return [b + i * min_gap for i, b in enumerate(base)]


def build_daily_schedule(day: date = None):
    day = day or date.today()
    start, end = _active_window_for(day)
    window_minutes = int((end - start).total_seconds() // 60)
    if window_minutes <= 0:
        return []

    slots = []
    for group_id in GROUP_IDS:
        for off in _spaced_offsets(window_minutes, POSTS_PER_DAY, POST_INTERVAL_MINUTES):
            slots.append({
                "time": (start + timedelta(minutes=off)).isoformat(),
                "group_id": group_id,
                "sent": False,
            })

    slots.sort(key=lambda s: s["time"])
    return slots
