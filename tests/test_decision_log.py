from src.decision_log import PlanningDecisionLog


def test_decision_log_records_events():
    log = PlanningDecisionLog()

    log.record(
        "retrieval",
        "Retrieved 5 attractions.",
        {"candidate_count": 5},
    )

    assert len(log) == 1
    assert log.events[0].event_type == "retrieval"
    assert log.events[0].message == "Retrieved 5 attractions."
    assert log.events[0].details["candidate_count"] == 5


def test_decision_log_serializes_events():
    log = PlanningDecisionLog()

    log.record(
        "validation_passed",
        "Itinerary passed validation.",
        {"activity_count": 3},
    )

    result = log.to_dict()

    assert result == [
        {
            "event_type": "validation_passed",
            "message": "Itinerary passed validation.",
            "details": {"activity_count": 3},
        }
    ]


def test_decision_log_starts_empty():
    log = PlanningDecisionLog()

    assert len(log) == 0
    assert log.to_dict() == []
from src.models import TripRequest
from src.planner import generate_itinerary
from src.decision_log import PlanningDecisionLog


def test_planner_records_decision_events():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=5000,
        travelers=1,
        preferences=["nature"],
    )

    log = PlanningDecisionLog()

    activities = generate_itinerary(request, decision_log=log)

    event_types = [event.event_type for event in log.events]

    assert "retrieval" in event_types
    assert "ranking" in event_types
    assert "allocation" in event_types
    assert "budget_repair_summary" in event_types
    assert "validation_passed" in event_types

    assert len(activities) > 0
