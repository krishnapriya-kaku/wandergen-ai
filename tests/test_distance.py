import pytest

from src.distance import haversine_distance_km


def test_same_location_distance_is_zero():
    distance = haversine_distance_km(11.4, 76.7, 11.4, 76.7)
    assert distance == pytest.approx(0.0)


def test_distance_between_ooty_attractions():
    distance = haversine_distance_km(
        11.4186235, 76.71094368,
        11.4066454, 76.6884032,
    )
    assert distance is not None
    assert 2.0 < distance < 3.0


def test_missing_coordinates_returns_none():
    assert haversine_distance_km(11.4, 76.7, None, None) is None


def test_invalid_latitude_raises_error():
    with pytest.raises(ValueError):
        haversine_distance_km(95, 76.7, 11.4, 76.7)


def test_invalid_longitude_raises_error():
    with pytest.raises(ValueError):
        haversine_distance_km(11.4, 181, 11.4, 76.7)
