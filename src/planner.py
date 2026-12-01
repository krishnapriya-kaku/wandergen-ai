from src.models import TripRequest, ItineraryActivity
from src.retrieval import retrieve_attractions
from src.scoring import rank_attractions
from src.constraints import validate_itinerary
from src.repair import repair_budget
from src.optimizer import allocate_across_days


def generate_itinerary(request: TripRequest) -> list[ItineraryActivity]:

    attractions = retrieve_attractions(request.destination)

    ranked_attractions = rank_attractions(
        request, attractions
    )

    activities = allocate_across_days(
        request, ranked_attractions
    )

    activities, repair_changes = repair_budget(
        request, activities
    )

    violations = validate_itinerary(
        request, activities
    )

    if violations:
        raise RuntimeError(
            "Planner generated an invalid itinerary: "
            + "; ".join(violations)
        )

    return activities
