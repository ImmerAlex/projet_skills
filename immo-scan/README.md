# immo-scan

Plugin **Claude Code** pour l'**aide à la décision immobilière et territoriale**.

À partir d'une simple adresse, l'agent active à la demande des *skills* qui interrogent
des sources publiques françaises pour répondre : *« est-ce un bon achat ? »*

- **Prix** au m² (DVF)
- **Risques** naturels et technologiques (Géorisques)
- **Équipements** de proximité — écoles, santé, commerces (OSM/BPE)
- **Démographie** — population, profil de la commune (INSEE / geo.api.gouv.fr)
- **Transports** — gares et arrêts à proximité (OSM)
- **Synthèse** — tableau de bord Mermaid du bien

## Pourquoi des skills et pas des MCP ?

C'est le cœur pédagogique du projet. Exposer ces ~7 capacités via des serveurs MCP
chargerait **en permanence** leurs noms, signatures et docstrings dans le contexte de
Claude (~1 000–2 000 tokens *par serveur*). Avec des skills, Claude ne voit par défaut
que le `name` + la `description` (~50 tokens par skill), et ne charge le `SKILL.md` que
si la description matche la demande.

| Approche | Empreinte *idle* (rien demandé) |
|---|---|
| 7 capacités en MCP | ~7 000–14 000 tokens en permanence |
| 7 skills (immo-scan) | ~350 tokens en permanence |

→ Empreinte *idle* **divisée par bien plus que 3**, conformément à l'objectif du projet.
Le détail des APIs vit dans `references/`, chargé seulement quand Claude en a besoin.

## Installation

### En tant que plugin

```bash
cp -r immo-scan ~/.claude/plugins/
```

### Ou skill par skill

```bash
cp -r immo-scan/skills/geocode ~/.claude/skills/
```

## Architecture

```
immo-scan/
├── .claude-plugin/plugin.json   # manifeste du plugin
├── skills/
│   ├── geocode/                 # utilitaire : adresse -> lat/lon + code INSEE (BAN)
│   ├── prix-immo/               # prix au m² (DVF)
│   ├── risques/                 # risques naturels/technologiques (Géorisques)
│   ├── equipements/             # équipements de proximité (OSM/BPE)
│   ├── demographie/             # population et profil commune (INSEE)
│   ├── transport/               # gares et arrêts (OSM)
│   └── synthese-bien/           # skill pur Markdown : tableau de bord Mermaid
├── tests/                       # tests unitaires des main.py
└── requirements.txt
```

Chaque skill repose sur un `main.py` en Python **standard** (aucune dépendance
d'exécution), testable seul. `geocode` est la brique transverse : il fournit le
`code_insee` et les coordonnées que consomment les autres skills.

## Tests

```bash
python -m pytest                      # tous les tests
python -m pytest -m "not network"     # sans appel réseau
```

## Sources de données

| Skill | Source | URL |
|---|---|---|
| geocode | API Adresse (BAN) | https://api-adresse.data.gouv.fr |
| prix-immo | DVF (data.gouv) | https://app.dvf.etalab.gouv.fr |
| risques | Géorisques | https://www.georisques.gouv.fr/doc-api |
| equipements | OpenStreetMap / Overpass | https://overpass-api.de |
| demographie | geo.api.gouv.fr / INSEE | https://geo.api.gouv.fr |
| transport | OpenStreetMap / Overpass | https://overpass-api.de |

## Licence

MIT.
