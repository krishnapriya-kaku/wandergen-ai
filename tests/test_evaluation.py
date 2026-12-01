from src.models import TripRequest
from src.planner import generate_itinerary
from src.evaluation import evaluate_itinerary


def test_evaluation_metrics():
    request = TripRequest(
        destination="Ooty",
        days=3,
        total_budget=2000,
        preferences=["nature", "lake"],
    )

    activities = generate_itinerary(request)

    metrics = evaluate_itinerary(request, activities)

    assert metrics["total_attractions"] == len(activities)
    assert metrics["total_cost"] >= 0
    assert 0 <= metrics["budget_utilization"] <= 1
    assert metrics["total_activity_hours"] > 0
    assert 0 <= metrics["schedule_utilization"] <= 1
    assert 0 <= metrics["preference_coverage"] <= 1
    assert metrics["constraint_violations"] == 0


def test_empty_itinerary_evaluation():
    request = TripRequest(
        destination="Unknown City",
        days=2,
        total_budget=1000,
        preferences=["nature"],
    )

    metrics = evaluate_itinerary(request, [])

    assert metrics["total_attractions"] == 0
    assert metrics["total_cost"] == 0
    assert metrics["budget_utilization"] == 0
    assert metrics["total_activity_hours"] == 0
    assert metrics["schedule_utilization"] == 0
    assert metrics["preference_coverage"] == 0
    assert metrics["constraint_violations"] == 0
