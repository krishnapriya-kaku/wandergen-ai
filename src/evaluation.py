from datetime import datetime

from src.models import TripRequest, ItineraryActivity
from src.constraints import validate_itinerary
from src.retrieval import retrieve_attractions


def evaluate_itinerary(
    request: TripRequest,
    activities: list[ItineraryActivity],
) -> dict:
    total_cost = sum(
        activity.estimated_cost for activity in activities
    )

    total_duration = sum(
        (
            datetime.strptime(activity.end_time, "%H:%M")
            - datetime.strptime(activity.start_time, "%H:%M")
        ).total_seconds() / 3600
        for activity in activities
    )

    daily_available_hours = (
        datetime.strptime(request.daily_end_time, "%H:%M")
        - datetime.strptime(request.daily_start_time, "%H:%M")
    ).total_seconds() / 3600

    total_available_hours = daily_available_hours * request.days

    budget_utilization = (
        total_cost / request.total_budget
        if request.total_budget > 0
        else 0.0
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

    destination_attractions = retrieve_attractions(request.destination)

    attraction_tags = {
        attraction.attraction_id: {
            tag.strip().casefold()
            for tag in attraction.tags
        }
        for attraction in destination_attractions
    }

    matched_preferences = set()

    for activity in activities:
        tags = attraction_tags.get(activity.attraction_id, set())

        for preference in requested_preferences:
            if any(
                preference in tag or tag in preference
                for tag in tags
            ):
                matched_preferences.add(preference)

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
