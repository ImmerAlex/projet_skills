"""Tests du skill demographie."""
import importlib.util
import os

import pytest

MAIN = os.path.join(os.path.dirname(__file__), "..", "skills", "demographie", "main.py")
_spec = importlib.util.spec_from_file_location("demo_main", MAIN)
demo_main = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo_main)


@pytest.mark.network
def test_demographie_cergy():
    res = demo_main.demographie_commune("95127")
    assert res["commune"] == "Cergy"
    assert res["population"] > 50000
    assert res["departement"] == "Val-d'Oise"
    # densite coherente avec population/surface
    assert res["densite_hab_km2"] == round(res["population"] / res["surface_km2"])


def test_public_api_stable():
    assert hasattr(demo_main, "demographie_commune")
    assert hasattr(demo_main, "main")
