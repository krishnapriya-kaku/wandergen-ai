from src.models import TripRequest, ItineraryActivity
from src.repair import repair_budget


def test_budget_repair_replaces_or_removes_activities_until_budget_is_met():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=500,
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
            estimated_cost=300,
            category="Nature",
        ),
        ItineraryActivity(
            attraction_id="OOTY002",
            name="Ooty Lake",
            day=1,
            start_time="11:30",
            end_time="13:30",
            estimated_cost=300,
            category="Lake",
        ),
    ]

    repaired, changes = repair_budget(request, activities)

    total_cost = sum(activity.estimated_cost for activity in repaired)

    assert total_cost <= request.total_budget
    assert len(repaired) > 0
    assert len(changes) > 0


def test_budget_repair_does_nothing_when_budget_is_satisfied():
    request = TripRequest(
        destination="Ooty",
        days=1,
        total_budget=1000,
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
            estimated_cost=150,
            category="Nature",
        )
    ]

    repaired, changes = repair_budget(request, activities)

    assert repaired == activities
    assert changes == []


def test_budget_repair_prefers_replacement_when_possible():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=500,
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
            estimated_cost=300,
            category="Nature",
        ),
        ItineraryActivity(
            attraction_id="OOTY002",
            name="Ooty Lake",
            day=1,
            start_time="11:30",
            end_time="13:30",
            estimated_cost=300,
            category="Lake",
        ),
    ]

    repaired, changes = repair_budget(request, activities)

    names = [activity.name for activity in repaired]
    total_cost = sum(activity.estimated_cost for activity in repaired)

    assert "Doddabetta Peak" in names
    assert "Botanical Garden" not in names
    assert len(repaired) == 2
    assert total_cost <= request.total_budget
    replacement_message = next(change for change in changes if "Replaced" in change)
    assert "saved" in replacement_message
    assert "replacement score" in replacement_message


