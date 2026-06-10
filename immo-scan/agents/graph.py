"""Orchestration MASTER en StateGraph (LangGraph) — variante déterministe.

Topologie :

    START → geocode → ┬→ prix       ┐
                      ├→ risques     │
                      ├→ demographie ├→ synthese → END
                      ├→ equipements │
                      └→ transport   ┘

Les 5 nœuds spécialistes partent tous de ``geocode`` : LangGraph les exécute en
parallèle (même superstep). ``synthese`` a 5 arêtes entrantes : il s'exécute une
seule fois, après que les 5 ont fini (barrière implicite). Chaque nœud écrit une
clé distincte de l'état, donc aucun reducer n'est nécessaire.

Contrairement au superviseur (piloté par le LLM), ici la trajectoire est fixe :
plus prévisible, idéal quand on veut TOUS les axes à chaque fois.
"""
from __future__ import annotations

import json
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from .llm import get_llm
from .tools import geocoder
from .workers import build_workers

SYNTHESE_PROMPT = """Tu produis une synthèse immobilière décisionnelle.

À partir des analyses ci-dessous, rends :
1. un tableau Markdown : | Axe | Indicateur clé | Appréciation | (5 lignes) ;
2. un diagramme Mermaid `graph LR` reliant le bien (ville: {ville}) aux 5 axes ;
3. 2-3 phrases d'avis orientées décision d'achat.

Ne masque jamais un risque fort. Rappelle brièvement les limites des données
(DVF historique, couverture OSM variable).

Prix :
{prix}

Risques :
{risques}

Démographie :
{demographie}

Équipements :
{equipements}

Transports :
{transport}
"""


class Etat(TypedDict):
    """État qui circule dans le graphe. Chaque nœud n'écrit que ses clés."""
    adresse: str
    type_local: str
    lat: float | None
    lon: float | None
    code_insee: str | None
    ville: str | None
    prix: str | None
    risques: str | None
    demographie: str | None
    equipements: str | None
    transport: str | None
    synthese: str | None


def build_graph(llm=None):
    """Compile le StateGraph maître. Renvoie un graphe invocable."""
    llm = llm or get_llm(temperature=0)
    workers = build_workers(llm)

    def noeud_geocode(etat: Etat) -> dict:
        brut = geocoder.invoke({"adresse": etat["adresse"]})
        try:
            geo = json.loads(brut)
        except (ValueError, TypeError):
            geo = {}
        return {
            "lat": geo.get("lat"),
            "lon": geo.get("lon"),
            "code_insee": geo.get("code_insee"),
            "ville": geo.get("ville") or etat["adresse"],
        }

    def _ask(axe: str, consigne: str) -> str:
        r = workers[axe].invoke({"messages": [{"role": "user", "content": consigne}]})
        return r["messages"][-1].content

    def noeud_prix(etat: Etat) -> dict:
        if not etat.get("code_insee"):
            return {"prix": "Indisponible (géocodage échoué)."}
        return {"prix": _ask(
            "prix",
            "Analyse le prix au m² de la commune {} (type {}).".format(
                etat["code_insee"], etat["type_local"]
            ),
        )}

    def noeud_risques(etat: Etat) -> dict:
        if not etat.get("code_insee"):
            return {"risques": "Indisponible (géocodage échoué)."}
        return {"risques": _ask(
            "risques", "Analyse les risques de la commune {}.".format(etat["code_insee"])
        )}

    def noeud_demographie(etat: Etat) -> dict:
        if not etat.get("code_insee"):
            return {"demographie": "Indisponible (géocodage échoué)."}
        return {"demographie": _ask(
            "demographie",
            "Analyse la démographie de la commune {}.".format(etat["code_insee"]),
        )}

    def noeud_equipements(etat: Etat) -> dict:
        if etat.get("lat") is None:
            return {"equipements": "Indisponible (géocodage échoué)."}
        return {"equipements": _ask(
            "equipements",
            "Analyse les équipements autour de lat={} lon={}.".format(
                etat["lat"], etat["lon"]
            ),
        )}

    def noeud_transport(etat: Etat) -> dict:
        if etat.get("lat") is None:
            return {"transport": "Indisponible (géocodage échoué)."}
        return {"transport": _ask(
            "transport",
            "Analyse les transports autour de lat={} lon={}.".format(
                etat["lat"], etat["lon"]
            ),
        )}

    def noeud_synthese(etat: Etat) -> dict:
        prompt = SYNTHESE_PROMPT.format(
            ville=etat.get("ville") or etat["adresse"],
            prix=etat.get("prix"),
            risques=etat.get("risques"),
            demographie=etat.get("demographie"),
            equipements=etat.get("equipements"),
            transport=etat.get("transport"),
        )
        return {"synthese": llm.invoke(prompt).content}

    axes = ["prix", "risques", "demographie", "equipements", "transport"]
    noeuds = {
        "prix": noeud_prix,
        "risques": noeud_risques,
        "demographie": noeud_demographie,
        "equipements": noeud_equipements,
        "transport": noeud_transport,
    }

    g = StateGraph(Etat)
    g.add_node("geocode", noeud_geocode)
    for axe in axes:
        g.add_node(axe, noeuds[axe])
    g.add_node("synthese", noeud_synthese)

    g.add_edge(START, "geocode")
    for axe in axes:           # fan-out parallèle depuis geocode
        g.add_edge("geocode", axe)
        g.add_edge(axe, "synthese")   # convergence : barrière avant synthese
    g.add_edge("synthese", END)

    return g.compile()


def analyser(adresse: str, type_local: str = "Maison", llm=None) -> str:
    """Lance le graphe sur une adresse et renvoie la synthèse texte."""
    graphe = build_graph(llm)
    etat = graphe.invoke({"adresse": adresse, "type_local": type_local})
    return etat["synthese"]
