"""Tests du skill geocode. Lance : python -m pytest tests/test_geocode.py

Les tests reseau sont marques 'network' et peuvent etre ignores hors ligne :
    python -m pytest tests/test_geocode.py -m "not network"
"""
import importlib.util
import json
import os
import subprocess
import sys

import pytest

SKILL_DIR = os.path.join(os.path.dirname(__file__), "..", "skills", "geocode")
MAIN = os.path.join(SKILL_DIR, "main.py")

# Import dynamique du module main.py du skill
_spec = importlib.util.spec_from_file_location("geocode_main", MAIN)
geocode_main = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(geocode_main)


@pytest.mark.network
def test_geocode_cergy_returns_insee_code():
    results = geocode_main.geocode("8 boulevard du port 95000 Cergy", limit=1)
    assert results, "doit renvoyer au moins un resultat"
    r = results[0]
    assert r["code_insee"] == "95127"
    assert r["ville"] == "Cergy"
    assert isinstance(r["lat"], float) and isinstance(r["lon"], float)


@pytest.mark.network
def test_cli_outputs_valid_json():
    proc = subprocess.run(
        [sys.executable, MAIN, "Tour Eiffel Paris"],
        capture_output=True, text=True, timeout=20,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    assert data["code_insee"].startswith("75")


def test_geocode_function_exists():
    # Test hors ligne : la signature publique est stable
    assert hasattr(geocode_main, "geocode")
    assert hasattr(geocode_main, "main")
