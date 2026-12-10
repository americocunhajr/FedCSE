"""
fcaprofile/envelope.py
======================

Typed parameters from versioned domain extensions, and the training-envelope
inheritance rule (rule TE1 of profile v0.8).

Definitions
-----------
Training envelope
    For each parameter p defined by the model's domain extension, the
    interval [min, max] of the values recorded for p in the training-data
    records of the model's generating run, after unit normalization; the
    envelope is the Cartesian product of these intervals.  A periodic
    parameter is represented by the shortest arc on its circle that contains
    every recorded arc.
    The envelope is a bounding box.  It does NOT establish joint parameter
    coverage, continuous sampling coverage, membership in the convex hull of
    the training observations, interpolation accuracy, scientific validity,
    or satisfaction of an acceptance requirement.

Evaluation domain
    The parameter conditions of the samples on which a model was evaluated
    (recorded in validation records; see applicability.py).

Applicability domain
    Conditions for which validation evidence supports a stated intended use
    and acceptance requirement.  It is declared, may extend beyond the
    training envelope when validated, and must cite its evidence.

Inheritance states (per parameter and for the whole envelope)
-------------------------------------------------------------
    complete      every training-data relation resolves and every resolved
                  record states the parameter compatibly
    partial       some training-data relations do not resolve; the bounds
                  come from the resolved records only.  For an interval
                  parameter the true envelope CONTAINS the partial one (a
                  monotonicity property used by the COVERS reading).  For a
                  periodic parameter it need not: adding records can move
                  the shortest covering arc, so containment in a partial arc
                  decides nothing (see covers())
    unknown       a resolved training record does not state the parameter,
                  or no usable training evidence exists
    incompatible  quantity kind, definition or unit disagree, or cannot be
                  converted

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""

import json
import math
from pathlib import Path

EXT_DIR = Path(__file__).resolve().parents[1] / "domain_extensions"
TRAINING_ROLES = ("training-data", "training-data@model")
INTERPRETATION = ("Bounding box of the recorded training parameters. It does not establish joint "
                  "parameter coverage, continuous sampling coverage, convex-hull membership, "
                  "interpolation accuracy, scientific validity or satisfaction of an acceptance requirement.")


# ----------------------------------------------------------------------
# Domain-extension registry
# ----------------------------------------------------------------------
def load_registry(ext_dir=EXT_DIR):
    reg = {}
    for p in sorted(Path(ext_dir).glob("*.json")):
        e = json.loads(p.read_text())
        reg[e["namespace"]] = e
    return reg


def is_versioned_namespace(ns):
    parts = str(ns).split(":")
    return (len(parts) == 5 and parts[:3] == ["urn", "dce", "domain-extension"] and parts[3]
            and all(x.isdigit() for x in parts[4].split(".")) and len(parts[4].split(".")) >= 2)


def parameter_definition_iri(namespace, key):
    return f"{namespace}#{key}"


def to_canonical(value, unit, pdef):
    """Convert a value to the canonical unit of the parameter, or raise."""
    if unit is None:
        raise ValueError("unit missing")
    if unit == pdef["unit"]:
        return float(value)
    factor = pdef.get("conversions", {}).get(unit)
    if factor is None:
        raise ValueError(f"unit {unit} not convertible to {pdef['unit']}")
    return float(value) * factor


# ----------------------------------------------------------------------
# Periodic arcs
# ----------------------------------------------------------------------
def covering_arc(values, period):
    """Shortest arc (start, length) containing all values on a circle."""
    v = sorted(float(x) % period for x in values)
    if len(v) == 1:
        return v[0], 0.0
    gaps = [(v[i + 1] - v[i], i) for i in range(len(v) - 1)] + [(v[0] + period - v[-1], len(v) - 1)]
    g, i = max(gaps)
    start = v[(i + 1) % len(v)]
    return start, period - g


def union_arc(arcs, period):
    """Shortest arc containing every arc in `arcs` (list of (start, length))."""
    if any(L >= period for _, L in arcs):
        return 0.0, period
    pieces = []
    for s, L in arcs:
        s %= period
        if s + L <= period:
            pieces.append((s, s + L))
        else:
            pieces += [(s, period), (0.0, s + L - period)]
    pieces.sort()
    merged = [list(pieces[0])]
    for a, b in pieces[1:]:
        if a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    gaps = [(merged[k + 1][0] - merged[k][1], merged[k + 1][0]) for k in range(len(merged) - 1)]
    gaps.append((merged[0][0] + period - merged[-1][1], merged[0][0]))
    g, gap_end = max(gaps)
    if g <= 0:
        return 0.0, period
    return gap_end % period, period - g


# ----------------------------------------------------------------------
# Dataset parameter entries
# ----------------------------------------------------------------------
def dataset_parameter(namespace, key, pdef, values, unit=None):
    """Typed parameter entry for a dataset record, computed from samples."""
    unit = unit or pdef["unit"]
    entry = {"eng:definition": parameter_definition_iri(namespace, key),
             "eng:quantityKind": pdef["quantityKind"], "eng:unit": unit}
    if pdef["kind"] == "periodic":
        start, length = covering_arc(values, pdef["period"])
        entry["eng:representations"] = [{"eng:form": "periodic-summary", "eng:arcStart": start,
                                         "eng:arcLength": length, "eng:period": pdef["period"],
                                         "eng:n": int(len(values)), "eng:kind": "range"}]
    else:
        entry["eng:representations"] = [{"eng:form": "summary", "eng:min": float(min(values)),
                                         "eng:max": float(max(values)), "eng:n": int(len(values)),
                                         "eng:kind": "range"}]
    return entry


# ----------------------------------------------------------------------
# Rule TE1: inheritance
# ----------------------------------------------------------------------
def _rel(rec, roles):
    return [r for r in rec.get("eng:relations", []) if r.get("eng:role") in roles]


def _namespace(rec):
    return (rec.get("eng:domainExtension") or {}).get("eng:namespace")


def _version(rec):
    v = rec.get("eng:versionLifecycle") or {}
    return v.get("eng:version") or v.get("eng:status")


def _summary(entry):
    reps = [r for r in entry.get("eng:representations", []) if r.get("eng:form") in ("summary", "periodic-summary")]
    return reps[0] if reps else None


def inherit(model, index, registry):
    """Return the training envelope of `model` as a dict (see module docstring)."""
    gen = [r["eng:target"] for r in _rel(model, ("generated-by",))]
    ns = _namespace(model)
    out = {"eng:basis": "rule TE1: inherited from the training-data records of the generating run",
           "eng:extension": ns, "eng:interpretation": INTERPRETATION,
           "eng:trainingData": [], "eng:unresolved": [], "eng:parameters": {}}
    if not gen:
        out["eng:status"] = "unknown"
        out["eng:reason"] = "no generating run recorded"
        return out
    if gen[0] not in index:
        out["eng:status"] = "unknown"
        out["eng:unresolved"] = [gen[0]]
        out["eng:reason"] = f"generating run {gen[0]} unresolved"
        return out
    run = index[gen[0]]
    targets = [r["eng:target"] for r in _rel(run, TRAINING_ROLES)]
    resolved = [index[t] for t in targets if t in index]
    out["eng:unresolved"] = [t for t in targets if t not in index]
    out["eng:trainingData"] = [{"eng:target": d["@id"], "eng:version": _version(d)} for d in resolved]
    ext = registry.get(ns)
    if ext is None:
        out["eng:status"] = "unknown"
        out["eng:reason"] = f"domain extension {ns!r} not in the registry"
        return out
    if not resolved:
        out["eng:status"] = "unknown"
        out["eng:reason"] = "no training-data record resolves" if targets else "no training-data relation"
        return out
    partial = bool(out["eng:unresolved"])
    states = []
    for key, pdef in ext["parameters"].items():
        p = _inherit_parameter("eng:" + key, key, pdef, resolved, ns)
        if partial and p["eng:status"] == "complete":
            p["eng:status"] = "partial"
            p["eng:reason"] = ("arc from resolved training records only; the shortest covering arc of all "
                               "records need not contain it" if pdef["kind"] == "periodic" else
                               "bounds from resolved training records only; the true envelope contains them")
        out["eng:parameters"]["eng:" + key] = p
        states.append(p["eng:status"])
    if not states or all(s in ("unknown", "incompatible") for s in states):
        out["eng:status"] = "unknown"
    elif partial:
        out["eng:status"] = "partial"
    elif all(s == "complete" for s in states):
        out["eng:status"] = "complete"
    else:
        out["eng:status"] = "complete-with-unknown-parameters"
    return out


def _inherit_parameter(pkey, key, pdef, datasets, namespace):
    iri = parameter_definition_iri(namespace, key)
    vals, arcs, n = [], [], 0
    for d in datasets:
        entry = (d.get("eng:parameters") or {}).get(pkey)
        if entry is None:
            return {"eng:status": "unknown", "eng:reason": f"{d['@id']} does not state {key}"}
        if entry.get("eng:quantityKind") not in (None, pdef["quantityKind"]) or \
                entry.get("eng:definition") not in (None, iri):
            return {"eng:status": "incompatible",
                    "eng:reason": f"{d['@id']}: {key} has a different quantity kind or definition"}
        rep = _summary(entry)
        if rep is None:
            return {"eng:status": "unknown", "eng:reason": f"{d['@id']}: no observed summary of {key}"}
        unit = entry.get("eng:unit")
        try:
            if pdef["kind"] == "periodic":
                f = to_canonical(1.0, unit, pdef)
                arcs.append((rep["eng:arcStart"] * f, rep["eng:arcLength"] * f))
            else:
                lo, hi = to_canonical(rep["eng:min"], unit, pdef), to_canonical(rep["eng:max"], unit, pdef)
                if not (math.isfinite(lo) and math.isfinite(hi)) or lo > hi:
                    return {"eng:status": "incompatible", "eng:reason": f"{d['@id']}: invalid interval for {key}"}
                vals += [lo, hi]
        except ValueError as err:
            return {"eng:status": "unknown" if "missing" in str(err) else "incompatible",
                    "eng:reason": f"{d['@id']}: {key}: {err}"}
        n += int(rep.get("eng:n", 0))
    base = {"eng:status": "complete", "eng:definition": iri, "eng:quantityKind": pdef["quantityKind"],
            "eng:unit": pdef["unit"], "eng:n": n}
    if pdef["kind"] == "periodic":
        s, L = union_arc(arcs, pdef["period"])
        return dict(base, **{"eng:kind": "periodic", "eng:period": pdef["period"], "eng:arcStart": s,
                             "eng:arcLength": L, "eng:coversFullPeriod": L >= pdef["period"]})
    return dict(base, **{"eng:kind": "interval", "eng:min": min(vals), "eng:max": max(vals)})


# ----------------------------------------------------------------------
# COVERS on one inherited parameter
# ----------------------------------------------------------------------
def _arc_contains(start, length, period, lo, hi):
    """Does the arc (start, length) contain the band from lo to hi (counter-clockwise)?"""
    if length >= period:
        return True
    if hi - lo >= period:
        return False
    return (lo - start) % period + (hi - lo) % period <= length + 1e-12


def covers(param, band):
    """Does an inherited envelope parameter cover the band? Returns (TV, reason).

    interval, complete : containment -> TRUE, else FALSE.
    interval, partial  : containment -> TRUE (the true interval contains the
                         partial one), else UNKNOWN.
    periodic, complete : arc containment -> TRUE, else FALSE.
    periodic, partial  : TRUE only if the partial arc already spans the full
                         period; otherwise UNKNOWN, because the shortest
                         covering arc is not monotone under adding records.
    other statuses     : UNKNOWN.
    `band` = (lo, hi) in the canonical unit; for a periodic parameter it is
    the arc from lo counter-clockwise to hi.
    """
    from .logic import TV
    status, kind = param.get("eng:status"), param.get("eng:kind")
    lo, hi = float(band[0]), float(band[1])
    if status not in ("complete", "partial") or kind not in ("interval", "periodic"):
        return TV.UNKNOWN, f"envelope status {status!r}: containment not established"
    if kind == "interval":
        inside = param["eng:min"] <= lo and hi <= param["eng:max"]
        if inside:
            return TV.TRUE, "band inside the training interval"
        return (TV.FALSE, "band outside the complete training interval") if status == "complete" else \
               (TV.UNKNOWN, "band outside the partial interval; unresolved records may extend it")
    period = param["eng:period"]
    if status == "partial":
        if param["eng:arcLength"] >= period:
            return TV.TRUE, "partial arc already spans the full period"
        return TV.UNKNOWN, "periodic coordinate with a partial envelope: containment cannot be established"
    inside = _arc_contains(param["eng:arcStart"], param["eng:arcLength"], period, lo, hi)
    return (TV.TRUE, "band inside the training arc") if inside else (TV.FALSE, "band outside the complete training arc")


def envelope_issues(records, registry):
    """A stored training envelope must equal the one rule TE1 recomputes."""
    index = {r["@id"]: r for r in records}
    issues = []
    for rec in records:
        env = rec.get("eng:trainingEnvelope")
        if not env or "eng:basis" not in env or not env["eng:basis"].startswith(("rule TE1", "rule E1")):
            continue
        again = inherit(rec, index, registry)
        if json.dumps(again, sort_keys=True) != json.dumps(env, sort_keys=True):
            issues.append(("semantic", "envelope-inconsistent", rec["@id"],
                           "stored training envelope differs from rule TE1"))
    return issues
