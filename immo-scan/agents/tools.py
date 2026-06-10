"""Outils Langchain (@tool) qui exposent les skills immo-scan au LLM.

Chaque outil lance le ``main.py`` du skill correspondant en sous-processus
(``python main.py ...``) et renvoie sa sortie JSON. Les skills restent ainsi
des unités autonomes, testables seules, réutilisables hors des agents.

Portabilité Windows/Linux :
- ``sys.executable`` = l'interpréteur Python courant (pas de ``python3`` codé en dur).
- ``pathlib.Path`` pour construire les chemins (pas de séparateur ``/`` ou ``\\``).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from langchain_core.tools import tool

# Racine du dépôt : .../immo-scan, puis le dossier skills/.
SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"

# Délai max d'un skill : le réseau (Overpass, DVF) peut être lent.
TIMEOUT_S = 90


def _run_skill(skill: str, *args: str) -> str:
    """Exécute ``skills/<skill>/main.py`` avec ``args`` et renvoie le JSON stdout.

    En cas d'échec (skill absent, erreur réseau, timeout), renvoie un JSON
    ``{"error": "..."}`` au lieu de lever : l'agent peut alors continuer et
    signaler l'axe manquant plutôt qu'abandonner.
    """
    main_py = SKILLS_DIR / skill / "main.py"
    if not main_py.exists():
        return json.dumps({"error": "skill introuvable: {}".format(main_py)})

    cmd = [sys.executable, str(main_py), *args]
    # Force le child Python à émettre de l'UTF-8 : sur Windows son stdout par
    # défaut est cp1252, ce qui casse le decode UTF-8 du parent dès qu'un skill
    # sort un accent (JSON ensure_ascii=False). errors="replace" en filet final.
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        return json.dumps({"error": "timeout ({}s) sur le skill {}".format(TIMEOUT_S, skill)})

    if proc.returncode != 0:
        # main.py écrit l'erreur en JSON sur stderr.
        err = (proc.stderr or proc.stdout or "").strip()
        return err or json.dumps({"error": "echec skill {}".format(skill)})

    return proc.stdout.strip()


@tool
def geocoder(adresse: str) -> str:
    """Géolocalise une adresse ou commune française.

    Renvoie un JSON avec lat, lon, code_insee, ville, code_postal. À appeler
    EN PREMIER : le code_insee alimente prix/risques/démographie, lat+lon
    alimentent équipements/transports.
    """
    return _run_skill("geocode", adresse)


@tool
def prix_m2(code_insee: str, type_local: str = "Maison") -> str:
    """Prix au m² d'une commune (données publiques DVF).

    code_insee : identifiant INSEE de la commune (via geocoder).
    type_local : 'Appartement' ou 'Maison'. Renvoie médiane/min/max et nb de ventes.
    """
    return _run_skill("prix-immo", "--code-insee", code_insee, "--type", type_local)


@tool
def risques_naturels(code_insee: str) -> str:
    """Risques naturels et technologiques d'une commune (Géorisques).

    code_insee : via geocoder. Renvoie inondation, séisme, radon, ICPE/SEVESO...
    """
    return _run_skill("risques", "--code-insee", code_insee)


@tool
def profil_demographique(code_insee: str) -> str:
    """Profil démographique d'une commune (INSEE / geo.api.gouv.fr).

    code_insee : via geocoder. Renvoie population, superficie, densité, dépt, région.
    """
    return _run_skill("demographie", "--code-insee", code_insee)


@tool
def equipements_proximite(lat: float, lon: float, rayon: int = 1000) -> str:
    """Équipements de proximité autour d'un point (OpenStreetMap).

    lat, lon : coordonnées (via geocoder). rayon : mètres (défaut 1000).
    Renvoie le comptage par catégorie : écoles, santé, commerces, transports, loisirs.
    """
    return _run_skill(
        "equipements", "--lat", str(lat), "--lon", str(lon), "--rayon", str(rayon)
    )


@tool
def transports_proximite(lat: float, lon: float, rayon: int = 1500) -> str:
    """Transports en commun proches d'un point (OpenStreetMap).

    lat, lon : coordonnées (via geocoder). rayon : mètres (défaut 1500).
    Renvoie les gares/stations nommées triées par distance + nombre d'arrêts de bus.
    """
    return _run_skill(
        "transport", "--lat", str(lat), "--lon", str(lon), "--rayon", str(rayon)
    )


# Regroupements pratiques pour le câblage des agents.
OUTIL_GEOCODE = geocoder
OUTILS_PAR_AXE = {
    "prix": prix_m2,
    "risques": risques_naturels,
    "demographie": profil_demographique,
    "equipements": equipements_proximite,
    "transport": transports_proximite,
}
