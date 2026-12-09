"""
tests/test_query_semantics.py -- numeric representations, clause semantics,
and positive / negative / indeterminate fixtures for every competency query.

Every evaluator outcome is also checked against the OPTIMADE filter pair
produced by translate(), executed by the local Boolean backend.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""
import copy
import json
import unittest
from pathlib import Path

from fcaprofile.logic import TV, Interval, best_support, covers, overlaps, within
from prepare_frozen_queries import ACC_PROP, QUERIES
from step06_three_valued_query import PROP, denormalize, evaluate, run_filter, translate

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "outputs/step06/frozen_queries.json").read_text())
PROP.update(SPEC["properties"])
B = Interval(30.0, 45.0)


def both(q, rec, world="open"):
    """Evaluator outcome and translated-filter outcome for one candidate record."""
    tv, why = evaluate(q, rec, {rec["@id"]: rec}, world)
    flat = denormalize(rec, {rec["@id"]: rec})
    d, p = translate(q, world)
    tr = TV.TRUE if run_filter(d, flat) else TV.UNKNOWN if run_filter(p, flat) else TV.FALSE
    return tv, tr, why


class Representations(unittest.TestCase):
    """within (ALL), overlaps (SOME), covers for the four representations."""
    cases = [  # (support, within, overlaps, covers) against the band [30, 45]
        ((Interval(30, 45), "range"), TV.TRUE, TV.TRUE, TV.TRUE),             # touching both ends
        ((Interval(45, 60), "range"), TV.FALSE, TV.TRUE, TV.FALSE),            # touching: 45 is a sample
        ((Interval(50, 60), "range"), TV.FALSE, TV.FALSE, TV.FALSE),           # disjoint
        ((Interval(20, 40), "range"), TV.FALSE, TV.TRUE, TV.FALSE),            # partial overlap
        ((Interval(10, 60), "range"), TV.FALSE, TV.UNKNOWN, TV.TRUE),          # sparse: band between extrema
        ((Interval(20, 40), "uncertain"), TV.UNKNOWN, TV.UNKNOWN, TV.UNKNOWN),
        ((Interval(32, 40), "uncertain"), TV.TRUE, TV.TRUE, TV.UNKNOWN),
        ((Interval(50, 60), "uncertain"), TV.FALSE, TV.FALSE, TV.FALSE),
        ((Interval(20, 40), "declared"), TV.FALSE, TV.TRUE, TV.FALSE),
        ((Interval(10, 60), "declared"), TV.FALSE, TV.TRUE, TV.TRUE),
        (None, TV.UNKNOWN, TV.UNKNOWN, TV.UNKNOWN),                            # missing information
    ]

    def test_truth_tables(self):
        for s, w, o, c in self.cases:
            self.assertEqual((within(s, B), overlaps(s, B), covers(s, B)), (w, o, c), s)

    def test_envelopes(self):
        self.assertEqual(covers((Interval(10, 50), "envelope-complete"), B), TV.TRUE)
        self.assertEqual(covers((Interval(10, 25), "envelope-complete"), B), TV.FALSE)
        self.assertEqual(covers((Interval(10, 50), "envelope-partial"), B), TV.TRUE)
        self.assertEqual(covers((Interval(10, 25), "envelope-partial"), B), TV.UNKNOWN)
        with self.assertRaises(ValueError):
            within((Interval(10, 50), "envelope-complete"), B)

    def test_reversed_and_contradictory(self):
        with self.assertRaises(ValueError):
            Interval(45, 30)
        with self.assertRaises(ValueError):
            best_support([{"form": "summary", "min": 1, "max": 2}, {"form": "summary", "min": 5, "max": 6}])


def model(env=None, unit="UNITLESS", ns="urn:dce:domain-extension:pde-surrogate:0.2", evid=None):
    r = {"@id": "urn:fix:m", "eng:assetType": "trained-model", "eng:domainNamespace": ns, "eng:relations": []}
    if env is not None:
        r["eng:envelopeRe"] = [env]
        r["eng:envelopeReMeta"] = {"quantityKind": "qk:ReynoldsNumber", "unit": unit} if unit else {"quantityKind": "qk:ReynoldsNumber"}
    if evid is not None:
        r["eng:regimeEvidence"] = [{"band": [30.0, 45.0], "metric": "relative L2 error", "n": len(evid),
                                    "sampleErrors": evid}]
        r[ACC_PROP] = sum(x <= 0.02 for x in evid) / len(evid)
    return r


class QueryFixtures(unittest.TestCase):
    """Positive, negative and indeterminate fixtures; evaluator == filters."""

    def check(self, cq, rec, expected, world="open"):
        tv, tr, why = both(QUERIES[cq]["predicate"], rec, world)
        self.assertEqual(tv, expected, (cq, why))
        self.assertEqual(tr, expected, (cq, "translation"))
        if expected != TV.TRUE:
            self.assertTrue(why, "a non-TRUE outcome must carry a reason")

    def test_cq1(self):
        base = {"@id": "urn:fix:d", "eng:assetType": "dataset", "eng:dataOrigin": "simulation", "eng:nx": 2048,
                "eng:frictionReynoldsNumber": [{"form": "summary", "min": 990, "max": 1010, "kind": "range"}],
                "eng:frictionReynoldsNumberMeta": {"quantityKind": "qk:ReynoldsNumber", "unit": "UNITLESS"},
                "eng:relations": []}
        self.check("CQ1", base, TV.TRUE)
        self.check("CQ1", dict(base, **{"eng:nx": 512}), TV.FALSE)
        nounit = dict(base, **{"eng:frictionReynoldsNumberMeta": {"quantityKind": "qk:ReynoldsNumber"}})
        self.check("CQ1", nounit, TV.UNKNOWN)                                   # missing unit
        other = dict(base, **{"eng:frictionReynoldsNumberMeta": {"quantityKind": "qk:MachNumber", "unit": "UNITLESS"}})
        tv, _, why = both(QUERIES["CQ1"]["predicate"], other)
        self.assertEqual(tv, TV.UNKNOWN)                                        # incompatible quantity
        self.assertIn("incompatible quantity kind", " ".join(why))
        self.check("CQ1", {k: v for k, v in base.items() if not k.startswith("eng:friction")}, TV.UNKNOWN)

    def test_cq2(self):
        d = {"@id": "urn:fix:d", "eng:assetType": "dataset", "eng:evidenceKind": "simulation",
             "eng:reproducibility": "replayable", "eng:relations": []}
        self.check("CQ2", d, TV.TRUE)
        self.check("CQ2", dict(d, **{"eng:reproducibility": "reconstructable"}), TV.TRUE)
        self.check("CQ2", dict(d, **{"eng:reproducibility": "none"}), TV.FALSE)
        self.check("CQ2", {k: v for k, v in d.items() if k != "eng:reproducibility"}, TV.UNKNOWN)

    def test_cq3(self):
        d = {"@id": "urn:fix:d", "eng:assetType": "dataset", "eng:trainingUse": "undetermined", "eng:relations": []}
        self.check("CQ3", d, TV.TRUE)
        self.check("CQ3", dict(d, **{"eng:trainingUse": "prohibition"}), TV.FALSE)   # prohibited is not unknown
        self.check("CQ3", {k: v for k, v in d.items() if k != "eng:trainingUse"}, TV.UNKNOWN)

    def test_cq4(self):
        m = {"@id": "urn:fix:m", "eng:assetType": "trained-model",
             "eng:domainNamespace": "urn:dce:domain-extension:turbulence:0.1", "eng:relations": [],
             "eng:envelopeRetau": [{"form": "envelope", "status": "complete", "min": 500, "max": 2000}],
             "eng:envelopeRetauMeta": {"quantityKind": "qk:ReynoldsNumber", "unit": "UNITLESS"}}
        self.check("CQ4", m, TV.TRUE)
        self.check("CQ4", dict(m, **{"eng:envelopeRetau": [{"form": "envelope", "status": "complete", "min": 1500,
                                                            "max": 2000}]}), TV.FALSE)
        self.check("CQ4", dict(m, **{"eng:envelopeRetau": [{"form": "envelope", "status": "unknown"}]}), TV.UNKNOWN)

    def test_cq5_positive_fixture(self):
        r = {"@id": "urn:fix:r", "eng:assetType": "benchmark-result", "eng:benchmarkResolution": "persistent",
             "eng:generatingResolution": "persistent", "eng:relations": []}
        self.check("CQ5", r, TV.TRUE)
        self.check("CQ5", dict(r, **{"eng:benchmarkResolution": "local"}), TV.FALSE)
        self.check("CQ5", {k: v for k, v in r.items() if k != "eng:benchmarkResolution"}, TV.UNKNOWN)

    def test_cq6(self):
        r = {"@id": "urn:fix:r", "eng:lifecycle": "legacy-unversioned", "eng:identityStrength": "proxy",
             "eng:integrity": "verification-failed", "eng:relations": []}
        self.check("CQ6", r, TV.TRUE)
        self.check("CQ6", dict(r, **{"eng:integrity": "institutional-host-no-checksum"}), TV.TRUE)
        self.check("CQ6", dict(r, **{"eng:integrity": "not-applicable"}), TV.FALSE)   # no distributed bytes
        self.check("CQ6", dict(r, **{"eng:integrity": "unknown"}), TV.UNKNOWN)

    def test_cq7(self):
        self.check("CQ7", model({"form": "envelope", "status": "complete", "min": 10, "max": 50}), TV.TRUE)
        self.check("CQ7", model({"form": "envelope", "status": "complete", "min": 10, "max": 25}), TV.FALSE)
        self.check("CQ7", model({"form": "envelope", "status": "partial", "min": 10, "max": 25}), TV.UNKNOWN)
        self.check("CQ7", model({"form": "envelope", "status": "partial", "min": 25, "max": 50}), TV.TRUE)
        self.check("CQ7", model({"form": "envelope", "status": "complete", "min": 10, "max": 50}, unit=None),
                   TV.UNKNOWN)
        self.check("CQ7", model({"form": "envelope", "status": "complete", "min": 10, "max": 50}, unit="RAD"),
                   TV.UNKNOWN)
        self.check("CQ7", model({"form": "envelope", "status": "incompatible"}), TV.UNKNOWN)

    def test_cq8(self):
        env = {"form": "envelope", "status": "complete", "min": 10, "max": 50}
        self.check("CQ8", model(env, evid=[0.01] * 19 + [0.05]), TV.TRUE)         # 95 % within 2 %
        self.check("CQ8", model(env, evid=[0.01] * 5 + [0.05] * 5), TV.FALSE)      # 50 %
        self.check("CQ8", model(env), TV.UNKNOWN)                                   # missing evidence
        small = {"form": "envelope", "status": "complete", "min": 10, "max": 25}
        self.check("CQ8", model(small), TV.FALSE)                                   # another clause decides


class Logic(unittest.TestCase):
    def test_negation_and_worlds(self):
        m = model({"form": "envelope", "status": "partial", "min": 10, "max": 25})
        q = {"not": QUERIES["CQ7"]["predicate"]}
        tv, tr, _ = both(q, m)
        self.assertEqual((tv, tr), (TV.UNKNOWN, TV.UNKNOWN))                        # NOT unknown = unknown
        m2 = model({"form": "envelope", "status": "complete", "min": 10, "max": 25})
        self.assertEqual(both(q, m2)[:2], (TV.TRUE, TV.TRUE))
        rec = {"@id": "urn:fix:r", "eng:assetType": "benchmark-result", "eng:relations": []}
        ex = {"exists": {"role": "generated-by", "where": {"eq": ["eng:runIdentity", "resolvable"]}}}
        self.assertEqual(evaluate(ex, rec, {}, "open")[0], TV.UNKNOWN)            # unrecorded may exist
        self.assertEqual(evaluate(ex, rec, {}, "closed")[0], TV.FALSE)            # closed world: absent is false

    def test_not_applicable_is_false(self):
        w = {"@id": "urn:fix:m", "eng:assetType": "trained-model",
             "eng:domainNamespace": "urn:dce:domain-extension:nonlinear-system-identification:0.1",
             "eng:relations": []}
        self.assertEqual(both(QUERIES["CQ7"]["predicate"], w)[:2], (TV.FALSE, TV.FALSE))


if __name__ == "__main__":
    unittest.main()
