from types import SimpleNamespace
from src.geographic_clustering import cluster_attractions_by_day


def make_attraction(name, lat=None, lon=None):
    return SimpleNamespace(name=name, latitude=lat, longitude=lon)


def test_clusters_all_attractions():
    attractions = [
        make_attraction("A", 11.40, 76.70),
        make_attraction("B", 11.41, 76.71),
        make_attraction("C", 11.50, 76.60),
        make_attraction("D", 11.51, 76.61),
    ]
    clusters = cluster_attractions_by_day(attractions, 2)
    assert len(clusters) == 2
    assert sum(map(len, clusters)) == 4


def test_nearby_attractions_cluster_together():
    attractions = [
        make_attraction("A", 11.40, 76.70),
        make_attraction("B", 11.401, 76.701),
        make_attraction("C", 11.50, 76.60),
        make_attraction("D", 11.501, 76.601),
    ]
    clusters = cluster_attractions_by_day(attractions, 2)
    grouped_names = [{a.name for a in cluster} for cluster in clusters]
    assert any({"A", "B"} <= group for group in grouped_names)
    assert any({"C", "D"} <= group for group in grouped_names)


def test_missing_coordinates_handled():
    attractions = [
        make_attraction("A", 11.40, 76.70),
        make_attraction("B", 11.50, 76.60),
        make_attraction("C"),
    ]
    clusters = cluster_attractions_by_day(attractions, 2)
    assert sum(map(len, clusters)) == 3


def test_empty_input():
    assert cluster_attractions_by_day([], 2) == [[], []]


def test_invalid_days():
    try:
        cluster_attractions_by_day([], 0)
        assert False
    except ValueError:
        pass
