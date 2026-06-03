---
name: equipements
description: Compte les équipements et services de proximité autour d'un point (écoles, santé, commerces, transports, loisirs) dans un rayon donné. Trigger when user asks "y a-t-il des écoles à proximité", "des commerces près de chez moi", "quels services autour de cette adresse", "pharmacie/médecin à proximité", "supermarché proche", "what amenities nearby", "walkability". Prend des coordonnées lat/lon (fournies par geocode) et un rayon en mètres. Source : OpenStreetMap via l'API Overpass.
allowed-tools: Bash(python3 *)
---

# Skill `equipements`

Compte les équipements de proximité autour d'un point, par catégorie : écoles,
santé, commerces, transports, loisirs. Source : OpenStreetMap (Overpass).

## Prérequis

Les coordonnées `lat`/`lon` du point (utilise `geocode` à partir d'une adresse).

## Usage

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/equipements/main.py --lat 49.031624 --lon 2.062821 --rayon 800
```

`--rayon` en mètres (défaut 1000, ~12 min à pied).

## Sortie

JSON : `equipements` (comptage par catégorie) + `total`. Reformule en évaluant la
proximité (bien/moyennement/peu équipé). Précise le rayon analysé.

Note : OpenStreetMap est contributif → couverture variable selon les communes.
Aucune dépendance externe (urllib seul).
