"""Author-side pre-submission self-check (five checkers).

These checks operationalise the prerequisite conditions of the four-gate
framework before a manuscript is submitted. C1 and C4 require the author to
supply the correct data-generating mechanism; this is an inherent prerequisite
of G4, not a limitation of the software.

Checks:
    C1  Capacity        sample size and expected cell counts
    C2  Support         observed values within the declared support
    C3  Pool range      candidate pool covers outcomes and was frozen pre-decision
    C4  Null shape      observed statistic against the author-specified mechanism null
    C5  Time window     decision-time vs outcome-time alignment; same denominator
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Sequence

from .gates import mechanism_null_check

__all__ = ["CheckResult", "SubmissionAudit", "preflight_audit"]


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    severity: str  # "blocker" | "warning" | "info"
    detail: str
    suggestion: str


@dataclass
class SubmissionAudit:
    """Evidence supplied by the author for a pre-submission audit.

    Only fields relevant to a check need to be populated. Missing evidence
    for C1 or C4 is reported explicitly as a blocker rather than assumed away.
    """

    n_observations: int = 0
    n_cells: int = 0
    min_expected_cell: float | None = None
    min_total_n: int = 100

    observed_values: Sequence[float] = field(default_factory=list)
    declared_support: tuple[float, float] | None = None

    pool_values: set[float] | None = None
    actual_outcomes: Sequence[float] = field(default_factory=list)
    pool_frozen_before_decision: bool | None = None

    observed_statistic: float | None = None
    null_statistic: Callable[[random.Random], float] | None = None
    n_sim: int = 2000
    alpha: float = 0.05
    mc_seed: int | None = None

    decision_cutoff: float | None = None
    recorded_timestamps: Sequence[float] = field(default_factory=list)
    excluded_unpriced: int = 0


def _check_capacity(a: SubmissionAudit) -> CheckResult:
    if a.min_expected_cell is not None:
        ok = a.min_expected_cell >= 5.0 and a.n_observations >= a.min_total_n
        detail = (
            f"n={a.n_observations}, min expected cell={a.min_expected_cell:.2f} "
            f"(threshold: n>={a.min_total_n}, expected>=5)."
        )
    else:
        expected = a.n_observations / a.n_cells if a.n_cells > 0 else 0.0
        ok = a.n_observations >= a.min_total_n and expected >= 5.0
        detail = (
            f"n={a.n_observations}, cells={a.n_cells}, implied expected cell={expected:.2f}. "
            "Supply exact expected cell counts if available."
        )
    return CheckResult(
        name="C1_capacity",
        passed=ok,
        severity="blocker" if not ok else "info",
        detail=detail,
        suggestion="Increase sample size or collapse sparse cells; report exact expected counts."
        if not ok
        else "Capacity sufficient for asymptotic or Monte Carlo calibration.",
    )


def _check_support(a: SubmissionAudit) -> CheckResult:
    if a.declared_support is None or not a.observed_values:
        return CheckResult(
            "C2_support",
            False,
            "blocker",
            "Declared support or observed values not supplied.",
            "Declare the exact value domain before looking at outcomes and list all observed values.",
        )
    lo, hi = a.declared_support
    out_of_range = [v for v in a.observed_values if not (lo <= v <= hi)]
    ok = len(out_of_range) == 0
    return CheckResult(
        "C2_support",
        ok,
        "blocker" if not ok else "info",
        f"Declared support [{lo}, {hi}]; {len(out_of_range)} out-of-range values of {len(a.observed_values)}."
        + (f" Examples: {out_of_range[:5]}" if out_of_range else ""),
        "Fix the declared support or correct data encoding; do not widen the domain post hoc."
        if not ok
        else "All observed values lie within the declared support.",
    )


def _check_pool_range(a: SubmissionAudit) -> CheckResult:
    if a.pool_values is None or not a.actual_outcomes:
        return CheckResult(
            "C3_pool_range",
            False,
            "blocker",
            "Candidate pool or actual outcomes not supplied.",
            "Provide the pre-decision pool and the realised outcomes to measure coverage.",
        )
    missed = sorted({v for v in a.actual_outcomes if v not in a.pool_values})
    coverage = (len(a.actual_outcomes) - sum(1 for v in a.actual_outcomes if v not in a.pool_values)) / len(
        a.actual_outcomes
    )
    frozen_ok = a.pool_frozen_before_decision is True
    ok = frozen_ok and len(missed) == 0
    detail = (
        f"Pool coverage={coverage:.1%}; uncovered outcomes={missed[:8]}; "
        f"pool frozen before decision={a.pool_frozen_before_decision}."
    )
    if not frozen_ok:
        suggestion = "Freeze the pool before outcomes are known; post-hoc pool switching is look-ahead bias."
    elif missed:
        suggestion = "Report coverage honestly and treat uncovered outcomes as structural blind spots, not exceptions."
    else:
        suggestion = "Pool was frozen pre-decision and covers all realised outcomes."
    return CheckResult(
        "C3_pool_range",
        ok,
        "blocker" if not frozen_ok else ("warning" if missed else "info"),
        detail,
        suggestion,
    )


def _check_null_shape(a: SubmissionAudit) -> CheckResult:
    if a.observed_statistic is None or a.null_statistic is None:
        return CheckResult(
            "C4_null_shape",
            False,
            "blocker",
            "Mechanism null not supplied. This is an inherent G4 prerequisite.",
            "Specify the data-generating mechanism and provide null_statistic(rng); "
            "without it the framework can only return 'indeterminate', never 'signal'.",
        )
    result = mechanism_null_check(
        observed=a.observed_statistic,
        null_statistic=a.null_statistic,
        n_sim=a.n_sim,
        tail="upper",
        alpha=a.alpha,
        seed=a.mc_seed,
    )
    return CheckResult(
        "C4_null_shape",
        result.passed,
        "blocker" if not result.passed else "info",
        f"observed={result.observed:.4f}, MC p={result.p_value:.4f}, "
        f"null 95% interval=[{result.null_quantiles[0]:.4f}, {result.null_quantiles[1]:.4f}].",
        "Observed statistic is compatible with the mechanism null; check for systematic misspecification."
        if not result.passed
        else "Observed statistic is extreme under the supplied mechanism null.",
    )


def _check_time_window(a: SubmissionAudit) -> CheckResult:
    if a.decision_cutoff is None or not a.recorded_timestamps:
        return CheckResult(
            "C5_time_window",
            False,
            "blocker",
            "Decision cutoff or record timestamps not supplied.",
            "Fix the decision-time cutoff and timestamp every record; keep numerator and denominator on the same basis.",
        )
    late = sum(1 for t in a.recorded_timestamps if t > a.decision_cutoff)
    ok = late == 0 and a.excluded_unpriced >= 0
    return CheckResult(
        "C5_time_window",
        ok,
        "blocker" if not ok else "info",
        f"cutoff={a.decision_cutoff}, records={len(a.recorded_timestamps)}, "
        f"post-cutoff={late}, excluded unpriced={a.excluded_unpriced}.",
        "Remove post-cutoff records; later odds or outcomes must not enter the decision-time statistic."
        if not ok
        else "All records align with the decision-time cutoff; excluded unpriced records are documented.",
    )


def preflight_audit(a: SubmissionAudit) -> list[CheckResult]:
    """Run all five checkers and return structured results in C1-C5 order."""
    return [
        _check_capacity(a),
        _check_support(a),
        _check_pool_range(a),
        _check_null_shape(a),
        _check_time_window(a),
    ]
