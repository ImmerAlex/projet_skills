"""Tests offline de la couche agents (aucun réseau, aucun LLM).

On mocke ``subprocess.run`` pour vérifier que chaque outil construit le bon
argv vers le bon ``main.py`` et fait transiter le JSON stdout. Le câblage des
agents (workers/supervisor/graph) demande Langchain + un LLM : hors périmètre ici.
"""
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("langchain_core")  # la couche tools dépend de @tool

from agents import tools  # noqa: E402


class _FakeProc:
    def __init__(self, stdout="", stderr="", returncode=0):
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = returncode


def test_geocoder_construit_argv(monkeypatch):
    captures = {}

    def fake_run(cmd, **kwargs):
        captures["cmd"] = cmd
        return _FakeProc(stdout=json.dumps({"code_insee": "95127", "lat": 49.0}))

    monkeypatch.setattr(tools.subprocess, "run", fake_run)
    out = tools.geocoder.invoke({"adresse": "Cergy"})

    cmd = captures["cmd"]
    assert cmd[0] == sys.executable                         # interpréteur courant
    assert Path(cmd[1]).name == "main.py"
    assert Path(cmd[1]).parent.name == "geocode"
    assert cmd[2] == "Cergy"
    assert json.loads(out)["code_insee"] == "95127"


def _capturing(captures, stdout="{}"):
    """Fabrique un faux subprocess.run qui mémorise l'argv et renvoie un _FakeProc."""
    def fake_run(cmd, **kwargs):
        captures["cmd"] = cmd
        return _FakeProc(stdout=stdout)
    return fake_run


def test_prix_passe_code_et_type(monkeypatch):
    captures = {}
    monkeypatch.setattr(tools.subprocess, "run", _capturing(captures))
    tools.prix_m2.invoke({"code_insee": "69383", "type_local": "Maison"})
    cmd = captures["cmd"]
    assert Path(cmd[1]).parent.name == "prix-immo"
    assert "--code-insee" in cmd and "69383" in cmd
    assert "--type" in cmd and "Maison" in cmd


def test_equipements_passe_coordonnees(monkeypatch):
    captures = {}
    monkeypatch.setattr(tools.subprocess, "run", _capturing(captures))
    tools.equipements_proximite.invoke({"lat": 49.0, "lon": 2.0, "rayon": 800})
    cmd = captures["cmd"]
    assert Path(cmd[1]).parent.name == "equipements"
    assert "--lat" in cmd and "--lon" in cmd and "800" in cmd


def test_erreur_skill_renvoyee_en_json(monkeypatch):
    monkeypatch.setattr(
        tools.subprocess, "run",
        lambda cmd, **kw: _FakeProc(
            stderr=json.dumps({"error": "boom"}), returncode=1
        ),
    )
    out = tools.risques_naturels.invoke({"code_insee": "00000"})
    assert json.loads(out)["error"] == "boom"


def test_timeout_renvoie_json(monkeypatch):
    def fake_run(cmd, **kw):
        raise tools.subprocess.TimeoutExpired(cmd, tools.TIMEOUT_S)

    monkeypatch.setattr(tools.subprocess, "run", fake_run)
    out = tools.profil_demographique.invoke({"code_insee": "95127"})
    assert "timeout" in json.loads(out)["error"]


def test_outils_par_axe_complet():
    assert set(tools.OUTILS_PAR_AXE) == {
        "prix", "risques", "demographie", "equipements", "transport"
    }
