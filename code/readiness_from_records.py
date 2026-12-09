#!/usr/bin/env python3
"""
readiness_from_records.py
=========================

Derive every cell of Figure 3b from the canonical records, and check each
stored judgment against the record's controlled fields.

Sources of each row
-------------------
  ten macro aspects,        curator judgments stored in eng:readinessEvidence,
  domain extension          each with its reason and sources (criteria in
                            Appendix D of the paper)
  identity ... relations,   eng:readinessEvidence, graded by
  fixity                    governance.READINESS_RULES and CHECKED against
                            the controlled fields of the record
  run identity,             computed from eng:evidence (two-axis evidence)
  reproducibility

The two permission rows show the stored use status of each activity
(explicit or conditional permission, undetermined, prohibition), so a missing
permission is never drawn as a prohibition.

Cells marked "this work" (dagger in the figure) take their value from the
open W-H lineage records produced in this study, so the reader can separate
repository evidence from evidence the study added.

Outputs
-------
  outputs/step11/readiness_from_records.json   rows used by figures.py
  outputs/step11/readiness_from_records.csv    supplementary table

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import csv
from pathlib import Path

from fcaprofile import records as R
from fcaprofile import vocabulary as V

ROOT = Path(__file__).resolve().parent

COLUMNS = [  # (label in the figure, record id, data origin)
    ("JHTDB", "https://turbulence.idies.jhu.edu/datasets/wallBoundedTurbulence/channelFlow", "simulation"),
    ("TOP", "https://github.com/ISosnovik/top", "simulation"),
    ("BistableX", "https://doi.org/10.5281/zenodo.15174157", "experiment"),
    ("W–H", "urn:fca:wh:dataset", "experiment"),
    ("ESM", "urn:fca:esm:IT-2012-0008:IT.NVL..HNE:ACC:MP", "field-monitoring"),
    ("Real Vibrations", "urn:fca:realvibrations:rv-000145", "field-monitoring"),
]

MACRO_ROWS = [  # (label, key in eng:readinessEvidence)
    ("Data origin", "eng:dataOrigin"), ("System", "eng:system"),
    ("Domain of definition", "eng:domainOfDefinition"),
    ("Discretization or sampling", "eng:discretizationOrSampling"), ("Forcing", "eng:forcing"),
    ("Quantities", "eng:quantities"), ("Fidelity and uncertainty", "eng:fidelityUncertainty"),
    ("Regime and parameter domain", "eng:regimeParameterDomain"), ("Volume and format", "eng:volumeFormat"),
    ("Intended tasks", "eng:intendedTasks"),
]
GOVERNANCE_ROWS = ["Identity", "Version", "Terms stated", "Training permitted",
                   "Redistribution permitted", "Domain extension", "Relations", "Fixity"]
EVIDENCE_ROWS = ["Run identity", "Reproducibility"]

TO_CODE = {"supported": "S", "partial": "P", "absent": "A", "not-assessed": "-"}

# The two permission rows show the stored use status, not an evidence grade,
# so a missing permission is never drawn as a prohibition (profile v0.8, R2).
USE_ROWS = {"Training permitted": "model-training", "Redistribution permitted": "redistribution"}
USE_CODE = {"explicit-permission": "S", "conditional-permission": "C", "undetermined": "U",
            "prohibition": "X", "not-applicable": "-"}
INTERPRETATION_ORIGIN = {"source-statement": "source-reported", "curator-interpretation": "curator-extracted",
                         "not-assessed": "none"}


def use_cell(rec, activity):
    """(code, evidence origin, status, interpretation status) of one use assessment."""
    u = next(x for x in rec["eng:accessAndTerms"]["eng:useAssessments"] if x["eng:activity"] == activity)
    how = u["eng:interpretation"]["eng:status"]
    origin = "none" if u["eng:status"] == "undetermined" else INTERPRETATION_ORIGIN[how]
    return USE_CODE[u["eng:status"]], origin, u["eng:status"], how


def _evidence_codes(rec):
    ev = rec.get("eng:evidence") or {}
    ident = TO_CODE[V.evidence_to_readiness(ev.get("eng:runIdentity", "not-assessed"))]
    repro = TO_CODE[V.evidence_to_readiness(ev.get("eng:reproducibility", "not-assessed"))]
    return ident, repro


def derive_rows(records):
    index = {r["@id"]: r for r in records}
    rows = []
    for label, rid, origin in COLUMNS:
        rec = index[rid]
        ev = rec["eng:readinessEvidence"]
        cells = {name: ev[key]["status"] for name, key in MACRO_ROWS}
        cells.update({name: ev[name]["status"] for name in GOVERNANCE_ROWS})
        if "eng:evidence" not in rec:
            raise SystemExit(f"{label}: dataset record lacks two-axis evidence")
        cells["Run identity"], cells["Reproducibility"] = _evidence_codes(rec)
        this_work, source_cells = {}, {}
        if rid == "urn:fca:wh:dataset":
            # Open lineage produced in this study: training and evaluation runs
            runs = [index[i] for i in ("urn:fca:wh:run:training", "urn:fca:wh:run:evaluation")]
            uses = [e for r in runs for e in r["eng:relations"]
                    if e["eng:target"] == rid and e["eng:resolution"] in ("local", "persistent")]
            if uses:
                this_work["Relations"] = "S"
            order = "-APS"  # not assessed < absent < partial < supported
            best = max((_evidence_codes(r)[1] for r in runs), key=order.index)
            if order.index(best) > order.index(cells["Reproducibility"]):
                this_work["Reproducibility"] = best
            source_cells = {k: cells[k] for k in this_work}
            cells.update(this_work)
        else:
            source_cells = {}
        # Evidence origin of every cell (profile v0.8, rule M6): the grade's
        # provenance is stored with the judgment; evidence rows inherit the
        # origin of the "Execution evidence" judgment; cells upgraded by the
        # open lineage of this work are newly generated.
        origins = {name: ev[key].get("evidenceOrigin", "source-reported") for name, key in MACRO_ROWS}
        origins.update({name: ev[name].get("evidenceOrigin", "source-reported") for name in GOVERNANCE_ROWS})
        exe = ev.get("Execution evidence", {}).get("evidenceOrigin", "source-reported")
        origins["Run identity"] = "none" if cells["Run identity"] in ("A", "-") else "source-reported"
        origins["Reproducibility"] = "none" if cells["Reproducibility"] in ("A", "-") else exe
        for name in this_work:
            origins[name] = "newly-generated"
        use = {}
        for name, activity in USE_ROWS.items():
            cells[name], origins[name], status, how = use_cell(rec, activity)
            use[name] = {"status": status, "interpretation": how}
        details = {name: {"grade": cells[name], "origin": origins[name],
                          "reason": (ev.get(dict(MACRO_ROWS).get(name, name)) or {}).get("reason")}
                   for name in cells}
        rows.append({"label": label, "record": rid, "origin": origin, "cells": cells,
                     "this_work": sorted(this_work), "source_cells": source_cells,
                     "evidence_origin": origins, "details": details, "use": use,
                     "enrichment": sorted(k for k, v in origins.items() if v in ("curator-computed", "newly-generated"))})
    return rows


# ----------------------------------------------------------------------
# Consistency between judgments and controlled fields
# ----------------------------------------------------------------------
ALLOWED = {
    "Identity": lambda r: {"direct": "SP", "proxy": "P", "annotation": "P"}[r["eng:identity"]["eng:strength"]],
    "Version": lambda r: {"versioned-active": "S", "legacy-unversioned": "P"}.get(
        r["eng:versionLifecycle"]["eng:status"], "A"),
    "Terms stated": lambda r: "S" if r["eng:accessAndTerms"]["eng:termsStatus"] in
                              ("explicit-license", "restricted-terms") else "A",
    "Training permitted": lambda r: _use_allowed(r, "model-training"),
    "Redistribution permitted": lambda r: _use_allowed(r, "redistribution"),
    "Fixity": lambda r: _fixity_allowed(r.get("eng:integrity") or {"eng:status": "unknown"}),
    # Relations are stored on activities (Table 5), so a dataset's relations
    # are the links that point to it.  Links from records produced in this
    # work are shown separately (dagger) and do not count here.
    "Relations": lambda r: ("A" if not r["_source_links"] else
                            "S" if any(e["eng:resolution"] == "persistent" for e in r["_source_links"])
                            else "P"),
    "Domain extension": lambda r: "SP" if r.get("eng:domainExtension") else "A",
}
CHECKED_ROWS = [k for k in GOVERNANCE_ROWS if k in ALLOWED]


def _use_allowed(r, activity):
    """Grades compatible with a v0.8 use assessment.

    S needs a permission stated by the source for that activity; a permission
    read by the curator from a general licence is at most P; an undetermined
    status is P or A; a prohibition is A; no stated terms at all is A.
    """
    a = r["eng:accessAndTerms"]
    if a.get("eng:termsStatus") == "rights-unknown":
        return "A"
    u = next(x for x in a["eng:useAssessments"] if x["eng:activity"] == activity)
    st, how = u["eng:status"], u["eng:interpretation"]["eng:status"]
    if st in ("explicit-permission", "conditional-permission"):
        return "SP" if how == "source-statement" else "P"
    return {"undetermined": "PA", "prohibition": "A", "not-applicable": "-"}[st]


def _fixity_allowed(integ):
    status = integ["eng:status"]
    if status == "checksum-verified":
        return "S"
    if status in ("unknown", "not-applicable"):
        return "-"
    return "P" if ("eng:checksumValue" in integ or "eng:partialChecksum" in integ) else "A"


def _source_links(records, rid):
    """Typed links that involve record `rid`, excluding records made in this work."""
    from governance import is_own
    links = [e for r in records if not is_own(r["@id"]) for e in r.get("eng:relations", [])
             if e["eng:target"] == rid]
    own_record = next(r for r in records if r["@id"] == rid)
    return links + list(own_record.get("eng:relations", []))


def consistency_issues(records):
    index = {r["@id"]: dict(r, _source_links=_source_links(records, r["@id"])) for r in records}
    issues = []
    for label, rid, _ in COLUMNS:
        rec = index.get(rid)
        if rec is None:
            issues.append(f"{label}: record missing")
            continue
        ev = rec.get("eng:readinessEvidence", {})
        for row, rule in ALLOWED.items():
            got = ev.get(row, {}).get("status")
            allowed = rule(rec)
            if got not in allowed:
                issues.append(f"{label} / {row}: judgment {got!r} disagrees with fields (allowed {allowed})")
        for name, key in MACRO_ROWS:
            if ev.get(key, {}).get("status") not in ("S", "P", "A", "-"):
                issues.append(f"{label} / {name}: macro judgment missing")
    return issues


def main():
    records = R.load_records(ROOT / "outputs/step05/canonical_records")
    issues = consistency_issues(records)
    if issues:
        raise SystemExit("Readiness judgments disagree with record fields:\n  " + "\n  ".join(issues))
    rows = derive_rows(records)
    out = ROOT / "outputs/step11"
    R.write_json(out / "readiness_from_records.json", {"rows": rows,
        "row_order": [m[0] for m in MACRO_ROWS] + GOVERNANCE_ROWS + EVIDENCE_ROWS,
        "checked_rows": CHECKED_ROWS, "computed_rows": EVIDENCE_ROWS,
        "curator_rows": [m[0] for m in MACRO_ROWS] + [k for k in GOVERNANCE_ROWS if k not in ALLOWED]})
    with open(out / "readiness_from_records.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Row"] + [c[0] for c in COLUMNS])
        for name in [m[0] for m in MACRO_ROWS] + GOVERNANCE_ROWS + EVIDENCE_ROWS:
            w.writerow([name] + [r["cells"][name] + ("†" if name in r["this_work"] else "")
                                 for r in rows])
    origin_ok = all(r["cells"]["Data origin"] == "S" and r["cells"]["System"] == "S" for r in rows)
    fidelity = [r["cells"]["Fidelity and uncertainty"] for r in rows]
    print(f"Readiness from {len(rows)} records; {len(CHECKED_ROWS)} governance rows checked "
          f"against fields, {len(EVIDENCE_ROWS)} computed from evidence. "
          f"Origin and system supported in all: {origin_ok}; fidelity cells: {fidelity}")


if __name__ == "__main__":
    main()
