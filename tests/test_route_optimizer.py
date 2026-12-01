from src.models import Attraction
from src.route_optimizer import optimize_route_order


def make_attraction(attraction_id, lat=None, lon=None):
    return Attraction(
        attraction_id=attraction_id,
        name=attraction_id,
        destination="Ooty",
        category="Test",
        duration_hours=1,
        latitude=lat,
        longitude=lon,
    )


def test_route_optimizer_returns_empty_list():
    assert optimize_route_order([]) == []


def test_route_optimizer_returns_single_attraction():
    a = make_attraction("A", 11.4, 76.7)
    assert optimize_route_order([a]) == [a]


def test_route_optimizer_selects_nearest_next_attraction():
    a = make_attraction("A", 11.4, 76.7)
    b = make_attraction("B", 11.5, 76.7)
    c = make_attraction("C", 11.401, 76.701)

    result = optimize_route_order([a, b, c])

    assert [x.attraction_id for x in result] == ["A", "C", "B"]


def test_route_optimizer_handles_missing_coordinates():
    a = make_attraction("A", 11.4, 76.7)
    b = make_attraction("B")
    c = make_attraction("C", 11.401, 76.701)

    result = optimize_route_order([a, b, c])

    assert result[0].attraction_id == "A"
    assert result[1].attraction_id == "C"
    assert result[2].attraction_id == "B"


def test_route_optimizer_preserves_all_attractions():
    attractions = [
        make_attraction("A", 11.4, 76.7),
        make_attraction("B", 11.5, 76.7),
        make_attraction("C", 11.401, 76.701),
        make_attraction("D", 11.402, 76.702),
    ]

    result = optimize_route_order(attractions)

    assert sorted(x.attraction_id for x in result) == ["A", "B", "C", "D"]


def test_route_optimizer_reduces_total_distance():
    from src.distance import haversine_distance_km

    attractions = [
        make_attraction("A", 11.4, 76.7),
        make_attraction("B", 11.5, 76.7),
        make_attraction("C", 11.401, 76.701),
    ]

    optimized = optimize_route_order(attractions)

    def route_distance(route):
        total = 0.0
        for first, second in zip(route, route[1:]):
            distance = haversine_distance_km(
                first.latitude,
                first.longitude,
                second.latitude,
                second.longitude,
            )
            total += distance
        return total

    assert route_distance(optimized) < route_distance(attractions)
