# Paper outline (methodology manuscript)

**Working title:** Four-Gate Null-Misspecification Control under Multiple Testing: Why Replication and Effect Size Cannot Detect Systematic Null Errors

**Target venues (descending):** *Computational Statistics & Data Analysis* / *Statistics and Computing* (Q2) → *Scientific Data* / *PeerJ* (Q3/methods). The package may also be released alongside the manuscript as a companion implementation.

> In the manuscript body, establish the formal identity as "four-gate null-misspecification control under multiple testing", and note once that the author calls this framework "Pangkeng Denoising" (胖坑降噪). Do not let the informal name substitute for the methodological identity.

## 1. Abstract (structure)

1. Multiplicity control and out-of-sample replication are standard safeguards against spurious findings.
2. Neither is valid when the null distribution is systematically misspecified.
3. We formalise a four-gate chain and prove that G2/G3 are blind to a constant-bias class of null misspecification.
4. We show G4 (mechanism-based null check) is necessary and sufficient within the chain to detect this class, and that omitting it must yield `indeterminate` rather than `signal`.
5. A deterministic six-pack benchmark reports 5/5 artifact specificity, 0/1 pure-null false alarm, 1/1 positive-control sensitivity.
6. An author-side pre-submission self-check operationalises the prerequisites (capacity, support, pool range, null shape, time window).

## 2. Sections

| Section | Content |
|---|---|
| 1 Introduction | Replication crisis framing; distinguish arithmetic error, p-hacking, and null misspecification |
| 2 Framework | Formal definitions of G1–G4; decision table and the four verdicts |
| 3 Propositions | Proof/simulation of P1 (G2/G3 blindness), P2 (necessity of G4), P3 (honest indeterminacy) |
| 4 Experiments | Ground-truth simulation with known DGP; six-pack artifact benchmark; sensitivity to $\alpha$, $V_0$, $B$, and split scheme |
| 5 Pre-submission self-check | C1–C5 with a worked example |
| 6 Worked case study | Four-gate self-audit of 22 shortlisted notes from `anthropics/crypto-notes` (222 scanned): 19/22 out of scope for integration; G4 addendum 16/16 out of scope; see `docs/CASE_STUDY_CRYPTO_NOTES.md` |
| 7 Discussion | Mechanism-elicitation burden; comparison with statcheck / GRIM / Paperpal; limits |
| 8 Data/code availability | Repository, seed, environment, license |

## 3. Simulation design (ground truth)

- Factor A — mechanism error: correct null, variance under-estimation (c = 0.25, 0.5), drift misspecification, outcome-conditioned subset.
- Factor B — split scheme: time-block vs random split; equal vs unequal halves.
- Factor C — number of tests $m \in \{10, 20, 50, 100\}$; $\alpha \in \{0.01, 0.05\}$; $V_0 \in \{0.15, 0.20, 0.30\}$.
- Outcomes: false-signal rate (main), artifact attribution accuracy, power on true-signal controls, false-alarm rate on pure-null controls.
- Report confidence intervals over replications; do not report a single lucky seed as evidence.

## 4. Case-study boundary

The primary case study is the public self-audit of 22 shortlisted notes from
`anthropics/crypto-notes` (222 scanned), fully documented in `docs/CASE_STUDY_CRYPTO_NOTES.md`
with structured data in `examples/case_study_22.json`. Its strengths: externally verifiable notes,
per-gate evidence for each of 22 items, a 16-item counterfactual G4 addendum, and explicit
retractions of the author's own earlier relevance matches.

Mandatory framing: this is a **self-audit of the author's own shortlist**, not an evaluation of the
correctness of Anthropic's 222 notes. The 22 were chosen by relevance, not sampled, so no conclusion
generalises to the full repository. Every rejection is a statement about scope and mechanism fit.
Also state the implementation difference openly: the case study used `four-gate-audit`
(G2 split-half residual `r > 0.20`, G3 calibrated `V_norm`, G4 external yardstick M1–M4), while
this paper's companion package is the Monte Carlo reference implementation.

A second, optional illustration may use the author's 100+ period high-noise repeated-decision
dataset, framed strictly as a demonstration of how the gates block false discoveries — never as
evidence of a profitable predictive signal, with any betting or investment interpretation explicitly
disclaimed.

## 5. Anticipated reviewer objections and responses

| Objection | Response |
|---|---|
| "G4 just assumes the answer." | G4 requires an explicit, falsifiable mechanism declaration *before* inspection; the framework's contribution is to make that requirement non-optional and to prove that omitting it is unsafe. |
| "This overlaps with statcheck / GRIM." | Those check arithmetic/numerical consistency of reported statistics; this checks the mechanism-level validity of the testing decision chain. Complementary layers. |
| "Monte Carlo p-values are approximate." | The +1 correction guarantees validity; report $B$ and seeds, and include a convergence check over $B \in \{1000, 2000, 5000, 10000\}$. |
| "Case study is not a scientific dataset." | It is used only as an adversarial demonstration; the core evidence is the controlled ground-truth simulation. |

## 6. Pre-submission checklist for this manuscript itself

- [ ] C1 capacity and expected cell counts reported for every simulation cell
- [ ] C2 declared support of every generating distribution stated
- [ ] C3 any candidate pool / selection rule frozen before outcome generation
- [ ] C4 mechanism null explicitly declared per experiment
- [ ] C5 decision-time vs outcome-time alignment documented
- [ ] All negative / null results reported as such
- [ ] Author name, affiliation, email, repository URL, DOI filled in (no placeholders at submission)
