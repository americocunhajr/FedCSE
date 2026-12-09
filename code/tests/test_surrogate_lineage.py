"""
tests/test_surrogate_lineage.py -- the Burgers simulation-to-surrogate lineage.

  * rule V1: a surrogate's validity domain equals the hull of its training
    records, and a declared domain wider than that hull is rejected;
  * the COVERS predicate and its OPTIMADE filter pair agree on every kind;
  * CQ7 matches the revised surrogate only;
  * the lineage uses the canonical roles, including derived-from,
    revision-of and validation-target (rewritten from "validates" by I3);
  * the validation records show the error growing outside the envelope.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""
import copy
import json
import unittest
from pathlib import Path

from fcaprofile import records as R
from fcaprofile.logic import TV, Interval, covers
from step06_three_valued_query import PROP, run_filter, translate
import math
from fcaprofile import envelope as E
from surrogate_lineage import P

ROOT = Path(__file__).resolve().parents[1]


def canonical():
    return R.load_records(ROOT / "outputs/step05/canonical_records")


class EnvelopeInheritance(unittest.TestCase):
    def setUp(self):
        self.recs = canonical()
        self.index = {r["@id"]: r for r in self.recs}
        self.reg = E.load_registry()

    def test_envelope_is_the_bounding_box_of_training_records(self):
        for tag, splits in (("v1", ("train-a",)), ("v2", ("train-a", "train-b"))):
            model = self.index[P + f"model:{tag}"]
            reps = [self.index[P + f"dataset:{s}"]["eng:parameters"]["eng:reynoldsNumber"]
                    ["eng:representations"][0] for s in splits]
            got = model["eng:trainingEnvelope"]["eng:parameters"]["eng:reynoldsNumber"]
            self.assertEqual(got["eng:min"], min(r["eng:min"] for r in reps))
            self.assertEqual(got["eng:max"], max(r["eng:max"] for r in reps))
            self.assertEqual(model["eng:trainingEnvelope"], E.inherit(model, self.index, self.reg))
            self.assertEqual(model["eng:trainingEnvelope"]["eng:status"], "complete")
            self.assertIn("does not establish", model["eng:trainingEnvelope"]["eng:interpretation"])
            self.assertNotIn("eng:validityDomain", model)

    def test_unresolved_training_relation_is_not_complete(self):
        """Regression: an unresolved training-data relation in the run of v2."""
        recs = copy.deepcopy(self.recs)
        index = {r["@id"]: r for r in recs}
        index[P + "run:training-v2"]["eng:relations"].append(
            {"eng:role": "training-data", "eng:target": P + "dataset:train-c", "eng:resolution": "unresolved"})
        env = E.inherit(index[P + "model:v2"], index, self.reg)
        self.assertEqual(env["eng:status"], "partial")
        self.assertEqual(env["eng:unresolved"], [P + "dataset:train-c"])
        self.assertEqual(env["eng:parameters"]["eng:reynoldsNumber"]["eng:status"], "partial")

    def test_silent_training_data_gives_unknown_parameter(self):
        recs = copy.deepcopy(self.recs)
        index = {r["@id"]: r for r in recs}
        index[P + "dataset:train-b"]["eng:parameters"].pop("eng:reynoldsNumber")
        env = E.inherit(index[P + "model:v2"], index, self.reg)
        self.assertEqual(env["eng:parameters"]["eng:reynoldsNumber"]["eng:status"], "unknown")

    def test_no_usable_training_evidence_gives_unknown_envelope(self):
        recs = copy.deepcopy(self.recs)
        index = {r["@id"]: r for r in recs if not r["@id"].startswith(P + "dataset:train")}
        self.assertEqual(E.inherit(index[P + "model:v1"], index, self.reg)["eng:status"], "unknown")

    def test_units_are_normalized_and_periodic_parameters_use_arcs(self):
        recs = copy.deepcopy(self.recs)
        index = {r["@id"]: r for r in recs}
        ph = index[P + "dataset:train-b"]["eng:parameters"]["eng:phase"]
        rep = ph["eng:representations"][0]
        ph["eng:unit"] = "DEG"
        rep["eng:arcStart"], rep["eng:arcLength"] = (rep["eng:arcStart"] * 180 / math.pi,
                                                     rep["eng:arcLength"] * 180 / math.pi)
        a = E.inherit(index[P + "model:v2"], index, self.reg)["eng:parameters"]["eng:phase"]
        b = self.index[P + "model:v2"]["eng:trainingEnvelope"]["eng:parameters"]["eng:phase"]
        self.assertAlmostEqual(a["eng:arcLength"], b["eng:arcLength"], places=9)
        self.assertEqual(a["eng:kind"], "periodic")


class CoversPredicate(unittest.TestCase):
    band = Interval(30, 45)
    cases = {(Interval(10, 50), "range"): TV.TRUE, (Interval(10, 40), "range"): TV.FALSE,
             (Interval(10, 25), "range"): TV.FALSE, (Interval(10, 50), "uncertain"): TV.UNKNOWN,
             (Interval(10, 25), "uncertain"): TV.FALSE, None: TV.UNKNOWN}

    def test_truth_table(self):
        for support, expected in self.cases.items():
            self.assertEqual(covers(support, self.band), expected, support)

    def test_filter_pair_reproduces_the_truth_table(self):
        PROP["eng:x"] = "_eng_x"
        d, p = translate({"covers": ["eng:x", [30, 45]]}, "open")
        for support, expected in self.cases.items():
            flat = {} if support is None else {"_eng_x_min": support[0].lo,
                                               "_eng_x_max": support[0].hi,
                                               "_eng_x_kind": support[1]}
            got = TV.TRUE if run_filter(d, flat) else TV.UNKNOWN if run_filter(p, flat) else TV.FALSE
            self.assertEqual(got, expected, support)


class LineageAndQuery(unittest.TestCase):
    def setUp(self):
        self.recs = [r for r in canonical() if r["@id"].startswith(P)]
        self.index = {r["@id"]: r for r in self.recs}

    def test_cq8_matches_neither_surrogate(self):
        results = json.loads((ROOT / "outputs/step06/query_results.json").read_text())["results"]
        cq8 = next(r for r in results if r["query"] == "CQ8" and r["world"] == "open")
        self.assertEqual([o["id"] for o in cq8["outcomes"] if o["outcome"] != "non-match"], [])
        v2 = next(o for o in cq8["outcomes"] if o["id"] == P + "model:v2")
        self.assertTrue(any("fraction within 0.02" in w for w in v2["reasons"]))

    def test_cq7_matches_the_revised_surrogate_only(self):
        results = json.loads((ROOT / "outputs/step06/query_results.json").read_text())["results"]
        cq7 = next(r for r in results if r["query"] == "CQ7" and r["world"] == "open")
        matches = [o["id"] for o in cq7["outcomes"] if o["outcome"] == "match"]
        self.assertEqual(matches, [P + "model:v2"])
        self.assertEqual(cq7["counts"]["indeterminate"], 0)

    def test_roles(self):
        roles = {e["eng:role"] for r in self.recs for e in r["eng:relations"]}
        self.assertEqual(roles, {"generated-by", "input", "training-data", "execution-environment",
                                 "validation-target", "derived-from", "revision-of"})
        for tag in ("v1", "v2"):
            run = self.index[P + f"run:validation-{tag}"]
            self.assertIn({"eng:role": "validation-target", "eng:target": P + f"model:{tag}",
                           "eng:resolution": "local"}, run["eng:relations"])
            vrec = self.index[P + f"validation-record:{tag}"]
            self.assertNotIn("validates", {e["eng:role"] for e in vrec["eng:relations"]})
        self.assertIn(P + "model:v1", [e["eng:target"] for e in self.index[P + "model:v2"]["eng:relations"]
                                       if e["eng:role"] == "revision-of"])

    def test_error_grows_outside_the_envelope(self):
        for tag in ("v1", "v2"):
            res = self.index[P + f"validation-record:{tag}"]["eng:validationEvidence"]["eng:summaries"]
            self.assertGreater(res["eng:outsideTrainingEnvelope"]["ci95"][0], 5 * res["eng:insideTrainingEnvelope"]["ci95"][1])

    def test_validation_evidence_is_complete(self):
        for tag in ("v1", "v2"):
            ev = self.index[P + f"validation-record:{tag}"]["eng:validationEvidence"]
            for key in ("eng:intendedTask", "eng:model", "eng:evaluationRun", "eng:reference", "eng:metric",
                        "eng:evaluatedConditions", "eng:regimeEvaluations", "eng:acceptance",
                        "eng:uncertaintyScope", "eng:guarantee", "eng:limitations"):
                self.assertIn(key, ev)
            g = ev["eng:regimeEvaluations"][0]
            self.assertEqual(len(g["eng:sampleIds"]), g["eng:n"])
            self.assertEqual(len(g["eng:sampleErrors"]), g["eng:n"])
            self.assertIn("illustrative", ev["eng:acceptance"]["eng:status"])


class DenormalizationVersions(unittest.TestCase):
    def test_copy_goes_stale_when_its_source_changes(self):
        from prepare_frozen_queries import project_records, stale_copies
        recs = canonical()
        projected, _ = project_records(recs)
        self.assertEqual(stale_copies(projected, recs), [])
        changed = copy.deepcopy(recs)
        run = next(r for r in changed if r["@id"] == "urn:fca:wh:run:evaluation")
        run["eng:versionLifecycle"]["eng:version"] = "1.0.1"
        self.assertIn(("urn:fca:wh:benchmark-result", "eng:benchmarkResolution"),
                      stale_copies(projected, changed))


if __name__ == "__main__":
    unittest.main()
