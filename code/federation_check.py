#!/usr/bin/env python3
"""
federation_check.py
===================

A two-provider run of the six competency queries.

What it tests
-------------
The canonical records are split between two providers that store them in
different local formats:

  provider A  simulation repository: one flat row per asset, local column
              names and local codes (e.g. origin "sim", support "bounds");
  provider B  laboratory and field repository: nested documents with typed
              links, its own codes (e.g. origin "measured").

Each provider has its own adapter that maps local fields to the Level 1
properties (`_eng_*`) and loads them into its own Mongo-compatible backend.
A registry sends the same official OPTIMADE filter pair (DEFINITELY,
POSSIBLY) to both providers, merges the identifiers they return and assigns
match, indeterminate or non-match.  The merged answers must equal the
central evaluation of step 6 for every record, query and world assumption.

What it does not test
---------------------
Both adapters were written by the same author, the providers run on one
machine, and no relation crosses providers.  Agreement between independently
written adapters is the subject of the pilot (Section 5 of the paper).

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : November 2026
"""

import json
from pathlib import Path

import mongomock
from optimade.filterparser import LarkParser
from optimade.filtertransformers.mongo import MongoTransformer

from fcaprofile import records as R
from fcaprofile.logic import best_support
from step06_three_valued_query import PROP, render, translate

ROOT = Path(__file__).resolve().parent
UNKNOWN = (None, "unknown", "not-assessed")

# ----------------------------------------------------------------------
# Local vocabularies (each provider has its own codes)
# ----------------------------------------------------------------------
A_ORIGIN = {"simulation": "sim", "experiment": "exp", "field-monitoring": "field"}
A_SUPPORT = {"range": "samples", "uncertain": "bounds"}
B_ORIGIN = {"simulation": "computed", "experiment": "measured", "field-monitoring": "monitored"}
B_LINK = {"local": "in-repository", "persistent": "pid", "unresolved": "dangling"}


def _get(rec, *path):
    for key in path:
        if not isinstance(rec, dict):
            return None
        rec = rec.get(key)
    return None if rec in UNKNOWN else rec


def _resolution(rec, index, role_chain):
    """Recorded resolution along generated-by -> (evaluation-benchmark)."""
    gen = [e for e in rec.get("eng:relations", []) if e["eng:role"] == "generated-by"]
    if not gen:
        return None
    if role_chain == "generated-by":
        return gen[0]["eng:resolution"]
    run = index.get(gen[0]["eng:target"])
    links = [e for e in (run or {}).get("eng:relations", []) if e["eng:role"] == "evaluation-benchmark"]
    return links[0]["eng:resolution"] if links else None


# ----------------------------------------------------------------------
# Provider A: flat rows
# ----------------------------------------------------------------------
def _derived(rec):
    """Provider-side derived values: training envelope (rule TE1) and the
    materialized CQ8 accuracy fraction, read from the projected record."""
    cand = CANDIDATES.get(rec["@id"], {})
    env = (cand.get("eng:envelopeRe") or [None])[0]
    meta = cand.get("eng:envelopeReMeta") or {}
    from prepare_frozen_queries import ACC_PROP
    return env, meta.get("unit"), cand.get(ACC_PROP), cand.get("eng:trainingUse")


CANDIDATES = {}


def export_a(rec):
    """How provider A stores a record natively."""
    reps = rec.get("eng:frictionReynoldsNumber")
    support = best_support(reps) if reps else None
    env, env_unit, acc, training = _derived(rec)
    row = {"asset_id": rec["@id"], "kind": rec["eng:assetType"], "training_use": training,
           "accuracy_cq8": acc, "envelope_unit": env_unit,
           "origin": A_ORIGIN.get(rec.get("eng:dataOrigin")),
           "grid_nx": _get(rec, "eng:numericalFidelity", "eng:grid", "eng:nx"),
           "licence_state": _get(rec, "eng:accessAndTerms", "eng:termsStatus"),
           "release": _get(rec, "eng:versionLifecycle", "eng:status"),
           "pid": _get(rec, "eng:identity", "eng:strength"),
           "bytes": _get(rec, "eng:integrity", "eng:status"),
           "run_named": _get(rec, "eng:evidence", "eng:runIdentity"),
           "rerun": _get(rec, "eng:evidence", "eng:reproducibility"),
           "evidence_type": _get(rec, "eng:evidence", "eng:kind"),
           "community": _get(rec, "eng:domainExtension", "eng:namespace")}
    if support:
        row.update(retau_lo=support[0].lo, retau_hi=support[0].hi, retau_how=A_SUPPORT[support[1]],
                   retau_unit=(CANDIDATES.get(rec["@id"], {}).get("eng:frictionReynoldsNumberMeta") or {}).get("unit"))
    if env:
        row.update(envelope_state=env["status"], envelope_re_lo=env.get("min"), envelope_re_hi=env.get("max"))
    return {k: v for k, v in row.items() if v is not None}


def adapter_a(row):
    """Provider A's adapter: local columns -> Level 1 properties."""
    inv = {v: k for k, v in A_ORIGIN.items()}
    out = {"_id": row["asset_id"], "_eng_assettype": row["kind"]}
    pairs = {"origin": "_eng_data_origin", "grid_nx": "_eng_nx", "licence_state": "_eng_termsstatus",
             "release": "_eng_lifecycle", "pid": "_eng_identitystrength", "bytes": "_eng_integrity",
             "run_named": "_eng_runidentity", "rerun": "_eng_reproducibility",
             "evidence_type": "_eng_evidencekind", "community": "_eng_domainnamespace",
             "training_use": "_eng_traininguse", "accuracy_cq8": "_eng_acc_re_30_45_rl2_0p02",
             "envelope_state": "_eng_envre_status", "envelope_re_lo": "_eng_envre_min",
             "envelope_re_hi": "_eng_envre_max", "envelope_unit": "_eng_envre_unit"}
    for local, prop in pairs.items():
        if local in row:
            out[prop] = inv[row[local]] if local == "origin" else row[local]
    if "retau_lo" in row:
        out.update(_eng_re_tau_min=row["retau_lo"], _eng_re_tau_max=row["retau_hi"],
                   _eng_re_tau_kind={v: k for k, v in A_SUPPORT.items()}[row["retau_how"]])
        if row.get("retau_unit"):
            out["_eng_re_tau_unit"] = row["retau_unit"]
    return out


# ----------------------------------------------------------------------
# Provider B: nested documents with typed links
# ----------------------------------------------------------------------
def export_b(rec, index):
    """How provider B stores a record natively."""
    doc = {"identifier": rec["@id"], "class": rec["eng:assetType"],
           "provenance": {"origin": B_ORIGIN.get(rec.get("eng:dataOrigin")),
                          "evidence": {k.removeprefix("eng:"): v for k, v in
                                       (rec.get("eng:evidence") or {}).items() if v not in UNKNOWN}},
           "rights": {"status": _get(rec, "eng:accessAndTerms", "eng:termsStatus"),
                      "training": _derived(rec)[3]},
           "release": {"state": _get(rec, "eng:versionLifecycle", "eng:status"),
                       "identifier_strength": _get(rec, "eng:identity", "eng:strength")},
           "checksum": {"state": _get(rec, "eng:integrity", "eng:status")},
           "domain": _get(rec, "eng:domainExtension", "eng:namespace"),
           "links": {"generator": B_LINK.get(_resolution(rec, index, "generated-by")),
                     "benchmark": B_LINK.get(_resolution(rec, index, "evaluation-benchmark"))}}
    env, env_unit, acc, _ = _derived(rec)
    if env:
        doc["training_envelope"] = {"reynolds": {"state": env["status"], "from": env.get("min"),
                                                 "to": env.get("max"), "unit": env_unit}}
    if acc is not None:
        doc["validation"] = {"cq8_fraction": acc}
    return doc


def adapter_b(doc):
    """Provider B's adapter: nested fields -> Level 1 properties."""
    inv_origin = {v: k for k, v in B_ORIGIN.items()}
    inv_link = {v: k for k, v in B_LINK.items()}
    ev = doc["provenance"]["evidence"]
    out = {"_id": doc["identifier"], "_eng_assettype": doc["class"],
           "_eng_data_origin": inv_origin.get(doc["provenance"]["origin"]),
           "_eng_termsstatus": doc["rights"]["status"],
           "_eng_traininguse": doc["rights"].get("training"),
           "_eng_lifecycle": doc["release"]["state"],
           "_eng_identitystrength": doc["release"]["identifier_strength"],
           "_eng_integrity": doc["checksum"]["state"],
           "_eng_runidentity": ev.get("runIdentity"),
           "_eng_reproducibility": ev.get("reproducibility"),
           "_eng_evidencekind": ev.get("kind"),
           "_eng_domainnamespace": doc["domain"],
           "_eng_generatingresolution": inv_link.get(doc["links"]["generator"]),
           "_eng_benchmarkresolution": inv_link.get(doc["links"]["benchmark"])}
    if "training_envelope" in doc:
        v = doc["training_envelope"]["reynolds"]
        out.update(_eng_envre_status=v["state"], _eng_envre_min=v["from"], _eng_envre_max=v["to"],
                   _eng_envre_unit=v["unit"])
    if "validation" in doc:
        out["_eng_acc_re_30_45_rl2_0p02"] = doc["validation"]["cq8_fraction"]
    return {k: v for k, v in out.items() if v is not None}


# ----------------------------------------------------------------------
# Registry
# ----------------------------------------------------------------------
def federate(adapt_a=None, adapt_b=None):
    """Run every query through the registry; return (rows, all_agree, providers)."""
    adapt_a, adapt_b = adapt_a or adapter_a, adapt_b or adapter_b
    spec = json.loads((ROOT / "outputs/step06/frozen_queries.json").read_text())
    PROP.update(spec["properties"])
    central = {(r["world"], r["query"]): {o["id"]: o["outcome"] for o in r["outcomes"]}
               for r in json.loads((ROOT / "outputs/step06/query_results.json").read_text())["results"]}
    records = R.load_records(ROOT / "outputs/step05/canonical_records")
    index = {r["@id"]: r for r in records}
    from prepare_frozen_queries import project_records
    CANDIDATES.clear()
    CANDIDATES.update({c["@id"]: c for c in project_records(records)[0]})
    # Provider A holds the simulation sources and the whole Burgers lineage
    # (its campaign run and environment carry no data origin of their own).
    in_a = lambda r: r.get("eng:dataOrigin") == "simulation" or r["@id"].startswith("urn:fca:burgers:")
    simulation = [r for r in records if in_a(r)]
    others = [r for r in records if not in_a(r)]

    providers = {"A (simulation, flat rows)": mongomock.MongoClient().a.records,
                 "B (laboratory and field, nested documents)": mongomock.MongoClient().b.records}
    coll_a, coll_b = providers.values()
    coll_a.insert_many([adapt_a(export_a(r)) for r in simulation])
    coll_b.insert_many([adapt_b(export_b(r, index)) for r in others])

    parser, transformer = LarkParser(), MongoTransformer()
    rows, all_ok = [], True
    for world in ("open", "closed"):
        for name, query in spec["queries"].items():
            definite, possible = set(), set()
            for coll in providers.values():                      # registry fan-out
                d, p = [transformer.transform(parser.parse(render(f))) for f in translate(query, world)]
                definite |= {x["_id"] for x in coll.find(d)}
                possible |= {x["_id"] for x in coll.find(p)}
            merged = {rid: "match" if rid in definite else "indeterminate" if rid in possible
                      else "non-match" for rid in index}
            expected = central[(world, name)]
            disagree = sorted(rid for rid in index if merged[rid] != expected[rid])
            m_fed = {r for r, o in merged.items() if o == "match"}
            m_cen = {r for r, o in expected.items() if o == "match"}
            jaccard = 1.0 if not (m_fed | m_cen) else len(m_fed & m_cen) / len(m_fed | m_cen)
            all_ok &= not disagree
            rows.append({"world": world, "query": name, "disagreements": disagree,
                         "match_set_jaccard": jaccard, "matches": len(m_fed),
                         "indeterminate": sum(o == "indeterminate" for o in merged.values())})
    return rows, all_ok, providers, index


def main():
    rows, all_ok, providers, index = federate()
    R.write_json(ROOT / "outputs/step06/federation_check.json", {
        "providers": {k: len(v.distinct("_id")) for k, v in providers.items()},
        "outcome_comparisons": len(rows) * len(index), "all_agree": all_ok, "checks": rows,
        "scope": "two providers with different local formats and separate adapters and backends, "
                 "on one machine; adapters written by one author; no cross-provider relation"})
    print(f"Two-provider federation reproduces the central outcomes: {all_ok} "
          f"({len(rows) * len(index)} record-query comparisons)")
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
