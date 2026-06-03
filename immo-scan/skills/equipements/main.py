#!/usr/bin/env python3
"""Skill equipements : equipements de proximite autour d'un point (OpenStreetMap).

Entree : lat/lon (via le skill geocode) + rayon en metres.
Sortie : comptage par categorie (ecoles, sante, commerces, transports...).
Source : API Overpass (OpenStreetMap).
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

# Categorie -> liste de filtres Overpass (cle=valeur)
CATEGORIES = {
    "ecoles": [
        ("amenity", "school"), ("amenity", "kindergarten"),
        ("amenity", "college"), ("amenity", "university"),
    ],
    "sante": [
        ("amenity", "pharmacy"), ("amenity", "doctors"),
        ("amenity", "hospital"), ("amenity", "clinic"), ("amenity", "dentist"),
    ],
    "commerces": [
        ("shop", "supermarket"), ("shop", "bakery"),
        ("shop", "convenience"), ("shop", "greengrocer"),
    ],
    "transports": [
        ("railway", "station"), ("highway", "bus_stop"),
        ("railway", "tram_stop"), ("amenity", "bus_station"),
    ],
    "loisirs": [
        ("leisure", "park"), ("leisure", "sports_centre"),
        ("amenity", "library"),
    ],
}


def _construire_requete(lat, lon, rayon):
    """Construit une requete Overpass QL comptant chaque categorie."""
    blocs = []
    for filtres in CATEGORIES.values():
        for cle, valeur in filtres:
            blocs.append(
                'nwr["{}"="{}"](around:{},{},{});'.format(cle, valeur, rayon, lat, lon)
            )
    corps = "\n".join(blocs)
    return "[out:json][timeout:25];\n(\n{}\n);\nout tags center;".format(corps)


def equipements(lat, lon, rayon=1000):
    requete = _construire_requete(lat, lon, rayon)
    data = urllib.parse.urlencode({"data": requete}).encode("utf-8")
    derniere_erreur = None
    result = None
    for url in OVERPASS_URLS:  # basculement si un miroir est surcharge (504/429)
        try:
            req = urllib.request.Request(
                url, data=data, headers={"User-Agent": "immo-scan/0.1"}
            )
            with urllib.request.urlopen(req, timeout=40) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            break
        except Exception as exc:  # noqa: BLE001
            derniere_erreur = exc
            continue
    if result is None:
        raise RuntimeError("Tous les miroirs Overpass ont echoue ({})".format(derniere_erreur))

    # Comptage par categorie
    index = {}
    for nom, filtres in CATEGORIES.items():
        for cle, valeur in filtres:
            index[(cle, valeur)] = nom

    comptes = {nom: 0 for nom in CATEGORIES}
    for el in result.get("elements", []):
        tags = el.get("tags", {})
        for (cle, valeur), nom in index.items():
            if tags.get(cle) == valeur:
                comptes[nom] += 1
                break

    return {
        "lat": lat, "lon": lon, "rayon_m": rayon,
        "equipements": comptes,
        "total": sum(comptes.values()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Equipements de proximite (OSM).")
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument("--lon", type=float, required=True)
    parser.add_argument("--rayon", type=int, default=1000, help="Rayon en metres (defaut 1000)")
    args = parser.parse_args(argv)
    try:
        result = equipements(args.lat, args.lon, args.rayon)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
