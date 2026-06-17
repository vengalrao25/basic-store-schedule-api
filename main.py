from datetime import datetime
from typing import Optional

import pytz
from fastapi import FastAPI, HTTPException, Query

from models import Store, StoreSchedule, HolidaySlot, IsOpenResponse
from schedule import is_open, hours_today
from store_data import stores

app = FastAPI(title="Store Schedule API", version="1.0.0")


# ─── Stores ──────────────────────────────────────────────────────────────────

@app.get("/stores", response_model=list[Store])
def list_stores():
    return list(stores.values())


@app.get("/stores/{outlet_id}", response_model=Store)
def get_store(outlet_id: str):
    store = stores.get(outlet_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Store '{outlet_id}' not found")
    return store


@app.post("/stores", response_model=Store, status_code=201)
def create_store(store: Store):
    if store.outlet_id in stores:
        raise HTTPException(status_code=409, detail=f"Store '{store.outlet_id}' already exists")
    _validate_timezone(store.timezone)
    stores[store.outlet_id] = store
    return store


# ─── Schedule ─────────────────────────────────────────────────────────────────

@app.post("/stores/{outlet_id}/schedule", response_model=Store)
def replace_schedule(outlet_id: str, schedule: StoreSchedule):
    store = _get_or_404(outlet_id)
    stores[outlet_id] = store.model_copy(update={"schedule": schedule})
    return stores[outlet_id]


@app.patch("/stores/{outlet_id}/schedule/holiday", response_model=Store)
def add_holiday(outlet_id: str, holiday: HolidaySlot):
    store = _get_or_404(outlet_id)
    existing_dates = {h.date for h in store.schedule.holiday_slots}
    if holiday.date in existing_dates:
        raise HTTPException(
            status_code=409,
            detail=f"Holiday for {holiday.date} already exists. Replace the full schedule to update it.",
        )
    updated_holidays = store.schedule.holiday_slots + [holiday]
    updated_schedule = store.schedule.model_copy(update={"holiday_slots": updated_holidays})
    stores[outlet_id] = store.model_copy(update={"schedule": updated_schedule})
    return stores[outlet_id]


# ─── Is-Open ──────────────────────────────────────────────────────────────────

@app.get("/stores/{outlet_id}/is-open", response_model=IsOpenResponse)
def check_is_open(
    outlet_id: str,
    at: Optional[str] = Query(default=None, description="ISO 8601 UTC datetime, e.g. 2025-12-25T14:00:00"),
):
    store = _get_or_404(outlet_id)
    at_dt = _parse_at(at)
    result = is_open(store, at_dt)
    return IsOpenResponse(**result)


# ─── Hours Today ──────────────────────────────────────────────────────────────

@app.get("/stores/{outlet_id}/hours-today")
def get_hours_today(
    outlet_id: str,
    at: Optional[str] = Query(default=None, description="ISO 8601 UTC datetime to anchor 'today'"),
):
    store = _get_or_404(outlet_id)
    at_dt = _parse_at(at)
    windows = hours_today(store, at_dt)
    return {
        "outlet_id": outlet_id,
        "timezone": store.timezone,
        "windows": windows,
        "open_today": len(windows) > 0,
    }


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _get_or_404(outlet_id: str) -> Store:
    store = stores.get(outlet_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Store '{outlet_id}' not found")
    return store


def _parse_at(at: Optional[str]) -> Optional[datetime]:
    if at is None:
        return None
    try:
        dt = datetime.fromisoformat(at)
        if dt.tzinfo is None:
            dt = pytz.utc.localize(dt)
        return dt
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid datetime format: '{at}'. Use ISO 8601, e.g. 2025-12-25T14:00:00",
        )


def _validate_timezone(tz: str) -> None:
    try:
        pytz.timezone(tz)
    except pytz.UnknownTimeZoneError:
        raise HTTPException(status_code=422, detail=f"Unknown timezone: '{tz}'")
