"""Point d'entrée CLI des agents immo-scan.

Exemples (Windows ou Linux, depuis la racine du dépôt) :

    python -m agents.run "8 bd du port 95000 Cergy"
    python -m agents.run "Lyon 3e" --mode graph --type Maison
    python -m agents.run "Brest" --mode supervisor

Le backend LLM (mistral|ollama) se choisit dans le fichier .env via LLM_BACKEND.
"""
from __future__ import annotations

import argparse
import sys


def main(argv=None) -> int:
    # Force la sortie en UTF-8 : sur Windows, stdout/stderr utilisent cp1252 par
    # défaut et affichent des « � » sur les accents de la synthèse. reconfigure()
    # existe depuis Python 3.7 ; on garde un try pour les flux non reconfigurables.
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    parser = argparse.ArgumentParser(
        description="Analyse immobilière multi-agents (Langchain) à partir d'une adresse."
    )
    parser.add_argument("adresse", help="Adresse ou commune, ex: '8 bd du port 95000 Cergy'")
    parser.add_argument(
        "--mode",
        choices=["supervisor", "graph"],
        default="supervisor",
        help="supervisor = master agents-as-tools (LLM décide) ; "
             "graph = StateGraph déterministe (tous les axes). Défaut: supervisor.",
    )
    parser.add_argument(
        "--type",
        choices=["Appartement", "Maison"],
        default="Maison",
        help="Type de bien (défaut: Maison).",
    )
    args = parser.parse_args(argv)

    if args.mode == "supervisor":
        from .supervisor import analyser
    else:
        from .graph import analyser

    try:
        print(analyser(args.adresse, args.type))
    except Exception as exc:  # noqa: BLE001
        print("Erreur: {}".format(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
