from src.models import TripRequest, ItineraryActivity
from src.constraints import validate_itinerary


def make_request():
    return TripRequest(
        destination="Ooty",
        days=2,
        total_budget=10000,
        travelers=2,
        preferences=["nature"],
        daily_start_time="09:00",
        daily_end_time="21:00",
    )


def make_activity(
    attraction_id="A1",
    name="Botanical Garden",
    day=1,
    start="09:00",
    end="11:00",
    cost=1000,
):
    return ItineraryActivity(
        attraction_id=attraction_id,
        name=name,
        day=day,
        start_time=start,
        end_time=end,
        estimated_cost=cost,
        category="Nature",
    )


def test_valid_itinerary():
    request = make_request()
    activities = [
        make_activity("A1", "Garden", 1, "09:00", "11:00", 1000),
        make_activity("A2", "Lake", 1, "12:00", "14:00", 1500),
    ]

    assert validate_itinerary(request, activities) == []


def test_budget_overflow():
    request = make_request()
    activities = [
        make_activity("A1", "Garden", cost=6000),
        make_activity("A2", "Lake", day=2, cost=5000),
    ]

    violations = validate_itinerary(request, activities)

    assert any("Budget exceeded" in v for v in violations)


def test_schedule_overlap():
    request = make_request()
    activities = [
        make_activity("A1", "Garden", 1, "09:00", "12:00"),
        make_activity("A2", "Lake", 1, "11:00", "13:00"),
    ]

    violations = validate_itinerary(request, activities)

    assert any("Schedule overlap" in v for v in violations)


def test_duplicate_attraction():
    request = make_request()
    activities = [
        make_activity("A1", "Garden", 1, "09:00", "11:00"),
        make_activity("A1", "Garden Again", 2, "10:00", "12:00"),
    ]

    violations = validate_itinerary(request, activities)

    assert any("Duplicate attraction" in v for v in violations)


def test_activity_beyond_trip_duration():
    request = make_request()
    activities = [
        make_activity("A1", "Garden", day=3),
    ]

    violations = validate_itinerary(request, activities)

    assert any("beyond the 2-day trip" in v for v in violations)
from src.models import TripRequest, ItineraryActivity
from src.constraints import validate_itinerary


def test_nested_overlap_detection():
    request = TripRequest(
        destination="Ooty",
        days=1,
        total_budget=10000,
        daily_start_time="09:00",
        daily_end_time="21:00",
    )

    activities = [
        ItineraryActivity(
            attraction_id="A1",
            name="Long Activity",
            day=1,
            start_time="09:00",
            end_time="15:00",
            estimated_cost=1000,
            category="Nature",
        ),
        ItineraryActivity(
            attraction_id="A2",
            name="Short Activity",
            day=1,
            start_time="10:00",
            end_time="11:00",
            estimated_cost=500,
            category="Nature",
        ),
        ItineraryActivity(
            attraction_id="A3",
            name="Another Activity",
            day=1,
            start_time="12:00",
            end_time="13:00",
            estimated_cost=500,
            category="Nature",
        ),
    ]

    violations = validate_itinerary(request, activities)

    assert any("Schedule overlap" in v for v in violations)
