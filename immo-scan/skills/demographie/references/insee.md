# Données démographiques — source et extensions

## Source câblée : geo.api.gouv.fr

```
GET https://geo.api.gouv.fr/communes/{CODE_INSEE}?fields=nom,code,population,surface,departement,region
```

- Pas de clé d'API. `population` = population municipale INSEE en vigueur.
- `surface` est en **hectares** → densité = `population / (surface / 100)` hab/km².

## Aller plus loin (non câblé par défaut)

Revenus, logement, structure par âge, emploi proviennent des bases **Filosofi** et
du **Recensement (RP)**. Deux voies :

1. **Statistiques locales INSEE** (consultation) :
   https://statistiques-locales.insee.fr — utile pour vérifier manuellement.
2. **API INSEE** (https://api.insee.fr) : nécessite un compte et une clé OAuth.
   Indicateurs intéressants pour l'immobilier :
   - revenu médian disponible par UC (Filosofi),
   - part de logements vacants, part de résidences secondaires,
   - taux de propriétaires / locataires.

Pour brancher l'API INSEE, ajouter un skill dédié `revenus-logement` avec gestion
du token (variable d'environnement `INSEE_API_KEY`), afin de garder le présent
skill sans authentification.

## Erreurs courantes

- HTTP 404 → code INSEE inexistant ou commune fusionnée (vérifier via geocode).
- `population` absente → commune très récente ; rare.
