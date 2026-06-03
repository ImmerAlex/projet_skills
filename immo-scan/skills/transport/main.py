#!/usr/bin/env python3
"""Skill transport : arrets et gares de transport en commun proches d'un point.

Entree : lat/lon (via le skill geocode) + rayon en metres.
Sortie : gares/stations nommees triees par distance + nombre d'arrets de bus.
Source : OpenStreetMap via l'API Overpass.
"""
import argparse
import json
import math
import sys
import urllib.parse
import urllib.request

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

# Filtres "stations structurantes" (gare, metro, tram) -> on remonte le nom + distance
STATIONS = [
    ("railway", "station", "gare/train"),
    ("station", "subway", "metro"),
    ("railway", "tram_stop", "tram"),
]


def _haversine(lat1, lon1, lat2, lon2):
    """Distance en metres entre deux points GPS."""
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _construire_requete(lat, lon, rayon):
    blocs = [
        'nwr["{}"="{}"](around:{},{},{});'.format(c, v, rayon, lat, lon)
        for c, v, _ in STATIONS
    ]
    blocs.append('node["highway"="bus_stop"](around:{},{},{});'.format(rayon, lat, lon))
    corps = "\n".join(blocs)
    return "[out:json][timeout:25];\n(\n{}\n);\nout tags center;".format(corps)


def _interroger(requete):
    data = urllib.parse.urlencode({"data": requete}).encode("utf-8")
    derniere_erreur = None
    for url in OVERPASS_URLS:
        try:
            req = urllib.request.Request(
                url, data=data, headers={"User-Agent": "immo-scan/0.1"}
            )
            with urllib.request.urlopen(req, timeout=40) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            derniere_erreur = exc
    raise RuntimeError("Tous les miroirs Overpass ont echoue ({})".format(derniere_erreur))


def _coord(el):
    if "lat" in el and "lon" in el:
        return el["lat"], el["lon"]
    centre = el.get("center", {})
    return centre.get("lat"), centre.get("lon")


def transport(lat, lon, rayon=1500):
    result = _interroger(_construire_requete(lat, lon, rayon))

    stations = []
    arrets_bus = 0
    vus = set()
    for el in result.get("elements", []):
        tags = el.get("tags", {})
        if tags.get("highway") == "bus_stop":
            arrets_bus += 1
            continue
        # Determiner le type de station
        type_station = None
        for cle, valeur, libelle in STATIONS:
            if tags.get(cle) == valeur:
                type_station = libelle
                break
        if not type_station:
            continue
        nom = tags.get("name")
        if not nom:
            continue
        slat, slon = _coord(el)
        if slat is None:
            continue
        cle = (nom, type_station)
        if cle in vus:
            continue
        vus.add(cle)
        stations.append({
            "nom": nom,
            "type": type_station,
            "distance_m": round(_haversine(lat, lon, slat, slon)),
        })

    stations.sort(key=lambda s: s["distance_m"])
    return {
        "lat": lat, "lon": lon, "rayon_m": rayon,
        "stations": stations[:10],
        "nb_arrets_bus": arrets_bus,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Transports en commun proches (OSM).")
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument("--lon", type=float, required=True)
    parser.add_argument("--rayon", type=int, default=1500, help="Rayon en metres (defaut 1500)")
    args = parser.parse_args(argv)
    try:
        result = transport(args.lat, args.lon, args.rayon)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
