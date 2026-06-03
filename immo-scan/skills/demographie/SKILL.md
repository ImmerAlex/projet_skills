---
name: demographie
description: Donne le profil démographique d'une commune française : population, superficie, densité, département, région. Trigger when user asks "combien d'habitants à...", "population de cette commune", "densité de population", "c'est urbain ou rural", "taille de la ville", "how many inhabitants", "population density". Prend un code INSEE (fourni par geocode). Source : API Découpage administratif (geo.api.gouv.fr), données INSEE.
allowed-tools: Bash(python3 *)
---

# Skill `demographie`

Profil d'une commune : population, superficie, densité (hab/km²), rattachement
administratif. Source : geo.api.gouv.fr (données INSEE).

## Prérequis

Le code INSEE de la commune (utilise `geocode` à partir d'une adresse).

## Usage

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/demographie/main.py --code-insee 95127
```

## Sortie

JSON : `population`, `surface_km2`, `densite_hab_km2`, `departement`, `region`.
Interprète la densité (rural < 150, périurbain, urbain dense > 3000 hab/km²).

Pour les revenus, le logement et la structure par âge (données Filosofi / RP),
voir `references/insee.md` : ces indicateurs nécessitent l'API INSEE
authentifiée et ne sont pas câblés par défaut. Aucune dépendance externe (urllib).
