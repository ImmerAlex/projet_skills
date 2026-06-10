"""Les 5 petits agents spécialistes (un par axe d'analyse).

Chacun est un ``create_agent`` doté d'UN seul outil (son skill) et d'un
``system_prompt`` court et spécifique — bonne pratique du cours : peu d'outils,
bien décrits, prompt ciblé.

Ces agents sont réutilisés par les deux orchestrations :
- ``supervisor.py`` les expose comme outils du master (agents-as-tools) ;
- ``graph.py`` les utilise comme nœuds d'un StateGraph.
"""
from __future__ import annotations

from langchain.agents import create_agent
from langchain_core.tools import tool

from .tools import OUTILS_PAR_AXE

# Persona + consigne de chaque spécialiste. Court = plus prévisible.
SYSTEM_PROMPTS = {
    "prix": (
        "Tu es analyste du marché immobilier. Utilise l'outil prix_m2 pour la "
        "commune demandée, puis résume le prix au m² (médiane, fourchette, nb de "
        "ventes) en 2 phrases. Signale si l'échantillon de ventes est faible."
    ),
    "risques": (
        "Tu es expert en risques territoriaux. Utilise l'outil risques_naturels, "
        "puis liste les risques en 2 phrases. N'atténue JAMAIS un risque fort "
        "(inondation, SEVESO, barrage, séisme élevé)."
    ),
    "demographie": (
        "Tu es démographe. Utilise l'outil profil_demographique, puis résume "
        "population, densité et rattachement administratif en 2 phrases."
    ),
    "equipements": (
        "Tu es analyste de cadre de vie. Utilise l'outil equipements_proximite, "
        "puis résume écoles, santé, commerces et loisirs à proximité en 2 phrases."
    ),
    "transport": (
        "Tu es expert mobilité. Utilise l'outil transports_proximite, puis résume "
        "la desserte (gare/station la plus proche et sa distance, arrêts de bus) "
        "en 2 phrases."
    ),
}


def build_workers(llm) -> dict:
    """Construit les 5 agents spécialistes, indexés par axe."""
    return {
        axe: create_agent(
            model=llm,
            tools=[OUTILS_PAR_AXE[axe]],
            system_prompt=SYSTEM_PROMPTS[axe],
        )
        for axe in OUTILS_PAR_AXE
    }


def _demander(agent, consigne: str) -> str:
    """Invoque un sous-agent et renvoie le texte de sa réponse finale."""
    r = agent.invoke({"messages": [{"role": "user", "content": consigne}]})
    return r["messages"][-1].content


def workers_as_tools(llm) -> list:
    """Emballe chaque spécialiste en outil appelable par le master.

    C'est le motif « agent-as-tool » : le master décide quel spécialiste
    déléguer ; le spécialiste fait sa propre boucle LLM ↔ outil.
    """
    workers = build_workers(llm)

    @tool
    def analyser_prix(code_insee: str, type_local: str = "Maison") -> str:
        """Délègue l'analyse du prix au m² (code INSEE, 'Appartement'|'Maison')."""
        return _demander(
            workers["prix"],
            "Analyse le prix au m² de la commune {} (type {}).".format(
                code_insee, type_local
            ),
        )

    @tool
    def analyser_risques(code_insee: str) -> str:
        """Délègue l'analyse des risques naturels/technologiques (code INSEE)."""
        return _demander(
            workers["risques"],
            "Analyse les risques de la commune {}.".format(code_insee),
        )

    @tool
    def analyser_demographie(code_insee: str) -> str:
        """Délègue l'analyse démographique de la commune (code INSEE)."""
        return _demander(
            workers["demographie"],
            "Analyse la démographie de la commune {}.".format(code_insee),
        )

    @tool
    def analyser_equipements(lat: float, lon: float, rayon: int = 1000) -> str:
        """Délègue l'analyse des équipements de proximité (lat, lon, rayon m)."""
        return _demander(
            workers["equipements"],
            "Analyse les équipements autour de lat={} lon={} (rayon {} m).".format(
                lat, lon, rayon
            ),
        )

    @tool
    def analyser_transport(lat: float, lon: float, rayon: int = 1500) -> str:
        """Délègue l'analyse des transports en commun (lat, lon, rayon m)."""
        return _demander(
            workers["transport"],
            "Analyse les transports autour de lat={} lon={} (rayon {} m).".format(
                lat, lon, rayon
            ),
        )

    return [
        analyser_prix,
        analyser_risques,
        analyser_demographie,
        analyser_equipements,
        analyser_transport,
    ]
