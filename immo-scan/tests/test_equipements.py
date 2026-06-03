"""Tests du skill equipements."""
import importlib.util
import os

import pytest

MAIN = os.path.join(os.path.dirname(__file__), "..", "skills", "equipements", "main.py")
_spec = importlib.util.spec_from_file_location("equip_main", MAIN)
equip_main = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(equip_main)


def test_requete_overpass_bien_formee():
    q = equip_main._construire_requete(48.85, 2.35, 500)
    assert "[out:json]" in q
    assert "around:500,48.85,2.35" in q
    assert q.strip().endswith("out tags center;")


def test_categories_couvrent_les_familles_attendues():
    assert set(equip_main.CATEGORIES) >= {"ecoles", "sante", "commerces", "transports"}


@pytest.mark.network
def test_equipements_centre_paris():
    res = equip_main.equipements(48.8566, 2.3522, rayon=500)
    assert res["total"] > 0
    assert set(res["equipements"]) == set(equip_main.CATEGORIES)
