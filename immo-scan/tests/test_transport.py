"""Tests du skill transport."""
import importlib.util
import os

import pytest

MAIN = os.path.join(os.path.dirname(__file__), "..", "skills", "transport", "main.py")
_spec = importlib.util.spec_from_file_location("transport_main", MAIN)
transport_main = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(transport_main)


def test_haversine_distance_connue():
    # ~111 km entre 1 degre de latitude
    d = transport_main._haversine(48.0, 2.0, 49.0, 2.0)
    assert 110000 < d < 112000


def test_haversine_meme_point():
    assert transport_main._haversine(48.85, 2.35, 48.85, 2.35) == 0


@pytest.mark.network
def test_transport_centre_paris():
    res = transport_main.transport(48.8566, 2.3522, rayon=1000)
    assert res["stations"], "Paris centre doit avoir des stations"
    # tri par distance croissante
    distances = [s["distance_m"] for s in res["stations"]]
    assert distances == sorted(distances)
    assert res["nb_arrets_bus"] > 0
