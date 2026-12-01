from src.models import TripRequest, Attraction
from src.scoring import score_attraction, rank_attractions


def test_preference_matching():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=10000,
        preferences=["nature", "lake"],
    )

    attraction = Attraction(
        attraction_id="A1",
        name="Ooty Lake",
        destination="Ooty",
        category="Nature",
        estimated_cost=500,
        duration_hours=2,
        rating=4.5,
        tags=["lake", "boating"],
    )

    score = score_attraction(request, attraction)

    assert score.preference_score == 1.0


def test_rating_normalization():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=10000,
    )

    attraction = Attraction(
        attraction_id="A1",
        name="Test Attraction",
        destination="Ooty",
        category="Nature",
        estimated_cost=100,
        duration_hours=2,
        rating=5,
    )

    score = score_attraction(request, attraction)

    assert score.rating_score == 1.0


def test_ranking():
    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=10000,
        preferences=["nature"],
    )

    expensive = Attraction(
        attraction_id="A1",
        name="Expensive Place",
        destination="Ooty",
        category="Nature",
        estimated_cost=5000,
        duration_hours=5,
        rating=3,
        tags=["nature"],
    )

    affordable = Attraction(
        attraction_id="A2",
        name="Affordable Place",
        destination="Ooty",
        category="Nature",
        estimated_cost=300,
        duration_hours=2,
        rating=4.5,
        tags=["nature"],
    )

    ranked = rank_attractions(request, [expensive, affordable])

    assert ranked[0][0].name == "Affordable Place"
