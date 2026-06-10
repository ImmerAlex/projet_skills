"""Présent à la racine : pytest ajoute ce dossier à sys.path.

Garantit que ``import agents`` fonctionne quel que soit le répertoire de lancement
(Windows comme Linux), sans dépendre de ``python -m pytest`` vs ``pytest``.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
