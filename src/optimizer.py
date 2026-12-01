from datetime import datetime, timedelta

from src.models import TripRequest, ItineraryActivity


def allocate_across_days(
    request: TripRequest,
    ranked_attractions: list,
    decision_log=None,
) -> list[ItineraryActivity]:

    daily_start = datetime.strptime(
        request.daily_start_time, "%H:%M"
    )

    daily_end = datetime.strptime(
        request.daily_end_time, "%H:%M"
    )

    daily_capacity = (
        daily_end - daily_start
    ).total_seconds() / 3600

    daily_schedules = {
        day: []
        for day in range(1, request.days + 1)
    }

    daily_occupied_hours = {
        day: 0.0
        for day in range(1, request.days + 1)
    }

    selected_ids = set()

    for attraction, score_breakdown in ranked_attractions:

        attraction_id = attraction.attraction_id
        duration = attraction.duration_hours

        if attraction_id in selected_ids:
            if decision_log is not None:
                decision_log.record(
                    "skipped_duplicate",
                    f"Skipped {attraction.name}: duplicate attraction.",
                    {
                        "attraction_id": attraction_id,
                        "reason": "duplicate",
                    },
                )
            continue

        if duration > daily_capacity:
            if decision_log is not None:
                decision_log.record(
                    "skipped_duration",
                    f"Skipped {attraction.name}: duration exceeds daily capacity.",
                    {
                        "attraction_id": attraction_id,
                        "duration_hours": duration,
                        "daily_capacity_hours": daily_capacity,
                        "reason": "duration_exceeds_daily_capacity",
                    },
                )
            continue

        available_days = []

        for day in range(1, request.days + 1):

            break_time = (
                0.5
                if daily_schedules[day]
                else 0.0
            )

            required_time = duration + break_time

            if (
                daily_occupied_hours[day]
                + required_time
                <= daily_capacity
            ):
                available_days.append(day)

        if not available_days:
            if decision_log is not None:
                decision_log.record(
                    "skipped_capacity",
                    f"Skipped {attraction.name}: no day has sufficient remaining capacity.",
                    {
                        "attraction_id": attraction_id,
                        "duration_hours": duration,
                        "daily_capacity_hours": daily_capacity,
                        "occupied_hours_by_day": dict(
                            daily_occupied_hours
                        ),
                        "reason": "no_feasible_day",
                    },
                )
            continue

        target_day = min(
            available_days,
            key=lambda day: daily_occupied_hours[day],
        )

        break_time = (
            0.5
            if daily_schedules[target_day]
            else 0.0
        )

        occupied_before = daily_occupied_hours[target_day]

        daily_schedules[target_day].append(attraction)

        daily_occupied_hours[target_day] += (
            duration + break_time
        )

        selected_ids.add(attraction_id)

        if decision_log is not None:
            decision_log.record(
                "selected",
                f"Selected {attraction.name} for Day {target_day}.",
                {
                    "attraction_id": attraction_id,
                    "day": target_day,
                    "duration_hours": duration,
                    "break_hours": break_time,
                    "occupied_hours_before": occupied_before,
                    "occupied_hours_after": daily_occupied_hours[target_day],
                    "score": getattr(
                        score_breakdown,
                        "total_score",
                        None,
                    ),
                },
            )

    activities = []

    for day, attractions in daily_schedules.items():

        current_time = daily_start

        for index, attraction in enumerate(attractions):

            end_time = current_time + timedelta(
                hours=attraction.duration_hours
            )

            activities.append(
                ItineraryActivity(
                    attraction_id=attraction.attraction_id,
                    name=attraction.name,
                    day=day,
                    start_time=current_time.strftime("%H:%M"),
                    end_time=end_time.strftime("%H:%M"),
                    estimated_cost=attraction.estimated_cost,
                    category=attraction.category,
                )
            )

            if index < len(attractions) - 1:
                current_time = end_time + timedelta(
                    minutes=30
                )
            else:
                current_time = end_time

    return activities
