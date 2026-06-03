# API Géorisques — endpoints utilisés

Base : `https://www.georisques.gouv.fr/api/v1`
Documentation officielle : https://www.georisques.gouv.fr/doc-api

Aucune clé d'API requise. Limiter le débit (usage raisonnable).

## `GET /gaspar/risques`

Risques recensés sur une commune (base GASPAR).

| Paramètre | Description |
|---|---|
| `code_insee` | Code INSEE de la commune (obligatoire) |
| `page`, `page_size` | Pagination |

Structure de réponse : `data[0].risques_detail[]`, chaque entrée ayant
`num_risque` et `libelle_risque_long`.

## `GET /radon`

Potentiel radon par commune.

| Paramètre | Description |
|---|---|
| `code_insee` | Code INSEE de la commune |

Réponse : `data[0].classe_potentiel` — classe **1** (faible), **2** (moyen),
**3** (significatif).

## `GET /zonage_sismique`

Zonage sismique réglementaire.

| Paramètre | Description |
|---|---|
| `code_insee` | Code INSEE de la commune |

Réponse : `data[0].zone_sismicite` — de « 1 - TRÈS FAIBLE » à « 5 - FORTE ».

## Autres endpoints utiles (non câblés par défaut)

- `GET /installations_classees` — ICPE/SEVESO à proximité (`code_insee` ou `rayon`+`latlon`).
- `GET /tim` — transport de matières dangereuses.
- `GET /pprn` / `GET /ppr` — plans de prévention des risques.

## Erreurs courantes

- Réponse vide `data: []` → commune sans risque recensé pour cet endpoint (normal).
- HTTP 429 → trop de requêtes, espacer les appels.
- Timeout → l'API Géorisques peut être lente ; le client utilise un timeout de 20 s.
