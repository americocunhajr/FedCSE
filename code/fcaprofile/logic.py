"""
fcaprofile.logic
================

Three-valued (strong Kleene) logic and interval predicates used by the
Level 1 query evaluator.

Why three values?  A metadata record can be silent.  "The record does not
say Re_tau" is different from "Re_tau is outside the range".  Two-valued
search must turn silence into "no", which hides reusable data.  With three
values the evaluator answers MATCH, NON-MATCH or INDETERMINATE and says why.

Encoding trick
--------------
With the order FALSE < UNKNOWN < TRUE, strong Kleene logic becomes
    AND = min,   OR = max,   NOT v = TRUE - v
so every connective is one line and easy to check by hand.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : October 2026
"""

from dataclasses import dataclass
from enum import IntEnum
import math


class TV(IntEnum):
    """Truth value. The integer order is what makes AND=min and OR=max work."""
    FALSE = 0
    UNKNOWN = 1
    TRUE = 2

    @property
    def outcome(self):
        """Name used in the manuscript for a query outcome."""
        return {TV.TRUE: "match", TV.FALSE: "non-match",
                TV.UNKNOWN: "indeterminate"}[self]

    @property
    def symbol(self):
        return {TV.TRUE: "✓", TV.FALSE: "✕", TV.UNKNOWN: "?"}[self]


def tv_and(*values):
    return TV(min(values)) if values else TV.TRUE


def tv_or(*values):
    return TV(max(values)) if values else TV.FALSE


def tv_not(value):
    return TV(TV.TRUE - value)


# ----------------------------------------------------------------------
# Intervals: every numeric representation is reduced to a "support"
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Interval:
    """Closed interval [lo, hi].  A point value is the interval [v, v].

    (Open endpoints can be added with two booleans; closed intervals are
    enough for the worked examples and keep the code short.)
    """
    lo: float
    hi: float

    def __post_init__(self):
        if not all(math.isfinite(v) for v in (self.lo,self.hi)) or self.lo > self.hi:
            raise ValueError(f"empty interval [{self.lo}, {self.hi}]")

    def contains(self, other):
        return self.lo <= other.lo and other.hi <= self.hi

    def intersects(self, other):
        return not (other.hi < self.lo or other.lo > self.hi)


def support_from_representation(rep):
    """Return (support, range|uncertain); never fetch an external pointer."""
    if rep is None: return None
    form=rep.get('form')
    if form=='exact': return Interval(rep['value'],rep['value']), 'range'
    if form=='summary': return Interval(rep['min'],rep['max']), 'range'
    if form=='approximate':
        # A tolerance is a bound stated by the source: the value lies in
        # [value - t, value + t].  A search tolerance belongs to the request
        # (its band) and must not be stored here; without a tolerance the
        # reported value is read as the value itself.
        t=rep.get('tolerance',0.)
        if t<0: raise ValueError('negative tolerance')
        return Interval(rep['value']-t,rep['value']+t),'uncertain'
    if form=='interval':
        kind=rep.get('kind','uncertain')
        if kind not in ('range','uncertain','declared'): raise ValueError('invalid support kind')
        return Interval(rep['lower'],rep['upper']),kind
    if form=='envelope':
        # Training envelope (rule TE1): a bounding box of recorded training values.
        st=rep.get('status')
        if st=='complete': return Interval(rep['min'],rep['max']),'envelope-complete'
        if st=='partial': return Interval(rep['min'],rep['max']),'envelope-partial'
        raise ValueError(f'training envelope {st}: '+str(rep.get('reason','')))
    if form in ('unknown','time-series-reference'): return None
    raise ValueError('unknown representation: '+str(form))

def best_support(representations):
    supports=[s for r in representations or [] if (s:=support_from_representation(r)) is not None]
    if not supports:return None
    if max(s[0].lo for s in supports)>min(s[0].hi for s in supports):
        raise ValueError('contradictory numeric representations')
    special=[(s,k) for s,k in supports if k not in ('range','uncertain')]
    if special:
        # an envelope or a declared domain is one statement; mixing it with
        # value representations of the same property is contradictory
        if len(supports)>1: raise ValueError('mixed envelope or declared-domain representations')
        return special[0]
    ranges=[s for s,k in supports if k=='range']
    if ranges:
        if any(s!=ranges[0] for s in ranges):raise ValueError('conflicting observed ranges')
        return ranges[0],'range'
    return Interval(max(s[0].lo for s in supports),min(s[0].hi for s in supports)),'uncertain'

# Four numeric representations (profile v0.8, interface v0.6)
#   range             finite-sample extrema of observed values
#   uncertain         bounds of one imprecisely known value
#   declared          a declared continuous domain: every value in it is claimed
#   envelope-complete bounding box of recorded training values (rule TE1),
#   envelope-partial  computed from resolved training records only
# Intervals are closed: touching boundaries intersect and contain.
ENVELOPES=('envelope-complete','envelope-partial')


def within(support,band):
    """ALL values inside the band.

    range     : partial overlap fails, because an extremum is a sample outside.
    uncertain : partial overlap is unknown.
    declared  : every declared value must be inside: containment or FALSE.
    envelope  : not a value; the reading does not apply (UNKNOWN with reason).
    """
    if support is None:return TV.UNKNOWN
    iv,kind=support
    if kind in ENVELOPES: raise ValueError('a training envelope is not a value; use COVERS')
    if band.contains(iv):return TV.TRUE
    if not band.intersects(iv):return TV.FALSE
    return TV.UNKNOWN if kind=='uncertain' else TV.FALSE

def overlaps(support,band):
    """SOME value inside the band.

    range     : an extremum inside the band witnesses a sample -> TRUE; a band
                strictly between the extrema may contain no sample -> UNKNOWN.
    uncertain : containment -> TRUE, disjoint -> FALSE, partial -> UNKNOWN.
    declared  : any intersection -> TRUE (the domain is continuous).
    envelope  : not a value -> raises.
    """
    if support is None:return TV.UNKNOWN
    iv,kind=support
    if kind in ENVELOPES: raise ValueError('a training envelope is not a value; use COVERS')
    if not band.intersects(iv):return TV.FALSE
    if band.contains(iv) or kind=='declared':return TV.TRUE
    if kind=='range':
        witnessed=band.lo<=iv.lo<=band.hi or band.lo<=iv.hi<=band.hi
        return TV.TRUE if witnessed else TV.UNKNOWN
    return TV.UNKNOWN


def covers(support,band):
    """COVERS: does the support contain the whole requested band?

    range, envelope-complete : bounding-range containment -> TRUE, else FALSE.
                Containment does NOT establish continuous sampling coverage.
    envelope-partial : the true envelope contains the partial one, so
                containment -> TRUE; otherwise UNKNOWN (unresolved training
                records may extend it).  This nesting holds for interval
                parameters only; periodic envelopes are decided by
                envelope.covers, which returns UNKNOWN for a partial arc.
    declared  : containment -> TRUE, else FALSE.
    uncertain : disjoint -> FALSE, otherwise UNKNOWN.
    """
    if support is None:return TV.UNKNOWN
    iv,kind=support
    if kind in ('range','envelope-complete','declared'):return TV.TRUE if iv.contains(band) else TV.FALSE
    if kind=='envelope-partial':return TV.TRUE if iv.contains(band) else TV.UNKNOWN
    return TV.FALSE if not band.intersects(iv) else TV.UNKNOWN


def accuracy(evaluations,band,threshold,min_fraction,metric):
    """Evidence clause: in the regime `band`, does at least `min_fraction` of
    the test predictions have error <= `threshold`?

    evaluations: regime evaluations from validation records of the model
    (list of dicts with band, metric, sampleErrors or fractionWithin at a
    threshold).  Only an evaluation of exactly the requested band and metric
    decides; no evidence -> UNKNOWN.  The fraction is empirical (finite test
    set), not a guarantee for future predictions.
    Returns (TV, reason, fraction or None).
    """
    matching=[e for e in evaluations or [] if list(e.get('band',[]))==list(band) and e.get('metric')==metric]
    if not matching: return TV.UNKNOWN,'no validation evidence for the requested regime and metric',None
    e=matching[0]
    if e.get('sampleErrors') is not None:
        errs=e['sampleErrors']
        if not errs: return TV.UNKNOWN,'validation evidence holds no samples in the regime',None
        frac=sum(x<=threshold for x in errs)/len(errs)
    elif e.get('threshold')==threshold and e.get('fractionWithin') is not None:
        frac=e['fractionWithin']
    else:
        return TV.UNKNOWN,'validation evidence uses another threshold and holds no sample errors',None
    return (TV.TRUE if frac>=min_fraction else TV.FALSE), f'fraction within {threshold:g}: {frac:.4f} (n = {e.get("n")})', frac


def equals(value, target):
    """Categorical equality; a missing value is UNKNOWN, never FALSE."""
    if value is None or (isinstance(value,str) and value in ('unknown','not-assessed')):
        return TV.UNKNOWN
    return TV.TRUE if value == target else TV.FALSE


# ----------------------------------------------------------------------
# Self-check: the full truth tables (run:  python fcaprofile/logic.py)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print("a       b       | a AND b  a OR b   NOT a")
    for a in TV:
        for b in TV:
            print(f"{a.name:7s} {b.name:7s} | {tv_and(a, b).name:8s} "
                  f"{tv_or(a, b).name:8s} {tv_not(a).name}")
    band = Interval(900, 1100)
    for s in (Interval(950, 1050), Interval(1050, 1150), Interval(1200, 1300), None):
        print(f"within({s}, {band}) = {within(None if s is None else (s,"range"), band).outcome}")
