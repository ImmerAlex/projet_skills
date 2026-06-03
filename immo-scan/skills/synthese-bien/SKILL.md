---
name: synthese-bien
description: Produit un bilan complet et un tableau de bord d'un bien immobilier ou d'une adresse, en combinant prix, risques, équipements, démographie et transports. Trigger when user asks "fais-moi un bilan complet de ce bien", "analyse cette adresse pour un achat", "dois-je acheter ici", "rapport complet sur cette commune", "tableau de bord immobilier", "full report on this property", "should I buy here". Orchestration des skills geocode, prix-immo, risques, equipements, demographie et transport, puis restitution synthétique avec un diagramme Mermaid.
allowed-tools: Bash(python3 *)
---

# Skill `synthese-bien`

Skill de **cadrage et de restitution** : ne fait aucun appel réseau lui-même,
mais orchestre les autres skills d'`immo-scan` pour produire un bilan décisionnel.

## Procédure

Suis ces étapes dans l'ordre. Réutilise les sorties JSON d'une étape à la suivante.

1. **Géolocaliser** l'adresse/commune avec `geocode` → récupère `lat`, `lon`,
   `code_insee`, `ville`.

   ```bash
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/geocode/main.py "<adresse fournie>"
   ```

2. **Collecter** les données en appelant les skills avec ces identifiants :

   ```bash
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/prix-immo/main.py --code-insee <CODE> --type Appartement
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/risques/main.py --code-insee <CODE>
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/demographie/main.py --code-insee <CODE>
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/equipements/main.py --lat <LAT> --lon <LON> --rayon 1000
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/transport/main.py --lat <LAT> --lon <LON> --rayon 1500
   ```

   Si l'utilisateur précise « maison », adapte `--type Maison`.

3. **Synthétiser** sous forme d'un tableau récapitulatif + un score qualitatif par
   axe (Prix, Risques, Équipements, Transports, Démographie), puis un avis global
   nuancé. Ne masque jamais un risque fort (inondation, SEVESO, barrage).

## Format de restitution

D'abord un tableau Markdown :

| Axe | Indicateur clé | Appréciation |
|---|---|---|
| Prix | … €/m² (médian, N ventes) | … |
| Risques | … | … |
| Équipements | … à proximité | … |
| Transports | gare la plus proche à … m | … |
| Démographie | … hab, densité … | … |

Puis un diagramme **Mermaid** de profil du bien :

```mermaid
graph LR
    B["Bien : <ville>"] --> P["Prix<br/>... EUR/m2"]
    B --> R["Risques<br/>..."]
    B --> E["Equipements<br/>... a proximite"]
    B --> T["Transports<br/>gare a ... m"]
    B --> D["Demographie<br/>... hab"]
```

Termine par **2-3 phrases d'avis** orientées décision d'achat, en rappelant les
limites des données (DVF historique, couverture OSM variable).

## Notes

- Ce skill ne contient pas de `main.py` : c'est un skill « pur Markdown » qui
  pilote les autres (voir consignes, *Markdown + script CLI* vs *Pur Markdown*).
- Si un skill échoue (API indisponible), continue avec les autres et signale
  l'axe manquant plutôt que d'abandonner le bilan.
