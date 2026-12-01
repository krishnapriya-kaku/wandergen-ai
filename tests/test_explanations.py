from src.models import TripRequest, Attraction
from src.scoring import score_attraction
from src.explanations import explain_attraction_score


def test_explanation_identifies_matched_preferences():

    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=5000,
        preferences=["nature"],
    )

    attraction = Attraction(
        attraction_id="A1",
        name="Botanical Garden",
        destination="Ooty",
        category="Nature",
        estimated_cost=100,
        duration_hours=2,
        rating=4.5,
        tags=["nature", "garden"],
    )

    breakdown = score_attraction(request, attraction)

    explanations = explain_attraction_score(
        request, attraction, breakdown
    )

    assert any(
        "nature" in explanation.lower()
        for explanation in explanations
    )

    assert any(
        "Final weighted score" in explanation
        for explanation in explanations
    )


def test_explanation_handles_unmatched_preferences():

    request = TripRequest(
        destination="Ooty",
        days=2,
        total_budget=5000,
        preferences=["adventure"],
    )

    attraction = Attraction(
        attraction_id="A2",
        name="Botanical Garden",
        destination="Ooty",
        category="Nature",
        estimated_cost=100,
        duration_hours=2,
        rating=4.5,
        tags=["nature", "garden"],
    )

    breakdown = score_attraction(request, attraction)

    explanations = explain_attraction_score(
        request, attraction, breakdown
    )

    assert any(
        "no direct preference match" in explanation.lower()
        for explanation in explanations
    )
