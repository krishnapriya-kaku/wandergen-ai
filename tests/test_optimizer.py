from src.models import TripRequest, Attraction
from src.optimizer import allocate_across_days


def test_optimizer_distributes_activities_across_days():

    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=5000,
        daily_start_time="09:00",
        daily_end_time="17:00",
    )

    attractions = [
        (Attraction(
            attraction_id="A1",
            name="Attraction 1",
            destination="Ooty",
            category="Nature",
            estimated_cost=100,
            duration_hours=3,
            rating=4.5,
        ), None),

        (Attraction(
            attraction_id="A2",
            name="Attraction 2",
            destination="Ooty",
            category="Nature",
            estimated_cost=100,
            duration_hours=3,
            rating=4.5,
        ), None),

        (Attraction(
            attraction_id="A3",
            name="Attraction 3",
            destination="Ooty",
            category="Nature",
            estimated_cost=100,
            duration_hours=3,
            rating=4.5,
        ), None),
    ]

    activities = allocate_across_days(request, attractions)

    days_used = {activity.day for activity in activities}

    assert len(activities) == 3
    assert len(days_used) == 2


def test_optimizer_respects_daily_schedule():

    request = TripRequest(
        destination="Ooty",
        days=1,
        total_budget=5000,
        daily_start_time="09:00",
        daily_end_time="17:00",
    )

    attractions = [
        (Attraction(
            attraction_id="A1",
            name="Attraction 1",
            destination="Ooty",
            category="Nature",
            estimated_cost=100,
            duration_hours=4,
            rating=4.5,
        ), None),

        (Attraction(
            attraction_id="A2",
            name="Attraction 2",
            destination="Ooty",
            category="Nature",
            estimated_cost=100,
            duration_hours=4,
            rating=4.5,
        ), None),
    ]

    activities = allocate_across_days(request, attractions)

    assert len(activities) == 1

    assert activities[0].end_time <= request.daily_end_time


def test_optimizer_prevents_duplicate_attractions():

    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=5000,
        daily_start_time="09:00",
        daily_end_time="17:00",
    )

    attraction = Attraction(
        attraction_id="A1",
        name="Attraction 1",
        destination="Ooty",
        category="Nature",
        estimated_cost=100,
        duration_hours=2,
        rating=4.5,
    )

    ranked = [
        (attraction, None),
        (attraction, None),
    ]

    activities = allocate_across_days(request, ranked)

    assert len(activities) == 1


def test_optimizer_skips_attractions_too_long_for_day():

    request = TripRequest(
        destination="Ooty",
        days=1,
        total_budget=5000,
        daily_start_time="09:00",
        daily_end_time="17:00",
    )

    attraction = Attraction(
        attraction_id="A1",
        name="Attraction 1",
        destination="Ooty",
        category="Nature",
        estimated_cost=100,
        duration_hours=9,
        rating=4.5,
    )

    activities = allocate_across_days(
        request,
        [(attraction, None)],
    )

    assert activities == []


def test_optimizer_accounts_for_break_between_activities():

    request = TripRequest(
        destination="Ooty",
        days=1,
        total_budget=5000,
        daily_start_time="09:00",
        daily_end_time="13:00",
    )

    attractions = [
        (Attraction(
            attraction_id="A1",
            name="Attraction 1",
            destination="Ooty",
            category="Nature",
            estimated_cost=100,
            duration_hours=2,
            rating=4.5,
        ), None),

        (Attraction(
            attraction_id="A2",
            name="Attraction 2",
            destination="Ooty",
            category="Nature",
            estimated_cost=100,
            duration_hours=2,
            rating=4.5,
        ), None),
    ]

    activities = allocate_across_days(request, attractions)

    assert len(activities) == 1
