#!/usr/bin/env python3
"""
migrate_v08.py
==============

Migration of canonical records from profile v0.7 to v0.8.  It is applied by
prepare_revision_evidence.py after governance completion and
canonicalization, and it is idempotent.  Each rule is listed in
MIGRATION_RULES and logged per record in outputs/step04/migration_v08.json.

  M1  profile version 0.8.0 and profile IRI urn:fca:profile:0.8.0
  M2  macro key regime_or_validity_domain -> regime_and_parameter_domain;
      readiness key eng:validityRegime -> eng:regimeParameterDomain
  M3  W-H model: eng:validityDomain -> eng:trainingEnvelope (training-input
      envelope computed by step 1 from the training input segment)
  M4  rights: v0.7 flags become use assessments that separate the
      source-declared terms, the reuse activity, the conditions, the
      interpretation status and its evidence; compact flags take the v0.8
      status vocabulary (reviewed against the source terms, RIGHTS_REVIEW)
  M5  data origin: source datasets keep eng:dataOrigin; every derived asset
      gets eng:originSummary from its lineage (single, multiple, incomplete,
      unknown); a compact eng:dataOrigin is kept for discovery only when the
      summary is complete
  M6  readiness judgments get eng:evidenceOrigin (source-reported,
      curator-extracted, curator-computed, newly-generated, none)
  M7  audited records get eng:auditedUnit
  M8  rule-TE1 training envelopes are recomputed after governance (versions
      of the training records are then known)
  M9  a checksum-verified integrity state names its verification evidence
  M10 corrections of statements that the archived source does not support
      (logged per record with the old and new text): the JHTDB terms page
      names ODC-By without a version, so "ODC-By 1.0" becomes "ODC-By"; the
      curator's illustrative +/-50 discovery width on the JHTDB Re_tau is
      removed, because an approximate tolerance states a bound on the value

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

from fcaprofile import envelope as E
from fcaprofile import vocabulary as V

MIGRATION_RULES = {
    "M1": "profile version and IRI 0.8.0",
    "M2": "macro and readiness key for regime and parameter domain",
    "M3": "W-H validity domain becomes a training-input envelope",
    "M4": "rights flags become use assessments; status vocabulary reviewed",
    "M5": "origin summary from lineage; compact origin only when complete",
    "M6": "evidence origin of every readiness judgment",
    "M7": "audited unit of each audited record",
    "M8": "rule-TE1 training envelopes recomputed after governance",
    "M9": "checksum-verified integrity states name their verification evidence",
    "M10": "corrections of statements that the archived source does not support (logged)",
}

JHTDB = "https://turbulence.idies.jhu.edu/datasets/wallBoundedTurbulence/channelFlow"
JHTDB5200 = "https://turbulence.pha.jhu.edu/Channel5200.aspx"
TOP = "https://github.com/ISosnovik/top"
BISTABLEX = "https://doi.org/10.5281/zenodo.15174157"
WH = "urn:fca:wh:dataset"
ESM = "urn:fca:esm:IT-2012-0008:IT.NVL..HNE:ACC:MP"
RV = "urn:fca:realvibrations:rv-000145"

VERIFICATION = {
    BISTABLEX: {"eng:method": "archive MD5 compared with the value published by Zenodo; SHA-256 recomputed",
                "eng:evidence": "manuscript/results/bistablex_archive_verification.json", "eng:verifiedBy": "audit"},
    "urn:fca:wh:trained-model": {"eng:method": "model file digest recomputed and predictions replayed by verify_step01.py",
                                 "eng:evidence": "outputs/step01/replay_checks.json", "eng:verifiedBy": "this work"},
}

AUDITED_UNIT = {
    JHTDB: ("dataset", "Channel-flow DNS dataset at Re_tau about 1000 served by the JHTDB service; "
                       "service-level documentation applies to the whole database"),
    JHTDB5200: ("dataset", "Channel-flow DNS dataset at Re_tau about 5200 (non-match example)"),
    TOP: ("collection", "Generated topology-optimization collection described by the repository at "
                        "the inspected generator commit; the deposited NPZ files were not retrieved"),
    BISTABLEX: ("component of a versioned release",
                "Experimental component of the BistableX v1.0.0 release and one selected trial; the version DOI "
                "identifies the enclosing release (identity partial), the release version covers the component "
                "(version supported) and the published archive checksum covers its bytes (fixity supported)"),
    WH: ("dataset", "Wiener-Hammerstein benchmark measurement file (one MAT file) as selected by the "
                    "official loader"),
    ESM: ("individual waveform", "One processed acceleration waveform (event IT-2012-0008, station "
                                 "IT.NVL, channel HNE); database-level documentation is not the unit"),
    RV: ("individual recording", "One vehicle recording (record rv-000145); site-level pages are not the unit"),
}

# Reviewed against the source terms (outputs of the audit in audits/sources).
# Each entry: activity -> (status, conditions, interpretation status, reason)
CC_BY = ("conditional-permission", ["attribution (CC BY 4.0)"], "source-statement",
         "Licence of a record produced in this work.")
RIGHTS_REVIEW = {
    JHTDB: {"model-training": ("conditional-permission", ["attribution (ODC-By)"], "curator-interpretation",
                               "ODC-By grants use and adaptation of the database for any purpose with "
                               "attribution; training is read as such a use. Obligations for model outputs "
                               "are not adjudicated."),
            "redistribution": ("conditional-permission", ["attribution (ODC-By)"], "source-statement",
                               "JHTDB states that its data are made available under the Open Data Commons Attribution License (ODC-By); the page links the licence family without a version.")},
    TOP: {"model-training": ("undetermined", [], "curator-interpretation",
                             "No dataset licence identified; absence of a licence grants nothing and "
                             "prohibits nothing explicitly."),
          "redistribution": ("undetermined", [], "curator-interpretation",
                             "No dataset licence identified.")},
    BISTABLEX: {"model-training": ("undetermined", ["noncommercial use", "no sharing of adapted material"],
                                   "curator-interpretation",
                                   "CC BY-NC-ND 4.0 does not address training; whether trained weights are "
                                   "adapted material is not settled."),
                "redistribution": ("conditional-permission", ["noncommercial", "unadapted", "attribution"],
                                   "source-statement", "CC BY-NC-ND 4.0 stated by the release.")},
    WH: {"model-training": ("undetermined", [], "curator-interpretation",
                            "No dataset-specific licence; the loader's software licence is not a data grant."),
         "redistribution": ("undetermined", [], "curator-interpretation",
                            "Dataset-specific redistribution conditions unresolved.")},
    ESM: {"model-training": ("conditional-permission", ["attribution (CC BY 3.0 IT)"], "curator-interpretation",
                             "CC BY 3.0 grants reproduction and adaptation with attribution; training is read "
                             "as such a use."),
          "redistribution": ("conditional-permission", ["attribution (CC BY 3.0 IT)"], "source-statement",
                             "ESM credits state CC BY 3.0.")},
    RV: {"model-training": ("undetermined", ["nonprofit use", "modification requires written authorization"],
                            "curator-interpretation",
                            "The policy restricts modification; whether training is modification is not settled."),
         "redistribution": ("prohibition", ["unless written authorization from the provider"], "source-statement",
                            "The policy requires written authorization for third-party distribution.")},
}
RIGHTS_REVIEW[JHTDB5200] = RIGHTS_REVIEW[JHTDB]   # same ODC-By terms; v0.7 'restricted' was an error


# Archived copies of the terms each review rests on (Step 8.1: evidence for
# every source statement and interpretation).  Paths are relative to the
# package root; URLs are the inspected pages.
TERMS_EVIDENCE = {
    JHTDB: ("https://turbulence.pha.jhu.edu/citing.aspx", "manuscript/audit/sources/jhtdb_terms.html"),
    JHTDB5200: ("https://turbulence.pha.jhu.edu/citing.aspx", "manuscript/audit/sources/jhtdb_terms.html"),
    TOP: ("https://github.com/ISosnovik/top", "manuscript/audit/sources/top_repo.json"),
    BISTABLEX: ("https://github.com/americocunhajr/BistableX", "manuscript/audit/sources/bistablex_license.txt"),
    WH: ("https://github.com/MaartenSchoukens/nonlinear_benchmarks", "manuscript/audit/sources/wh_repo.json"),
    ESM: ("ESM credits web service, event IT-2012-0008, station IT.NVL", "code/audits/sources/esm_credits.json"),
    RV: ("http://realvibrations.nipslab.org (data policy page)", "code/audits/sources/rv_policy.html"),
}
TERMS_FINDING = {
    TOP: "Repository metadata report no licence (license: null); no dataset deposit terms were inspected.",
    WH: "Repository licence is NOASSERTION and covers the loader software; no dataset-specific terms found.",
}


def _rights_for(rec):
    rid = rec["@id"]
    a = rec.get("eng:accessAndTerms", {})
    if rid in RIGHTS_REVIEW:
        return RIGHTS_REVIEW[rid]
    lic = a.get("eng:license") or ""
    if "creativecommons.org/licenses/by/4.0" in lic:
        return {"model-training": CC_BY, "redistribution": CC_BY}
    if "BSD-3-Clause" in lic:
        bsd = ("conditional-permission", ["BSD 3-clause conditions"], "source-statement",
               "Software licence of the benchmark definition.")
        return {"model-training": ("not-applicable", [], "curator-interpretation",
                                   "A benchmark definition is not training data."), "redistribution": bsd}
    reason = "No licence identified for this record."
    return {k: ("undetermined", [], "curator-interpretation", reason) for k in V.USE_ACTIVITIES}


def migrate_rights(rec):
    a = rec.setdefault("eng:accessAndTerms", {})
    review = _rights_for(rec)
    src, archived = TERMS_EVIDENCE.get(rec["@id"], (a.get("eng:source"), None))
    a["eng:sourceTerms"] = {"eng:termsStatus": a.get("eng:termsStatus"), "eng:license": a.get("eng:license"),
                            "eng:source": src, "eng:archivedCopy": archived,
                            "eng:statement": TERMS_FINDING.get(rec["@id"], a.get("eng:note"))}
    a["eng:useAssessments"] = [
        {"eng:activity": act, "eng:status": st, "eng:conditions": cond,
         "eng:interpretation": {"eng:status": interp, "eng:reason": why,
                                "eng:evidence": archived or src or a.get("eng:license")},
         "eng:disclaimer": "Records evidence and an interpretation; not a legal assessment."}
        for act, (st, cond, interp, why) in review.items()]
    a["eng:legacyFlags"] = {"eng:trainingUse": a.get("eng:trainingUse"), "eng:redistribution": a.get("eng:redistribution")}
    a["eng:trainingUse"] = review["model-training"][0]
    a["eng:redistribution"] = review["redistribution"][0]


# Evidence origin of each readiness judgment (curator classification made in
# v0.8 from the stated reason and sources of every judgment).
DEFAULT_ORIGIN = {JHTDB: "source-reported", TOP: "source-reported", BISTABLEX: "source-reported",
                  WH: "source-reported", ESM: "source-reported", RV: "source-reported"}
ORIGIN_OVERRIDES = {
    (JHTDB, "eng:regimeParameterDomain"): ("curator-computed", "observed Re_tau range computed from the published series"),
    (JHTDB, "eng:volumeFormat"): ("curator-computed", "series bytes hashed by the audit"),
    (JHTDB, "Fixity"): ("curator-computed", "SHA-256 of the metadata series computed by the audit"),
    (JHTDB, "Training permitted"): ("curator-extracted", "interpretation of the stated licence"),
    (TOP, "eng:dataOrigin"): ("curator-extracted", "read from the generator code"),
    (TOP, "eng:domainOfDefinition"): ("curator-extracted", "read from the generator code"),
    (TOP, "eng:discretizationOrSampling"): ("curator-extracted", "read from the generator code"),
    (TOP, "eng:fidelityUncertainty"): ("curator-computed", "SIMP settings reproduced by an illustrative computation"),
    (TOP, "Execution evidence"): ("curator-computed", "procedure reconstructed and partly rerun from code"),
    (BISTABLEX, "eng:discretizationOrSampling"): ("curator-extracted", "read from the selected MAT file"),
    (BISTABLEX, "eng:forcing"): ("curator-extracted", "read from file labels"),
    (BISTABLEX, "eng:quantities"): ("curator-extracted", "read from file headers"),
    (BISTABLEX, "eng:volumeFormat"): ("curator-computed", "archive checksums recomputed by the audit"),
    (BISTABLEX, "Fixity"): ("curator-computed", "MD5 compared with the published value; SHA-256 recomputed"),
    (WH, "eng:discretizationOrSampling"): ("curator-computed", "loader slice and sampling interval recomputed"),
    (WH, "eng:volumeFormat"): ("curator-computed", "MAT bytes retrieved and hashed by the audit"),
    (WH, "Fixity"): ("curator-computed", "SHA-256 of the retrieved MAT bytes; no published checksum"),
    (WH, "Relations"): ("newly-generated", "typed links come from the open lineage made in this work"),
    (ESM, "eng:intendedTasks"): ("curator-extracted", "use inferred by the curator"),
    (ESM, "Fixity"): ("curator-computed", "checksum computed by the audit on retrieved bytes"),
    (ESM, "Training permitted"): ("curator-extracted", "interpretation of the stated licence"),
    (RV, "eng:quantities"): ("curator-extracted", "interpreted from two source pages"),
    (RV, "eng:intendedTasks"): ("curator-extracted", "not a per-record task statement"),
}


def migrate_readiness(rec):
    ev = rec.get("eng:readinessEvidence")
    if not ev:
        return
    if "eng:validityRegime" in ev:
        ev["eng:regimeParameterDomain"] = ev.pop("eng:validityRegime")
    for key, cell in ev.items():
        if not isinstance(cell, dict) or "status" not in cell:
            continue
        origin, why = ORIGIN_OVERRIDES.get((rec["@id"], key), (DEFAULT_ORIGIN.get(rec["@id"], "source-reported"), None))
        if cell["status"] in ("A", "-"):
            origin, why = "none", "no evidence supports the cell"
        cell["evidenceOrigin"] = origin
        if why:
            cell["evidenceOriginReason"] = why


def migrate_macro(rec):
    m = rec.get("eng:macro")
    if isinstance(m, dict):
        for old, new in V.LEGACY_MACRO_KEYS.items():
            if old in m:
                m[new] = m.pop(old)


def migrate_wh_envelope(rec):
    vd = rec.pop("eng:validityDomain", None)
    if not vd or rec.get("eng:trainingEnvelope"):
        return
    amp, band = vd.get("input_amplitude", {}), vd.get("input_band", {})
    params = {}
    if amp:
        params["eng:inputAmplitude"] = {"eng:status": "complete", "eng:kind": "interval", "eng:unit": "V",
                                        "eng:min": amp.get("lower"), "eng:max": amp.get("upper")}
    if band:
        params["eng:inputBand"] = {"eng:status": "complete", "eng:kind": "interval", "eng:unit": "HZ",
                                   "eng:min": band.get("lower"), "eng:max": band.get("upper")}
    rec["eng:trainingEnvelope"] = {
        "eng:basis": "training-input envelope computed by step 1 from the training input segment",
        "eng:status": "complete", "eng:extension": (rec.get("eng:domainExtension") or {}).get("eng:namespace"),
        "eng:parameters": params, "eng:interpretation": E.INTERPRETATION, "eng:legacy": vd}


def origin_summaries(recs):
    index = {r["@id"]: r for r in recs}
    lineage_roles = ("input", "training-data", "generated-by", "derived-from")
    sources = {r["@id"]: r["eng:dataOrigin"] for r in recs
               if r.get("eng:assetType") == "dataset" and r.get("eng:dataOrigin") in V.DATA_ORIGINS}

    def upstream(rid, seen):
        if rid in sources:
            return {sources[rid]}
        rec = index.get(rid)
        if rec is None:
            return {"unresolved"}
        out = set()
        for e in rec.get("eng:relations", []):
            if e["eng:role"] in lineage_roles and e["eng:target"] not in seen:
                out |= upstream(e["eng:target"], seen | {e["eng:target"]})
        return out

    for rec in recs:
        if rec["@id"] in sources:
            rec["eng:originSummary"] = {"eng:class": "single", "eng:origins": [sources[rec["@id"]]],
                                        "eng:basis": "stated for this dataset"}
            continue
        if rec.get("eng:assetType") in ("execution-environment", "benchmark-definition") or (
                rec.get("eng:assetType") == "workflow-run" and not any(
                    e["eng:role"] in ("input", "training-data") for e in rec.get("eng:relations", []))):
            rec["eng:originSummary"] = {"eng:class": "not-applicable", "eng:origins": [],
                                        "eng:basis": "no data inputs: the asset is not derived from data"}
            rec.pop("eng:dataOrigin", None)
            continue
        got = upstream(rec["@id"], {rec["@id"]})
        known = sorted(got & set(V.DATA_ORIGINS))
        missing = "unresolved" in got
        cls = ("unknown" if not known else "incomplete" if missing else
               "single" if len(known) == 1 else "multiple")
        rec["eng:originSummary"] = {"eng:class": cls, "eng:origins": known,
                                    "eng:basis": "inherited from the lineage graph; the graph is authoritative"}
        if cls == "single":
            rec["eng:dataOrigin"] = known[0]
        elif cls == "multiple":
            rec["eng:dataOrigin"] = "hybrid"
        else:
            rec.pop("eng:dataOrigin", None)


CORRECTIONS = [  # (record ids, old substring, new substring, evidence)
    ((JHTDB, JHTDB5200), "ODC-By 1.0", "ODC-By",
     "manuscript/audit/sources/jhtdb_terms.html names the Open Data Commons Attribution License (ODC-By) "
     "and links http://opendatacommons.org/licenses/by/ without a version"),
    ((JHTDB, JHTDB5200), "https://opendatacommons.org/licenses/by/1-0/", "http://opendatacommons.org/licenses/by/",
     "manuscript/audit/sources/jhtdb_terms.html links http://opendatacommons.org/licenses/by/ without a version "
     "(manuscript v40: the licence IRI now matches the archived terms page)"),
]


# Structural corrections (M10, manuscript v40).  The JHTDB v0.6 record carried
# "Re_tau = 1000 +/- 50" as an approximate value whose tolerance was an
# illustrative discovery width chosen by the curator.  In interface 0.6 an
# approximate tolerance states that the value lies within it (an uncertainty
# interval; docs/INTERFACE_SEMANTICS.md), so the record asserted a bound that
# the source does not give.  The representation is removed; the nominal regime
# stays in the regime text, and the observed range of the 800 published samples
# decides band queries.
REMOVED_REPRESENTATIONS = [
    ((JHTDB,), {"form": "approximate", "value": 1000.0, "tolerance": 50.0},
     "the sources state Re_tau of about 1000 without a bound; the +/-50 was a discovery width chosen by "
     "the curator, and an approximate tolerance states a bound on the value (docs/INTERFACE_SEMANTICS.md)"),
]


def _matches(d, pattern):
    return all(d.get(k, d.get("eng:" + k)) == v for k, v in pattern.items())


def _drop(node, pattern):
    """Remove every dict matching `pattern` from the lists of a JSON tree; return the count."""
    count = 0
    if isinstance(node, dict):
        for v in node.values():
            count += _drop(v, pattern)
    elif isinstance(node, list):
        keep = [x for x in node if not (isinstance(x, dict) and _matches(x, pattern))]
        count += len(node) - len(keep)
        node[:] = keep
        for x in node:
            count += _drop(x, pattern)
    return count


def _replace_strings(node, old, new):
    """Replace `old` by `new` in every string of a JSON tree; return the count."""
    count = 0
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(v, str) and old in v:
                node[k] = v.replace(old, new)
                count += 1
            else:
                count += _replace_strings(v, old, new)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            if isinstance(v, str) and old in v:
                node[i] = v.replace(old, new)
                count += 1
            else:
                count += _replace_strings(v, old, new)
    return count


def apply_corrections(rec):
    done = []
    for ids, old, new, evidence in CORRECTIONS:
        if rec["@id"] in ids:
            n = _replace_strings(rec, old, new)
            if n:
                done.append({"old": old, "new": new, "occurrences": n, "evidence": evidence})
    for ids, pattern, evidence in REMOVED_REPRESENTATIONS:
        if rec["@id"] in ids:
            n = _drop(rec, pattern)
            if n:
                done.append({"old": "representation " + ", ".join(f"{k}={v}" for k, v in pattern.items()),
                             "new": "(removed)", "occurrences": n, "evidence": evidence})
    return done


def migrate(recs, registry=None):
    registry = registry or E.load_registry()
    log = []
    for rec in recs:
        rec["eng:profileVersion"] = V.PROFILE_VERSION
        rec["dcterms:conformsTo"] = V.PROFILE_IRI
        migrate_macro(rec)
        migrate_readiness(rec)
        if rec["@id"] == "urn:fca:wh:trained-model":
            migrate_wh_envelope(rec)
        migrate_rights(rec)
        integ = rec.get("eng:integrity")
        if isinstance(integ, dict) and integ.get("eng:status") == "checksum-verified" and not integ.get("eng:verification"):
            if rec["@id"] in VERIFICATION:
                integ["eng:verification"] = VERIFICATION[rec["@id"]]
        if rec["@id"] in AUDITED_UNIT:
            unit, note = AUDITED_UNIT[rec["@id"]]
            rec["eng:auditedUnit"] = {"eng:unit": unit, "eng:note": note}
        corrections = apply_corrections(rec)
        log.append({"record": rec["@id"], "rules": [k for k in MIGRATION_RULES if (k != "M3" or
                                                    rec["@id"] == "urn:fca:wh:trained-model") and k != "M10"]
                    + (["M10"] if corrections else []), "corrections": corrections})
    origin_summaries(recs)
    index = {r["@id"]: r for r in recs}
    for rec in recs:
        env = rec.get("eng:trainingEnvelope")
        if env and str(env.get("eng:basis", "")).startswith(("rule TE1", "rule E1")):
            rec["eng:trainingEnvelope"] = E.inherit(rec, index, registry)
    return recs, {"rules": MIGRATION_RULES, "records": log}
