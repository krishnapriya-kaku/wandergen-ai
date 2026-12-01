from src.distance import haversine_distance_km


def optimize_route_order(attractions: list) -> list:
    """Reorder attractions using a nearest-neighbor distance heuristic."""

    if len(attractions) <= 1:
        return list(attractions)

    remaining = list(attractions)
    route = [remaining.pop(0)]

    while remaining:
        current = route[-1]

        current_lat = getattr(current, "latitude", None)
        current_lon = getattr(current, "longitude", None)

        best_index = None
        best_distance = float("inf")

        if current_lat is not None and current_lon is not None:
            for index, candidate in enumerate(remaining):
                candidate_lat = getattr(candidate, "latitude", None)
                candidate_lon = getattr(candidate, "longitude", None)

                if candidate_lat is None or candidate_lon is None:
                    continue

                distance = haversine_distance_km(
                    current_lat,
                    current_lon,
                    candidate_lat,
                    candidate_lon,
                )

                if distance is not None and distance < best_distance:
                    best_distance = distance
                    best_index = index

        if best_index is None:
            next_attraction = remaining.pop(0)
        else:
            next_attraction = remaining.pop(best_index)

        route.append(next_attraction)

    return route
