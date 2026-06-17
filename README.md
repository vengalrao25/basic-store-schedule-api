# Store Schedule API

A FastAPI service that models and serves restaurant operating hours — including timezone-aware open/close checks, holiday overrides, and split-shift support.

---

## Project Structure

```
FastApi/
├── main.py          # FastAPI app and routes
├── models.py        # Pydantic models
├── store_data.py    # In-memory seed data (3 stores)
├── schedule.py      # is-open logic (pure functions, no FastAPI dependency)
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## Running with Docker

```bash
docker compose up --build
```

API will be available at `http://localhost:8000`

Interactive docs (Swagger UI) at `http://localhost:8000/docs`

---

## API Endpoints

### Stores

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/stores` | List all stores |
| `GET` | `/stores/{outlet_id}` | Get a store with its full schedule |
| `POST` | `/stores` | Add a new store |
| `POST` | `/stores/{outlet_id}/schedule` | Replace a store's entire schedule |
| `PATCH` | `/stores/{outlet_id}/schedule/holiday` | Add a single holiday to a store |

### Availability

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/stores/{outlet_id}/is-open` | Is the store open right now? |
| `GET` | `/stores/{outlet_id}/is-open?at=<datetime>` | Is it open at a specific time? |
| `GET` | `/stores/{outlet_id}/hours-today` | Today's operating windows |

---

## is-open Logic

Given a datetime (defaults to now), the check follows this priority:

1. Convert to the store's local timezone
2. **Holiday slots take priority** — if today is a holiday:
   - Empty `time_slots` → store is **closed all day**
   - Otherwise check if the current time falls within any holiday window
3. Fall back to regular `ordering_slots` for the current day of week
4. No slot configured for that day → closed

### Response

```json
{
  "outlet_id": "store-001",
  "is_open": true,
  "reason": "within_ordering_hours",
  "checked_at_local": "2025-06-17T21:30:00+05:30"
}
```

| `reason` | Meaning |
|----------|---------|
| `within_ordering_hours` | Open — current time is within a regular slot |
| `outside_ordering_hours` | Closed — slot exists for the day but time is outside it |
| `holiday_open` | Open — within a holiday time window |
| `holiday_closed` | Closed — holiday with no open windows |
| `no_schedule_configured` | Closed — store has no schedule at all |

---

## Data Models

```
TimeSlot      → start_time: "HH:MM", end_time: "HH:MM"
OrderingSlot  → day_of_week: int (1=Mon … 7=Sun), timings: list[TimeSlot]
HolidaySlot   → date: "YYYY-MM-DD", time_slots: list[TimeSlot]  (empty = fully closed)
StoreSchedule → ordering_slots, holiday_slots
Store         → outlet_id, name, timezone, schedule
```

- `end_time: "00:00"` is treated as midnight (end of day)
- Multiple time windows per day are supported (e.g. lunch 11–14, dinner 18–22)
- The `at` query param is expected in UTC; the service converts to the store's local timezone

---

## Seeded Stores

| outlet_id | Name | Timezone |
|-----------|------|----------|
| `store-001` | Spice Garden - Bangalore | `Asia/Kolkata` |
| `store-002` | The Burger Co - New York | `America/New_York` |
| `store-003` | Sushi Zen - Tokyo | `Asia/Tokyo` |

---

## Example Requests

```bash
# Check if Bangalore store is open right now
curl http://localhost:8000/stores/store-001/is-open

# Check at a specific UTC time
curl "http://localhost:8000/stores/store-001/is-open?at=2025-12-25T14:00:00"

# Get today's hours for New York store
curl http://localhost:8000/stores/store-002/hours-today

# Add a new holiday
curl -X PATCH http://localhost:8000/stores/store-001/schedule/holiday \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-08-15", "time_slots": []}'
```
