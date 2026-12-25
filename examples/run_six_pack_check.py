"""Minimal runnable example: six-pack artifact benchmark + preflight self-check.

Run from the repository root:
    python examples/run_six_pack_check.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pangkeng import SubmissionAudit, preflight_audit, six_pack_benchmark


def main() -> int:
    results = six_pack_benchmark()

    print("SIX-PACK ARTIFACT BENCHMARK (5 artifacts + 1 pure-null control + 1 positive control)")
    print(f"{'ID':<4} {'Case':<42} {'Truth':<10} {'Verdict':<15} {'Blocked':<8} {'OK'}")
    print("-" * 98)
    for r in results:
        print(
            f"{r.key:<4} {r.label:<42} {r.kind:<10} "
            f"{r.actual_verdict:<15} {r.blocked_at:<8} {'PASS' if r.correct else 'FAIL'}"
        )

    artifacts = [r for r in results if r.kind == "artifact"]
    control = next(r for r in results if r.kind == "control")
    positive = next(r for r in results if r.kind == "signal")
    n_rejected = sum(1 for r in artifacts if r.actual_verdict != "signal")
    false_alarm = 0 if control.actual_verdict == "noise" else 1
    sensitivity = 1 if positive.actual_verdict == "signal" else 0

    print("-" * 98)
    print(f"Artifact specificity: {n_rejected}/{len(artifacts)}")
    print(f"Pure-null false alarms: {false_alarm}/1")
    print(f"Positive-control sensitivity: {sensitivity}/1")

    print("\nPRE-SUBMISSION SELF-CHECK (five checkers)")
    audit = SubmissionAudit(
        n_observations=240,
        n_cells=12,
        min_expected_cell=20.0,
        observed_values=[1, 2, 3, 4, 5, 6, 7, 8, 9],
        declared_support=(1, 9),
        pool_values={1, 3, 6},
        actual_outcomes=[1, 3, 6, 9],
        pool_frozen_before_decision=False,
        observed_statistic=0.9,
        null_statistic=lambda rng: abs(rng.gauss(0.0, 1.0)),
        n_sim=1000,
        mc_seed=42,
        decision_cutoff=17.0,
        recorded_timestamps=[12.0, 15.5, 16.9, 18.2],
        excluded_unpriced=3,
    )
    for check in preflight_audit(audit):
        status = "PASS" if check.passed else "FLAG"
        print(f"[{status}] {check.name:<16} ({check.severity}) {check.detail}")
        print(f"          -> {check.suggestion}")

    ok = n_rejected == len(artifacts) and false_alarm == 0 and sensitivity == 1
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
