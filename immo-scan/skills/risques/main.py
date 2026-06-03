#!/usr/bin/env python3
"""Skill risques : risques naturels et technologiques d'une commune via Georisques.

Entree : code INSEE (obtenu via le skill geocode).
Sortie : JSON synthetique des risques (inondation, seisme, radon, ICPE/SEVESO...).
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

BASE = "https://www.georisques.gouv.fr/api/v1"


def _get(path, params):
    url = "{}/{}?{}".format(BASE, path, urllib.parse.urlencode(params))
    req = urllib.request.Request(url, headers={"User-Agent": "immo-scan/0.1"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def risques_commune(code_insee):
    """Agrege plusieurs endpoints Georisques pour une commune."""
    out = {"code_insee": code_insee}

    # Risques recenses (GASPAR) : data[0].risques_detail[].libelle_risque_long
    try:
        gaspar = _get("gaspar/risques", {"code_insee": code_insee, "page": 1, "page_size": 50})
        data = gaspar.get("data", [])
        details = data[0].get("risques_detail", []) if data else []
        out["risques_recenses"] = [
            d.get("libelle_risque_long") for d in details if d.get("libelle_risque_long")
        ]
    except Exception as exc:  # noqa: BLE001
        out["risques_recenses_erreur"] = str(exc)

    # Radon (potentiel par commune)
    try:
        radon = _get("radon", {"code_insee": code_insee})
        data = radon.get("data", [])
        if data:
            out["radon_potentiel"] = data[0].get("classe_potentiel")
    except Exception as exc:  # noqa: BLE001
        out["radon_erreur"] = str(exc)

    # Zonage sismique
    try:
        sismique = _get("zonage_sismique", {"code_insee": code_insee})
        data = sismique.get("data", [])
        if data:
            out["zonage_sismique"] = data[0].get("zone_sismicite")
    except Exception as exc:  # noqa: BLE001
        out["sismique_erreur"] = str(exc)

    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description="Risques d'une commune (Georisques).")
    parser.add_argument("--code-insee", required=True, help="Code INSEE commune (ex: 95127)")
    args = parser.parse_args(argv)
    try:
        result = risques_commune(args.code_insee)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
