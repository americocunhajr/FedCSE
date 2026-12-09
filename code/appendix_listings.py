#!/usr/bin/env python3
"""
appendix_listings.py
====================

Write three condensed excerpts for the supplement (moved out of the paper in
v35) from the canonical records and the query results:

    outputs/listings/jhtdb_record.txt      a condensed audited dataset record
    outputs/listings/burgers_lineage.txt   the lineage of Burgers surrogate v2
    outputs/listings/cq6_response.txt      a Level 1 answer with an indeterminate candidate

Condensing drops the "eng:" prefix, keeps the stated keys only and rounds
numbers for print; the full JSON-LD records are in the supplement.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import json
from pathlib import Path

from fcaprofile import records as R

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs/listings"
JHTDB = "https://turbulence.idies.jhu.edu/datasets/wallBoundedTurbulence/channelFlow"
P = "urn:fca:burgers:"


def strip(obj):
    if isinstance(obj, dict):
        return {k.removeprefix("eng:"): strip(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [strip(v) for v in obj]
    return obj


def rnd(x, digits):
    return round(x, digits) if isinstance(x, float) else x


def dump(obj):
    """Two-level JSON: one key per line, inner objects on one line."""
    lines = ["{"]
    items = list(obj.items())
    for i, (k, v) in enumerate(items):
        if isinstance(v, dict) and any(isinstance(x, (dict, list)) for x in v.values()):
            inner = ",\n".join(f'   "{a}": {json.dumps(b, ensure_ascii=False)}' for a, b in v.items())
            text = f' "{k}": {{\n{inner}}}'
        elif isinstance(v, list) and len(json.dumps(v)) > 80:
            inner = ",\n".join(f"   {json.dumps(b, ensure_ascii=False)}" for b in v)
            text = f' "{k}": [\n{inner}]'
        else:
            text = f' "{k}": {json.dumps(v, ensure_ascii=False)}'
        lines.append(text + ("," if i < len(items) - 1 else ""))
    return "\n".join(lines) + "}\n"


def main():
    recs = {r["@id"]: r for r in R.load_records(ROOT / "outputs/step05/canonical_records")}
    OUT.mkdir(parents=True, exist_ok=True)

    j = strip(recs[JHTDB])
    retau = [x for x in j["frictionReynoldsNumber"]]
    summary = next(x for x in retau if x.get("form") == "summary")
    approx = next(x for x in retau if x.get("form") == "approximate")
    fid = j["fidelityStatements"][0]
    jhtdb = {
        "@id": JHTDB, "assetType": j["assetType"], "dataOrigin": j["dataOrigin"],
        "identity": {"mode": j["identity"]["mode"], "strength": j["identity"]["strength"],
                     "proxyPublication": j["identity"]["proxyPublication"]},
        "versionLifecycle": {"status": j["versionLifecycle"]["status"]},
        "accessAndTerms": {"license": j["accessAndTerms"]["license"],
                           "trainingUse": j["accessAndTerms"]["trainingUse"],
                           "redistribution": j["accessAndTerms"]["redistribution"]},
        "frictionReynoldsNumber": [
            {"form": "approximate", "value": approx["value"], "tolerance": approx.get("tolerance")},
            {"form": "time-series-reference",
             "reference": next(x for x in retau if x.get("form") == "time-series-reference")["reference"]},
            {"form": "summary", "min": rnd(summary["min"], 2), "max": rnd(summary["max"], 2),
             "n": summary["n"], "kind": summary["kind"]}],
        "fidelityStatements": [{"quantity": fid["quantity"], "estimate": rnd(fid["estimate"], 2),
                                "uncertainty": {"type": fid["uncertainty"]["type"],
                                                "value": rnd(fid["uncertainty"]["value"], 2)},
                                "effectiveSampleSize": rnd(fid["effectiveSampleSize"], 1),
                                "computedBy": "this work"}],
        "evidence": {k: j["evidence"][k] for k in ("kind", "runIdentity", "reproducibility")},
        "integrity": {"status": j["integrity"]["status"],
                      "partialChecksum": j["integrity"]["partialChecksum"]["scope"].split(";")[0]},
        "domainExtension": {"namespace": j["domainExtension"]["namespace"]},
    }
    (OUT / "jhtdb_record.txt").write_text(dump(jhtdb))

    m = strip(recs[P + "model:v2"])
    run = strip(recs[P + "run:training-v2"])
    vrun = strip(recs[P + "run:validation-v2"])
    vrec = strip(recs[P + "validation-record:v2"])
    rel = lambda r, role: [e["target"] for e in r["relations"] if e["role"] == role]
    env = m["trainingEnvelope"]
    ev = vrec["validationEvidence"]
    reg = ev["regimeEvaluations"][0]
    lineage = {
        "model": P + "model:v2",
        "revision-of": rel(m, "revision-of")[0],
        "generated-by": {"run": rel(m, "generated-by")[0], "training-data": rel(run, "training-data")},
        "trainingEnvelope": {"rule": "E1", "status": env["status"],
                             "Re": [rnd(env["parameters"]["reynoldsNumber"]["min"], 2),
                                    rnd(env["parameters"]["reynoldsNumber"]["max"], 2)]},
        "validation": {"run": P + "run:validation-v2",
                       "validation-target": rel(vrun, "validation-target")[0],
                       "input": rel(vrun, "input")[0],
                       "record": P + "validation-record:v2"},
        "regimeEvaluation": {"band": reg["band"], "n": reg["n"], "median": rnd(reg["median"], 4),
                             "p90": rnd(reg["p90"], 4), "fractionWithin": rnd(reg["fractionWithin"], 4),
                             "threshold": reg["threshold"]},
    }
    (OUT / "burgers_lineage.txt").write_text(dump(lineage))

    results = json.loads((ROOT / "outputs/step06/query_results.json").read_text())["results"]
    cq6 = next(r for r in results if r["query"] == "CQ6" and r["world"] == "open")
    ind = [o for o in cq6["outcomes"] if o["outcome"] == "indeterminate"]
    response = {"query": "CQ6", "world": "open",
                "matches": [o["id"] for o in cq6["outcomes"] if o["outcome"] == "match"],
                "indeterminate": [{"id": o["id"], "reason": o["reasons"][0],
                                   "furtherReasons": len(o["reasons"]) - 1} for o in ind]}
    (OUT / "cq6_response.txt").write_text(dump(response))
    print("Supplement listings written:", ", ".join(p.name for p in sorted(OUT.glob("*.txt"))))


if __name__ == "__main__":
    main()
