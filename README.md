# Pangkeng Denoising

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25738545.svg)](https://doi.org/10.5281/zenodo.25738545)

**Four-Gate Null-Misspecification Control under Multiple Testing**

A lightweight, dependency-free Python reference implementation of a four-gate screening framework that separates **genuine signals**, **random noise**, and **systematic null-misspecification artifacts** before a manuscript is submitted.

> Formal method identity for submissions: *Four-Gate Null-Misspecification Control under Multiple Testing*.
> The author also refers to this framework as **Pangkeng Denoising** (胖坑降噪).

---

## The problem

Standard multiplicity and replication checks are not sufficient when the **null distribution itself is misspecified**. If a data-generating mechanism carries a systematic bias of the same direction and magnitude in both halves of a sample, then:

- Benjamini-Hochberg FDR control (G1) can pass, because the raw p-values are computed under the wrong null;
- out-of-sample replication (G2) **passes by construction**, because the bias replicates in both halves;
- an effect-size threshold (G3) can pass, because the induced association is not necessarily small.

**Only a mechanism-based null check (G4) can detect this class of artifact**, and only when the author supplies the correct data-generating mechanism. This is the central methodological claim of the package.

## The four gates

| Gate | Test | What it screens |
|---|---|---|
| G1 | Benjamini-Hochberg step-up FDR | Multiple-comparison luck |
| G2 | Direction + significance in two disjoint halves | In-sample overfitting / OOS reversal |
| G3 | Cramer's V against a pre-set threshold | Statistically significant but trivial effects |
| G4 | Monte Carlo against an author-specified mechanism null | Systematic null misspecification |

Verdicts are deliberately conservative:

- `signal` — G1–G4 all cleared under the supplied mechanism null;
- `noise` — failed G1, G2 or G3;
- `artifact` — cleared G1–G3 but failed G4;
- `indeterminate` — cleared G1–G3 but **no mechanism null was supplied**; never upgraded to `signal`.

## Installation

```bash
pip install pangkeng-denoising
```

Python 3.10+, standard library only.

## Quick start

```python
from pangkeng import mechanism_null_check, run_four_gates, split_replicate

# Author-specified mechanism null: correct null distribution of the statistic
null_check = mechanism_null_check(
    observed=1.8,
    null_statistic=lambda rng: abs(rng.gauss(0.0, 2.0)),
    n_sim=2000,
    seed=7,
)

report = run_four_gates(
    pvals=[0.00016] + [0.3] * 19,
    split=split_replicate(3.6, 0.00016, 3.6, 0.00016),
    effect_size=0.26,
    effect_threshold=0.20,
    mechanism=null_check,
)
print(report.verdict, report.reasons)
# artifact ['G4: observed statistic is not extreme under the mechanism null; artifact.']
```

Run the full benchmark and pre-submission self-check:

```bash
python examples/run_six_pack_check.py
```

## Six-pack artifact benchmark

Five synthetic artifact packs + one pure-null control + one true-signal positive control, all run through the identical pipeline:

| ID | Case | Ground truth | Verdict | Blocked at |
|---|---|---|---|---|
| A1 | Systematic variance misspecification | artifact | `artifact` | G4 |
| A2 | Multiple-comparison luck | artifact | `noise` | G1 |
| A3 | In-sample overfit / OOS reversal | artifact | `noise` | G2 |
| A4 | Trivial effect size | artifact | `noise` | G3 |
| A5 | Outcome-conditioned denominator mismatch | artifact | `artifact` | G4 |
| C0 | Pure null control | control | `noise` | G1 |
| S0 | True signal (positive control) | signal | `signal` | none |

Result: **5/5 artifact specificity, 0/1 pure-null false alarm, 1/1 positive-control sensitivity** (deterministic seeds, `n_sim=2000`).

## Pre-submission self-check (five checkers)

`SubmissionAudit` + `preflight_audit()` implements five author-side checks:

| Check | Question |
|---|---|
| C1 capacity | Are sample size and expected cell counts sufficient? |
| C2 support | Do all observed values lie inside the declared support? |
| C3 pool range | Is the candidate pool frozen pre-decision, and does it cover realised outcomes? |
| C4 null shape | Is the observed statistic extreme under the author-specified mechanism null? |
| C5 time window | Do decision-time records align with the decision cutoff, with numerator and denominator on the same basis? |

C1 and C4 require the author to supply the correct mechanism. This is an **inherent prerequisite of G4**, not a software limitation: when it is absent the check is flagged as a blocker and the framework returns `indeterminate`.

## Relation to existing tools

| Tool | What it checks | Overlap |
|---|---|---|
| `statcheck` | Arithmetic consistency between reported test statistics and p-values | Complementary: different question |
| GRIM / SPRITE / Carlisle | Numerical impossibilities in reported summary statistics | Complementary: different question |
| Paperpal / editorial preflight | Language, journal format, citation integrity, similarity | Complementary: different question |
| **Pangkeng Denoising** | Whether the **testing decision chain** survives a correctly specified mechanism null | Distinct layer |

## Worked real-world case study

[`docs/CASE_STUDY_CRYPTO_NOTES.md`](docs/CASE_STUDY_CRYPTO_NOTES.md) documents a real, publicly
verifiable screening run: the author's four-gate self-audit of **22 shortlisted notes** from
`anthropics/crypto-notes` (222 numbered research notes scanned).

- 22/22 cleared G1; **3 cleared all four gates; 19 were out of scope** for integration into `V_diag`.
- Sequential stops: G2 = 1 (000090, outcome-aware LLM classification), G3 = 16, G4 = 2 (000091,
  monotone-noise mechanism mismatch; 000201, ripple test lacking a true-code constraint).
- Independent G4 addendum on the 16 G3-stopped notes: **16/16 out of scope**, 0 re-entered the
  diagnostic chain; 22/22 G4 column filled.
- The 3 all-pass notes contribute mechanism-level evidence and delivery format only — no new
  runnable diagnostic part. Earlier relevance matches for 000128, 000208 and 000059 were retracted
  as vocabulary associations.

Structured per-gate record: [`examples/case_study_22.json`](examples/case_study_22.json).

```bash
python examples/summarize_case_study.py
```

**Caveat, stated explicitly:** the 22-note audit used the author's companion implementation
`pangkeng123/four-gate-audit` (G2 split-half residual `r > 0.20`, G3 calibrated
`V_norm = sqrt(chi^2/(k-1))`, G4 external yardstick M1–M4). This package v0.1.0 is the Monte Carlo
reference implementation (G2 direction + significance, G3 Cramér's V, G4 null sampler). They share
the four-gate skeleton and the G4 principle, but the case study is **not** a line-by-line reproduction
by this package. It is also a self-audit of the author's own shortlist, not an evaluation of the 222
notes' mathematical correctness; the 22 were selected by relevance, not sampled, so no conclusion
generalises to the full repository.

## Scope and limitations

- G4 is only as valid as the mechanism null supplied by the author. An incorrect mechanism produces an incorrect verdict; the package never infers the mechanism automatically.
- `indeterminate` is a first-class outcome. Negative results are reported as negative and are never promoted to findings.
- This is a general research-methodology tool. It is **not** a betting, investment, or prediction service, and no dataset distributed with this package is intended as one.
- Author is listed as `pangkeng123` (independent researcher); no institutional affiliation or email is claimed.

## Distribution one-pager

[`docs/ONE_PAGE_COMMUNITY.md`](docs/ONE_PAGE_COMMUNITY.md) is a short entry point for open-science and research-methodology communities, with a 30-second runnable hook and the primary case-study links pointing into this repository. The academic two-language summary remains in [`docs/ONE_PAGE_EN.md`](docs/ONE_PAGE_EN.md).

## Citation

See [`CITATION.cff`](CITATION.cff) and [`docs/PAPER_OUTLINE.md`](docs/PAPER_OUTLINE.md). Archived on Zenodo. Cite the concept DOI [10.5281/zenodo.25738545](https://doi.org/10.5281/zenodo.25738545), which always resolves to the latest version.

## License

MIT — see [`LICENSE`](LICENSE).
