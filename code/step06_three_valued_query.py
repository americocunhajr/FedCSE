#!/usr/bin/env python3
"""
step06_three_valued_query.py
============================

Purpose
-------
#8  The three-valued semantics was underspecified:
    (a) absent relations: open-world or closed-world?
    (b) on legacy records most answers may be "indeterminate": how many?
    (c) negation and relation (EXISTS) clauses were not defined;
    (d) OPTIMADE already has IS KNOWN / IS UNKNOWN: is a new grammar needed?

What this script provides
-------------------------
1. A complete evaluator: AND, OR, NOT (strong Kleene), EQ, WITHIN, OVERLAPS
   and EXISTS(role, condition on the target), with an explicit world
   assumption for missing relations:
     closed world : a relation that is not recorded does not exist  -> FALSE
     open world   : a relation that is not recorded may exist       -> UNKNOWN
   "generated-by" is FUNCTIONAL (an asset has one generating run), so once
   it is recorded, no further unrecorded run is assumed.
2. A report per query: outcome, the clauses that decided it, and the
   fraction of indeterminate answers.
3. A translation of every query into TWO standard OPTIMADE filters:
     DEFINITELY  -> records whose outcome is MATCH
     POSSIBLY    -> MATCH or INDETERMINATE
   INDETERMINATE = POSSIBLY minus DEFINITELY.  This is the classical
   encoding of three-valued logic by two two-valued queries.  The script
   runs both filters on a miniature OPTIMADE-like back end (SQL semantics:
   a comparison with a missing property is false) and checks that they
   reproduce the evaluator exactly.

Conclusion for the manuscript: three-valued answers do not require a new
grammar; they require (i) provider-specific properties (prefix "_eng_"),
(ii) the IS UNKNOWN operator and (iii) two filter calls per query.

Usage
-----
  python step06_three_valued_query.py              # built-in records and queries
  python step06_three_valued_query.py --world open

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

import argparse
import json
from pathlib import Path

from fcaprofile import records as R
from fcaprofile.logic import (TV, Interval, accuracy, best_support, covers, equals, overlaps, tv_and,
                              tv_not, tv_or, within)

FUNCTIONAL_ROLES = {"generated-by"}


# ======================================================================
# 1. Candidate records (values from the manuscript, Section 4.1)
# ======================================================================
def candidate_records():
    P = "urn:fca:query-demo:"
    run_jhtdb = R.new_record(P + "jhtdb:dns-run", "workflow-run", "JHTDB channel DNS run",
                             runKind="simulation")
    R.set_evidence(run_jhtdb, "asserted", "none", note="named by Graham et al. (2016)")

    def channel(rid, title, retau_reps, with_run=True, **extra):
        r = R.new_record(P + rid, "dataset", title, data_origin="simulation",
                         system="channel-flow", fidelity="DNS",
                         frictionReynoldsNumber=retau_reps, **extra)
        if with_run:
            R.add_relation(r, "generated-by", run_jhtdb["@id"])
        return r

    recs = [
        run_jhtdb,
        channel("jhtdb:nominal", "JHTDB channel, value stated to lie within 1000 +/- 50 (hypothetical bound)",
                [{"form": "approximate", "value": 1000.0, "tolerance": 50.0}]),
        channel("jhtdb:pointer-only", "JHTDB channel, external Re_tau series only",
                [{"form": "time-series-reference", "reference": "retau.txt"}], with_run=False),
        channel("jhtdb:pointer+summary", "JHTDB channel, series plus published summary",
                [{"form": "time-series-reference", "reference": "retau.txt"},
                 {"form": "summary", "min": 997.7561, "max": 1000.669}], with_run=False),
        channel("jhtdb:retau5200", "JHTDB channel at Re_tau ~ 5200",
                [{"form": "exact", "value": 5185.897}]),
        R.new_record(P + "wh", "dataset", "Wiener-Hammerstein measured data",
                     data_origin="experiment", system="electronic-circuit"),
        R.new_record(P + "top", "dataset", "TOP topology-optimization histories",
                     data_origin="simulation", system="2D-topology-optimization"),
        R.new_record(P + "legacy-channel", "dataset",
                     "Legacy channel dataset: no fidelity field, Re_tau range only",
                     data_origin="simulation", system="channel-flow",
                     frictionReynoldsNumber=[{"form": "interval", "lower": 980.0,
                                              "upper": 1010.0}]),
    ]
    return [r for r in recs if R.asset_type_of(r) == "dataset"], recs


# ======================================================================
# 2. Queries (JSON-like trees)
# ======================================================================
CHANNEL_DNS = [{"eq": ["eng:dataOrigin", "simulation"]},
               {"eq": ["eng:system", "channel-flow"]},
               {"eq": ["eng:fidelity", "DNS"]}]
QUERIES = {
    "Q1 worked query: channel DNS, 900 <= Re_tau <= 1100 (all values)":
        {"and": CHANNEL_DNS + [{"within": ["eng:frictionReynoldsNumber", [900, 1100]]}]},
    "Q2 partial overlap: channel DNS, 1000 <= Re_tau <= 1100 (all values)":
        {"and": CHANNEL_DNS + [{"within": ["eng:frictionReynoldsNumber", [1000, 1100]]}]},
    "Q3 same band, 'some value' reading (OVERLAPS)":
        {"and": CHANNEL_DNS + [{"overlaps": ["eng:frictionReynoldsNumber", [1000, 1100]]}]},
    "Q4 lineage: Q1 AND generating run resolvable":
        {"and": CHANNEL_DNS + [{"within": ["eng:frictionReynoldsNumber", [900, 1100]]},
                               {"exists": {"role": "generated-by",
                                           "where": {"eq": ["eng:runIdentity", "resolvable"]}}}]},
    "Q5 negation: NOT experimental AND Re_tau in [900, 1100]":
        {"and": [{"not": {"eq": ["eng:dataOrigin", "experiment"]}},
                 {"within": ["eng:frictionReynoldsNumber", [900, 1100]]}]},
}


# ======================================================================
# 3. The evaluator
# ======================================================================
def check_meta(q, rec, name):
    """Quantity kind and unit stated in the clause must match the record's."""
    if "quantityKind" not in q and "unit" not in q:
        return None
    if rec.get(name) is None:
        return None                         # nothing recorded: the clause stays unknown
    meta = rec.get(name + "Meta") or {}
    if meta.get("unit") is None:
        return "unit missing"
    if "quantityKind" in q and meta.get("quantityKind") not in (None, q["quantityKind"]):
        return f"incompatible quantity kind {meta.get('quantityKind')} (asked {q['quantityKind']})"
    if "unit" in q and meta["unit"] != q["unit"]:
        return f"unit {meta['unit']} differs from {q['unit']} and no conversion is defined"
    return None


def field(rec, name):
    if name == "eng:runIdentity":
        return rec.get("eng:evidence", {}).get("eng:runIdentity")
    return rec.get(name)


def evaluate(q, rec, index, world):
    """Return (truth value, list of explanations for non-TRUE clauses)."""
    if "and" in q or "or" in q:
        op = "and" if "and" in q else "or"
        parts = [evaluate(c, rec, index, world) for c in q[op]]
        tv = (tv_and if op == "and" else tv_or)(*(p[0] for p in parts))
        # Explain with the clauses that DECIDED the result only
        why = [w for p in parts if p[0] == tv for w in p[1]]
        return tv, why
    if "not" in q:
        inner, why = evaluate(q["not"], rec, index, world)
        tv = tv_not(inner)
        if tv == TV.TRUE:
            return tv, []
        return tv, (why if tv == TV.UNKNOWN else [f"negated clause holds: {q['not']}"])
    if "eq" in q:
        name, target = q["eq"]
        tv = equals(field(rec, name), target)
        return tv, ([] if tv == TV.TRUE else
                    [f"{name}={field(rec, name)!r} vs {target!r}: {tv.outcome}"])
    if "gte" in q:
        name, target = q['gte']; value=field(rec,name)
        tv=TV.UNKNOWN if value is None else TV.TRUE if value>=target else TV.FALSE
        return tv, [] if tv==TV.TRUE else [f'{name} >= {target}: {value!r} -> {tv.outcome}']
    if "within" in q or "overlaps" in q or "covers" in q or "envelope_covers" in q:
        op = next(k for k in ("within", "overlaps", "covers", "envelope_covers") if k in q)
        name, (lo, hi) = q[op]
        bad = check_meta(q, rec, name)
        if bad:
            return TV.UNKNOWN, [f"{op} {name}: {bad}"]
        try:
            support = best_support(rec.get(name))
        except ValueError as error:
            return TV.UNKNOWN, [f'{name}: invalid, contradictory or undecidable information: {error}']
        if op == "envelope_covers" and support is not None and not support[1].startswith("envelope"):
            return TV.UNKNOWN, [f"{name}: not a training envelope"]
        fn = {"within": within, "overlaps": overlaps, "covers": covers, "envelope_covers": covers}[op]
        try:
            tv = fn(support, Interval(lo, hi))
        except ValueError as error:
            return TV.UNKNOWN, [f"{op} {name}: {error}"]
        shown = "no machine-readable value" if support is None else f"[{support[0].lo}, {support[0].hi}] ({support[1]})"
        return tv, ([] if tv == TV.TRUE else [f"{op} {name} [{lo}, {hi}]: {shown} -> {tv.outcome}"])
    if "accuracy" in q:
        a = q["accuracy"]
        tv, why, _ = accuracy(rec.get("eng:regimeEvidence"), a["band"], a["threshold"], a["minFraction"], a["metric"])
        return tv, ([] if tv == TV.TRUE else [f"accuracy {a['band']} (error <= {a['threshold']:g} for >= "
                                               f"{a['minFraction']:.0%}): {why} -> {tv.outcome}"])
    if "exists" in q:
        role, cond = q["exists"]["role"], q["exists"]["where"]
        rels = [r for r in rec.get("eng:relations", []) if r["eng:role"] == role]
        values, why = [], []
        for rel in rels:
            tgt = index.get(rel["eng:target"])
            if tgt is None or rel["eng:resolution"] == "unresolved":
                values.append(TV.UNKNOWN)
                why.append(f"{role} target {rel['eng:target']} unresolved")
            else:
                tv, w = evaluate(cond, tgt, index, world)
                values.append(tv)
                why += [f"{role} target: {x}" for x in w]
        if world == "open" and not (rels and role in FUNCTIONAL_ROLES):
            values.append(TV.UNKNOWN)          # an unrecorded relation may exist
            if not rels:
                why.append(f"no '{role}' relation recorded (open world)")
        elif not rels:
            why.append(f"no '{role}' relation recorded (closed world)")
        tv = tv_or(*values)
        return tv, ([] if tv == TV.TRUE else why)
    raise ValueError(f"unknown clause {q}")


# ======================================================================
# 4. Translation to OPTIMADE: two two-valued filters
# ======================================================================
# Provider-specific OPTIMADE properties need a registered prefix; "_eng_"
# is used here for the pilot.  Each record is DENORMALIZED by its provider:
#   numeric quantity -> _eng_<q>_min / _eng_<q>_max  (absent if no support)
#   relation clause  -> _eng_generated_by_run_identity
#                       (absent: no relation; "unresolved": relation exists
#                        but its target cannot be evaluated)
PROP = {"eng:dataOrigin": "_eng_data_origin", "eng:system": "_eng_system",
        "eng:fidelity": "_eng_fidelity", "eng:frictionReynoldsNumber": "_eng_re_tau"}


def denormalize(rec, index):
    flat = {}
    for key, prop in PROP.items():
        if key in ("eng:envelopeRe", "eng:envelopeRetau"):
            reps = rec.get(key) or []
            if reps:
                flat[prop + "_status"] = reps[0].get("status")
                if "min" in reps[0]:
                    flat[prop + "_min"], flat[prop + "_max"] = reps[0]["min"], reps[0]["max"]
            meta = rec.get(key + "Meta") or {}
            if meta.get("unit"):
                flat[prop + "_unit"] = meta["unit"]
            continue
        if key in ("eng:frictionReynoldsNumber",):
            try:
                s = best_support(rec.get(key))
            except ValueError:
                s = None
            if s is not None:
                flat[prop + "_min"], flat[prop + "_max"] = s[0].lo, s[0].hi
                flat[prop + "_kind"] = s[1]
            meta = rec.get(key + "Meta") or {}
            if meta.get("unit"):
                flat[prop + "_unit"] = meta["unit"]
        elif rec.get(key) is not None and rec.get(key) not in ('unknown','not-assessed'):
            flat[prop] = rec[key]
    rels = [r for r in rec.get("eng:relations", []) if r["eng:role"] == "generated-by"]
    if rels:
        tgt = index.get(rels[0]["eng:target"])
        ident = field(tgt, "eng:runIdentity") if tgt else None
        flat["_eng_generated_by_run_identity"] = (ident if rels[0].get('eng:resolution')!='unresolved' and ident not in ('unknown','not-assessed') else None) or "unresolved"
    return flat


# Filter AST: ("cmp", prop, op, value) | ("unknown", prop) | ("and", [...]) |
#             ("or", [...]) | ("not", f) | ("true",) | ("false",)
def unknown_any(*props):
    return ("or", [("unknown", p) for p in props])


def boolean_complement(f):
    """Complement a total match-set filter under OPTIMADE null semantics.

    NOT a comparison excludes unknown values in the official transformer.
    Include IS UNKNOWN explicitly when complementing its match set.
    """
    kind=f[0]
    if kind=='cmp':return ('or',[('unknown',f[1]),('not',f)])
    if kind=='unknown':return ('not',f)
    if kind=='not':return f[1]
    if kind in ('and','or'):
        return ('or' if kind=='and' else 'and',[boolean_complement(x) for x in f[1]])
    return ('false',) if kind=='true' else ('true',)


def translate(q, world):
    """Return (DEFINITELY filter, POSSIBLY filter) for query q.

    Pair rules (Kleene logic as two Boolean queries):
      def(A and B) = def A and def B      pos(A and B) = pos A and pos B
      def(A or B)  = def A or def B       pos(A or B)  = pos A or pos B
      def(not A)   = not pos A            pos(not A)   = not def A
    """
    if "and" in q or "or" in q:
        op = "and" if "and" in q else "or"
        pairs = [translate(c, world) for c in q[op]]
        return (op, [p[0] for p in pairs]), (op, [p[1] for p in pairs])
    if "not" in q:
        d, p = translate(q["not"], world)
        return boolean_complement(p), boolean_complement(d)
    if "eq" in q:
        prop, v = PROP[q["eq"][0]], q["eq"][1]
        d = ("cmp", prop, "=", v)
        return d, ("or", [d, ("unknown", prop)])
    if 'gte' in q:
        prop,v=PROP[q['gte'][0]],q['gte'][1]
        d=('cmp',prop,'>=',v)
        return d,('or',[d,('unknown',prop)])
    if "accuracy" in q:
        a = q["accuracy"]
        prop = PROP[a["property"]]
        d = ("cmp", prop, ">=", a["minFraction"])
        return d, ("or", [d, ("unknown", prop)])
    if "envelope_covers" in q:
        # TRUE : usable envelope (complete or partial), unit as asked, band inside
        # FALSE: complete envelope, unit as asked, band not inside
        # else UNKNOWN (absent, partial without containment, unknown or
        #        incompatible status, unit missing or different)
        base, (lo, hi) = PROP[q["envelope_covers"][0]], q["envelope_covers"][1]
        st, lo_p, hi_p, unit = base + "_status", base + "_min", base + "_max", base + "_unit"
        contains = ("and", [("cmp", lo_p, "<=", lo), ("cmp", hi_p, ">=", hi)])
        usable = ("or", [("cmp", st, "=", "complete"), ("cmp", st, "=", "partial")])
        d = ("and", [usable, contains] + ([("cmp", unit, "=", q["unit"])] if "unit" in q else []))
        undecided = [("unknown", st)] + [("cmp", st, "=", x) for x in ("partial", "unknown", "incompatible")]
        if "unit" in q:
            undecided += [("unknown", unit), ("not", ("cmp", unit, "=", q["unit"]))]
        return d, ("or", [d] + undecided)
    if ("within" in q or "overlaps" in q or "covers" in q) and "unit" in q:
        # A stated unit must match the record's: a missing or different unit is
        # undecided.  (A flat property is published under one quantity
        # definition, so the quantity-kind check has no flat counterpart.)
        unit = PROP[next(q[k] for k in ("within", "overlaps", "covers") if k in q)[0]] + "_unit"
        d, p = translate({k: v for k, v in q.items() if k not in ("unit", "quantityKind")}, world)
        return (("and", [d, ("cmp", unit, "=", q["unit"])]),
                ("or", [p, ("unknown", unit), ("not", ("cmp", unit, "=", q["unit"]))]))
    if "within" in q or "overlaps" in q or "covers" in q:
        op = next(k for k in ("within", "overlaps", "covers") if k in q)
        base, (lo, hi) = PROP[q[op][0]], q[op][1]
        lo_p, hi_p = base + "_min", base + "_max"
        inter = ("and", [("cmp", lo_p, "<=", hi), ("cmp", hi_p, ">=", lo)])
        inside = ("and", [("cmp", lo_p, ">=", lo), ("cmp", hi_p, "<=", hi)])
        kind=base+'_kind'
        kr=('cmp',kind,'=','range');ku=('cmp',kind,'=','uncertain')
        if op=='covers':
            # The band lies inside an observed envelope; an uncertain domain that
            # meets the band may or may not contain it.
            contains=('and',[('cmp',lo_p,'<=',lo),('cmp',hi_p,'>=',hi)])
            return ('and',[kr,contains]),('or',[('and',[kr,contains]),('and',[ku,inter]),unknown_any(lo_p,hi_p,kind)])
        if op=='within':
            return inside,('or',[inside,('and',[ku,inter]),unknown_any(lo_p,hi_p,kind)])
        # SOME on a sampled range: an extremum inside the band witnesses a sample.
        lo_in=('and',[('cmp',lo_p,'>=',lo),('cmp',lo_p,'<=',hi)])
        hi_in=('and',[('cmp',hi_p,'>=',lo),('cmp',hi_p,'<=',hi)])
        return ('or',[inside,('and',[kr,('or',[lo_in,hi_in])])]),('or',[inter,unknown_any(lo_p,hi_p,kind)])
    if "exists" in q:
        cond = q["exists"]["where"]
        if q["exists"]["role"] != "generated-by" or "eq" not in cond \
                or cond["eq"][0] != "eng:runIdentity":
            raise NotImplementedError("translation shown for generated-by + runIdentity only")
        prop, v = "_eng_generated_by_run_identity", cond["eq"][1]
        d = ("cmp", prop, "=", v)
        possible = [d, ("cmp", prop, "=", "unresolved")]
        if world == "open":
            possible.append(("unknown", prop))
        return d, ("or", possible)
    raise ValueError(q)


def render(f):
    """OPTIMADE filter-language text for a filter AST."""
    kind = f[0]
    if kind == "cmp":
        v = f'"{f[3]}"' if isinstance(f[3], str) else f"{f[3]}"
        return f"{f[1]} {f[2]} {v}"
    if kind == "unknown":
        return f"{f[1]} IS UNKNOWN"
    if kind in ("and", "or"):
        return "(" + f" {kind.upper()} ".join(render(x) for x in f[1]) + ")"
    if kind == "not":
        return f"NOT {render(f[1])}"
    return kind.upper()


def run_filter(f, flat):
    """Local Boolean filter backend: comparisons on missing properties do not match."""
    kind = f[0]
    if kind == "cmp":
        _, prop, op, v = f
        if prop not in flat:
            return False
        x = flat[prop]
        if op == "=": return x == v
        if op == "<=": return x <= v
        if op == ">=": return x >= v
        raise ValueError(f"Unsupported comparison: {op}")
    if kind == "unknown":
        return f[1] not in flat
    if kind == "and":
        return all(run_filter(x, flat) for x in f[1])
    if kind == "or":
        return any(run_filter(x, flat) for x in f[1])
    if kind == "not":
        return not run_filter(f[1], flat)
    return kind == "true"


# ======================================================================
# 5. Main
# ======================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--world", choices=["open", "closed", "both"], default="both")
    ap.add_argument("--out", default="outputs/step06")
    ap.add_argument('--records', help='Real canonical record directory; all asset types are candidates')
    ap.add_argument('--queries', help='Frozen query mapping JSON with properties and queries')
    args = ap.parse_args()
    out = Path(args.out)
    datasets, all_recs = candidate_records() if not args.records else (R.load_records(args.records),R.load_records(args.records))
    if args.records:
        invalid=R.validate_records(all_recs)
        if invalid:raise ValueError('Invalid candidate records: '+str(invalid))
    queries=QUERIES
    if args.queries:
        specification=json.loads(Path(args.queries).read_text())
        PROP.update(specification['properties']); queries=specification['queries']
    index = {r["@id"]: r for r in all_recs}
    worlds = ["closed", "open"] if args.world == "both" else [args.world]

    report = ["# Three-valued query report", ""]
    all_ok = True
    results=[]
    for world in worlds:
        report += [f"## World assumption: {world}", ""]
        for qname, q in queries.items():
            rows, counts = [], {TV.TRUE: 0, TV.UNKNOWN: 0, TV.FALSE: 0}
            for rec in datasets:
                tv, why = evaluate(q, rec, index, world)
                counts[tv] += 1
                rows.append((tv, rec, why))
            # Presentation policy: matches first, then indeterminate WITH reasons
            rows.sort(key=lambda r: -int(r[0]))
            frac = counts[TV.UNKNOWN] / len(datasets)
            print(f"\n[{world} world] {qname}")
            report += [f"### {qname}", "",
                       f"match {counts[TV.TRUE]}, indeterminate {counts[TV.UNKNOWN]} "
                       f"({100 * frac:.0f}%), non-match {counts[TV.FALSE]}", "",
                       "| Outcome | Record | Deciding clauses |", "|---|---|---|"]
            for tv, rec, why in rows:
                short = rec["@id"].split(":")[-1] if ":" in rec["@id"] else rec["@id"]
                reason = "; ".join(why) if why else "all clauses true"
                print(f"  {tv.symbol} {tv.outcome:13s} {rec['@id']} {reason}")
                report.append(f"| {tv.symbol} {tv.outcome} | {rec['eng:title']} | {reason} |")

            # OPTIMADE translation and its check
            d, p = translate(q, world)
            ok = True
            for tv, rec, _ in rows:
                flat = denormalize(rec, index)
                got = (TV.TRUE if run_filter(d, flat) else
                       TV.UNKNOWN if run_filter(p, flat) else TV.FALSE)
                ok &= (got == tv)
            all_ok &= ok
            results.append({'world':world,'query':qname,'records':len(rows),'counts':{k.outcome:v for k,v in counts.items()},'indeterminate_fraction':frac,'translation_verified':bool(ok),'definitely':render(d),'possibly':render(p),'outcomes':[{'id':r['@id'],'outcome':tv.outcome,'reasons':why} for tv,r,why in rows]})
            print(f"  OPTIMADE pair reproduces the three-valued outcomes: {ok}")
            report += ["", "OPTIMADE filters (two calls):", "",
                       f"- DEFINITELY: `{render(d)}`", f"- POSSIBLY: `{render(p)}`",
                       f"- Check against the evaluator: {'passed' if ok else 'FAILED'}", ""]

    out.mkdir(parents=True, exist_ok=True)
    (out / "query_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    R.write_json(out/'query_results.json',{'isSyntheticDemo':not bool(args.records),'record_count':len(datasets),'query_count':len(queries),'all_translations_verified':bool(all_ok),'results':results,'verification_scope':'Local Boolean filter backend on provider-specific denormalized properties; no remote OPTIMADE provider tested.'})
    print(f"\nall OPTIMADE translations verified: {all_ok}")
    print(f"wrote {out}/query_report.md")
    if not all_ok: raise SystemExit(1)


if __name__ == "__main__":
    main()
