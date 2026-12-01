from datetime import datetime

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
        used_ids = {
            activity.attraction_id for activity in repaired
        }

        replacement_options = []

        for activity in repaired:
            original = attractions.get(activity.attraction_id)

            if original is None:
                continue

            original_score = score_attraction(
                request, original
            ).total_score

            slot_duration = (
                datetime.strptime(activity.end_time, "%H:%M")
                - datetime.strptime(activity.start_time, "%H:%M")
            ).total_seconds() / 3600

            for candidate in attractions.values():
                if candidate.attraction_id in used_ids:
                    continue

                if candidate.estimated_cost >= activity.estimated_cost:
                    continue

                if candidate.duration_hours > slot_duration:
                    continue

                candidate_score = score_attraction(
                    request, candidate
                ).total_score

                if candidate_score < original_score:
                    continue

                savings = (
                    activity.estimated_cost
                    - candidate.estimated_cost
                )

                replacement_options.append(
                    (
                        activity,
                        candidate,
                        candidate_score,
                        savings,
                    )
                )

        if replacement_options:
            activity, candidate, candidate_score, savings = max(
                replacement_options,
                key=lambda option: (
                    option[2],
                    option[3],
                ),
            )

            replacement = ItineraryActivity(
                attraction_id=candidate.attraction_id,
                name=candidate.name,
                day=activity.day,
                start_time=activity.start_time,
                end_time=activity.end_time,
                estimated_cost=candidate.estimated_cost,
                category=candidate.category,
            )

            index = repaired.index(activity)
            repaired[index] = replacement

            total_cost -= savings

            changes.append(
                f"Replaced {activity.name} with {candidate.name} "
                f"(saved {savings}; replacement score: {candidate_score:.2f})"
            )

            continue

        scored_activities = []

        for activity in repaired:
            attraction = attractions.get(activity.attraction_id)

            if attraction is not None:
                score = score_attraction(
                    request, attraction
                ).total_score
            else:
                score = 0.0

            scored_activities.append((activity, score))

        weakest_activity, weakest_score = min(
            scored_activities,
            key=lambda item: item[1],
        )

        repaired.remove(weakest_activity)
        total_cost -= weakest_activity.estimated_cost

        changes.append(
            f"Removed {weakest_activity.name} "
            f"(estimated cost: {weakest_activity.estimated_cost}; "
            f"score: {weakest_score:.2f}; "
            "no qualifying budget-friendly replacement was found)"
        )

    if total_cost > request.total_budget:
        changes.append(
            "Budget could not be satisfied even after removing all activities."
        )

    return repaired, changes


