#!/usr/bin/env python3
"""Skill prix-immo : prix au m2 d'une commune a partir des donnees DVF officielles.

Source : fichiers geo-dvf d'Etalab (CSV par commune), donnees publiques des
Demandes de Valeurs Foncieres.

Entree : code INSEE (via le skill geocode). Sortie : statistiques de prix au m2.
"""
import argparse
import csv
import io
import json
import statistics
import sys
import urllib.request

BASE = "https://files.data.gouv.fr/geo-dvf/latest/csv"
ANNEES_PAR_DEFAUT = ["2024", "2023", "2022"]


def _departement(code_insee):
    """Dossier departemental geo-dvf a partir du code INSEE commune."""
    if code_insee[:2] in ("97", "98"):  # DOM-TOM : departement sur 3 chiffres
        return code_insee[:3]
    return code_insee[:2]  # metropole + Corse (2A/2B)


def _telecharger_csv(code_insee, annee):
    dep = _departement(code_insee)
    url = "{}/{}/communes/{}/{}.csv".format(BASE, annee, dep, code_insee)
    req = urllib.request.Request(url, headers={"User-Agent": "immo-scan/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def prix_commune(code_insee, type_local="Appartement", annee=None):
    """Calcule les statistiques de prix au m2 pour un type de bien."""
    annees = [annee] if annee else ANNEES_PAR_DEFAUT
    contenu = None
    annee_retenue = None
    derniere_erreur = None
    for an in annees:
        try:
            contenu = _telecharger_csv(code_insee, an)
            annee_retenue = an
            break
        except Exception as exc:  # noqa: BLE001
            derniere_erreur = exc
            continue
    if contenu is None:
        raise RuntimeError("Aucune donnee DVF trouvee ({})".format(derniere_erreur))

    reader = csv.DictReader(io.StringIO(contenu))
    prix_m2 = []
    vus = set()
    for row in reader:
        if row.get("nature_mutation") != "Vente":
            continue
        if row.get("type_local") != type_local:
            continue
        try:
            valeur = float(row["valeur_fonciere"])
            surface = float(row["surface_reelle_bati"])
        except (ValueError, KeyError):
            continue
        if surface <= 0 or valeur <= 0:
            continue
        # Dedoublonnage simple : une meme mutation peut apparaitre en plusieurs lignes
        cle = (row.get("id_mutation"), surface)
        if cle in vus:
            continue
        vus.add(cle)
        pm2 = valeur / surface
        if 200 <= pm2 <= 30000:  # filtre des valeurs aberrantes
            prix_m2.append(pm2)

    result = {
        "code_insee": code_insee,
        "type_local": type_local,
        "annee": annee_retenue,
        "nb_ventes": len(prix_m2),
    }
    if prix_m2:
        result.update({
            "prix_m2_median": round(statistics.median(prix_m2)),
            "prix_m2_min": round(min(prix_m2)),
            "prix_m2_max": round(max(prix_m2)),
        })
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="Prix au m2 d'une commune (DVF).")
    parser.add_argument("--code-insee", required=True, help="Code INSEE (ex: 95127)")
    parser.add_argument("--type", default="Appartement",
                        choices=["Appartement", "Maison"], help="Type de bien")
    parser.add_argument("--annee", help="Annee precise (defaut : la plus recente dispo)")
    args = parser.parse_args(argv)
    try:
        result = prix_commune(args.code_insee, args.type, args.annee)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
