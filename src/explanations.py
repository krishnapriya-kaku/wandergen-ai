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


def explain_attraction_decision(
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
            f"{attraction.name} was considered relevant because it matches "
            f"your preferences: {', '.join(sorted(matched_preferences))}."
        )
    else:
        explanations.append(
            f"{attraction.name} has no direct match with your requested "
            "preferences, but it was evaluated using the scoring system."
        )

    if attraction.rating is not None:
        explanations.append(
            f"It has a dataset rating of {attraction.rating}, "
            f"contributing {breakdown.rating_score:.2f} to its rating score."
        )
    else:
        explanations.append(
            "Its rating is unavailable, so the scoring system used "
            "its default rating treatment."
        )

    explanations.append(
        f"Its estimated cost is {attraction.estimated_cost} "
        f"{request.currency}, and its estimated duration is "
        f"{attraction.duration_hours:g} hours."
    )

    explanations.append(
        f"Its final weighted score is {breakdown.total_score:.2f}."
    )

    return explanations

