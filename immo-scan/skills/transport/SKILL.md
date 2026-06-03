---
name: transport
description: Liste les gares, stations de métro/tram et arrêts de bus proches d'un point, triés par distance. Trigger when user asks "y a-t-il une gare à proximité", "station de métro proche", "comment me déplacer depuis cette adresse", "transports en commun près de...", "distance jusqu'à la gare", "is there a train station nearby", "public transport access". Prend des coordonnées lat/lon (fournies par geocode) et un rayon en mètres. Source : OpenStreetMap via l'API Overpass.
allowed-tools: Bash(python3 *)
---

# Skill `transport`

Trouve les stations structurantes (gare, métro, tram) proches d'un point, avec
leur distance, plus le nombre d'arrêts de bus. Source : OpenStreetMap (Overpass).

## Prérequis

Les coordonnées `lat`/`lon` du point (utilise `geocode` à partir d'une adresse).

## Usage

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/transport/main.py --lat 48.8566 --lon 2.3522 --rayon 1500
```

`--rayon` en mètres (défaut 1500).

## Sortie

JSON : `stations` (10 plus proches : nom, type, `distance_m`) + `nb_arrets_bus`.
Mets en avant la station la plus proche et son type. Une gare à moins de ~800 m
est un atout fort pour un bien.

Distances calculées à vol d'oiseau (Haversine). Couverture OSM variable.
Aucune dépendance externe (urllib seul).
