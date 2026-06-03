#!/usr/bin/env python3
"""Skill geocode : adresse -> coordonnees + code INSEE via l'API Adresse (BAN).

Pas de framework, pas de serveur. Script CLI testable seul.
Sortie : JSON sur stdout, code retour 0 si succes, 1 sinon.
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

BAN_URL = "https://api-adresse.data.gouv.fr/search/"


def geocode(query, limit=1):
    """Interroge la BAN et renvoie une liste de resultats normalises."""
    params = urllib.parse.urlencode({"q": query, "limit": limit})
    url = "{}?{}".format(BAN_URL, params)
    req = urllib.request.Request(url, headers={"User-Agent": "immo-scan/0.1"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    results = []
    for feat in data.get("features", []):
        props = feat.get("properties", {})
        lon, lat = feat.get("geometry", {}).get("coordinates", [None, None])
        results.append({
            "label": props.get("label"),
            "lat": lat,
            "lon": lon,
            "code_insee": props.get("citycode"),
            "ville": props.get("city"),
            "code_postal": props.get("postcode"),
            "departement": props.get("context"),
            "score": props.get("score"),
            "type": props.get("type"),
        })
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description="Geocode une adresse francaise via la BAN.")
    parser.add_argument("query", help="Adresse libre, ex: '8 bd du port 95000 Cergy'")
    parser.add_argument("--limit", type=int, default=1, help="Nombre de resultats (defaut 1)")
    args = parser.parse_args(argv)

    try:
        results = geocode(args.query, args.limit)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1

    if not results:
        print(json.dumps({"error": "Aucun resultat", "query": args.query}, ensure_ascii=False))
        return 1

    out = results[0] if args.limit == 1 else results
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
