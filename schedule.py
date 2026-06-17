from datetime import datetime, time
from typing import Optional

import pytz

from models import Store, TimeSlot


def _to_minutes(t: str) -> int:
    """Convert HH:MM to minutes since midnight. '00:00' means end-of-day (1440)."""
    h, m = map(int, t.split(":"))
    return 24 * 60 if (h == 0 and m == 0) else h * 60 + m


def _current_minutes(t: time) -> int:
    return t.hour * 60 + t.minute


def _in_slot(current: time, slot: TimeSlot) -> bool:
    start = _to_minutes(slot.start_time)
    end = _to_minutes(slot.end_time)
    curr = _current_minutes(current)
    return start <= curr < end


def is_open(store: Store, at: Optional[datetime] = None) -> dict:
    if at is None:
        at = datetime.now(pytz.utc)
    elif at.tzinfo is None:
        at = pytz.utc.localize(at)

    tz = pytz.timezone(store.timezone)
    local_dt = at.astimezone(tz)
    local_date = local_dt.date().isoformat()   # "YYYY-MM-DD"
    local_time = local_dt.time()
    local_dow = local_dt.isoweekday()          # 1=Mon, 7=Sun
    checked_at_local = local_dt.isoformat()

    schedule = store.schedule

    if not schedule.ordering_slots and not schedule.holiday_slots:
        return _result(store.outlet_id, False, "no_schedule_configured", checked_at_local)

    # Holiday check takes priority
    for holiday in schedule.holiday_slots:
        if holiday.date == local_date:
            if not holiday.time_slots:
                return _result(store.outlet_id, False, "holiday_closed", checked_at_local)
            for slot in holiday.time_slots:
                if _in_slot(local_time, slot):
                    return _result(store.outlet_id, True, "holiday_open", checked_at_local)
            return _result(store.outlet_id, False, "holiday_closed", checked_at_local)

    # Regular ordering hours
    day_slots = [s for s in schedule.ordering_slots if s.day_of_week == local_dow]
    if not day_slots:
        return _result(store.outlet_id, False, "outside_ordering_hours", checked_at_local)

    for day_slot in day_slots:
        for slot in day_slot.timings:
            if _in_slot(local_time, slot):
                return _result(store.outlet_id, True, "within_ordering_hours", checked_at_local)

    return _result(store.outlet_id, False, "outside_ordering_hours", checked_at_local)


def hours_today(store: Store, at: Optional[datetime] = None) -> list[dict]:
    """Return today's operating windows in local time."""
    if at is None:
        at = datetime.now(pytz.utc)
    elif at.tzinfo is None:
        at = pytz.utc.localize(at)

    tz = pytz.timezone(store.timezone)
    local_dt = at.astimezone(tz)
    local_date = local_dt.date().isoformat()
    local_dow = local_dt.isoweekday()

    # Holiday overrides normal schedule
    for holiday in store.schedule.holiday_slots:
        if holiday.date == local_date:
            if not holiday.time_slots:
                return []
            return [{"start": s.start_time, "end": s.end_time} for s in holiday.time_slots]

    day_slots = [s for s in store.schedule.ordering_slots if s.day_of_week == local_dow]
    windows = []
    for ds in day_slots:
        for slot in ds.timings:
            windows.append({"start": slot.start_time, "end": slot.end_time})
    return windows


def _result(outlet_id: str, is_open_: bool, reason: str, checked_at_local: str) -> dict:
    return {
        "outlet_id": outlet_id,
        "is_open": is_open_,
        "reason": reason,
        "checked_at_local": checked_at_local,
    }
