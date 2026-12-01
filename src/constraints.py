from datetime import time
from collections import defaultdict

from src.models import TripRequest, ItineraryActivity


def parse_time(value: str) -> time:
    try:
        return time.fromisoformat(value)
    except ValueError:
        raise ValueError(f"Invalid time format: {value}. Expected HH:MM.")


def validate_itinerary(
    request: TripRequest,
    activities: list[ItineraryActivity],
) -> list[str]:
    violations: list[str] = []

    total_cost = sum(activity.estimated_cost for activity in activities)

    if total_cost > request.total_budget:
        violations.append(
            f"Budget exceeded: planned {total_cost:.2f}, "
            f"limit {request.total_budget:.2f}."
        )

    attraction_ids = set()
    daily_activities = defaultdict(list)

    trip_start = parse_time(request.daily_start_time)
    trip_end = parse_time(request.daily_end_time)

    for activity in activities:
        if activity.day > request.days:
            violations.append(
                f"Activity '{activity.name}' is scheduled on day "
                f"{activity.day}, beyond the {request.days}-day trip."
            )

        if activity.attraction_id in attraction_ids:
            violations.append(
                f"Duplicate attraction scheduled: '{activity.name}'."
            )
        attraction_ids.add(activity.attraction_id)

        try:
            start = parse_time(activity.start_time)
            end = parse_time(activity.end_time)

            if start >= end:
                violations.append(
                    f"Invalid time range for '{activity.name}': "
                    f"start must be earlier than end."
                )
                continue

            if start < trip_start or end > trip_end:
                violations.append(
                    f"'{activity.name}' falls outside the allowed "
                    f"daily schedule ({request.daily_start_time}-"
                    f"{request.daily_end_time})."
                )

            daily_activities[activity.day].append(
                (start, end, activity.name)
            )

        except ValueError as error:
            violations.append(str(error))

    for day, scheduled in daily_activities.items():
        scheduled.sort(key=lambda item: item[0])

        furthest_end = None
        furthest_activity_name = None

        for start, end, name in scheduled:
            if furthest_end is not None and start < furthest_end:
                violations.append(
                    f"Schedule overlap on day {day}: "
                    f"'{furthest_activity_name}' and '{name}'."
                )

            if furthest_end is None or end > furthest_end:
                furthest_end = end
                furthest_activity_name = name

    return violations
