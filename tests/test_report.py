from src.models import TripRequest, ItineraryActivity
from src.decision_log import PlanningDecisionLog
from src.report import generate_planning_report


def test_report_contains_trip_overview_and_itinerary():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=1000,
        preferences=["nature"],
        daily_start_time="09:00",
        daily_end_time="18:00",
    )

    activities = [
        ItineraryActivity(
            attraction_id="OOTY001",
            name="Botanical Garden",
            day=1,
            start_time="09:00",
            end_time="11:00",
            estimated_cost=200,
            category="Garden",
        )
    ]

    report = generate_planning_report(request, activities)

    assert "WanderGen Planning Report: Ooty" in report
    assert "Trip Overview" in report
    assert "Botanical Garden" in report
    assert "### Day 2" in report
    assert "No activities scheduled." in report
    assert "Evaluation" in report
    assert "Constraint violations: 0" in report


def test_report_includes_decision_log():
    request = TripRequest(
        destination="Ooty",
        days=1,
        total_budget=1000,
        preferences=["nature"],
    )

    activities = []

    log = PlanningDecisionLog()
    log.record("retrieval", "Retrieved 10 attractions.")
    log.record("budget_repair", "Removed an expensive attraction.")

    report = generate_planning_report(request, activities, log)

    assert "retrieval" in report
    assert "Retrieved 10 attractions." in report
    assert "budget_repair" in report
    assert "Removed an expensive attraction." in report


def test_report_without_decision_log():
    request = TripRequest(
        destination="Unknown City",
        days=1,
        total_budget=1000,
        preferences=["nature"],
    )

    report = generate_planning_report(request, [])

    assert "No decision log was provided." in report
    assert "Constraint violations: 0" in report
