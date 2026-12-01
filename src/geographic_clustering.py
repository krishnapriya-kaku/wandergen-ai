from src.distance import haversine_distance_km


def cluster_attractions_by_day(attractions: list, days: int) -> list[list]:
    """Group attractions into geographically compact day clusters."""

    if days <= 0:
        raise ValueError("Days must be greater than zero.")

    if not attractions:
        return [[] for _ in range(days)]

    clusters = [[] for _ in range(days)]

    geo_attractions = [
        attraction
        for attraction in attractions
        if getattr(attraction, "latitude", None) is not None
        and getattr(attraction, "longitude", None) is not None
    ]

    non_geo_attractions = [
        attraction
        for attraction in attractions
        if getattr(attraction, "latitude", None) is None
        or getattr(attraction, "longitude", None) is None
    ]

    if not geo_attractions:
        for index, attraction in enumerate(attractions):
            clusters[index % days].append(attraction)
        return clusters

    # Select geographically spread initial seeds.
    seeds = [geo_attractions[0]]

    while len(seeds) < min(days, len(geo_attractions)):
        best_candidate = None
        best_distance = -1

        for candidate in geo_attractions:
            if candidate in seeds:
                continue

            nearest_seed_distance = min(
                haversine_distance_km(
                    candidate.latitude,
                    candidate.longitude,
                    seed.latitude,
                    seed.longitude,
                )
                for seed in seeds
            )

            if nearest_seed_distance is not None and nearest_seed_distance > best_distance:
                best_distance = nearest_seed_distance
                best_candidate = candidate

        if best_candidate is None:
            break

        seeds.append(best_candidate)

    # Assign each attraction to its nearest seed.
    for attraction in geo_attractions:
        nearest_cluster = min(
            range(len(seeds)),
            key=lambda index: haversine_distance_km(
                attraction.latitude,
                attraction.longitude,
                seeds[index].latitude,
                seeds[index].longitude,
            ),
        )
        clusters[nearest_cluster].append(attraction)

    # Spread attractions without coordinates across clusters.
    for index, attraction in enumerate(non_geo_attractions):
        clusters[index % days].append(attraction)

    return clusters
