from src.models import TripRequest, ItineraryActivity
from src.constraints import validate_itinerary


def evaluate_itinerary(
    request: TripRequest,
    activities: list[ItineraryActivity],
) -> dict:
    total_cost = sum(
        activity.estimated_cost for activity in activities
    )

    total_duration = sum(
        (
            __import__("datetime").datetime.strptime(
                activity.end_time, "%H:%M"
            )
            - __import__("datetime").datetime.strptime(
                activity.start_time, "%H:%M"
            )
        ).total_seconds() / 3600
        for activity in activities
    )

    daily_available_hours = (
        __import__("datetime").datetime.strptime(
            request.daily_end_time, "%H:%M"
        )
        - __import__("datetime").datetime.strptime(
            request.daily_start_time, "%H:%M"
        )
    ).total_seconds() / 3600

    total_available_hours = (
        daily_available_hours * request.days
    )

    budget_utilization = (
        total_cost / request.total_budget
    )

    schedule_utilization = (
        total_duration / total_available_hours
        if total_available_hours > 0
        else 0.0
    )

    requested_preferences = {
        preference.strip().casefold()
        for preference in request.preferences
        if preference.strip()
    }

    matched_preferences = set()

    for activity in activities:
        activity_terms = {
            activity.category.casefold(),
            activity.name.casefold(),
        }

        matched_preferences.update(
            preference
            for preference in requested_preferences
            if any(
                preference in term or term in preference
                for term in activity_terms
            )
        )

    preference_coverage = (
        len(matched_preferences) / len(requested_preferences)
        if requested_preferences
        else 1.0
    )

    violations = validate_itinerary(request, activities)

    return {
        "total_attractions": len(activities),
        "total_cost": round(total_cost, 2),
        "budget_utilization": round(budget_utilization, 4),
        "total_activity_hours": round(total_duration, 2),
        "schedule_utilization": round(schedule_utilization, 4),
        "preference_coverage": round(preference_coverage, 4),
        "constraint_violations": len(violations),
        "violations": violations,
    }
