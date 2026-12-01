from src.retrieval import load_attractions, retrieve_attractions


def test_dataset_loads():
    attractions = load_attractions()

    assert len(attractions) >= 1
    assert all(isinstance(a.name, str) for a in attractions)


def test_destination_filtering():
    attractions = retrieve_attractions("Ooty")

    assert len(attractions) > 0
    assert all(a.destination == "Ooty" for a in attractions)


def test_case_insensitive_destination():
    attractions = retrieve_attractions("ooty")

    assert len(attractions) > 0


def test_unknown_destination():
    attractions = retrieve_attractions("Unknown City")

    assert attractions == []
