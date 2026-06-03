#!/usr/bin/env python3
"""Skill demographie : profil d'une commune (population, densite, rattachement).

Entree : code INSEE (via le skill geocode).
Sortie : population, superficie, densite, departement, region.
Source : API Decoupage administratif (geo.api.gouv.fr), donnees INSEE.
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

BASE = "https://geo.api.gouv.fr/communes"
CHAMPS = "nom,code,population,surface,codesPostaux,departement,region"


def demographie_commune(code_insee):
    params = urllib.parse.urlencode({"fields": CHAMPS})
    url = "{}/{}?{}".format(BASE, code_insee, params)
    req = urllib.request.Request(url, headers={"User-Agent": "immo-scan/0.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    population = data.get("population")
    surface_ha = data.get("surface")  # en hectares
    densite = None
    surface_km2 = None
    if population and surface_ha:
        surface_km2 = round(surface_ha / 100, 2)  # ha -> km2
        densite = round(population / surface_km2)

    return {
        "code_insee": data.get("code"),
        "commune": data.get("nom"),
        "population": population,
        "surface_km2": surface_km2,
        "densite_hab_km2": densite,
        "codes_postaux": data.get("codesPostaux"),
        "departement": (data.get("departement") or {}).get("nom"),
        "region": (data.get("region") or {}).get("nom"),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Profil demographique d'une commune.")
    parser.add_argument("--code-insee", required=True, help="Code INSEE (ex: 95127)")
    args = parser.parse_args(argv)
    try:
        result = demographie_commune(args.code_insee)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
