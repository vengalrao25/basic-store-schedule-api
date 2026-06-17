from pydantic import BaseModel, field_validator
from typing import Optional


class TimeSlot(BaseModel):
    start_time: str  # "HH:MM"
    end_time: str    # "HH:MM"

    @field_validator("start_time", "end_time")
    @classmethod
    def validate_time_format(cls, v: str) -> str:
        parts = v.split(":")
        if len(parts) != 2:
            raise ValueError(f"Time must be HH:MM, got: {v}")
        h, m = parts
        if not (h.isdigit() and m.isdigit()):
            raise ValueError(f"Time must be HH:MM, got: {v}")
        if not (0 <= int(h) <= 23 and 0 <= int(m) <= 59):
            raise ValueError(f"Invalid time value: {v}")
        return v

    @field_validator("end_time")
    @classmethod
    def end_after_start(cls, end: str, info) -> str:
        start = info.data.get("start_time")
        if start is None:
            return end

        def to_mins(t: str) -> int:
            h, m = map(int, t.split(":"))
            return 24 * 60 if (h == 0 and m == 0) else h * 60 + m

        if to_mins(end) <= to_mins(start):
            raise ValueError(f"end_time ({end}) must be after start_time ({start})")
        return end


class OrderingSlot(BaseModel):
    day_of_week: int  # 1=Mon … 7=Sun
    timings: list[TimeSlot]

    @field_validator("day_of_week")
    @classmethod
    def valid_dow(cls, v: int) -> int:
        if v not in range(1, 8):
            raise ValueError("day_of_week must be 1 (Mon) – 7 (Sun)")
        return v


class HolidaySlot(BaseModel):
    date: str              # "YYYY-MM-DD"
    time_slots: list[TimeSlot] = []   # empty list = fully closed


class StoreSchedule(BaseModel):
    ordering_slots: list[OrderingSlot] = []
    holiday_slots: list[HolidaySlot] = []


class Store(BaseModel):
    outlet_id: str
    name: str
    timezone: str
    schedule: StoreSchedule = StoreSchedule()


class IsOpenResponse(BaseModel):
    outlet_id: str
    is_open: bool
    reason: str
    checked_at_local: str
