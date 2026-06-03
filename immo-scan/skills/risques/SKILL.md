---
name: risques
description: Liste les risques naturels et technologiques d'une commune française (inondation, mouvement de terrain, séisme, feu de forêt, radon, rupture de barrage, transport de matières dangereuses, ICPE/SEVESO). Trigger when user asks "y a-t-il un risque inondation ici", "zone inondable", "risques de cette adresse/commune", "potentiel radon", "zone sismique", "risque SEVESO/industriel", "is this area flood-prone", "natural hazards". Prend un code INSEE (fourni par le skill geocode). Source : API Géorisques (georisques.gouv.fr).
allowed-tools: Bash(python3 *)
---

# Skill `risques`

Synthétise les risques d'une commune via l'API Géorisques : risques recensés
(GASPAR), potentiel radon, zonage sismique.

## Prérequis

Le code INSEE de la commune. Si l'utilisateur donne une adresse, obtiens-le
d'abord avec le skill `geocode`.

## Usage

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/risques/main.py --code-insee 13001
```

## Sortie

JSON : `risques_recenses` (liste), `radon_potentiel` (1 à 3), `zonage_sismique`.
Reformule en bilan clair, en signalant en priorité inondation, mouvement de
terrain et risques technologiques (SEVESO, barrage).

Détail des endpoints et codes : voir `references/api.md`.
Aucune dépendance externe (urllib seul).
