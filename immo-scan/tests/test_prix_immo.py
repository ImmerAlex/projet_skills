"""Tests du skill prix-immo."""
import importlib.util
import os

import pytest

MAIN = os.path.join(os.path.dirname(__file__), "..", "skills", "prix-immo", "main.py")
_spec = importlib.util.spec_from_file_location("prix_main", MAIN)
prix_main = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prix_main)


def test_departement_metropole():
    assert prix_main._departement("95127") == "95"


def test_departement_corse():
    assert prix_main._departement("2A004") == "2A"


def test_departement_dom():
    assert prix_main._departement("97411") == "974"


@pytest.mark.network
def test_prix_cergy_appartement():
    res = prix_main.prix_commune("95127", "Appartement")
    assert res["nb_ventes"] > 10
    # Cergy : prix au m2 plausible pour un appartement
    assert 1500 < res["prix_m2_median"] < 6000
    assert res["prix_m2_min"] <= res["prix_m2_median"] <= res["prix_m2_max"]
