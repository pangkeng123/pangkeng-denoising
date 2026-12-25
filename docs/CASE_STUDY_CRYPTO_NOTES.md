# Real-world case study: four-gate self-audit of 22 shortlisted crypto-notes

> **Positioning — read this first.** This is a **self-audit of the author's own shortlist**, not an
> evaluation of the correctness of Anthropic's 222 research notes. All mathematical results in those
> notes stand untouched. The single question asked is: *can any of these 22 notes be used as a
> component of the author's `V_diag` workflow?* Every rejection is a statement about scope and
> mechanism fit, not about whether a theorem is valid. The substantive corrections in the source
> audit are retractions of the author's own earlier relevance matches and integration routes.
>
> Scope is **22 notes only** (10 S-tier + 12 A-tier selected by relevance to the author's own method,
> not a random sample from the 222). No conclusion generalises to the full repository.

## 1. Why this is the reference case study

The six-pack benchmark in `pangkeng/simulate.py` uses synthetic ground truth. This case study is the
opposite: a real, adversarial, publicly verifiable screening run on 222 external research notes from
[`anthropics/crypto-notes`](https://github.com/anthropics/crypto-notes) (numbered 000001–000222,
Claude-authored, provided "as is" without peer review, MIT/CC0).

A first relevance pass shortlisted 22 notes and proposed three integration routes (A: diagnostic
enhancement, B: early warning, C: post-alarm localisation). Applying the four gates to that shortlist
**retracted 19 of 22** and most of the proposed routes. That is the framework doing its intended job:
blocking plausible-looking matches that fail mechanism fit.

## 2. Correspondence with this package (important caveat)

The 22-note audit was run with the author's companion implementation
[`pangkeng123/four-gate-audit`](https://github.com/pangkeng123/four-gate-audit), not line-by-line
with `pangkeng-denoising` v0.1.0. Both share the four-gate skeleton and the same G4 principle; G2/G3
parameterisation and G4's external yardstick differ.

| Gate | `pangkeng-denoising` v0.1.0 (reference implementation) | `four-gate-audit` (used in this case study) |
|---|---|---|
| G1 | Benjamini-Hochberg FDR on a family of p-values | BH-FDR ≤ 0.05 (BY / max-T in parallel under dependence) |
| G2 | Signed effect + significance in two disjoint halves | Pearson correlation of residual vectors from two random halves, `r > 0.20` |
| G3 | Cramér's V against a pre-set threshold | `V_norm = sqrt(chi^2/(k-1)) >= V_norm*` (calibrated) |
| G4 | Monte Carlo check against an author-supplied null sampler | Mechanism validity against external yardstick M1–M4 |

Therefore the results below are **a real-world application of the same framework**, not a reproduction
output of this package's code. The structured record is in
[`examples/case_study_22.json`](../examples/case_study_22.json); run
`python examples/summarize_case_study.py` to verify all counts.

## 3. The external yardstick (M1–M4)

The companion paper `manuscript/oracle_free_diagnostic.tex` defines the oracle-free pooled diagnostic
`V_diag`, with analytic level-α threshold `v_alpha = sqrt(chi^2_{k-1,1-alpha}/(k-1))`, noncentrality
`lambda = m n Delta(q', q)`, and a design-effect correction for equicorrelated tests. Its real-data
case is the Milk Sad weak-secp256k1 private keys.

| ID | Yardstick fact |
|---|---|
| M1 | **Mechanism fact**: 57 public weak-PRNG secp256k1 private keys; zero-byte share 77.2% / 77.2% / 77.2% / 78.9% in bytes 1–4, 50.9% in byte 5, 8.8% in byte 8, near-uniform afterwards |
| M2 | **Derived null**: `q_M` vs uniform `q` has a systematic, aligned zero-excess; `V_diag` = 5.92 / 6.10 / 5.74 against analytic thresholds 1.07 / 1.29 / 1.39; `lambda = m n Delta(q', q)`, `m = 32`, `k = 256` |
| M3 | **Independent controls**: CSPRNG and hashed-address groups were not flagged |
| M4 | **Object type**: static distributional misspecification on a fixed finite sample (`n = 57`) of categorical counts — not an iterative attacker, black-box circuit query, multi-party protocol or CSP |

Any note can pass G4 only if its randomness / null model is derivable from M1–M4, rather than
resembling them in vocabulary.

## 4. Result summary

All 22 notes clear G1. **3 clear all four gates; 19 are out of scope for `V_diag` integration.**

| Sequential stop | Count | Notes |
|---|---|---|
| Pass (all four) | 3 | 000037, 000011, 000131 |
| G2 | 1 | 000090 |
| G3 | 16 | 000133, 000188, 000093, 000210, 000130, 000140, 000128, 000208, 000187, 000141, 000059, 000060, 000095, 000082, 000211, 000199 |
| G4 | 2 | 000091, 000201 |

A follow-up addendum (`g4_addendum.html`) gave all 16 G3-stopped notes an independent counterfactual
G4 verdict assuming G3 had passed: **16/16 out of scope** (14 mechanism non-isomorphism / premise
conflicts, 2 retained for limited reference value: 000093 as a writing template for proving a null
expectation, 000208 as a parameter in reverse noise stress-testing), **0 re-entered the diagnostic
chain**. The G4 column of the main report therefore has no gaps.

## 5. The three instructive rejections

**G2 stops 000090 (*Which public-key designs get broken*).** The most citable empirical numbers in the
shortlist: 57% vs 7%, 24% vs 6% across 125 competition submissions and 478 ePrint schemes. But the
classification was made by an LLM that knew the schemes' outcomes; reclassifying trap-flagged cases
moved 57%/7% to 45%/10%, the 2026 blind test was inconclusive, and the generic bucket was
overwhelmingly lattice-based (not independent). This is the batch / post-hoc effect from the four-gate
paper appearing in real data. The earlier "directly citable" verdict was withdrawn.

**G4 stops 000091 (*Would we see a break coming? Errors in the role of rounds*).** Lean proofs, Rust
implementation and simulations all present, and the splitting early-warning theorem clears G1–G3.
But it assumes a monotone noise process ("an iterative attacker progressively reduces noise"), while
Milk Sad is a **static distributional misspecification on a fixed weak-PRNG sample**. Mechanism
mismatch is more insidious than insufficient evidence: all three preceding gates pass, and only G4
sees it.

**G3 stops 16 notes in two characteristic ways.** (i) Unusable constants or cost: 000133's ~2^54
sample combinations, 000210's `C > 10^13`, 000211's `C = (2k)^(2k)` (17 million at k=4), 000141's
`k ≈ 1.3e7`, 000199's `log n > 1e7`. (ii) Non-isomorphic problem or ≈0 gain: 000188, 000128,
000059, 000082, 000095, 000060 have no computable interface with `V_diag`; 000208's noise threshold
pushes `Delta -> 0`, the opposite direction from detection. The earlier matches for **000128, 000208
and 000059** were vocabulary associations and were retracted outright.

**G4 stops 000201 (*The limit of Delsarte's linear program*).** The argument ("moment / linear
constraints alone are insufficient") is valid and citable, but transplanting the ripple test into the
audit requires a definable true-code inner-product constraint that byte-binned counts do not have.
Argument citation passes; detector transplantation is suspended.

## 6. What actually passed

None of the three passing notes adds a runnable diagnostic statistic or sample-size formula to
`V_diag`. They pass in their role as **mechanism-level evidence and delivery format**:

- **000037** (*Neither dual distance nor expansion makes noisy 3-XOR hard*) — counterexample library
  and a parallel low-rank rank diagnostic where algebraic structure is constructible; discloses its
  own unresolved noise range 3/16–1/2.
- **000011** (*Notes on a design for a Bitcoin cryptography upgrade*) — engineering template for G4
  delivery: mechanism–assumption–validity-range checklist, 156 minimal-breaking test vectors,
  `check.sh`, and an explicit statement that conclusions expire with proposal revisions.
- **000131** (*The black-box hypothesis is false under standard assumptions*) — theoretical backing
  for "G4 cannot be replaced by black-box testing", with self-stated boundaries.

Conclusion: `v_alpha`, `lambda = m n Delta` and the design-effect correction are self-sufficient;
no new diagnostic part was borrowed. Earlier routes A/B/C were withdrawn accordingly.

## 7. Source and reproducibility

- Published English audit: <https://github.com/pangkeng123/crypto-notes-four-gate-audit>
  (`audit_report.html`, `g4_addendum.html`, `README.md`, `build_audit.py`, `build_g4_addendum.py`,
  `cards.json`; commits `b5f659f` and `129b34b`).
- Structured 22-note record with per-gate evidence and G4 addendum verdicts:
  [`examples/case_study_22.json`](../examples/case_study_22.json).
- Verify counts: `python examples/summarize_case_study.py`.
