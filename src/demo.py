from src.models import TripRequest
from src.planner import generate_itinerary
from src.evaluation import evaluate_itinerary


def main():
    request = TripRequest(
        destination="Ooty",
        days=3,
        total_budget=2000,
        travelers=2,
        preferences=["nature", "lake", "photography"],
        daily_start_time="09:00",
        daily_end_time="18:00",
    )

    itinerary = generate_itinerary(request)
    metrics = evaluate_itinerary(request, itinerary)

    print("\n" + "=" * 50)
    print("WANDERGEN | GENERATED TRAVEL PLAN")
    print("=" * 50)

    for day in range(1, request.days + 1):
        day_activities = [
            activity for activity in itinerary
            if activity.day == day
        ]

        print(f"\nDAY {day}")

        if not day_activities:
            print("No activities scheduled.")
            continue

        for activity in day_activities:
            print(
                f"{activity.start_time} - {activity.end_time} | "
                f"{activity.name} | "
                f"{activity.category} | "
                f"Rs. {activity.estimated_cost}"
            )

    print("\n" + "=" * 50)
    print("EVALUATION REPORT")
    print("=" * 50)

    print(f"Attractions selected: {metrics['total_attractions']}")
    print(f"Total estimated cost: Rs. {metrics['total_cost']}")
    print(
        f"Budget utilization: "
        f"{metrics['budget_utilization'] * 100:.2f}%"
    )
    print(
        f"Activity hours: "
        f"{metrics['total_activity_hours']}"
    )
    print(
        f"Schedule utilization: "
        f"{metrics['schedule_utilization'] * 100:.2f}%"
    )
    print(
        f"Preference coverage: "
        f"{metrics['preference_coverage'] * 100:.2f}%"
    )
    print(
        f"Constraint violations: "
        f"{metrics['constraint_violations']}"
    )

    if metrics["violations"]:
        for violation in metrics["violations"]:
            print(f"- {violation}")

    print("=" * 50)


if __name__ == "__main__":
    main()
