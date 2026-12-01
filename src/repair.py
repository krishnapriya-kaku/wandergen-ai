from src.models import TripRequest, ItineraryActivity
from src.retrieval import retrieve_attractions
from src.scoring import score_attraction


def repair_budget(
    request: TripRequest,
    activities: list[ItineraryActivity],
) -> tuple[list[ItineraryActivity], list[str]]:
    repaired = activities.copy()
    changes = []

    total_cost = sum(activity.estimated_cost for activity in repaired)

    if total_cost <= request.total_budget:
        return repaired, changes

    attractions = {
        attraction.attraction_id: attraction
        for attraction in retrieve_attractions(request.destination)
    }

    while total_cost > request.total_budget and repaired:
        scored_activities = []

        for activity in repaired:
            attraction = attractions.get(activity.attraction_id)

            if attraction is not None:
                score = score_attraction(request, attraction)
                scored_activities.append((activity, score.total_score))

            else:
                scored_activities.append((activity, 0.0))

        weakest_activity, _ = min(
            scored_activities,
            key=lambda item: item[1],
        )

        repaired.remove(weakest_activity)
        total_cost -= weakest_activity.estimated_cost

        changes.append(
            f"Removed {weakest_activity.name} "
            f"(estimated cost: {weakest_activity.estimated_cost})"
        )

    if total_cost > request.total_budget:
        changes.append(
            "Budget could not be satisfied even after removing all activities."
        )

    return repaired, changes
