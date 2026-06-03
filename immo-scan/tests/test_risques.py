"""Tests du skill risques."""
import importlib.util
import os

import pytest

MAIN = os.path.join(os.path.dirname(__file__), "..", "skills", "risques", "main.py")
_spec = importlib.util.spec_from_file_location("risques_main", MAIN)
risques_main = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(risques_main)


@pytest.mark.network
def test_risques_aix_en_provence():
    res = risques_main.risques_commune("13001")
    assert res["code_insee"] == "13001"
    # Aix-en-Provence est en zone sismique moyenne et recense plusieurs risques
    assert res["risques_recenses"], "doit lister des risques recenses"
    assert "Inondation" in res["risques_recenses"]
    assert res["zonage_sismique"].startswith("4")


def test_public_api_stable():
    assert hasattr(risques_main, "risques_commune")
    assert hasattr(risques_main, "main")
