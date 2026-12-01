from src.models import TripRequest, ItineraryActivity
from src.retrieval import retrieve_attractions
from src.scoring import rank_attractions
from src.constraints import validate_itinerary
from src.repair import repair_budget
from src.optimizer import allocate_across_days
from src.decision_log import PlanningDecisionLog


def generate_itinerary(
    request: TripRequest,
    decision_log: PlanningDecisionLog | None = None,
) -> list[ItineraryActivity]:

    log = decision_log if decision_log is not None else PlanningDecisionLog()

    # Step 1: Retrieve candidate attractions
    attractions = retrieve_attractions(request.destination)

    log.record(
        "retrieval",
        f"Retrieved {len(attractions)} attractions for {request.destination}.",
        {
            "destination": request.destination,
            "candidate_count": len(attractions),
        },
    )

    # Step 2: Rank attractions
    ranked_attractions = rank_attractions(request, attractions)

    log.record(
        "ranking",
        f"Ranked {len(ranked_attractions)} candidate attractions.",
        {
            "ranked_count": len(ranked_attractions),
        },
    )

    # Step 3: Allocate attractions across trip days
    activities = allocate_across_days(request, ranked_attractions, decision_log=log)

    log.record(
        "allocation",
        f"Allocated {len(activities)} activities across {request.days} days.",
        {
            "activity_count": len(activities),
            "trip_days": request.days,
        },
    )

    # Step 4: Repair budget if necessary
    activities, repair_changes = repair_budget(request, activities)

    for change in repair_changes:
        log.record(
            "budget_repair",
            change,
        )

    log.record(
        "budget_repair_summary",
        "Budget repair stage completed.",
        {
            "changes_made": len(repair_changes),
            "total_cost": sum(activity.estimated_cost for activity in activities),
            "budget": request.total_budget,
        },
    )

    # Step 5: Validate final itinerary
    violations = validate_itinerary(request, activities)

    if violations:
        log.record(
            "validation_failed",
            "Final itinerary failed constraint validation.",
            {
                "violations": violations,
            },
        )

        raise RuntimeError(
            "Planner generated an invalid itinerary: "
            + "; ".join(violations)
        )

    log.record(
        "validation_passed",
        "Final itinerary passed constraint validation.",
        {
            "activity_count": len(activities),
        },
    )

    return activities
