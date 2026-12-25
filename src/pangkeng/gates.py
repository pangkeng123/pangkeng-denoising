"""Four-gate null-misspecification control under multiple testing.

Formal method name: Four-Gate Null-Misspecification Control under Multiple Testing.
Author's informal name: Pangkeng Denoising (胖坑降噪).

The four gates are:
    G1  Benjamini-Hochberg FDR control across the tested family
    G2  Out-of-sample replication (direction and significance in both halves)
    G3  Effect size threshold (Cramer's V for contingency tables)
    G4  Mechanism-based null check (Monte Carlo against an author-specified DGP)

Central claim (Proposition 1): G2 and G3 are blind to systematic null
misspecification. A bias shared in direction and magnitude across both
halves of the data replicates by construction and can clear G1-G3. Only G4
can detect that class of artifact, and only when the author supplies the
correct mechanism null.

Pure standard library; no third-party dependencies.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable, Sequence

__all__ = [
    "bh_adjust",
    "cramers_v",
    "monte_carlo_pvalue",
    "mechanism_null_check",
    "split_replicate",
    "GateReport",
    "SplitResult",
    "NullCheckResult",
    "run_four_gates",
]


@dataclass(frozen=True)
class SplitResult:
    """Outcome of G2: out-of-sample replication across two disjoint halves."""

    stat_a: float
    stat_b: float
    p_a: float
    p_b: float
    direction_consistent: bool
    both_significant: bool
    replicated: bool


@dataclass(frozen=True)
class NullCheckResult:
    """Outcome of G4: observed statistic against an author-specified null DGP."""

    observed: float
    p_value: float
    alpha: float
    n_sim: int
    null_quantiles: tuple[float, float]
    passed: bool


@dataclass(frozen=True)
class GateReport:
    """Combined verdict of the four gates.

    Verdicts:
        signal        cleared G1-G4
        noise         failed G1, G2 or G3
        artifact      cleared G1-G3 but failed G4 (systematic null misspecification)
        indeterminate cleared G1-G3 but G4 was not supplied (never upgraded to signal)
    """

    g1_rejected: bool
    g1_qvalues: list[float]
    g2: SplitResult | None
    g3_effect_size: float | None
    g4: NullCheckResult | None
    verdict: str
    reasons: list[str] = field(default_factory=list)


def bh_adjust(pvals: Sequence[float], alpha: float = 0.05) -> tuple[list[bool], list[float]]:
    """Benjamini-Hochberg step-up FDR control.

    Returns (rejected, qvalues) in the original input order.
    """
    if not pvals:
        return [], []
    if any(not (0.0 <= p <= 1.0) for p in pvals):
        raise ValueError("All p-values must lie in [0, 1].")
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    qvalues = [0.0] * m
    running_min = 1.0
    for rank in range(m, 0, -1):
        idx = order[rank - 1]
        running_min = min(running_min, pvals[idx] * m / rank)
        qvalues[idx] = min(1.0, running_min)
    rejected = [q <= alpha for q in qvalues]
    return rejected, qvalues


def cramers_v(table: Sequence[Sequence[float]]) -> tuple[float, float, float]:
    """Cramer's V for an r x c contingency table.

    Returns (v, chi_square, n). Returns v = 0.0 when the table has a single
    effective dimension (min(r, c) < 2).
    """
    rows = [list(row) for row in table]
    if not rows or not rows[0]:
        raise ValueError("Contingency table must be non-empty.")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("All rows must have the same length.")
    if any(cell < 0 for row in rows for cell in row):
        raise ValueError("Counts must be non-negative.")
    n = sum(sum(row) for row in rows)
    if n <= 0:
        raise ValueError("Total count must be positive.")
    k = min(len(rows), width)
    if k < 2:
        return 0.0, 0.0, n
    row_sums = [sum(row) for row in rows]
    col_sums = [sum(rows[i][j] for i in range(len(rows))) for j in range(width)]
    chi2 = 0.0
    for i, row in enumerate(rows):
        for j, observed in enumerate(row):
            expected = row_sums[i] * col_sums[j] / n
            if expected > 0:
                chi2 += (observed - expected) ** 2 / expected
    v = math.sqrt(chi2 / (n * (k - 1)))
    return v, chi2, n


def monte_carlo_pvalue(
    observed: float,
    null_statistic: Callable[[random.Random], float],
    n_sim: int = 2000,
    tail: str = "upper",
    seed: int | None = None,
) -> tuple[float, tuple[float, float]]:
    """Monte Carlo p-value plus a central (1 - 2/alpha) null interval.

    ``null_statistic(rng)`` draws one statistic from the null data-generating
    process. The +1 correction guarantees a non-zero p-value.
    """
    if n_sim < 100:
        raise ValueError("n_sim must be at least 100 for a stable Monte Carlo tail.")
    if tail not in ("upper", "lower", "two"):
        raise ValueError("tail must be one of 'upper', 'lower', 'two'.")
    rng = random.Random(seed)
    sims = sorted(float(null_statistic(rng)) for _ in range(n_sim))
    if tail == "upper":
        extreme = sum(s >= observed for s in sims)
    elif tail == "lower":
        extreme = sum(s <= observed for s in sims)
    else:
        center = sum(sims) / n_sim
        extreme = sum(abs(s - center) >= abs(observed - center) for s in sims)
    p_value = (1 + extreme) / (n_sim + 1)
    lo = sims[max(0, int(0.025 * n_sim))]
    hi = sims[min(n_sim - 1, int(0.975 * n_sim))]
    return p_value, (lo, hi)


def mechanism_null_check(
    observed: float,
    null_statistic: Callable[[random.Random], float],
    n_sim: int = 2000,
    tail: str = "upper",
    alpha: float = 0.05,
    seed: int | None = None,
) -> NullCheckResult:
    """G4: test the observed statistic against the author-specified mechanism null.

    The author must supply the correct data-generating mechanism. If the
    mechanism is unknown, this gate cannot be evaluated and the overall
    verdict must stay ``indeterminate`` rather than ``signal``.
    """
    p_value, quantiles = monte_carlo_pvalue(observed, null_statistic, n_sim, tail, seed)
    return NullCheckResult(
        observed=observed,
        p_value=p_value,
        alpha=alpha,
        n_sim=n_sim,
        null_quantiles=quantiles,
        passed=p_value <= alpha,
    )


def split_replicate(
    stat_a: float,
    p_a: float,
    stat_b: float,
    p_b: float,
    alpha: float = 0.05,
) -> SplitResult:
    """G2: replication across two disjoint halves.

    Direction consistency and significance are required in both halves.
    A systematic null misspecification biases both halves in the same
    direction and magnitude, so this gate passes by construction for that
    class of artifact.
    """
    direction_consistent = (stat_a > 0 and stat_b > 0) or (stat_a < 0 and stat_b < 0)
    both_significant = p_a <= alpha and p_b <= alpha
    return SplitResult(
        stat_a=stat_a,
        stat_b=stat_b,
        p_a=p_a,
        p_b=p_b,
        direction_consistent=direction_consistent,
        both_significant=both_significant,
        replicated=direction_consistent and both_significant,
    )


def run_four_gates(
    pvals: Sequence[float],
    split: SplitResult | None,
    effect_size: float | None,
    effect_threshold: float,
    mechanism: NullCheckResult | None,
    alpha: float = 0.05,
) -> GateReport:
    """Combine G1-G4 into a single, conservative verdict.

    ``pvals`` is the family of tests subjected to BH (G1). ``split`` is G2,
    ``effect_size`` is G3 (e.g. Cramer's V), and ``mechanism`` is G4.
    Passing G1-G3 without G4 yields ``indeterminate``, never ``signal``.
    """
    g1_rejected, g1_qvalues = bh_adjust(pvals, alpha)
    any_g1 = any(g1_rejected)
    reasons: list[str] = []

    if not any_g1:
        reasons.append("G1: no hypothesis survives BH FDR control.")
        return GateReport(True, g1_qvalues, split, effect_size, mechanism, "noise", reasons)

    if split is not None and not split.replicated:
        reasons.append("G2: effect did not replicate in both halves.")
        return GateReport(True, g1_qvalues, split, effect_size, mechanism, "noise", reasons)

    if effect_size is None or effect_size < effect_threshold:
        reasons.append(f"G3: effect size below threshold {effect_threshold:.3f}.")
        return GateReport(True, g1_qvalues, split, effect_size, mechanism, "noise", reasons)

    if mechanism is None:
        reasons.append("G4: no mechanism null supplied; verdict held at indeterminate.")
        return GateReport(True, g1_qvalues, split, effect_size, mechanism, "indeterminate", reasons)

    if not mechanism.passed:
        reasons.append("G4: observed statistic is not extreme under the mechanism null; artifact.")
        return GateReport(True, g1_qvalues, split, effect_size, mechanism, "artifact", reasons)

    reasons.append("G1-G4 cleared under the supplied mechanism null.")
    return GateReport(True, g1_qvalues, split, effect_size, mechanism, "signal", reasons)
