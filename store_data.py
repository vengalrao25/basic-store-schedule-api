from models import Store, StoreSchedule, OrderingSlot, HolidaySlot, TimeSlot

stores: dict[str, Store] = {
    "store-001": Store(
        outlet_id="store-001",
        name="Spice Garden - Bangalore",
        timezone="Asia/Kolkata",
        schedule=StoreSchedule(
            ordering_slots=[
                OrderingSlot(day_of_week=1, timings=[TimeSlot(start_time="10:00", end_time="22:00")]),
                OrderingSlot(day_of_week=2, timings=[TimeSlot(start_time="10:00", end_time="22:00")]),
                OrderingSlot(day_of_week=3, timings=[TimeSlot(start_time="10:00", end_time="22:00")]),
                OrderingSlot(day_of_week=4, timings=[TimeSlot(start_time="10:00", end_time="22:00")]),
                OrderingSlot(day_of_week=5, timings=[TimeSlot(start_time="10:00", end_time="22:00")]),
                OrderingSlot(day_of_week=6, timings=[TimeSlot(start_time="11:00", end_time="23:00")]),
                # Sunday closed — no slot
            ],
            holiday_slots=[
                HolidaySlot(date="2025-12-25", time_slots=[]),  # Christmas — fully closed
                HolidaySlot(                                     # Republic Day — limited hours
                    date="2026-01-26",
                    time_slots=[TimeSlot(start_time="12:00", end_time="18:00")],
                ),
            ],
        ),
    ),
    "store-002": Store(
        outlet_id="store-002",
        name="The Burger Co - New York",
        timezone="America/New_York",
        schedule=StoreSchedule(
            ordering_slots=[
                # Lunch + Dinner split shift, Mon–Fri
                OrderingSlot(day_of_week=1, timings=[
                    TimeSlot(start_time="11:00", end_time="14:00"),
                    TimeSlot(start_time="18:00", end_time="22:00"),
                ]),
                OrderingSlot(day_of_week=2, timings=[
                    TimeSlot(start_time="11:00", end_time="14:00"),
                    TimeSlot(start_time="18:00", end_time="22:00"),
                ]),
                OrderingSlot(day_of_week=3, timings=[
                    TimeSlot(start_time="11:00", end_time="14:00"),
                    TimeSlot(start_time="18:00", end_time="22:00"),
                ]),
                OrderingSlot(day_of_week=4, timings=[
                    TimeSlot(start_time="11:00", end_time="14:00"),
                    TimeSlot(start_time="18:00", end_time="22:00"),
                ]),
                OrderingSlot(day_of_week=5, timings=[
                    TimeSlot(start_time="11:00", end_time="14:00"),
                    TimeSlot(start_time="18:00", end_time="23:00"),
                ]),
                # Weekend — all day
                OrderingSlot(day_of_week=6, timings=[TimeSlot(start_time="10:00", end_time="00:00")]),
                OrderingSlot(day_of_week=7, timings=[TimeSlot(start_time="10:00", end_time="21:00")]),
            ],
            holiday_slots=[
                HolidaySlot(date="2025-11-27", time_slots=[]),  # Thanksgiving — closed
            ],
        ),
    ),
    "store-003": Store(
        outlet_id="store-003",
        name="Sushi Zen - Tokyo",
        timezone="Asia/Tokyo",
        schedule=StoreSchedule(
            ordering_slots=[
                OrderingSlot(day_of_week=2, timings=[TimeSlot(start_time="11:30", end_time="14:30"), TimeSlot(start_time="17:30", end_time="21:30")]),
                OrderingSlot(day_of_week=3, timings=[TimeSlot(start_time="11:30", end_time="14:30"), TimeSlot(start_time="17:30", end_time="21:30")]),
                OrderingSlot(day_of_week=4, timings=[TimeSlot(start_time="11:30", end_time="14:30"), TimeSlot(start_time="17:30", end_time="21:30")]),
                OrderingSlot(day_of_week=5, timings=[TimeSlot(start_time="11:30", end_time="14:30"), TimeSlot(start_time="17:30", end_time="22:00")]),
                OrderingSlot(day_of_week=6, timings=[TimeSlot(start_time="11:00", end_time="22:00")]),
                OrderingSlot(day_of_week=7, timings=[TimeSlot(start_time="11:00", end_time="20:00")]),
                # Monday closed
            ],
            holiday_slots=[],
        ),
    ),
}
