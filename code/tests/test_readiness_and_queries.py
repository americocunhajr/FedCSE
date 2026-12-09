"""
tests/test_readiness_and_queries.py -- readiness, mandatory fields and query semantics.

  * witness rule for SOME on sampled ranges (band strictly between extrema);
  * every canonical record carries the mandatory governance fields of Table 4;
  * readiness judgments stored in records agree with their controlled fields.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : November 2026
"""
import unittest
from pathlib import Path

from fcaprofile import records as R
from fcaprofile.logic import TV, Interval, overlaps, within

ROOT = Path(__file__).resolve().parents[1]


class WitnessRule(unittest.TestCase):
    rng = (Interval(997.76, 1000.67), "range")

    def test_extremum_inside_band_is_a_witness(self):
        self.assertEqual(overlaps(self.rng, Interval(1000, 1100)), TV.TRUE)

    def test_band_strictly_between_extrema_is_indeterminate(self):
        self.assertEqual(overlaps(self.rng, Interval(998.5, 999.5)), TV.UNKNOWN)

    def test_disjoint_band_is_a_non_match(self):
        self.assertEqual(overlaps(self.rng, Interval(1001, 1100)), TV.FALSE)

    def test_all_values_reading_fails_on_partial_range(self):
        self.assertEqual(within(self.rng, Interval(1000, 1100)), TV.FALSE)

    def test_uncertain_partial_overlap_stays_indeterminate(self):
        self.assertEqual(overlaps((Interval(950, 1050), "uncertain"), Interval(1000, 1100)),
                         TV.UNKNOWN)


class MandatoryFields(unittest.TestCase):
    def setUp(self):
        self.records = R.load_records(ROOT / "outputs/step05/canonical_records")

    def test_every_record_has_table4_mandatory_fields(self):
        for rec in self.records:
            for key in ("eng:identity", "eng:steward", "eng:versionLifecycle", "eng:accessAndTerms"):
                self.assertIn(key, rec, f"{rec['@id']} lacks {key}")
            self.assertNotEqual(rec["eng:accessAndTerms"]["eng:termsStatus"], "unknown")
            self.assertNotIn("unknown", str(rec["eng:versionLifecycle"]["eng:status"]))

    def test_readiness_judgments_match_controlled_fields(self):
        from readiness_from_records import consistency_issues
        self.assertEqual(consistency_issues(self.records), [])


if __name__ == "__main__":
    unittest.main()


class QuerySemantics(unittest.TestCase):
    """Indeterminate must mean missing evidence, never an adapter gap."""

    @classmethod
    def setUpClass(cls):
        import json
        cls.results = {(r["world"], r["query"]): r for r in json.loads(
            (ROOT / "outputs/step06/query_results.json").read_text())["results"]}

    def outcome(self, query, rid, world="open"):
        return next(o["outcome"] for o in self.results[(world, query)]["outcomes"] if o["id"] == rid)

    def test_local_lineage_is_known_evidence(self):
        # CQ5: the open result's links are recorded as local, so it is not persistent.
        self.assertEqual(self.outcome("CQ5", "urn:fca:wh:benchmark-result"), "non-match")

    def test_quantity_of_another_domain_is_a_non_match(self):
        # CQ4: Re_tau does not apply to the W-H circuit model.
        self.assertEqual(self.outcome("CQ4", "urn:fca:wh:trained-model"), "non-match")

    def test_no_distributed_bytes_is_a_non_match(self):
        self.assertEqual(self.outcome("CQ6", "urn:fca:wh:benchmark-result:published"), "non-match")

    def test_unknown_integrity_stays_indeterminate(self):
        self.assertEqual(self.outcome("CQ6", "urn:fca:realvibrations:rv-000145"), "indeterminate")

    def test_experimental_dataset_is_not_simulation_evidence(self):
        self.assertEqual(self.outcome("CQ2", "urn:fca:wh:dataset"), "non-match")


class ConditionalRules(unittest.TestCase):
    def test_dataset_without_evidence_is_rejected(self):
        rec = next(r for r in R.load_records(ROOT / "outputs/step05/canonical_records")
                   if r["@id"] == "urn:fca:wh:dataset")
        rec = dict(rec)
        rec.pop("eng:evidence")
        self.assertTrue(any("without run-identity" in i for i in R.validate_records([rec])))

    def test_field_monitoring_cannot_be_repeatable(self):
        from fcaprofile import vocabulary as V
        with self.assertRaises(ValueError):
            R.set_evidence({}, "asserted", "repeatable", kind="field-monitoring")
        self.assertIn("reprocessable", V.EVIDENCE_KINDS["field-monitoring"])


class Federation(unittest.TestCase):
    def test_two_providers_reproduce_central_outcomes(self):
        from federation_check import federate
        self.assertTrue(federate()[1])

    def test_a_faulty_adapter_is_detected(self):
        from federation_check import adapter_b, federate

        def drops_integrity(doc):
            out = adapter_b(doc)
            out.pop("_eng_integrity", None)
            return out
        self.assertFalse(federate(adapt_b=drops_integrity)[1])
