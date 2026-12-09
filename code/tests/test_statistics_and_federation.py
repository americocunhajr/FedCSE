"""
tests/test_statistics_and_federation.py -- JHTDB integrated autocorrelation
time (including series without a non-positive lag), and the three-provider
lineage federation with its failure scenarios.

Programmer : Americo Cunha Jr
Affiliation: LNCC / UERJ, Brazil
Date       : December 2026
"""
import unittest

import numpy as np

from governance import integrated_autocorrelation_time, retau_mean_statement


class AutocorrelationTime(unittest.TestCase):
    def test_ar1_matches_theory(self):
        rng = np.random.default_rng(3)
        phi, n = 0.8, 200_000
        x = np.empty(n)
        x[0] = 0.0
        e = rng.standard_normal(n)
        for i in range(1, n):
            x[i] = phi * x[i - 1] + e[i]
        tau, lag, ok = integrated_autocorrelation_time(x)
        self.assertTrue(ok)
        self.assertAlmostEqual(tau, (1 + phi) / (1 - phi), delta=0.5)   # 9

    def test_no_nonpositive_lag_is_flagged_not_one(self):
        x = np.linspace(0.0, 1.0, 50) ** 3                              # monotone: no crossing within the biased acf?
        tau, lag, ok = integrated_autocorrelation_time(np.exp(np.linspace(0, 1, 5)))
        self.assertGreater(tau, 1.0 - 1e-12)
        # A series whose autocorrelation stays positive at every lag:
        y = np.array([0.0, 1.0, 2.0, 3.0, 100.0])
        acf_positive = np.correlate(y - y.mean(), y - y.mean(), "full")[len(y) - 1:]
        if (acf_positive[1:] > 0).all():
            tau, lag, ok = integrated_autocorrelation_time(y)
            self.assertFalse(ok)
            self.assertEqual(lag, len(y))
            self.assertGreater(tau, 1.0)

    def test_constant_series_is_rejected(self):
        with self.assertRaises(ValueError):
            integrated_autocorrelation_time(np.ones(10))

    def test_statement_reports_estimand_and_convergence(self):
        rng = np.random.default_rng(1)
        st = retau_mean_statement(1000 + rng.standard_normal(400))
        for key in ("eng:estimand", "eng:sampleVariance", "eng:integratedAutocorrelationTime", "eng:truncationLag",
                    "eng:converged", "eng:effectiveSampleSize", "eng:limitations"):
            self.assertIn(key, st)
        self.assertGreater(st["eng:uncertainty"]["eng:value"], 0)


class LineageFederation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pathlib import Path
        from fcaprofile import records as R
        from federation_lineage import P
        root = Path(__file__).resolve().parents[1]
        cls.records = [r for r in R.load_records(root / "outputs/step05/canonical_records") if r["@id"].startswith(P)]

    def test_all_scenarios(self):
        from federation_lineage import EXPECTED, run_scenario
        for s in EXPECTED:
            res = run_scenario(self.records, s)
            self.assertTrue(res["passed"], (s, res["got"], [d["code"] for d in res["diagnostics"]]))

    def test_decision_needs_three_providers(self):
        from federation_lineage import P, run_scenario
        res = run_scenario(self.records, "all-available")
        self.assertEqual(res["details"][P + "model:v2"]["providersUsed"], ["A", "B", "C"])

    def test_incomplete_search_is_not_an_empty_complete_search(self):
        from federation_lineage import run_scenario
        res = run_scenario(self.records, "profile-version")
        self.assertFalse(res["got"][4])
        self.assertIn("unsupported-profile-version", {d["code"] for d in res["diagnostics"]})


if __name__ == "__main__":
    unittest.main()


class RoCrateExport(unittest.TestCase):
    """The RO-Crate export agrees with the records, and the check detects tampering."""

    @classmethod
    def setUpClass(cls):
        import export_rocrate as X
        from fcaprofile import records as R
        cls.X, cls.R = X, R
        cls.records = R.load_records(X.ROOT / "outputs/step05/canonical_records")
        X.build(cls.records)

    def test_export_consistent(self):
        rep = self.X.check(self.records)
        self.assertTrue(rep["passed"], rep["problems"])
        self.assertEqual(rep["createActions"], 2)

    def test_tampered_training_data_detected(self):
        import json
        path = self.X.OUT / "ro-crate-metadata.json"
        original = path.read_text()
        try:
            meta = json.loads(original)
            for g in meta["@graph"]:
                if g["@id"] == "#run-training-v2":
                    g["eng:trainingData"] = g["eng:trainingData"][:1]
            path.write_text(json.dumps(meta))
            rep = self.X.check(self.records)
            self.assertIn("training data differ from the canonical records", rep["problems"])
        finally:
            path.write_text(original)

    def test_tampered_file_detected(self):
        f = self.X.OUT / "data/test.npz"
        original = f.read_bytes()
        try:
            f.write_bytes(original + b"\0")
            rep = self.X.check(self.records)
            self.assertIn("digest mismatch data/test.npz", rep["problems"])
        finally:
            f.write_bytes(original)
