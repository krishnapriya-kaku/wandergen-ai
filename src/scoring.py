from dataclasses import dataclass

from src.models import TripRequest, Attraction


@dataclass
class ScoreBreakdown:
    preference_score: float
    rating_score: float
    cost_score: float
    duration_score: float
    total_score: float


def score_attraction(
    request: TripRequest,
    attraction: Attraction,
) -> ScoreBreakdown:
    # 1. Preference matching
    preferences = {p.strip().lower() for p in request.preferences}
    attraction_tags = {t.strip().lower() for t in attraction.tags}
    category = attraction.category.strip().lower()

    matched_preferences = preferences.intersection(attraction_tags | {category})

    preference_score = (
        len(matched_preferences) / len(preferences)
        if preferences
        else 0.5
    )

    # 2. Rating normalization (ratings are assumed to be on a 0-5 scale)
    rating_score = (
        attraction.rating / 5.0
        if attraction.rating is not None
        else 0.5
    )

    # 3. Cost affordability
    daily_budget = request.total_budget / request.days

    # Approximate allowance for one attraction from a daily budget.
    attraction_budget = daily_budget / 3

    if attraction_budget <= 0:
        cost_score = 0.0
    else:
        cost_score = max(
            0.0,
            min(1.0, 1.0 - attraction.estimated_cost / attraction_budget),
        )

    # 4. Duration feasibility
    available_hours = (
        (
            int(request.daily_end_time[:2])
            + int(request.daily_end_time[3:5]) / 60
        )
        -
        (
            int(request.daily_start_time[:2])
            + int(request.daily_start_time[3:5]) / 60
        )
    )

    duration_score = (
        max(0.0, min(1.0, 1.0 - attraction.duration_hours / available_hours))
        if available_hours > 0
        else 0.0
    )

    # Weighted score
    total_score = (
        0.40 * preference_score
        + 0.25 * rating_score
        + 0.20 * cost_score
        + 0.15 * duration_score
    )

    return ScoreBreakdown(
        preference_score=round(preference_score, 4),
        rating_score=round(rating_score, 4),
        cost_score=round(cost_score, 4),
        duration_score=round(duration_score, 4),
        total_score=round(total_score, 4),
    )


def rank_attractions(
    request: TripRequest,
    attractions: list[Attraction],
) -> list[tuple[Attraction, ScoreBreakdown]]:
    scored = [
        (attraction, score_attraction(request, attraction))
        for attraction in attractions
    ]

    return sorted(
        scored,
        key=lambda item: item[1].total_score,
        reverse=True,
    )
