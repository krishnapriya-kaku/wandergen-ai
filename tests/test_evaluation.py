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
from src.models import TripRequest, ItineraryActivity
from src.evaluation import evaluate_itinerary


def test_preference_coverage_uses_attraction_tags():
    request = TripRequest(
        destination="Ooty",
        days=1,
        total_budget=500,
        preferences=["photography", "nature"],
        daily_start_time="09:00",
        daily_end_time="18:00",
    )

    activities = [
        ItineraryActivity(
            attraction_id="OOTY009",
            name="Shooting Point",
            day=1,
            start_time="09:00",
            end_time="10:00",
            estimated_cost=100,
            category="Viewpoint",
        )
    ]

    metrics = evaluate_itinerary(request, activities)

    assert metrics["preference_coverage"] == 1.0

def test_spatial_metrics_calculate_distance_and_coverage(monkeypatch):
    from src.models import Attraction, ItineraryActivity
    import src.evaluation as evaluation

    attractions = [
        Attraction(
            attraction_id="A",
            name="A",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=0,
        ),
        Attraction(
            attraction_id="B",
            name="B",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=1,
        ),
        Attraction(
            attraction_id="C",
            name="C",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=2,
        ),
    ]

    monkeypatch.setattr(
        evaluation,
        "retrieve_attractions",
        lambda destination: attractions,
    )

    request = TripRequest(
        destination="Test",
        days=1,
        total_budget=1000,
        preferences=[],
        daily_start_time="09:00",
        daily_end_time="18:00",
    category="Test",
    )

    activities = [
        ItineraryActivity(
            attraction_id="A",
            name="A",
            day=1,
            start_time="09:00",
            end_time="10:00",
        category="Test",
        ),
        ItineraryActivity(
            attraction_id="B",
            name="B",
            day=1,
            start_time="10:30",
            end_time="11:30",
        category="Test",
        ),
        ItineraryActivity(
            attraction_id="C",
            name="C",
            day=1,
            start_time="12:00",
            end_time="13:00",
        category="Test",
        ),
    ]

    metrics = evaluation.evaluate_itinerary(request, activities)

    assert metrics["distance_transitions_calculated"] == 2
    assert metrics["distance_transitions_missing"] == 0
    assert metrics["distance_coverage"] == 1.0
    assert metrics["estimated_daily_distances_km"][1] == 222.39
    assert metrics["estimated_total_distance_km"] == 222.39


def test_spatial_metrics_count_missing_coordinates(monkeypatch):
    from src.models import Attraction, ItineraryActivity
    import src.evaluation as evaluation

    attractions = [
        Attraction(
            attraction_id="A",
            name="A",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=0,
        ),
        Attraction(
            attraction_id="B",
            name="B",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=None,
            longitude=None,
        ),
        Attraction(
            attraction_id="C",
            name="C",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=1,
        ),
    ]

    monkeypatch.setattr(
        evaluation,
        "retrieve_attractions",
        lambda destination: attractions,
    )

    request = TripRequest(
        destination="Test",
        days=1,
        total_budget=1000,
        preferences=[],
    )

    activities = [
        ItineraryActivity(
            attraction_id="A",
            name="A",
            day=1,
            start_time="09:00",
            end_time="10:00",
        category="Test",
        ),
        ItineraryActivity(
            attraction_id="B",
            name="B",
            day=1,
            start_time="10:30",
            end_time="11:30",
        category="Test",
        ),
        ItineraryActivity(
            attraction_id="C",
            name="C",
            day=1,
            start_time="12:00",
            end_time="13:00",
        category="Test",
        ),
    ]

    metrics = evaluation.evaluate_itinerary(request, activities)

    assert metrics["distance_transitions_calculated"] == 0
    assert metrics["distance_transitions_missing"] == 2
    assert metrics["distance_coverage"] == 0.0
    assert metrics["estimated_total_distance_km"] == 0.0


def test_spatial_metrics_separate_distances_by_day(monkeypatch):
    from src.models import Attraction, ItineraryActivity
    import src.evaluation as evaluation

    attractions = [
        Attraction(
            attraction_id="A",
            name="A",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=0,
        ),
        Attraction(
            attraction_id="B",
            name="B",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=1,
        ),
        Attraction(
            attraction_id="C",
            name="C",
            destination="Test",
            category="Test",
            duration_hours=1,
            latitude=0,
            longitude=2,
        ),
    ]

    monkeypatch.setattr(
        evaluation,
        "retrieve_attractions",
        lambda destination: attractions,
    )

    request = TripRequest(
        destination="Test",
        days=2,
        total_budget=1000,
        preferences=[],
    )

    activities = [
        ItineraryActivity(
            attraction_id="A",
            name="A",
            day=1,
            start_time="09:00",
            end_time="10:00",
        category="Test",
        ),
        ItineraryActivity(
            attraction_id="B",
            name="B",
            day=2,
            start_time="09:00",
            end_time="10:00",
        category="Test",
        ),
        ItineraryActivity(
            attraction_id="C",
            name="C",
            day=2,
            start_time="10:30",
            end_time="11:30",
        category="Test",
        ),
    ]

    metrics = evaluation.evaluate_itinerary(request, activities)

    assert metrics["estimated_daily_distances_km"][1] == 0.0
    assert metrics["estimated_daily_distances_km"][2] == 111.195
    assert metrics["estimated_total_distance_km"] == 111.195
    assert metrics["distance_transitions_calculated"] == 1
    assert metrics["distance_transitions_missing"] == 0
