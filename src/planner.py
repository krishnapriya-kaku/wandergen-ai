from datetime import datetime, timedelta

from src.models import TripRequest, ItineraryActivity
from src.retrieval import retrieve_attractions
from src.scoring import rank_attractions
from src.constraints import validate_itinerary


def generate_itinerary(request: TripRequest) -> list[ItineraryActivity]:
    attractions = retrieve_attractions(request.destination)

    ranked_attractions = rank_attractions(request, attractions)

    selected_attractions = []
    total_cost = 0.0

    daily_start = datetime.strptime(
        request.daily_start_time, "%H:%M"
    )
    daily_end = datetime.strptime(
        request.daily_end_time, "%H:%M"
    )

    available_hours = (
        daily_end - daily_start
    ).total_seconds() / 3600

    for attraction, score_breakdown in ranked_attractions:
        if total_cost + attraction.estimated_cost > request.total_budget:
            continue

        if attraction.duration_hours > available_hours:
            continue

        selected_attractions.append(attraction)
        total_cost += attraction.estimated_cost

    activities = []
    selected_index = 0

    for day in range(1, request.days + 1):
        current_time = daily_start

        while selected_index < len(selected_attractions):
            attraction = selected_attractions[selected_index]

            duration = timedelta(
                hours=attraction.duration_hours
            )

            end_time = current_time + duration

            if end_time > daily_end:
                break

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

            selected_index += 1
            current_time = end_time + timedelta(minutes=30)

        if selected_index >= len(selected_attractions):
            break

    violations = validate_itinerary(request, activities)

    if violations:
        raise RuntimeError(
            "Planner generated an invalid itinerary: "
            + "; ".join(violations)
        )

    return activities
