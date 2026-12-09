#!/usr/bin/env python3
"""
governance.py
==============

Complete the mandatory governance fields of every candidate record and
store the Figure 3 readiness judgments inside the records.

Why this step exists
--------------------
Table 4 of the manuscript makes identity, steward, version/lifecycle and
access/terms mandatory, and requires two-axis evidence for datasets and runs.
The migrated records do not all carry these fields: the records produced in
this work for the Wiener-Hammerstein (W-H) lineage know their steward and
terms, and the field records (ESM, Real Vibrations) need an identity object,
a field-monitoring evidence kind and a namespaced domain extension.  This
module

  1. fills the governance fields from documented facts only:
       - this work's records: steward, licence and version of the supplement;
       - third-party records: values already established by the audit
         sources (publication DOIs, database versions, licence pages);
  2. normalizes integrity to the profile's object form;
  3. writes `eng:readinessEvidence` into every audited dataset record using
     ONE set of grading rules (READINESS_RULES below), so Figure 3 can be
     drawn from the records and checked against their controlled fields.

One rule set grades every source; HARMONIZED_CHANGES lists the four
judgments that the per-source audits had graded differently for the same
situation.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : November 2026
"""

import copy
import hashlib
from pathlib import Path

from fcaprofile import records as R

ROOT = Path(__file__).resolve().parent
AUTHOR = {"schema:name": "Americo Cunha Jr",
          "schema:identifier": "https://orcid.org/0000-0002-8342-0363"}
SUPPLEMENT_VERSION = "1.0.0"
CC_BY_4 = "https://creativecommons.org/licenses/by/4.0/"
WH_PAPER = "https://doi.org/10.1017/dce.2026.10067"

# Records produced by this work (open W-H lineage)
OWN = ("urn:fca:wh:environment", "urn:fca:wh:run:training", "urn:fca:wh:trained-model",
       "urn:fca:wh:run:evaluation", "urn:fca:wh:benchmark-result")

# Records of the Burgers simulation-to-surrogate lineage (surrogate_lineage.py)
OWN_PREFIX = "urn:fca:burgers:"


def is_own(record_id):
    return record_id in OWN or record_id.startswith(OWN_PREFIX)


ESM_ID = "urn:fca:esm:IT-2012-0008:IT.NVL..HNE:ACC:MP"
RV_ID = "urn:fca:realvibrations:rv-000145"
JHTDB_ID = "https://turbulence.idies.jhu.edu/datasets/wallBoundedTurbulence/channelFlow"
WH_DATASET = "urn:fca:wh:dataset"
NS = {k: f"urn:dce:domain-extension:{k}:0.1" for k in (
    "turbulence", "nonlinear-system-identification", "strong-motion-seismology",
    "field-vibration")}

# ----------------------------------------------------------------------
# One set of grading rules for every readiness row (Figure 3b)
# ----------------------------------------------------------------------
READINESS_RULES = {
    "Identity": {
        "S": "a persistent identifier resolves to the audited unit itself",
        "P": "proxy publication, repository identifier, or PID of an enclosing archive",
        "A": "no identifier"},
    "Version": {
        "S": "versioned release covering the audited unit",
        "P": "version of an enclosing database, or an unversioned asset with a dated source",
        "A": "no version or date"},
    "Terms stated": {
        "S": "licence or terms document identified",
        "A": "no licence or terms found"},
    "Training permitted": {
        "S": "terms affirmatively permit model training",
        "P": "licence permits reuse and adaptation but does not address training",
        "A": "rights unknown, or terms restrict adaptation, commercial use or derivative sharing"},
    "Redistribution permitted": {
        "S": "permitted with attribution only",
        "P": "permitted under further conditions (e.g. non-commercial or unadapted copies)",
        "A": "requires permission, or rights unknown"},
    "Domain extension": {
        "S": "every extension field filled from the source",
        "P": "extension present with unknown fields",
        "A": "no extension"},
    "Relations": {
        "S": "a typed relation resolves to a run, model or result",
        "P": "relations named but unresolved",
        "A": "no typed relation"},
    "Fixity": {
        "S": "checksum matches a value published by the source",
        "P": "checksum computed by the audit on retrieved bytes, or only part of the asset hashed",
        "A": "no checksum",
        "-": "bytes not retrieved"},
}

# Judgments changed by the harmonized rules (documented in CHANGES.md)
HARMONIZED_CHANGES = [
    ("JHTDB", "Training permitted", "A", "P",
     "ODC-By permits use and adaptation with attribution; training is not addressed"),
    ("JHTDB", "Redistribution permitted", "P", "S",
     "ODC-By requires attribution only (audit source: jhtdb_terms.html)"),
    ("Real Vibrations", "Training permitted", "P", "A",
     "NiPS policy limits use to nonprofit research and requires authorization to modify data"),
    ("Wiener-Hammerstein", "Fixity", "S", "P",
     "SHA-256 computed by the audit from the retrieved MAT file; the source publishes no checksum"),
]


def _cell(status, reason, sources):
    return {"status": status, "reason": reason, "sources": list(sources)}


# ----------------------------------------------------------------------
# 1. Governance fields
# ----------------------------------------------------------------------
def _own(rec):
    rid = rec["@id"]
    rec["eng:steward"] = [dict(AUTHOR)]
    rec["eng:accessAndTerms"] = {
        "eng:visibility": "public", "eng:termsStatus": "explicit-license",
        "eng:license": CC_BY_4, "eng:trainingUse": "permitted", "eng:redistribution": "permitted",
        "eng:note": "Supplementary records, model parameters and results: CC BY 4.0; "
                    "code: MIT licence."}
    rec["eng:versionLifecycle"] = {"eng:status": "versioned-active",
                                   "eng:version": SUPPLEMENT_VERSION}
    rec["eng:identity"] = {
        "eng:mode": "local-annotation", "eng:assetUri": rid, "eng:strength": "annotation",
        "eng:note": "Resolves inside the supplementary package; becomes a direct PID "
                    "when the package DOI is assigned."}
    if rid == "urn:fca:wh:trained-model":
        rec["eng:domainExtension"] = {
            "eng:namespace": NS["nonlinear-system-identification"], "eng:version": "0.1",
            "eng:community": "nonlinear system identification",
            "eng:fields": {"eng:modelClass": "discrete-time LTI state space, order 6",
                           "eng:errorMetric": "free-run RMSE on the official test slice"}}
    if rid == "urn:fca:wh:trained-model" and rec.get("eng:parameterSha256"):
        rec["eng:integrity"] = {
            "eng:status": "checksum-verified", "eng:checksumAlgorithm": "SHA-256",
            "eng:checksumValue": rec["eng:parameterSha256"],
            "eng:localFile": rec.get("eng:parameterFile", "model_loader_prefix.npz"),
            "eng:note": "Published with the supplement; the replay check recomputes it."}


def _third_party_wh(rec):
    rid = rec["@id"]
    if rid == "urn:fca:wh:benchmark-definition":
        rec["eng:steward"] = [{"schema:name": "nonlinearbenchmark.org maintainers",
                               "schema:url": "https://www.nonlinearbenchmark.org/"}]
        rec["eng:accessAndTerms"] = {
            "eng:visibility": "public", "eng:termsStatus": "explicit-license",
            "eng:license": "https://opensource.org/licenses/BSD-3-Clause",
            "eng:trainingUse": "undetermined", "eng:redistribution": "permitted",
            "eng:note": "Licence of the official loader that encodes split and metric; "
                        "dataset terms are recorded on the dataset."}
        rec["eng:versionLifecycle"] = {"eng:status": "versioned-active",
                                       "eng:version": "nonlinear_benchmarks 1.0.1"}
        rec["eng:identity"] = {"eng:mode": "proxy-publication",
                               "eng:assetUri": "https://github.com/MaartenSchoukens/nonlinear_benchmarks",
                               "eng:proxyPublication": WH_PAPER, "eng:strength": "proxy"}
    elif rid in ("urn:fca:wh:run:published-evaluation", "urn:fca:wh:benchmark-result:published"):
        rec["eng:steward"] = [{"schema:name": "M. Schoukens, M. Champneys, G. I. Beintema "
                                              "and T. J. Rogers (authors)"}]
        rec["eng:accessAndTerms"] = {
            "eng:visibility": "public", "eng:termsStatus": "rights-unknown",
            "eng:trainingUse": "undetermined", "eng:redistribution": "undetermined",
            "eng:note": "Reported in the cited article; reuse terms of the run artefacts "
                        "were not reviewed."}
        rec["eng:versionLifecycle"] = {"eng:status": "legacy-unversioned",
                                       "eng:legacyProxy": WH_PAPER}
        rec["eng:identity"] = {"eng:mode": "proxy-publication", "eng:assetUri": rid,
                               "eng:proxyPublication": WH_PAPER, "eng:strength": "proxy"}
        rec["eng:integrity"] = {
            "eng:status": "not-applicable",
            "eng:note": "No distributed file: the run and its value are reported in the cited article."}


def _field_records(rec, audits):
    rid = rec["@id"]
    if rid == ESM_ID:
        sheet = audits["esm"]
        rec["eng:steward"] = [{"schema:name": "ESM database (INGV and ORFEUS Strong-Motion SMC)",
                               "schema:url": "https://esm-db.eu"}]
        rec["eng:accessAndTerms"] = {
            "eng:visibility": "public", "eng:termsStatus": "explicit-license",
            "eng:license": "https://creativecommons.org/licenses/by/3.0/",
            "eng:trainingUse": "undetermined", "eng:redistribution": "permitted",
            "eng:note": "Waveform credits state CC BY 3.0 (label CC-BY3_0-IT); attribution "
                        "of the original network is required."}
        rec["eng:versionLifecycle"] = {
            "eng:status": "legacy-unversioned", "eng:legacyProxy": "https://doi.org/10.13127/esm.3",
            "eng:note": "Database release ESM 3.0 is citable; the waveform header leaves "
                        "DATABASE_VERSION empty."}
        rec["eng:identity"] = {
            "eng:mode": "proxy-publication", "eng:assetUri": rec["eng:sourceURL"][0],
            "eng:proxyPublication": "https://doi.org/10.13127/esm.3", "eng:strength": "proxy",
            "eng:note": "Waveform identified by event, network, station and stream; "
                        "no waveform-level PID."}
        fx = (rec.get("eng:fixity") or [{}])[0]
        rec["eng:integrity"] = {
            "eng:status": "third-party-host-no-checksum", "eng:checksumAlgorithm": "SHA-256",
            "eng:checksumValue": fx.get("sha256"), "eng:localFile": fx.get("file"),
            "eng:note": "Computed by the audit on the retrieved file; ESM publishes no checksum."}
        R.set_evidence(rec, "asserted", "described", kind="field-monitoring",
                       note="Event, station and stream identify the recording; the processed "
                            "waveform and its filter parameters are published.")
        _namespace_extension(rec, NS["strong-motion-seismology"], "strong-motion seismology")
        sheet["macro"]["regime_or_validity_domain"]["evidence"] = (
            "ESM ASCII header keys MAGNITUDE_W, EPICENTRAL_DISTANCE_KM, VS30_M/S and "
            "SITE_CLASSIFICATION_EC8")
        rec["eng:macro"]["regime_or_validity_domain"]["evidence"] = \
            sheet["macro"]["regime_or_validity_domain"]["evidence"]
    elif rid == RV_ID:
        rec["eng:steward"] = [{"schema:name": "NiPS Laboratory (Real Vibrations database)",
                               "schema:url": "https://realvibrations.nipslab.org/"}]
        rec["eng:accessAndTerms"] = {
            "eng:visibility": "public", "eng:termsStatus": "restricted-terms",
            "eng:trainingUse": "permission-required", "eng:redistribution": "permission-required",
            "eng:note": "Policy: nonprofit scientific use with attribution; modification and "
                        "third-party distribution require written authorization."}
        rec["eng:versionLifecycle"] = {
            "eng:status": "legacy-unversioned", "eng:legacyProxy": "https://realvibrations.nipslab.org/data/car/",
            "eng:note": "Published 23/07/2010; no version stated."}
        rec["eng:identity"] = {
            "eng:mode": "proxy-publication", "eng:assetUri": "https://realvibrations.nipslab.org/data/car/",
            "eng:proxyPublication": "https://doi.org/10.1177/1045389X12444488", "eng:strength": "proxy",
            "eng:note": "Repository record ID rv-000145; no persistence commitment stated."}
        rec["eng:integrity"] = {
            "eng:status": "unknown",
            "eng:note": "Signal bytes not retrieved under the redistribution policy; only the "
                        "metadata page was hashed."}
        R.set_evidence(rec, "asserted", "described", kind="field-monitoring",
                       note="Record ID, vehicle and operating state named; acquisition kit described.")
        _namespace_extension(rec, NS["field-vibration"], "field vibration sources")


def _namespace_extension(rec, namespace, community):
    """Use the same key style and namespace pattern as the other extensions."""
    ext = rec.get("eng:domainExtension") or {}
    fixed = {("eng:" + k if not k.startswith("eng:") else k): v for k, v in ext.items()}
    fixed["eng:sourceNamespace"] = fixed.get("eng:namespace")
    fixed["eng:namespace"] = namespace
    fixed.setdefault("eng:community", community)
    rec["eng:domainExtension"] = fixed


def _complete_evidence(rec):
    """Two-axis evidence for the measured W-H dataset (Table 4 conditional rule)."""
    if rec["@id"] == WH_DATASET:
        R.set_evidence(rec, "asserted", "described", kind="experiment",
                       note="The benchmark article names the measurement; excitation and setup are "
                            "described, and the circuit is not available to repeat the test.")


def _normalize_integrity(rec):
    integ = rec.get("eng:integrity")
    if isinstance(integ, str):
        rec["eng:integrity"] = {"eng:status": integ}


# ----------------------------------------------------------------------
# 2. Readiness judgments stored in the records
# ----------------------------------------------------------------------
def _readiness_field_records(rec, audits, key):
    """Readiness evidence for ESM and Real Vibrations from their audit sheets."""
    sheet, row = audits[key], audits[key + "_row"]
    code = {"supported": "S", "partial": "P", "absent": "A", "not-assessed": "-"}
    macro_names = {"data_origin": "dataOrigin", "system": "system",
                   "domain_of_definition": "domainOfDefinition",
                   "discretization_or_sampling": "discretizationOrSampling", "forcing": "forcing",
                   "quantities": "quantities", "fidelity_and_uncertainty": "fidelityUncertainty",
                   "regime_or_validity_domain": "validityRegime", "volume_and_format": "volumeFormat",
                   "intended_tasks": "intendedTasks"}
    src = f"outputs/step02/{'realvibrations' if key == 'rv' else key}/filled_sheet.json"
    ev = {}
    for aspect, name in macro_names.items():
        item = sheet["macro"][aspect]
        ev["eng:" + name] = _cell(code[item["status"]], str(item.get("evidence", "")), [src])
    cells = row["cells"]
    rights = sheet["rights"]
    ev["Identity"] = _cell("P", str(sheet["identity"].get("evidence")), [src])
    ev["Version"] = _cell(code[cells["version"]], str(sheet["version"].get("evidence")), [src])
    ev["Terms stated"] = _cell("S", str(rights["license"].get("evidence")), [src])
    if key == "esm":
        ev["Training permitted"] = _cell("P", READINESS_RULES["Training permitted"]["P"]
                                         + "; CC BY 3.0 credits", [src])
        ev["Redistribution permitted"] = _cell("S", "CC BY 3.0: attribution only", [src])
        ev["Fixity"] = _cell("P", READINESS_RULES["Fixity"]["P"], [src])
    else:
        ev["Training permitted"] = _cell("A", "NiPS policy: nonprofit use; modification requires "
                                         "written authorization", [src])
        ev["Redistribution permitted"] = _cell("A", "Third-party distribution requires written "
                                               "authorization", [src])
        ev["Fixity"] = _cell("-", READINESS_RULES["Fixity"]["-"], [src])
    ev["Domain extension"] = _cell(code[cells["domain_extension"]],
                                   str(sheet["domain_extension"].get("evidence")), [src])
    ev["Relations"] = _cell("A", READINESS_RULES["Relations"]["A"], [src])
    return ev


def _harmonize_worked(rec):
    ev = rec.get("eng:readinessEvidence")
    if not ev:
        return
    if rec["@id"] == JHTDB_ID:
        series = ROOT.parent / "manuscript/audit/sources/jhtdb_re_tau.txt"
        if series.exists():
            rec["eng:integrity"]["eng:partialChecksum"] = {
                "eng:localFile": "audit/sources/jhtdb_re_tau.txt", "eng:checksumAlgorithm": "SHA-256",
                "eng:checksumValue": hashlib.sha256(series.read_bytes()).hexdigest(),
                "eng:scope": "friction-Reynolds metadata series only; production fields not retrieved"}
        # Publish the observed range of the 800 Re_tau samples next to the
        # nominal value (Section 4.2): a range decides band queries.
        values = [float(line.split()[1]) for line in series.read_text().splitlines()[2:] if line.strip()]
        reps = [x for x in rec.get("eng:frictionReynoldsNumber", []) if x.get("form") != "summary"]
        reps.append({"form": "summary", "min": min(values), "max": max(values),
                     "n": len(values), "kind": "range", "unit": "unit:UNITLESS",
                     "source": "audit/sources/jhtdb_re_tau.txt"})
        rec["eng:frictionReynoldsNumber"] = reps
        rec["eng:fidelityStatements"] = [retau_mean_statement(values)]
        ev["Training permitted"] = _cell("P", READINESS_RULES["Training permitted"]["P"]
                                         + "; ODC-By (jhtdb_terms.html)", ["audit/sources/jhtdb_terms.html"])
        ev["Redistribution permitted"] = _cell("S", "ODC-By: open to use with attribution",
                                               ["audit/sources/jhtdb_terms.html"])
        rec["eng:accessAndTerms"]["eng:redistribution"] = "permitted"
    if rec["@id"] == WH_DATASET:
        old = ev.get("Fixity", {})
        ev["Fixity"] = _cell("P", "SHA-256 computed from the retrieved MAT bytes; no published "
                             "checksum", old.get("sources", []))
        rec["eng:integrity"]["eng:status"] = "institutional-host-no-checksum"
        rec["eng:integrity"]["eng:note"] = ("Checksum computed by the audit on the retrieved file; "
                                            "the host publishes no checksum.")


def integrated_autocorrelation_time(x):
    """Integrated autocorrelation time with the initial-positive-sequence cut.

    rho(k) is the biased sample autocorrelation (sum over the series divided
    by the lag-0 sum).  tau = 1 + 2 sum_{k=1}^{K-1} rho(k), where K is the first
    lag with rho(K) <= 0.  If rho never becomes non-positive within the series
    (a trend or a window too short for the correlation time), tau cannot be
    estimated: the function returns the sum over all lags, which is then a
    lower bound, and flags the result as not converged.

    Returns (tau, K, converged).
    """
    import numpy as np
    x = np.asarray(x, float) - np.mean(x)
    n = len(x)
    if n < 3 or not np.any(x):
        raise ValueError("series too short or constant")
    acf = np.correlate(x, x, "full")[n - 1:] / (x @ x)
    nonpos = np.flatnonzero(acf[1:] <= 0)
    if nonpos.size == 0:
        return float(1 + 2 * acf[1:].sum()), n, False
    cut = int(nonpos[0]) + 1
    return float(1 + 2 * acf[1:cut].sum()), cut, True


def retau_mean_statement(values, dt=None):
    """Fidelity statement for the mean of the published Re_tau series.

    Estimand: the long-time mean of the (approximately stationary) process
    Re_tau(t) of which the 800 archived samples are a finite, correlated
    window.  The arithmetic mean of the archived samples is exact as a
    description of the archive; its standard error describes how far that
    window mean may lie from the long-time mean.  Effective sample size
    n / tau; Type A standard uncertainty s / sqrt(n_eff).
    """
    import numpy as np
    v = np.asarray(values, float)
    tau, lag, converged = integrated_autocorrelation_time(v)
    n_eff = len(v) / tau
    return {"eng:quantity": "long-time mean of Re_tau (stationary-process mean)",
            "eng:estimand": "mean of the approximately stationary process Re_tau(t); "
                            "the archive mean is the estimator, not the estimand",
            "eng:statistic": "mean", "eng:estimate": float(v.mean()),
            "eng:sampleVariance": float(v.var(ddof=1)),
            "eng:uncertainty": {"eng:type": "standard uncertainty (k = 1)",
                                "eng:value": float(v.std(ddof=1) / np.sqrt(n_eff))},
            "eng:method": ("biased sample autocorrelation; integrated autocorrelation time summed up to the "
                           "first non-positive lag (initial positive sequence)"),
            "eng:sampleSize": len(v), "eng:integratedAutocorrelationTime": tau,
            "eng:truncationLag": lag, "eng:converged": converged,
            "eng:effectiveSampleSize": float(n_eff),
            "eng:limitations": ("about six independent samples: the standard error is itself uncertain; "
                                "stationarity over the window is assumed; describes a flow statistic, "
                                "not numerical error of the stored velocity fields"),
            "eng:scope": "published Re_tau series (audit/sources/jhtdb_re_tau.txt)",
            "eng:computedBy": "this work, from the published series; not a source statement"}


def apply(records, audits):
    """Complete governance fields in place; return a log of what changed."""
    log = []
    for rec in records:
        before = copy.deepcopy({k: rec.get(k) for k in (
            "eng:steward", "eng:accessAndTerms", "eng:versionLifecycle", "eng:identity",
            "eng:integrity", "eng:readinessEvidence", "eng:evidence", "eng:domainExtension")})
        if is_own(rec["@id"]):
            _own(rec)
        elif rec["@id"].startswith("urn:fca:wh:") and rec["@id"] != WH_DATASET:
            _third_party_wh(rec)
        else:
            _field_records(rec, audits)
        _normalize_integrity(rec)
        _complete_evidence(rec)
        if rec["@id"] == ESM_ID:
            rec["eng:readinessEvidence"] = _readiness_field_records(rec, audits, "esm")
        elif rec["@id"] == RV_ID:
            rec["eng:readinessEvidence"] = _readiness_field_records(rec, audits, "rv")
        else:
            _harmonize_worked(rec)
        if rec.get("eng:readinessEvidence"):
            rec["eng:readinessRules"] = "governance.READINESS_RULES"
        after = {k: rec.get(k) for k in before}
        changed = [k for k in before if before[k] != after[k]]
        if changed:
            log.append({"record": rec["@id"], "fields": changed})
    return log
