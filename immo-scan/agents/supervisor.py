"""Agent MASTER (motif superviseur « agents-as-tools »).

Le master est un ``create_agent`` qui dispose :
- de l'outil ``geocoder`` (brique transverse) ;
- des 5 sous-agents spécialistes, exposés comme outils.

Il décide lui-même de la trajectoire : géolocaliser d'abord, déléguer à chaque
spécialiste avec les bons identifiants, puis produire la synthèse décisionnelle
(tableau + diagramme Mermaid), au format du skill ``synthese-bien``.
"""
from __future__ import annotations

from langchain.agents import create_agent

from .llm import get_llm
from .tools import OUTIL_GEOCODE
from .workers import workers_as_tools

SYSTEM_MASTER = """Tu es le coordinateur d'une analyse immobilière territoriale.

Procédure (suis-la dans l'ordre) :
1. Appelle `geocoder` sur l'adresse fournie pour obtenir lat, lon, code_insee, ville.
2. Délègue aux spécialistes avec ces identifiants :
   - analyser_prix(code_insee, type_local)
   - analyser_risques(code_insee)
   - analyser_demographie(code_insee)
   - analyser_equipements(lat, lon)
   - analyser_transport(lat, lon)
   Utilise 'Maison' par défaut, 'Appartement' si l'utilisateur le précise.
3. Produis la synthèse finale :
   - un tableau Markdown : | Axe | Indicateur clé | Appréciation | pour les 5 axes ;
   - puis un diagramme Mermaid `graph LR` reliant le bien aux 5 axes ;
   - 2-3 phrases d'avis orientées décision d'achat.

Ne masque jamais un risque fort (inondation, SEVESO, barrage, séisme élevé).
Si un axe échoue (API indisponible), signale-le et continue avec les autres.
"""


def build_supervisor(llm=None):
    """Construit l'agent master. Réutilisable (tests, API web, CLI)."""
    llm = llm or get_llm(temperature=0)
    outils = [OUTIL_GEOCODE, *workers_as_tools(llm)]
    return create_agent(model=llm, tools=outils, system_prompt=SYSTEM_MASTER)


def analyser(adresse: str, type_local: str = "Maison", llm=None) -> str:
    """Lance l'analyse complète d'une adresse et renvoie la synthèse texte."""
    master = build_supervisor(llm)
    consigne = "Analyse ce bien en vue d'un achat : {} (type {}).".format(
        adresse, type_local
    )
    # recursion_limit : garde-fou contre une boucle d'outils trop longue.
    r = master.invoke(
        {"messages": [{"role": "user", "content": consigne}]},
        {"recursion_limit": 40},
    )
    return r["messages"][-1].content
