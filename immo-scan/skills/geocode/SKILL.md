---
name: geocode
description: Convertit une adresse ou un lieu français en coordonnées GPS et code commune INSEE. Trigger when user asks "où se trouve cette adresse", "coordonnées GPS de...", "code INSEE de...", "géolocalise...", "latitude longitude de...", "geocode this address". Utilitaire transverse appelé par les autres skills immo-scan (prix-immo, risques, équipements, démographie, transport) qui ont besoin de lat/lon ou du code INSEE. Source : API Adresse (BAN), Base Adresse Nationale.
allowed-tools: Bash(python3 *)
---

# Skill `geocode`

Transforme une adresse libre en coordonnées (lat/lon) + code INSEE de la commune,
via l'API Adresse (BAN). Brique de base des autres skills `immo-scan`.

## Usage

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/geocode/main.py "8 boulevard du port 95000 Cergy"
```

Plusieurs résultats (désambiguïsation) :

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/geocode/main.py "rue de la paix" --limit 5
```

## Sortie

JSON avec `lat`, `lon`, `code_insee`, `ville`, `code_postal`, `score`.
Reformule en phrase naturelle avant de répondre. Le `code_insee` et `lat`/`lon`
sont à réutiliser pour appeler les autres skills.

Aucune dépendance externe (urllib seul). Code retour 1 si aucun résultat.
