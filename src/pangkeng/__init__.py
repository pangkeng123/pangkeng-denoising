"""Pangkeng Denoising: four-gate null-misspecification control.

Formal method identity: Four-Gate Null-Misspecification Control under
Multiple Testing. Author's informal name: Pangkeng Denoising (胖坑降噪).
"""

from .gates import (
    GateReport,
    NullCheckResult,
    SplitResult,
    bh_adjust,
    cramers_v,
    mechanism_null_check,
    monte_carlo_pvalue,
    run_four_gates,
    split_replicate,
)
from .preflight import CheckResult, SubmissionAudit, preflight_audit
from .simulate import BenchmarkCase, BenchmarkResult, run_case, six_pack_benchmark

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "GateReport",
    "NullCheckResult",
    "SplitResult",
    "bh_adjust",
    "cramers_v",
    "mechanism_null_check",
    "monte_carlo_pvalue",
    "run_four_gates",
    "split_replicate",
    "CheckResult",
    "SubmissionAudit",
    "preflight_audit",
    "BenchmarkCase",
    "BenchmarkResult",
    "run_case",
    "six_pack_benchmark",
]
