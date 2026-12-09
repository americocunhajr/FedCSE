#!/usr/bin/env python3
"""
step05_canonical_relations.py
=============================

Purpose
-------
#6  The v0.6 schema allows several encodings of the same fact.  "The model
    was trained on dataset X" can be written on the model OR on the
    training run; a run can point to X with both "input" and
    "training-data".  The pilot measures role agreement, so encoding
    variance would be counted as disagreement, and queries would miss links.

#7  The asset type "validation record" had no role, so it could not be linked.

The rule adopted in profile v0.7
--------------------------------
    Annotators may write shortcuts.  Storage is canonical: every usage is
    recorded on the ACTIVITY (the run) that used the asset.  Queries see
    the shortcuts again through inference rules.

Canonicalization rules (applied in this order)
----------------------------------------------
  C0  alias       v0.6 'software-environment'      -> 'execution-environment'
  C1  training    model --training-data--> X       -> T --training-data--> X,
                  where model --generated-by--> T  (T created as an
                  UNRESOLVED placeholder run if the model names none)
  C2  evaluation  result --evaluation-benchmark--> D -> E --evaluation-benchmark--> D,
                  where result --generated-by--> E (placeholder if missing)
  C3  validation  record --validates--> X          -> V --validation-target--> X,
                  where record --generated-by--> V (placeholder if missing)
  C4  duplicates  run --input--> X  and  run --training-data--> X
                  -> keep only training-data (the more specific role)

Inference rules (derived views for queries; never stored)
---------------------------------------------------------
  I1  model trainedOn X        <=  model generated-by T  and  T training-data X
  I2  result followedBenchmark D <= result generated-by E and E evaluation-benchmark D
  I3  record validates X       <=  record generated-by V and V validation-target X

The demo encodes the same W-H lineage in two styles (two annotators) and
shows that edge agreement rises after canonicalization; the edges that
still differ are genuine disagreements.

Usage
-----
  python step05_canonical_relations.py                  # built-in two-annotator demo
  python step05_canonical_relations.py --records DIR    # canonicalize your records
  python step05_canonical_relations.py --records DIR --export-prov

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

import argparse
import copy
from pathlib import Path

from fcaprofile import records as R
from fcaprofile import vocabulary as V


# ======================================================================
# 1. Helpers
# ======================================================================
def index_of(records):
    return {r["@id"]: r for r in records}


def edges(records):
    """All relations as (source, role, target) triples."""
    return {(r["@id"], rel["eng:role"], rel["eng:target"])
            for r in records for rel in r.get("eng:relations", [])}


def generating_run(rec):
    for rel in rec.get("eng:relations", []):
        if rel["eng:role"] == "generated-by":
            return rel["eng:target"]
    return None


def placeholder_run(records, asset, kind, log):
    """Create an UNRESOLVED run that generated `asset` (a PROV 'blank node')."""
    run_id = f"{asset['@id']}#generating-{kind}-run"
    if run_id not in index_of(records):
        run = R.new_record(run_id, "workflow-run",
                           f"Unidentified {kind} run that produced {asset['@id']}",
                           runKind=kind, placeholder=True)
        R.set_evidence(run, "none", "not-assessed",
                       note="created by canonicalization; the source names no run")
        records.append(run)
        R.add_relation(asset, "generated-by", run_id, resolution="unresolved",
                       note="placeholder created by canonicalization")
        log.append(f"placeholder {kind} run created for {asset['@id']}")
    return run_id


# ======================================================================
# 2. Canonicalization
# ======================================================================
SHORTCUTS = {
    # (role written, source type) -> (canonical role, run kind)
    ("training-data", "trained-model"): ("training-data", "training"),
    ("training-data@model", "trained-model"): ("training-data", "training"),
    ("evaluation-benchmark", "benchmark-result"): ("evaluation-benchmark", "evaluation"),
    ("evaluation-benchmark@result", "benchmark-result"): ("evaluation-benchmark", "evaluation"),
    ("validates", "validation-record"): ("validation-target", "validation"),
}


def canonicalize(records):
    """Return (new records, log).  The input list is not modified."""
    records = copy.deepcopy(records)
    log = []
    idx = index_of(records)

    for rec in list(records):
        atype = R.asset_type_of(rec)
        kept = []
        for rel in rec.get("eng:relations", []):
            role = V.ROLE_ALIASES_V06.get(rel["eng:role"], rel["eng:role"])     # C0
            if role != rel["eng:role"]:
                log.append(f"C0 {rec['@id']}: '{rel['eng:role']}' -> '{role}'")
                rel["eng:role"] = role
            key = (role, atype)
            if key not in SHORTCUTS:
                kept.append(rel)
                continue
            canon_role, kind = SHORTCUTS[key]                                   # C1-C3
            run_id = generating_run(rec) or placeholder_run(records, rec, kind, log)
            idx = index_of(records)
            if run_id not in idx:
                run = R.new_record(run_id, "workflow-run", "Unresolved source-named run", placeholder=True)
                R.set_evidence(run, "none", "not-assessed", note="target absent; no run identity inferred")
                records.append(run)
                idx[run_id] = run
            run = idx[run_id]
            if not any(r["eng:role"] == canon_role and r["eng:target"] == rel["eng:target"]
                       for r in run["eng:relations"]):
                R.add_relation(run, canon_role, rel["eng:target"], rel.get("eng:resolution", "unresolved"),
                               rel.get("eng:note"))
            log.append(f"{ {'training': 'C1', 'evaluation': 'C2', 'validation': 'C3'}[kind]} "
                       f"{rec['@id']} --{role}--> {rel['eng:target']}  moved to run {run_id}")
        rec["eng:relations"] = kept

    for rec in records:                                                        # C4
        rels = rec.get("eng:relations", [])
        trained_on = {r["eng:target"] for r in rels if r["eng:role"] == "training-data"}
        before = len(rels)
        rec["eng:relations"] = [r for r in rels if not (r["eng:role"] == "input"
                                                        and r["eng:target"] in trained_on)]
        if len(rec["eng:relations"]) < before:
            log.append(f"C4 {rec['@id']}: duplicate 'input' removed (kept 'training-data')")
    return records, log


# ======================================================================
# 3. Inference: derived views for queries
# ======================================================================
def infer_views(records):
    idx = index_of(records)
    views = set()
    rule = {("trained-model", "training-data"): "trainedOn",
            ("benchmark-result", "evaluation-benchmark"): "followedBenchmark",
            ("validation-record", "validation-target"): "validates"}
    for rec in records:
        run_id = generating_run(rec)
        if run_id is None or run_id not in idx:
            continue
        for rel in idx[run_id]["eng:relations"]:
            key = (R.asset_type_of(rec), rel["eng:role"])
            if key in rule:
                views.add((rec["@id"], rule[key], rel["eng:target"]))
    return views


# ======================================================================
# 4. Comparing two annotators' graphs
# ======================================================================
def comparable_edges(records):
    """Name each run by WHAT it generated, so placeholder and explicit runs
    that play the same part compare equal (graph comparison modulo blank nodes)."""
    idx = index_of(records)
    produced = {}
    for rec in records:
        run_id = generating_run(rec)
        if run_id:
            produced.setdefault(run_id, []).append(rec["@id"])
    alias = {rid: "run-that-generated[" + ",".join(sorted(a)) + "]"
             for rid, a in produced.items() if rid in idx}
    return {(alias.get(s, s), role, alias.get(t, t)) for s, role, t in edges(records)}


def jaccard(a, b):
    return 1.0 if not (a or b) else len(a & b) / len(a | b)


# ======================================================================
# 5. PROV export (to show the mapping is mechanical)
# ======================================================================
def to_prov_lines(records):
    """Canonical edges as PROV-O statements (Turtle-like, one per line)."""
    lines = ["@prefix prov: <http://www.w3.org/ns/prov#> .",
             f"@prefix eng: <{V.TERMS_NAMESPACE}> .", ""]
    for s, role, t in sorted(edges(records)):
        r = V.ROLES[role]
        if r.prov.startswith("prov:qualifiedUsage"):
            hadrole = r.prov.split("prov:hadRole ")[1].rstrip("]")
            lines.append(f"<{s}> prov:qualifiedUsage [ a prov:Usage ; prov:entity <{t}> ; "
                         f"prov:hadRole {hadrole} ] .")
        else:
            lines.append(f"<{s}> {r.prov} <{t}> .")
    return lines


# ======================================================================
# 6. Demo: the W-H lineage written by two annotators
# ======================================================================
def demo_records():
    P = "urn:fca:demo:wh:"
    base = [R.new_record(P + "dataset", "dataset", "W-H measured data", data_origin="experiment"),
            R.new_record(P + "definition", "benchmark-definition", "split + free-run RMSE"),
            R.new_record(P + "environment", "execution-environment", "Python environment"),
            R.new_record(P + "model", "trained-model", "LTI model"),
            R.new_record(P + "run:evaluation", "workflow-run", "evaluation run"),
            R.new_record(P + "result", "benchmark-result", "test RMSE"),
            R.new_record(P + "validation", "validation-record", "residual check of the model")]

    # Annotator A: shortcut style, v0.6 role names
    A = copy.deepcopy(base)
    a = index_of(A)
    a[P + "model"]["eng:relations"].append(
        {"eng:role": "training-data", "eng:target": P + "dataset", "eng:resolution": "local"})
    a[P + "result"]["eng:relations"] += [
        {"eng:role": "generated-by", "eng:target": P + "run:evaluation", "eng:resolution": "local"},
        {"eng:role": "evaluation-benchmark", "eng:target": P + "definition", "eng:resolution": "local"}]
    a[P + "run:evaluation"]["eng:relations"] += [
        {"eng:role": "input", "eng:target": P + "model", "eng:resolution": "local"},
        {"eng:role": "software-environment", "eng:target": P + "environment", "eng:resolution": "local"}]
    a[P + "validation"]["eng:relations"].append(
        {"eng:role": "validates", "eng:target": P + "model", "eng:resolution": "local"})

    # Annotator B: activity-centred style, with one redundant 'input'
    B = copy.deepcopy(base)
    B += [R.new_record(P + "run:training", "workflow-run", "training run"),
          R.new_record(P + "run:validation", "workflow-run", "validation run")]
    b = index_of(B)
    R.add_relation(b[P + "model"], "generated-by", P + "run:training")
    R.add_relation(b[P + "run:training"], "training-data", P + "dataset")
    R.add_relation(b[P + "run:training"], "input", P + "dataset")          # redundant
    R.add_relation(b[P + "run:evaluation"], "input", P + "model")
    R.add_relation(b[P + "run:evaluation"], "evaluation-benchmark", P + "definition")
    R.add_relation(b[P + "result"], "generated-by", P + "run:evaluation")
    R.add_relation(b[P + "validation"], "generated-by", P + "run:validation")
    R.add_relation(b[P + "run:validation"], "validation-target", P + "model")
    # B forgot the execution environment of the evaluation run (a REAL disagreement)
    return A, B


# ======================================================================
# 7. Main
# ======================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records", help="folder of *.jsonld records to canonicalize")
    ap.add_argument("--export-prov", action="store_true")
    ap.add_argument("--out", default="outputs/step05")
    args = ap.parse_args()
    out = Path(args.out)

    if args.records:
        recs, log = canonicalize(R.load_records(args.records))
        print("\n".join(log) or "already canonical")
        problems = R.validate_records(recs)
        leftover = [e for e in edges(recs) if not V.ROLES[e[1]].canonical]
        print("validation:", "OK" if not problems else problems)
        print("non-canonical roles left:", leftover or "none")
        R.save_records(recs, out / "canonical_records")
        if args.export_prov:
            (out / "lineage_prov.ttl").write_text("\n".join(to_prov_lines(recs)) + "\n")
        return

    A, B = demo_records()
    before = jaccard(comparable_edges(A), comparable_edges(B))
    A2, logA = canonicalize(A)
    B2, logB = canonicalize(B)
    eA, eB = comparable_edges(A2), comparable_edges(B2)
    after = jaccard(eA, eB)

    print("Annotator A, canonicalization log:")
    print("  " + "\n  ".join(logA))
    print("Annotator B, canonicalization log:")
    print("  " + "\n  ".join(logB))
    print(f"\nEdge agreement (Jaccard) before: {before:.2f}   after: {after:.2f}")
    print('Synthetic encoding illustration; run identifiers are excluded from this structural-role score and require separate identity agreement.')
    R.write_json(out / 'demo_agreement.json', {'isSyntheticDemo':True,'before':before,'after':after,'identity_agreement':'not assessed; distinct named runs must be assessed separately'})
    print("Edges that still differ (genuine disagreements):")
    for e in sorted(eA ^ eB):
        print(f"  {'A only' if e in eA else 'B only'}: {e[0]} --{e[1]}--> {e[2]}")
    print("\nDerived views (identical for A and B):", infer_views(A2) == infer_views(B2))
    for v in sorted(infer_views(A2)):
        print(f"  {v[0]} {v[1]} {v[2]}")
    for name, recs in (("A", A2), ("B", B2)):
        problems = R.validate_records(recs)
        print(f"validation {name}:", "OK" if not problems else problems)
    R.save_records(A2, out / "demo_annotator_A")
    R.save_records(B2, out / "demo_annotator_B")
    if args.export_prov:
        (out / "demo_prov_B.ttl").write_text("\n".join(to_prov_lines(B2)) + "\n")
        print(f"PROV export: {out}/demo_prov_B.ttl")


if __name__ == "__main__":
    main()
