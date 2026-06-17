# Store Schedule API — Problem Statement

## Context

You work on a food-tech platform. Restaurants (stores) operate on specific hours —
they open and close at different times on different days, and they may have holiday
closures. Your job is to build a small FastAPI service that models and serves this
information.

---

## The Domain

A **store** has:
- A unique `outlet_id` (string)
- A name
- A timezone (e.g. `"Asia/Kolkata"`, `"America/New_York"`)
- A **schedule** — which days it's open and at what hours

A **schedule** has:
- `ordering_slots` — a list of day-of-week entries, each with one or more time windows
- `holiday_slots` — specific dates (or date ranges) where the store is **closed** or has special hours

```
Example schedule:
  Mon–Fri: 10:00 – 22:00
  Sat:     11:00 – 23:00
  Sun:     closed
  Holiday: 2025-12-25 → closed all day
```

---

## What You Need to Build

### 1. Data models (Pydantic)

- `TimeSlot`         → `start_time: str`, `end_time: str` (format: "HH:MM")
- `OrderingSlot`     → `day_of_week: int` (1=Mon, 7=Sun), `timings: list[TimeSlot]`
- `HolidaySlot`      → `date: str` (YYYY-MM-DD), `time_slots: list[TimeSlot]` (empty = fully closed)
- `StoreSchedule`    → `ordering_slots`, `holiday_slots`
- `Store`            → `outlet_id`, `name`, `timezone`, `schedule: StoreSchedule`

### 2. In-memory store (no database needed)

Keep a dict `stores: dict[str, Store]` in memory. Pre-seed it with 2–3 sample stores.

### 3. API Endpoints

| Method | Path | What it does |
|--------|------|--------------|
| `GET`  | `/stores` | List all stores |
| `GET`  | `/stores/{outlet_id}` | Get one store with its schedule |
| `POST` | `/stores/{outlet_id}/schedule` | Replace the schedule for a store |
| `GET`  | `/stores/{outlet_id}/is-open` | Is this store open RIGHT NOW? |
| `GET`  | `/stores/{outlet_id}/is-open?at=2025-12-25T14:00:00` | Is it open at a specific datetime? |

### 4. The interesting part — `is-open` logic

Given a datetime (default: now), determine if the store is open:

1. Convert the datetime to the store's local timezone
2. Check holiday slots first — if today is a holiday:
   - If `time_slots` is empty → store is **closed**
   - Otherwise check if current time falls within any holiday time slot
3. If no holiday applies, check `ordering_slots` for the current day of week
4. If no `ordering_slots` exist for that day → store is **closed**
5. Check if current time falls within any of the day's time windows

Return:
```json
{
  "outlet_id": "store-001",
  "is_open": true,
  "reason": "within_ordering_hours",
  "checked_at_local": "2025-06-17T21:30:00+05:30"
}
```

Possible `reason` values: `"within_ordering_hours"`, `"outside_ordering_hours"`,
`"holiday_open"`, `"holiday_closed"`, `"no_schedule_configured"`

---

## Things to Think About

- What happens if the store has no schedule at all?
- What if a day has multiple time windows (e.g. lunch 11-14, dinner 18-22)?
- What if `end_time` is `"00:00"` — does that mean midnight (end of day)?
- Timezones: the `at` query param will be UTC — you need to convert to store-local time

---

## Stretch Goals (after the basics work)

- `GET /stores/{outlet_id}/next-open` — when does the store open next?
- `GET /stores/{outlet_id}/hours-today` — return today's operating windows
- `POST /stores` — add a new store
- Validate that `end_time > start_time` in every slot
- Add a `PATCH /stores/{outlet_id}/schedule/holiday` endpoint to add a single holiday

---

## File Structure to Aim For

```
FastApi/
  main.py          ← FastAPI app, routes
  models.py        ← Pydantic models
  store_data.py    ← in-memory seed data
  schedule.py      ← is-open logic (pure functions, no FastAPI dependency)
  requirements.txt
```

Keeping `schedule.py` logic pure (no FastAPI) means you can unit-test it easily
without spinning up a server.
