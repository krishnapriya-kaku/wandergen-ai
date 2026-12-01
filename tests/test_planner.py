from src.models import TripRequest
from src.planner import generate_itinerary
from src.constraints import validate_itinerary


def test_planner_generates_activities():
    request = TripRequest(
        destination="Ooty",
        days=3,
        total_budget=2000,
        preferences=["nature", "lake"],
    )

    activities = generate_itinerary(request)

    assert len(activities) > 0
    assert all(activity.day <= request.days for activity in activities)


def test_planner_respects_budget():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=500,
        preferences=["nature"],
    )

    activities = generate_itinerary(request)

    assert sum(
        activity.estimated_cost for activity in activities
    ) <= request.total_budget


def test_planner_respects_schedule():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=2000,
        daily_start_time="09:00",
        daily_end_time="18:00",
    )

    activities = generate_itinerary(request)

    violations = validate_itinerary(request, activities)

    assert violations == []


def test_unknown_destination_returns_empty_itinerary():
    request = TripRequest(
        destination="Unknown City",
        days=2,
        total_budget=2000,
    )

    activities = generate_itinerary(request)

    assert activities == []
from src.models import TripRequest
from src.planner import generate_itinerary


def test_integrated_planner_repairs_budget():
    request = TripRequest(
        destination="Ooty",
        days=3,
        total_budget=500,
        preferences=["nature", "lake"],
        daily_start_time="09:00",
        daily_end_time="18:00",
    )

    itinerary = generate_itinerary(request)

    total_cost = sum(
        activity.estimated_cost for activity in itinerary
    )

    assert total_cost <= request.total_budget
