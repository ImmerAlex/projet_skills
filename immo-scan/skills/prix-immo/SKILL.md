---
name: prix-immo
description: Donne le prix de l'immobilier au m² (médian, min, max) d'une commune française à partir des ventes réelles DVF. Trigger when user asks "quel est le prix au m²", "c'est cher ici", "prix immobilier à...", "combien vaut un appartement/maison à...", "prix de vente moyen", "real estate price per square meter", "is it expensive". Prend un code INSEE (fourni par geocode) et un type de bien (Appartement ou Maison). Source : DVF (Demandes de Valeurs Foncières), fichiers geo-dvf officiels d'Etalab.
allowed-tools: Bash(python3 *)
---

# Skill `prix-immo`

Calcule le prix au m² d'une commune à partir des ventes réelles enregistrées
(DVF), via les fichiers officiels geo-dvf d'Etalab.

## Prérequis

Le code INSEE de la commune (utilise `geocode` si l'utilisateur donne une adresse).

## Usage

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/prix-immo/main.py --code-insee 95127 --type Appartement
python3 ${CLAUDE_PLUGIN_ROOT}/skills/prix-immo/main.py --code-insee 95127 --type Maison --annee 2023
```

## Sortie

JSON : `prix_m2_median`, `prix_m2_min`, `prix_m2_max`, `nb_ventes`, `annee`.
Mets en avant le **médian** (plus robuste que la moyenne) et le nombre de ventes
(fiabilité). Précise toujours l'année et le type de bien.

Méthodologie et limites (mutations multi-lots, filtrage des aberrations) :
voir `references/methodologie.md`. Aucune dépendance externe (urllib + csv).
