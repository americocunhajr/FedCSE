"""
tests/test_adversarial.py -- deliberate mutations of synthetic v0.8 records.

Every test checks the conformance category, the status and the diagnostic
code.  The fixtures (tests/fixtures_v08.py) are separate from the canonical
scientific records, which are never modified to obtain an outcome.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from fcaprofile import conformance as C
from fcaprofile import envelope as E
from fcaprofile.logic import TV, accuracy
from fcaprofile.schema_v08 import build_schema
from fixtures_v08 import X, by_id, clone, lineage

SCHEMA = Draft202012Validator(build_schema())


def run(recs, tmp, reg, stale=None):
    findings, _ = C.run_all(recs, SCHEMA, roots=(tmp,), registry=reg, stale=stale)
    return findings


def codes(findings, status="fail"):
    return {(f["level"], f["code"]) for f in findings if f["status"] == status}


class Baseline(unittest.TestCase):
    def test_fixture_is_valid(self):
        recs, tmp, reg = lineage()
        self.assertEqual(codes(run(recs, tmp, reg)), set())


class Mutations(unittest.TestCase):
    def setUp(self):
        self.recs, self.tmp, self.reg = lineage()
        self.ix = by_id(self.recs)

    def fails(self, level, code, recs=None, stale=None):
        f = run(recs or self.recs, self.tmp, self.reg, stale)
        self.assertIn((level, code), codes(f), [x for x in f if x["status"] == "fail"])
        return f

    def test_01_missing_integrity_declaration(self):
        del self.ix[X + "model"]["eng:integrity"]
        self.fails("semantic", "integrity-missing")

    def test_02_empty_steward_name(self):
        self.ix[X + "data:a"]["eng:steward"] = [{"schema:name": "  "}]
        self.fails("semantic", "steward-empty")

    def test_03_empty_asset_identifier(self):
        self.ix[X + "env"]["@id"] = ""
        self.fails("structural", "id-empty")

    def test_04_identity_mode_contradicts_strength(self):
        self.ix[X + "data:a"]["eng:identity"]["eng:strength"] = "direct"
        self.fails("semantic", "identity-inconsistent")

    def test_05_missing_or_incompatible_context(self):
        del self.ix[X + "data:a"]["@context"]
        self.fails("structural", "context-missing")
        recs, tmp, reg = lineage()
        by_id(recs)[X + "data:b"]["@context"]["prov"] = "http://example.org/not-prov#"
        self.assertIn(("structural", "context-incompatible"), codes(run(recs, tmp, reg)))

    def test_06_reversed_interval(self):
        rep = self.ix[X + "data:a"]["eng:parameters"]["eng:reynoldsNumber"]["eng:representations"][0]
        rep["eng:min"], rep["eng:max"] = 25.0, 10.0
        self.fails("structural", "interval-reversed")

    def test_07_negative_uncertainty(self):
        self.ix[X + "data:a"]["eng:fidelityStatements"] = [{"eng:uncertainty": {"eng:type": "standard uncertainty",
                                                                               "eng:value": -0.1},
                                                            "eng:method": "m", "eng:scope": "s"}]
        self.fails("structural", "uncertainty-negative")

    def test_08_invalid_relation_source_type(self):
        self.ix[X + "data:a"]["eng:relations"].append({"eng:role": "training-data", "eng:target": X + "data:b",
                                                        "eng:resolution": "local"})
        self.fails("semantic", "role-source-type")

    def test_09_invalid_relation_target_type(self):
        self.ix[X + "train"]["eng:relations"].append({"eng:role": "training-data", "eng:target": X + "env",
                                                       "eng:resolution": "local"})
        self.fails("semantic", "role-target-type")

    def test_10_multiple_generating_runs(self):
        self.ix[X + "model"]["eng:relations"].append({"eng:role": "generated-by", "eng:target": X + "sim",
                                                       "eng:resolution": "local"})
        self.fails("semantic", "generated-by-multiple")

    def test_11_unresolved_training_data(self):
        self.ix[X + "train"]["eng:relations"].append({"eng:role": "training-data", "eng:target": X + "data:missing",
                                                       "eng:resolution": "unresolved"})
        f = run(self.recs, self.tmp, self.reg)
        self.assertIn(("referential", "training-data-unresolved"), codes(f, "incomplete"))
        env = E.inherit(self.ix[X + "model"], self.ix, self.reg)
        self.assertEqual(env["eng:status"], "partial")
        self.assertIn(("semantic", "envelope-inconsistent"), codes(f))   # stored envelope says complete

    def test_12_incompatible_units(self):
        p = self.ix[X + "data:b"]["eng:parameters"]["eng:reynoldsNumber"]
        p["eng:unit"] = "M-PER-SEC"
        env = E.inherit(self.ix[X + "model"], self.ix, self.reg)
        self.assertEqual(env["eng:parameters"]["eng:reynoldsNumber"]["eng:status"], "incompatible")
        self.assertIn("not convertible", env["eng:parameters"]["eng:reynoldsNumber"]["eng:reason"])
        self.fails("semantic", "envelope-inconsistent")

    def test_13_incompatible_quantity_definitions(self):
        p = self.ix[X + "data:b"]["eng:parameters"]["eng:reynoldsNumber"]
        p["eng:definition"] = "urn:dce:domain-extension:pde-surrogate:0.2#bulkReynoldsNumber"
        env = E.inherit(self.ix[X + "model"], self.ix, self.reg)
        self.assertEqual(env["eng:parameters"]["eng:reynoldsNumber"]["eng:status"], "incompatible")
        self.assertIn("different quantity kind or definition", env["eng:parameters"]["eng:reynoldsNumber"]["eng:reason"])

    def test_14_unsupported_applicability_assertion(self):
        m = self.ix[X + "model"]
        m["eng:applicabilityDomain"] = {"eng:band": [30.0, 45.0], "eng:evidence": [],
                                        "eng:requirement": {"threshold": 0.02, "minFraction": 0.9,
                                                            "metric": "relative L2 error"}}
        self.fails("semantic", "applicability-unsupported")
        m["eng:applicabilityDomain"]["eng:evidence"] = [X + "vrec"]       # evidence: 90 % within 2 %
        self.assertNotIn(("semantic", "applicability-unsupported"), codes(run(self.recs, self.tmp, self.reg)))
        m["eng:applicabilityDomain"]["eng:requirement"]["minFraction"] = 0.95
        self.fails("semantic", "applicability-unsupported")

    def test_15_stale_denormalized_property(self):
        # A copied property stamped with its source version goes stale when the
        # source record changes version; stale_copies finds it by comparing versions.
        from prepare_frozen_queries import stale_copies, version_of
        vrec = self.ix[X + "vrec"]
        projected = [{"@id": X + "model", "eng:denormalizedFrom": [
            {"eng:property": "eng:acc_re_30_45_rl2_0p02", "eng:source": X + "vrec",
             "eng:sourceVersion": version_of(vrec)}]}]
        self.assertEqual(stale_copies(projected, self.recs), [])
        vrec.setdefault("eng:versionLifecycle", {})["eng:version"] = "2.0.0-test"
        stale = stale_copies(projected, self.recs)
        self.assertEqual(stale, [(X + "model", "eng:acc_re_30_45_rl2_0p02")])
        self.fails("referential", "stale-denormalized", stale=stale)

    def test_16_conflicting_versions_of_one_record(self):
        other = json.loads(json.dumps(self.ix[X + "data:a"]))
        other["eng:versionLifecycle"]["eng:version"] = "2.0.0"
        self.fails("referential", "conflicting-copies", recs=self.recs + [other])

    def test_17_altered_model_checksum(self):
        self.ix[X + "model"]["eng:integrity"]["eng:checksumValue"] = "0" * 64
        self.fails("integrity", "checksum-mismatch")

    def test_18_altered_dataset_checksum(self):
        (Path(self.tmp) / "a.bin").write_bytes(b"tampered")
        self.fails("integrity", "checksum-mismatch")

    def test_19_missing_validation_evidence(self):
        tv, why, _ = accuracy([], [30.0, 45.0], 0.02, 0.9, "relative L2 error")
        self.assertEqual(tv, TV.UNKNOWN)
        self.assertIn("no validation evidence", why)

    def test_20_unverified_remote_provider_response(self):
        from federation_lineage import Registry, verify_response
        reg = Registry({"A": {"url": "http://127.0.0.1:1", "prefixes": ["urn:fca:burgers:dataset:"]}})
        ok, why = verify_response(reg, "Z", {"@id": "urn:fca:burgers:dataset:train-a"})
        self.assertFalse(ok)
        self.assertIn("not registered", why)
        ok, why = verify_response(reg, "A", {"@id": "urn:fca:burgers:model:v2"})
        self.assertFalse(ok)
        self.assertIn("not authorized", why)


class ExtrapolationIsRepresentable(unittest.TestCase):
    def test_validated_domain_beyond_the_envelope_passes(self):
        recs, tmp, reg = lineage()
        m = by_id(recs)[X + "model"]
        self.assertLess(m["eng:trainingEnvelope"]["eng:parameters"]["eng:reynoldsNumber"]["eng:max"], 51)
        v = by_id(recs)[X + "vrec"]
        v["eng:validationEvidence"]["eng:regimeEvaluations"].append(
            {"eng:parameter": "eng:reynoldsNumber", "eng:band": [55.0, 60.0], "eng:n": 10,
             "eng:sampleErrors": [0.01] * 10})
        m["eng:applicabilityDomain"] = {"eng:band": [55.0, 60.0], "eng:evidence": [X + "vrec"],
                                        "eng:requirement": {"threshold": 0.02, "minFraction": 0.9,
                                                            "metric": "relative L2 error"}}
        self.assertEqual(codes(run(recs, tmp, reg)), set())


class PeriodicEnvelope(unittest.TestCase):
    """The partial-envelope argument holds for interval parameters only.

    On a circle, adding training records can move the shortest covering arc,
    so a band inside the partial arc may lie outside the true arc.  COVERS on
    a partial periodic envelope must then be indeterminate, never a match.
    """

    def _records(self):
        reg = E.load_registry()
        ns = "urn:dce:domain-extension:pde-surrogate:0.2"
        pdefs = reg[ns]["parameters"]
        values = {"d1": ([30.0, 35.0], [0.0, 0.5, 1.0]),     # phase arc [0, 1] rad
                  "d2": ([36.0, 40.0], [3.0]),               # phase point 3 rad
                  "d3": ([41.0, 50.0], [4.0, 5.0, 6.0])}     # phase arc [4, 6] rad
        data = {k: {"@id": X + k, "eng:parameters": {
                    "eng:reynoldsNumber": E.dataset_parameter(ns, "reynoldsNumber", pdefs["reynoldsNumber"], re),
                    "eng:modeRatio": E.dataset_parameter(ns, "modeRatio", pdefs["modeRatio"], [0.1, 0.2]),
                    "eng:phase": E.dataset_parameter(ns, "phase", pdefs["phase"], ph)}}
                for k, (re, ph) in values.items()}
        run = {"@id": X + "prun", "eng:relations": [{"eng:role": "training-data", "eng:target": X + k}
                                                     for k in values]}
        model = {"@id": X + "pmodel", "eng:domainExtension": {"eng:namespace": ns},
                 "eng:relations": [{"eng:role": "generated-by", "eng:target": X + "prun"}]}
        return reg, model, run, data

    def test_periodic_partial_envelope_is_indeterminate(self):
        reg, model, run, data = self._records()
        full = E.inherit(model, {r["@id"]: r for r in [model, run, *data.values()]}, reg)
        part = E.inherit(model, {r["@id"]: r for r in [model, run, data["d1"], data["d2"]]}, reg)
        self.assertEqual((full["eng:status"], part["eng:status"]), ("complete", "partial"))
        ph_full, ph_part = full["eng:parameters"]["eng:phase"], part["eng:parameters"]["eng:phase"]
        # nesting fails: the partial arc [0, 3] is not inside the true arc, which runs from 3 through 2 pi to 1
        self.assertAlmostEqual(ph_part["eng:arcStart"], 0.0)
        self.assertAlmostEqual(ph_part["eng:arcLength"], 3.0)
        self.assertFalse(E._arc_contains(ph_full["eng:arcStart"], ph_full["eng:arcLength"], ph_full["eng:period"],
                                         ph_part["eng:arcStart"], ph_part["eng:arcStart"] + ph_part["eng:arcLength"]))
        band = (1.5, 2.5)                                   # inside the partial arc, outside the true arc
        self.assertEqual(E.covers(ph_full, band)[0], TV.FALSE)
        tv, why = E.covers(ph_part, band)
        self.assertEqual(tv, TV.UNKNOWN)
        self.assertIn("periodic", why)
        self.assertEqual(E.covers(ph_part, (0.2, 0.8))[0], TV.UNKNOWN)   # conservative even where true arc covers
        self.assertEqual(E.covers(ph_full, (0.2, 0.8))[0], TV.TRUE)
        # the interval parameter of the same records keeps the nesting property
        re_full, re_part = full["eng:parameters"]["eng:reynoldsNumber"], part["eng:parameters"]["eng:reynoldsNumber"]
        self.assertTrue(re_full["eng:min"] <= re_part["eng:min"] and re_part["eng:max"] <= re_full["eng:max"])
        self.assertEqual(E.covers(re_part, (32.0, 38.0))[0], TV.TRUE)
        self.assertEqual(E.covers(re_full, (32.0, 38.0))[0], TV.TRUE)
        self.assertEqual(E.covers(re_part, (32.0, 45.0))[0], TV.UNKNOWN)
        self.assertEqual(E.covers(re_full, (32.0, 45.0))[0], TV.TRUE)


if __name__ == "__main__":
    unittest.main()
