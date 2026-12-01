from datetime import datetime

from src.models import TripRequest, ItineraryActivity
from src.constraints import validate_itinerary
from src.retrieval import retrieve_attractions
from src.distance import haversine_distance_km


def evaluate_itinerary(
    request: TripRequest,
    activities: list[ItineraryActivity],
) -> dict:
    total_cost = sum(activity.estimated_cost for activity in activities)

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

    attraction_coordinates = {
        attraction.attraction_id: (
            attraction.latitude,
            attraction.longitude,
        )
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

    daily_distance_km = {}
    total_distance_km = 0.0
    valid_distance_transitions = 0
    missing_distance_transitions = 0

    for day in range(1, request.days + 1):
        day_activities = sorted(
            [activity for activity in activities if activity.day == day],
            key=lambda activity: activity.start_time,
        )

        day_distance = 0.0

        for index in range(1, len(day_activities)):
            previous = day_activities[index - 1]
            current = day_activities[index]

            previous_coordinates = attraction_coordinates.get(
                previous.attraction_id
            )
            current_coordinates = attraction_coordinates.get(
                current.attraction_id
            )

            distance = None

            if previous_coordinates and current_coordinates:
                distance = haversine_distance_km(
                    previous_coordinates[0],
                    previous_coordinates[1],
                    current_coordinates[0],
                    current_coordinates[1],
                )

            if distance is None:
                missing_distance_transitions += 1
            else:
                day_distance += distance
                valid_distance_transitions += 1

        daily_distance_km[day] = round(day_distance, 3)
        total_distance_km += day_distance

    total_transitions = (
        valid_distance_transitions + missing_distance_transitions
    )

    distance_coverage = (
        valid_distance_transitions / total_transitions
        if total_transitions > 0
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
        "estimated_total_distance_km": round(total_distance_km, 3),
        "estimated_daily_distances_km": daily_distance_km,
        "distance_transitions_calculated": valid_distance_transitions,
        "distance_transitions_missing": missing_distance_transitions,
        "distance_coverage": round(distance_coverage, 4),
    }
