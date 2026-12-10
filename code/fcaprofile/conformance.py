"""
fcaprofile/conformance.py
=========================

Five validation categories of profile v0.8.  Passing one category never
implies passing another, and none of them certifies scientific accuracy,
physical validity or legal permission.

  1 structural   serialization, JSON Schema, identifiers, JSON-LD context,
                 finite numbers, ordered intervals, non-negative uncertainty,
                 positive integer sample counts
  2 semantic     internal consistency: steward, identity mode and strength,
                 PID syntax, uncertainty declarations, integrity declarations,
                 relation roles and types, one generating run, versioned
                 extension namespaces, rule-TE1 envelopes, applicability
                 claims linked to evidence
  3 referential  resolution of referenced records and versions, conflicting
                 copies of one identifier, stale denormalized properties
  4 integrity    agreement between retrievable bytes and recorded digests
  5 scientific   not automated: reports which judgments need a curator

A finding is (level, status, code, record, message) with status "fail" or
"incomplete".  "incomplete" marks an explicitly unknown or unretrievable
item: structurally valid, but not affirmative evidence.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import hashlib
import json
import math
import re
from pathlib import Path

from . import envelope as E
from . import vocabulary as V

ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:[^\s]+$")
DOI_RE = re.compile(r"^(https://doi\.org/)?10\.\d{4,9}/[^\s]+$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
REQUIRED_CONTEXT = {"eng": V.TERMS_NAMESPACE, "prov": "http://www.w3.org/ns/prov#",
                    "dcterms": "http://purl.org/dc/terms/", "schema": "https://schema.org/"}
MODE_STRENGTH = {"direct-pid": "direct", "proxy-publication": "proxy", "local-annotation": "annotation"}


def finding(level, status, code, rid, msg):
    return {"level": level, "status": status, "code": code, "record": rid, "message": msg}


def _walk(obj, path=""):
    if isinstance(obj, dict):
        yield path, obj
        for k, v in obj.items():
            yield from _walk(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk(v, f"{path}/{i}")


def _numbers(obj, path=""):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _numbers(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _numbers(v, f"{path}/{i}")


# ----------------------------------------------------------------------
# 1. Structural
# ----------------------------------------------------------------------
def structural(rec, schema_validator=None):
    rid = rec.get("@id") if isinstance(rec.get("@id"), str) else "<no id>"
    out = []
    if not rec.get("@id") or not isinstance(rec.get("@id"), str) or not rec["@id"].strip():
        out.append(finding("structural", "fail", "id-empty", rid, "asset identifier missing or empty"))
    elif not ID_RE.match(rec["@id"]):
        out.append(finding("structural", "fail", "id-syntax", rid, f"identifier is not a URI or URN: {rec['@id']!r}"))
    ctx = rec.get("@context")
    if not ctx:
        out.append(finding("structural", "fail", "context-missing", rid, "JSON-LD @context missing"))
    else:
        ctx = ctx if isinstance(ctx, dict) else {k: v for c in ctx if isinstance(c, dict) for k, v in c.items()}
        bad = [k for k, v in REQUIRED_CONTEXT.items() if ctx.get(k) != v]
        if bad:
            out.append(finding("structural", "fail", "context-incompatible", rid,
                               f"@context prefixes missing or remapped: {bad}"))
    if schema_validator is not None:
        for e in schema_validator.iter_errors(rec):
            out.append(finding("structural", "fail", "schema", rid, f"{'/'.join(map(str, e.path))}: {e.message}"))
    for p, x in _numbers(rec):
        if isinstance(x, float) and not math.isfinite(x):
            out.append(finding("structural", "fail", "non-finite", rid, f"{p} is not finite"))
    for p, d in _walk(rec):
        for lo_k, hi_k in (("eng:min", "eng:max"), ("min", "max"), ("lower", "upper"), ("eng:lower", "eng:upper")):
            lo, hi = d.get(lo_k), d.get(hi_k)
            if isinstance(lo, (int, float)) and isinstance(hi, (int, float)) and lo > hi:
                out.append(finding("structural", "fail", "interval-reversed", rid, f"{p}: {lo_k} {lo} > {hi_k} {hi}"))
        u = d.get("eng:uncertainty")
        if isinstance(u, dict) and isinstance(u.get("eng:value"), (int, float)) and u["eng:value"] < 0:
            out.append(finding("structural", "fail", "uncertainty-negative", rid, f"{p}: negative uncertainty"))
        for k in ("eng:n", "eng:sampleSize"):
            if k in d and not (isinstance(d[k], int) and not isinstance(d[k], bool) and d[k] >= 1):
                out.append(finding("structural", "fail", "sample-count", rid, f"{p}/{k} must be a positive integer"))
    return out


# ----------------------------------------------------------------------
# 2. Semantic
# ----------------------------------------------------------------------
def _distributed_files(rec):
    integ = rec.get("eng:integrity") or {}
    return bool(rec.get("eng:parameterFile") or rec.get("eng:distribution") or integ.get("eng:localFile")
                or integ.get("eng:fileUri"))


def semantic(rec, types=None, index=None, registry=None):
    """`types`: {id: asset type} of known records (local or remote)."""
    rid = rec.get("@id", "<no id>")
    out = []
    try:
        atype = rec["@type"].split(":", 1)[-1]
    except (KeyError, AttributeError):
        return [finding("semantic", "fail", "type-missing", rid, "@type missing")]
    stewards = rec.get("eng:steward")
    if not isinstance(stewards, list) or not stewards or any(
            not str((s or {}).get("schema:name", "")).strip() for s in stewards):
        out.append(finding("semantic", "fail", "steward-empty", rid, "accountable steward without a name"))
    ident = rec.get("eng:identity") or {}
    if ident:
        if MODE_STRENGTH.get(ident.get("eng:mode")) != ident.get("eng:strength"):
            out.append(finding("semantic", "fail", "identity-inconsistent", rid,
                               f"identity mode {ident.get('eng:mode')!r} with strength {ident.get('eng:strength')!r}"))
        if ident.get("eng:mode") == "direct-pid" and not DOI_RE.match(str(ident.get("eng:pid") or "")):
            out.append(finding("semantic", "fail", "pid-syntax", rid, f"direct PID is not a DOI: {ident.get('eng:pid')!r}"))
    for p, d in _walk(rec):
        if p.split("/")[-2:-1] == ["eng:fidelityStatements"] or re.search(r"eng:fidelityStatements/\d+$", p):
            u = d.get("eng:uncertainty") or {}
            if not u.get("eng:type") or not d.get("eng:method") or not d.get("eng:scope"):
                out.append(finding("semantic", "fail", "uncertainty-undeclared", rid,
                                   f"{p}: uncertainty type, method and scope are required"))
    integ = rec.get("eng:integrity")
    if _distributed_files(rec) and not (isinstance(integ, dict) and integ.get("eng:status")):
        out.append(finding("semantic", "fail", "integrity-missing", rid, "distributed files without an integrity declaration"))
    if isinstance(integ, dict) and integ.get("eng:status") == "checksum-verified":
        miss = [k for k in ("eng:checksumAlgorithm", "eng:checksumValue", "eng:verification") if not integ.get(k)]
        if not (integ.get("eng:localFile") or integ.get("eng:fileUri") or integ.get("eng:reference")):
            miss.append("file identity")
        if integ.get("eng:checksumAlgorithm") == "SHA-256" and not SHA256_RE.match(str(integ.get("eng:checksumValue", ""))):
            miss.append("SHA-256 digest syntax")
        if miss:
            out.append(finding("semantic", "fail", "integrity-incomplete", rid, f"checksum-verified without {miss}"))
    if isinstance(integ, dict) and integ.get("eng:status") not in (None, *V.INTEGRITY_STATES):
        out.append(finding("semantic", "fail", "integrity-state", rid, f"uncontrolled integrity state {integ.get('eng:status')!r}"))
    gens = [r for r in rec.get("eng:relations", []) if r.get("eng:role") == "generated-by"]
    if len(gens) > 1:
        out.append(finding("semantic", "fail", "generated-by-multiple", rid, f"{len(gens)} generating runs"))
    for rel in rec.get("eng:relations", []):
        role = V.ROLES.get(rel.get("eng:role"))
        if role is None or not role.canonical:
            out.append(finding("semantic", "fail", "role-uncontrolled", rid, f"role {rel.get('eng:role')!r}"))
            continue
        if atype not in role.sources:
            out.append(finding("semantic", "fail", "role-source-type", rid, f"{role.name} not allowed from {atype}"))
        ttype = (types or {}).get(rel.get("eng:target"))
        if ttype is not None and ttype not in role.targets:
            out.append(finding("semantic", "fail", "role-target-type", rid, f"{role.name} cannot point to {ttype}"))
    ext = rec.get("eng:domainExtension") or {}
    if ext and not E.is_versioned_namespace(ext.get("eng:namespace")):
        out.append(finding("semantic", "fail", "namespace-unversioned", rid, f"{ext.get('eng:namespace')!r}"))
    if atype in ("dataset", "workflow-run") and not rec.get("eng:evidence"):
        out.append(finding("semantic", "fail", "evidence-missing", rid, "two-axis evidence missing"))
    summ = (rec.get("eng:originSummary") or {}).get("eng:class")
    if atype == "dataset" and summ is None and rec.get("eng:dataOrigin") not in V.DATA_ORIGINS:
        out.append(finding("semantic", "fail", "origin-missing", rid, "dataset without origin or origin summary"))
    if summ in ("unknown", "incomplete"):
        out.append(finding("semantic", "incomplete", "origin-incomplete", rid, f"origin summary {summ}"))
    out += applicability_issues(rec, index)
    if index is not None and registry is not None:
        env = rec.get("eng:trainingEnvelope")
        if env and str(env.get("eng:basis", "")).startswith(("rule TE1", "rule E1")):
            again = E.inherit(rec, index, registry)
            if json.dumps(again, sort_keys=True) != json.dumps(env, sort_keys=True):
                out.append(finding("semantic", "fail", "envelope-inconsistent", rid,
                                   "stored training envelope differs from rule TE1"))
            if again.get("eng:status") != "complete":
                out.append(finding("semantic", "incomplete", "envelope-" + again.get("eng:status", "unknown"), rid,
                                   f"training envelope {again.get('eng:status')}: {again.get('eng:unresolved') or again.get('eng:reason', '')}"))
    return out


def applicability_issues(rec, index=None):
    """A declared applicability domain must cite validation evidence that
    supports it: an evaluation of the declared regime meeting the declared
    requirement.  Extrapolation beyond the training envelope is allowed."""
    from .logic import TV, accuracy
    rid = rec.get("@id", "<no id>")
    dom = rec.get("eng:applicabilityDomain")
    if not dom:
        return []
    ev_ids = dom.get("eng:evidence") or []
    if not ev_ids:
        return [finding("semantic", "fail", "applicability-unsupported", rid, "applicability declared without evidence")]
    if index is None:
        return []
    req = dom.get("eng:requirement") or {}
    band = dom.get("eng:band")
    for vid in ev_ids:
        v = index.get(vid)
        if v is None:
            return [finding("semantic", "fail", "applicability-unsupported", rid, f"evidence {vid} does not resolve")]
        evals = [{"band": g.get("eng:band"), "metric": v.get("eng:validationEvidence", {}).get("eng:metric", {}).get("eng:name"),
                  "n": g.get("eng:n"), "sampleErrors": g.get("eng:sampleErrors"), "threshold": g.get("eng:threshold"),
                  "fractionWithin": g.get("eng:fractionWithin")}
                 for g in v.get("eng:validationEvidence", {}).get("eng:regimeEvaluations", [])]
        tv, why, _ = accuracy(evals, band, req.get("threshold"), req.get("minFraction"), req.get("metric"))
        if tv != TV.TRUE:
            return [finding("semantic", "fail", "applicability-unsupported", rid, f"evidence {vid}: {why}")]
    return []


# ----------------------------------------------------------------------
# 3. Referential
# ----------------------------------------------------------------------
def referential(records, stale=None):
    out = []
    seen = {}
    for r in records:
        rid = r.get("@id")
        if rid in seen and json.dumps(seen[rid], sort_keys=True) != json.dumps(r, sort_keys=True):
            v1 = (seen[rid].get("eng:versionLifecycle") or {}).get("eng:version")
            v2 = (r.get("eng:versionLifecycle") or {}).get("eng:version")
            out.append(finding("referential", "fail", "conflicting-copies", rid,
                               f"two different records share this identifier (versions {v1!r}, {v2!r})"))
        seen.setdefault(rid, r)
    index = seen
    for r in records:
        for rel in r.get("eng:relations", []):
            tgt, res = rel.get("eng:target"), rel.get("eng:resolution")
            if res == "local" and tgt not in index:
                out.append(finding("referential", "fail", "local-unresolved", r["@id"], f"local target {tgt} missing"))
            elif res == "unresolved" or (res == "local" and tgt not in index):
                status = "incomplete"
                code = "training-data-unresolved" if rel.get("eng:role") == "training-data" else "target-unresolved"
                out.append(finding("referential", status, code, r["@id"], f"{rel.get('eng:role')} -> {tgt} unresolved"))
            pinned = rel.get("eng:targetVersion")
            if pinned and tgt in index:
                actual = (index[tgt].get("eng:versionLifecycle") or {}).get("eng:version")
                if actual != pinned:
                    out.append(finding("referential", "fail", "version-mismatch", r["@id"],
                                       f"{tgt}: pinned {pinned}, found {actual}"))
    for rid, prop in stale or []:
        out.append(finding("referential", "fail", "stale-denormalized", rid, f"{prop} copied from an older version"))
    return out


# ----------------------------------------------------------------------
# 4. Integrity
# ----------------------------------------------------------------------
def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def integrity(records, roots):
    """Recompute SHA-256 of every retrievable local file and compare."""
    out = []
    for r in records:
        integ = r.get("eng:integrity") or {}
        local, value = integ.get("eng:localFile"), integ.get("eng:checksumValue")
        if not local or not value or integ.get("eng:checksumAlgorithm") != "SHA-256":
            continue
        found = next((Path(root) / local for root in roots if (Path(root) / local).is_file()), None)
        if found is None:
            out.append(finding("integrity", "incomplete", "file-not-retrievable", r["@id"],
                               f"{local} not available here (withheld or not retrieved)"))
        elif _sha256(found) != value:
            out.append(finding("integrity", "fail", "checksum-mismatch", r["@id"], f"{local}: digest differs"))
    return out


# ----------------------------------------------------------------------
# 5. Scientific
# ----------------------------------------------------------------------
def scientific(records):
    """No automated verdict: list what a curator must assess."""
    out = []
    for r in records:
        if r.get("eng:readinessEvidence"):
            out.append(finding("scientific", "incomplete", "curator-assessment", r["@id"],
                               "readiness judgments are curator assessments, not automated checks"))
        if r.get("eng:applicabilityDomain"):
            out.append(finding("scientific", "incomplete", "applicability-review", r["@id"],
                               "evidence is linked; suitability for a use remains a scientific judgment"))
    return out


def run_all(records, schema_validator=None, roots=(), registry=None, stale=None):
    types = {r["@id"]: r["@type"].split(":", 1)[-1] for r in records if isinstance(r.get("@id"), str) and r.get("@type")}
    index = {r["@id"]: r for r in records if isinstance(r.get("@id"), str)}
    out = []
    for r in records:
        out += structural(r, schema_validator)
        out += semantic(r, types, index, registry)
    out += referential(records, stale)
    out += integrity(records, roots)
    out += scientific(records)
    summary = {lvl: {"fail": sum(1 for f in out if f["level"] == lvl and f["status"] == "fail"),
                     "incomplete": sum(1 for f in out if f["level"] == lvl and f["status"] == "incomplete")}
               for lvl in V.CONFORMANCE_LEVELS}
    for lvl in V.CONFORMANCE_LEVELS:
        summary[lvl]["passed"] = summary[lvl]["fail"] == 0 if lvl != "scientific" else None
    return out, summary
