from src.models import TripRequest, ItineraryActivity
from src.evaluation import evaluate_itinerary
from src.decision_log import PlanningDecisionLog


def generate_planning_report(
    request: TripRequest,
    activities: list[ItineraryActivity],
    decision_log: PlanningDecisionLog | None = None,
) -> str:
    metrics = evaluate_itinerary(request, activities)

    lines = [
        f"# WanderGen Planning Report: {request.destination}",
        "",
        "## Trip Overview",
        f"- Destination: {request.destination}",
        f"- Duration: {request.days} days",
        f"- Budget: {request.total_budget}",
        f"- Activities planned: {metrics['total_attractions']}",
        "",
        "## Itinerary",
    ]

    for day in range(1, request.days + 1):
        lines.extend(["", f"### Day {day}"])

        day_activities = [
            activity
            for activity in activities
            if activity.day == day
        ]

        if not day_activities:
            lines.append("- No activities scheduled.")
            continue

        for activity in sorted(
            day_activities,
            key=lambda item: item.start_time,
        ):
            lines.append(
                f"- {activity.start_time} to {activity.end_time}: "
                f"{activity.name} "
                f"(Estimated cost: {activity.estimated_cost})"
            )

    lines.extend([
        "",
        "## Evaluation",
        f"- Total estimated cost: {metrics['total_cost']}",
        f"- Budget utilization: {metrics['budget_utilization']:.1%}",
        f"- Total activity hours: {metrics['total_activity_hours']}",
        f"- Schedule utilization: {metrics['schedule_utilization']:.1%}",
        f"- Preference coverage: {metrics['preference_coverage']:.1%}",
        f"- Constraint violations: {metrics['constraint_violations']}",
        "",
        "## Spatial Evaluation",
        f"- Estimated total straight-line distance: "
        f"{metrics['estimated_total_distance_km']} km",
        f"- Distance coverage: {metrics['distance_coverage']:.1%}",
        f"- Transitions calculated: "
        f"{metrics['distance_transitions_calculated']}",
        f"- Transitions missing coordinates: "
        f"{metrics['distance_transitions_missing']}",
    ])

    for day, distance in metrics["estimated_daily_distances_km"].items():
        lines.append(
            f"- Day {day} estimated distance: {distance} km"
        )

    lines.append(
        "- Distances are straight-line estimates, not road distances."
    )

    if metrics["violations"]:
        lines.extend(["", "### Constraint Violations"])
        lines.extend(f"- {violation}" for violation in metrics["violations"])

    lines.extend(["", "## Planning Decisions"])

    if decision_log and len(decision_log):
        for event in decision_log.events:
            lines.append(f"- **{event.event_type}**: {event.message}")
    else:
        lines.append("- No decision log was provided.")

    return "\n".join(lines)
