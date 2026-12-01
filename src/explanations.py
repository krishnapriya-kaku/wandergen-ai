from src.models import TripRequest, Attraction
from src.scoring import ScoreBreakdown


def explain_attraction_score(
    request: TripRequest,
    attraction: Attraction,
    breakdown: ScoreBreakdown,
) -> list[str]:

    explanations = []

    requested_preferences = {
        preference.lower()
        for preference in request.preferences
    }

    attraction_tags = {
        tag.lower()
        for tag in attraction.tags
    }

    attraction_category = attraction.category.lower()

    matched_preferences = (
        requested_preferences
        & (attraction_tags | {attraction_category})
    )

    if matched_preferences:
        explanations.append(
            "Preference match: "
            + ", ".join(sorted(matched_preferences))
        )
    else:
        explanations.append(
            "Preference match: no direct preference match found"
        )

    if attraction.rating is not None:
        explanations.append(
            f"Rating contribution: {breakdown.rating_score:.2f}"
        )
    else:
        explanations.append(
            "Rating contribution: default score used because rating is unavailable"
        )

    explanations.append(
        f"Cost contribution: {breakdown.cost_score:.2f}"
    )

    explanations.append(
        f"Duration contribution: {breakdown.duration_score:.2f}"
    )

    explanations.append(
        f"Preference contribution: {breakdown.preference_score:.2f}"
    )

    explanations.append(
        f"Final weighted score: {breakdown.total_score:.2f}"
    )

    return explanations
