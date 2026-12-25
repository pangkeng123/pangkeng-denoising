"""Unit tests for the four-gate framework. Standard library only."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pangkeng import (
    SubmissionAudit,
    bh_adjust,
    cramers_v,
    mechanism_null_check,
    preflight_audit,
    run_four_gates,
    six_pack_benchmark,
    split_replicate,
)


class TestGates(unittest.TestCase):
    def test_bh_adjust_monotone_and_q_control(self):
        pvals = [0.001, 0.02, 0.04, 0.2, 0.6, 0.9]
        rejected, q = bh_adjust(pvals, alpha=0.05)
        self.assertEqual(len(rejected), len(pvals))
        self.assertTrue(all(q[i] <= q[i + 1] for i in range(len(q) - 1)))
        self.assertEqual(rejected, [True, False, False, False, False, False])

    def test_bh_all_null_gives_no_rejection(self):
        pvals = [0.07, 0.11, 0.22, 0.35, 0.41, 0.58]
        rejected, _ = bh_adjust(pvals, alpha=0.05)
        self.assertFalse(any(rejected))

    def test_cramers_v_known_table(self):
        v, chi2, n = cramers_v([[30, 10], [10, 30]])
        self.assertEqual(n, 80)
        self.assertAlmostEqual(chi2, 20.0, places=6)
        self.assertAlmostEqual(v, 0.5, places=6)

    def test_g2_blind_to_systematic_misspecification(self):
        # Identical bias in both halves passes G2 by construction.
        split = split_replicate(3.6, 0.00016, 3.6, 0.00016)
        self.assertTrue(split.replicated)

    def test_g4_catches_variance_misspecification(self):
        # Correct null is N(0, 2); observed 1.8 is not extreme under it.
        res = mechanism_null_check(
            observed=1.8,
            null_statistic=lambda rng: abs(rng.gauss(0.0, 2.0)),
            n_sim=2000,
            seed=7,
        )
        self.assertFalse(res.passed)
        self.assertGreater(res.p_value, 0.05)

    def test_no_mechanism_never_yields_signal(self):
        report = run_four_gates(
            pvals=[0.0001] + [0.3] * 19,
            split=split_replicate(3.0, 0.001, 3.0, 0.001),
            effect_size=0.35,
            effect_threshold=0.20,
            mechanism=None,
        )
        self.assertEqual(report.verdict, "indeterminate")

    def test_six_pack_benchmark(self):
        results = six_pack_benchmark(n_sim=2000)
        artifacts = [r for r in results if r.kind == "artifact"]
        control = next(r for r in results if r.kind == "control")
        positive = next(r for r in results if r.kind == "signal")
        self.assertEqual(len(artifacts), 5)
        self.assertTrue(all(r.actual_verdict != "signal" for r in artifacts))
        self.assertEqual(control.actual_verdict, "noise")
        self.assertEqual(positive.actual_verdict, "signal")

    def test_preflight_blocks_post_hoc_pool_and_time_mismatch(self):
        audit = SubmissionAudit(
            n_observations=240,
            n_cells=12,
            observed_values=[1, 2, 3],
            declared_support=(1, 9),
            pool_values={1, 3, 6},
            actual_outcomes=[1, 3, 9],
            pool_frozen_before_decision=False,
            observed_statistic=0.9,
            null_statistic=lambda rng: abs(rng.gauss(0.0, 1.0)),
            n_sim=1000,
            mc_seed=11,
            decision_cutoff=17.0,
            recorded_timestamps=[12.0, 16.9, 18.2],
        )
        checks = {c.name: c for c in preflight_audit(audit)}
        self.assertFalse(checks["C3_pool_range"].passed)
        self.assertFalse(checks["C4_null_shape"].passed)
        self.assertFalse(checks["C5_time_window"].passed)


if __name__ == "__main__":
    unittest.main()
