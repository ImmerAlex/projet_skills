# Agents Langchain — couche `agents/`

Couche **multi-agents** au-dessus des skills `immo-scan`. À partir d'une adresse,
un **agent master** dirige **5 petits agents spécialistes** (un par axe d'analyse)
qui appellent les skills, puis produit une synthèse décisionnelle (tableau + Mermaid).

Mise en œuvre directe du cours *« Agents IA à base de LLM avec Langchain »* :
`create_agent`, outils `@tool`, `StateGraph`, backend Mistral/Ollama via `.env`.

## Les 6 agents

| Agent | Rôle | Outil(s) / skill |
|---|---|---|
| **master** | géolocalise, délègue aux 5 spécialistes, synthétise | `geocoder` + les 5 sous-agents |
| prix | prix au m² | `prix_m2` → skill `prix-immo` |
| risques | risques naturels/techno | `risques_naturels` → skill `risques` |
| démographie | population, densité | `profil_demographique` → skill `demographie` |
| équipements | écoles, santé, commerces | `equipements_proximite` → skill `equipements` |
| transport | gares, bus | `transports_proximite` → skill `transport` |

## Deux orchestrations du même problème

- **`supervisor.py`** — motif *agents-as-tools*. Le master est un `create_agent`
  dont les 5 spécialistes sont des **outils**. Le LLM décide de la trajectoire.
  Souple, proche du chapitre 4 du cours.
- **`graph.py`** — `StateGraph` LangGraph **déterministe**. `geocode` → fan-out
  parallèle vers les 5 workers → `synthese`. Toujours tous les axes, prévisible.
  Chapitre 6 du cours.

```
START → geocode ┬→ prix       ┐
                ├→ risques     │
                ├→ demographie ├→ synthese → END
                ├→ equipements │
                └→ transport   ┘
```

## Fichiers

| Fichier | Contenu |
|---|---|
| `llm.py` | `get_llm()` — choix backend Mistral/Ollama via `LLM_BACKEND` |
| `tools.py` | 6 outils `@tool` → `subprocess` vers `skills/*/main.py` |
| `workers.py` | les 5 sous-agents + leur emballage en outils du master |
| `supervisor.py` | agent master (agents-as-tools) |
| `graph.py` | orchestration `StateGraph` |
| `run.py` | CLI |

## Installation

```bash
pip install -r requirements.txt        # ou : uv pip install -r requirements.txt
cp .env.example .env                   # Windows : copy .env.example .env
```

Renseigner `.env` :
- **Mistral** : `LLM_BACKEND=mistral` + `MISTRAL_API_KEY=...` (clé gratuite sur console.mistral.ai).
- **Ollama** (local, sans clé) : `LLM_BACKEND=ollama` puis `ollama pull qwen2.5:3b`.

## Utilisation

```bash
# Depuis la racine du dépôt (immo-scan/)
python -m agents.run "8 bd du port 95000 Cergy"
python -m agents.run "Lyon 3e" --mode graph --type Maison
python -m agents.run "Brest"   --mode supervisor
```

En Python :

```python
from agents.supervisor import analyser      # ou: from agents.graph import analyser
print(analyser("Cergy", type_local="Appartement"))
```

## Portabilité Windows / Linux

- `sys.executable` (jamais `python3` codé en dur) pour relancer les skills.
- `pathlib.Path` pour tous les chemins.
- `subprocess.run(..., encoding="utf-8")` pour un décodage stable.
- `.env` identique sur les deux OS.

## Tests (offline, sans réseau ni LLM)

```bash
python -m pytest tests/test_agents.py -q
```

Ces tests mockent `subprocess.run` : ils vérifient le câblage des outils
(argv correct vers le bon `main.py`, passage du JSON, gestion erreur/timeout).
