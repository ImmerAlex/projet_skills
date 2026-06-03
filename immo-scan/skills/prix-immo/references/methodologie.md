# DVF — source, méthodologie et limites

## Source

Fichiers **geo-dvf** d'Etalab (open data), un CSV par commune :

```
https://files.data.gouv.fr/geo-dvf/latest/csv/{ANNEE}/communes/{DEP}/{CODE_INSEE}.csv
```

- `{ANNEE}` : millésime (2024, 2023, 2022...). Le skill essaie les plus récents.
- `{DEP}` : dossier départemental. Métropole et Corse = 2 caractères (`75`, `2A`),
  DOM = 3 caractères (`971`).
- Pas de clé d'API. Le fichier est suivi d'une redirection (HTTP 302) gérée par urllib.

DVF = **Demandes de Valeurs Foncières** : ventes immobilières réelles publiées par
la DGFiP. Hors Alsace-Moselle et Mayotte (registres fonciers spécifiques).

## Colonnes utilisées

| Colonne | Usage |
|---|---|
| `nature_mutation` | filtré sur `Vente` |
| `type_local` | `Appartement` ou `Maison` |
| `valeur_fonciere` | prix de la mutation (€) |
| `surface_reelle_bati` | surface (m²) |
| `id_mutation` | dédoublonnage |

Prix au m² = `valeur_fonciere / surface_reelle_bati`.

## Limites assumées (simplifications)

- **Mutations multi-lots** : une vente peut couvrir plusieurs lots partageant la même
  `valeur_fonciere`. Le skill dédoublonne par `(id_mutation, surface)` mais ne
  ventile pas finement la valeur entre lots → léger biais sur les ventes groupées.
- **Filtre d'aberrations** : on ne garde que 200 €/m² ≤ prix ≤ 30 000 €/m².
- On retient la **médiane** (robuste aux extrêmes) plutôt que la moyenne.

Pour une analyse fine (DV3F, ventilation par lot), voir la documentation Etalab DVF.

## Erreurs courantes

- HTTP 404 → la commune n'a pas de fichier pour cette année (peu/pas de ventes) :
  le skill bascule sur l'année précédente.
- `nb_ventes` faible (< 10) → statistique peu fiable, le signaler à l'utilisateur.
