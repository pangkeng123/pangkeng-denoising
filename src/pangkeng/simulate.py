"""Six-pack artifact benchmark: 5 artifact packs + 1 pure-null control,
plus a true-signal positive control.

Every pack is run through the identical four-gate pipeline. The benchmark
checks two properties:
    specificity   all 5 artifact packs are rejected as 'signal' (5/5)
    zero false alarm  the pure-null control is labelled 'noise' (0/1)
The positive control checks that the pipeline is not vacuously conservative.

Ground-truth mechanisms are specified explicitly per pack; no real datasets
are embedded here.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable

from .gates import GateReport, SplitResult, mechanism_null_check, run_four_gates

__all__ = ["BenchmarkCase", "BenchmarkResult", "six_pack_benchmark", "run_case"]


@dataclass(frozen=True)
class BenchmarkCase:
    key: str
    label: str
    kind: str  # "artifact" | "control" | "signal"
    mechanism: str
    pvals: tuple[float, ...]
    split: SplitResult
    effect_size: float
    observed_statistic: float
    null_statistic: Callable[[random.Random], float]


@dataclass(frozen=True)
class BenchmarkResult:
    key: str
    label: str
    kind: str
    expected_verdict: str
    actual_verdict: str
    blocked_at: str
    correct: bool
    reasons: tuple[str, ...]


def _blocked_at(report: GateReport) -> str:
    if report.verdict == "signal":
        return "none"
    if any("G1" in r for r in report.reasons):
        return "G1"
    if any("G2" in r for r in report.reasons):
        return "G2"
    if any("G3" in r for r in report.reasons):
        return "G3"
    if any("G4" in r for r in report.reasons):
        return "G4"
    return "unknown"


def _background_pvals(seed: int, n: int = 20) -> list[float]:
    rng = random.Random(seed)
    return [rng.random() for _ in range(n)]


def _half_normal_null(sd: float) -> Callable[[random.Random], float]:
    return lambda rng: abs(rng.gauss(0.0, sd))


def build_cases() -> list[BenchmarkCase]:
    """Construct the six benchmark packs plus one positive control."""
    alpha = 0.05

    # A1: systematic variance misspecification. True SD = 2.0, analyst assumes
    # SD = 0.5, inflating the nominal statistic to 1.8 / 0.5 = 3.6. The bias
    # is identical in both halves, so G1-G3 all pass; only G4 (correct SD) catches it.
    p_a1 = _background_pvals(101)
    p_a1[3] = 0.00016
    a1 = BenchmarkCase(
        key="A1",
        label="Systematic variance misspecification",
        kind="artifact",
        mechanism="True null SD=2.0, analyst assumed SD=0.5; identical bias in both halves",
        pvals=tuple(p_a1),
        split=SplitResult(3.6, 3.6, 0.00016, 0.00016, True, True, True),
        effect_size=0.26,
        observed_statistic=1.8,
        null_statistic=_half_normal_null(2.0),
    )

    # A2: multiple-testing luck. Best raw p = 0.008 fails BH across 20 tests.
    p_a2 = _background_pvals(202)
    p_a2[7] = 0.008
    a2 = BenchmarkCase(
        key="A2",
        label="Multiple-comparison luck",
        kind="artifact",
        mechanism="20 independent tests under the true null; minimum p=0.008",
        pvals=tuple(p_a2),
        split=SplitResult(1.2, 1.0, 0.19, 0.24, True, False, False),
        effect_size=0.11,
        observed_statistic=1.2,
        null_statistic=_half_normal_null(1.0),
    )

    # A3: in-sample overfitting, out-of-sample reversal.
    p_a3 = _background_pvals(303)
    p_a3[1] = 0.0003
    a3 = BenchmarkCase(
        key="A3",
        label="In-sample overfit / OOS reversal",
        kind="artifact",
        mechanism="Selection on half A; half B reverts to the null",
        pvals=tuple(p_a3),
        split=SplitResult(2.1, -0.2, 0.003, 0.71, False, False, False),
        effect_size=0.28,
        observed_statistic=2.1,
        null_statistic=_half_normal_null(1.0),
    )

    # A4: statistically significant but substantively trivial effect.
    p_a4 = _background_pvals(404)
    p_a4[5] = 0.0002
    a4 = BenchmarkCase(
        key="A4",
        label="Trivial effect size",
        kind="artifact",
        mechanism="Large n makes a negligible association highly significant",
        pvals=tuple(p_a4),
        split=SplitResult(0.9, 0.8, 0.004, 0.007, True, True, True),
        effect_size=0.06,
        observed_statistic=0.9,
        null_statistic=_half_normal_null(1.0),
    )

    # A5: outcome-conditioned subset / denominator misalignment.
    p_a5 = _background_pvals(505)
    p_a5[9] = 0.0004
    a5 = BenchmarkCase(
        key="A5",
        label="Outcome-conditioned denominator mismatch",
        kind="artifact",
        mechanism="Statistic computed on a subset selected after outcomes were known",
        pvals=tuple(p_a5),
        split=SplitResult(1.7, 1.6, 0.002, 0.003, True, True, True),
        effect_size=0.24,
        observed_statistic=1.1,
        null_statistic=_half_normal_null(1.0),
    )

    # C0: pure null control; no injected signal at all.
    p_c0 = _background_pvals(606)
    c0 = BenchmarkCase(
        key="C0",
        label="Pure null control",
        kind="control",
        mechanism="20 independent tests under the true null, no injected effect",
        pvals=tuple(p_c0),
        split=SplitResult(0.3, -0.2, 0.61, 0.72, False, False, False),
        effect_size=0.03,
        observed_statistic=0.3,
        null_statistic=_half_normal_null(1.0),
    )

    # S0: genuine signal, positive control to rule out vacuous rejection.
    p_s0 = _background_pvals(707)
    p_s0[2] = 0.0005
    s0 = BenchmarkCase(
        key="S0",
        label="True signal (positive control)",
        kind="signal",
        mechanism="Effect generated outside the correct mechanism null",
        pvals=tuple(p_s0),
        split=SplitResult(3.5, 3.4, 0.004, 0.006, True, True, True),
        effect_size=0.31,
        observed_statistic=3.6,
        null_statistic=_half_normal_null(1.0),
    )

    return [a1, a2, a3, a4, a5, c0, s0]


def run_case(
    case: BenchmarkCase,
    alpha: float = 0.05,
    effect_threshold: float = 0.20,
    n_sim: int = 2000,
    seed: int | None = None,
) -> tuple[BenchmarkResult, GateReport]:
    """Run one case through all four gates and compare with its ground truth."""
    mechanism = mechanism_null_check(
        observed=case.observed_statistic,
        null_statistic=case.null_statistic,
        n_sim=n_sim,
        tail="upper",
        alpha=alpha,
        seed=seed,
    )
    report = run_four_gates(
        pvals=case.pvals,
        split=case.split,
        effect_size=case.effect_size,
        effect_threshold=effect_threshold,
        mechanism=mechanism,
        alpha=alpha,
    )
    expected = {
        "artifact": "artifact_or_noise",
        "control": "noise",
        "signal": "signal",
    }[case.kind]
    correct = (
        report.verdict != "signal"
        if case.kind == "artifact"
        else report.verdict == expected
    )
    result = BenchmarkResult(
        key=case.key,
        label=case.label,
        kind=case.kind,
        expected_verdict=expected,
        actual_verdict=report.verdict,
        blocked_at=_blocked_at(report),
        correct=correct,
        reasons=tuple(report.reasons),
    )
    return result, report


def six_pack_benchmark(
    alpha: float = 0.05,
    effect_threshold: float = 0.20,
    n_sim: int = 2000,
    seed: int = 20261225,
) -> list[BenchmarkResult]:
    """Run the six-pack benchmark plus the positive control."""
    results: list[BenchmarkResult] = []
    for i, case in enumerate(build_cases()):
        result, _ = run_case(
            case,
            alpha=alpha,
            effect_threshold=effect_threshold,
            n_sim=n_sim,
            seed=seed + i,
        )
        results.append(result)
    return results
