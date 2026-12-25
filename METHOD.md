# Method note: Four-Gate Null-Misspecification Control

**Formal name:** Four-Gate Null-Misspecification Control under Multiple Testing
**Author's informal name:** Pangkeng Denoising (胖坑降噪)
**Version:** 0.1.0 (2026-12-25)

## 1. Setting

Consider a family of $m$ tests $H_1, \dots, H_m$ evaluated on a dataset that is split into two disjoint halves $D_A, D_B$ (e.g. by time block or random split). Let $T$ be the focal test statistic, $V$ an effect-size measure, and $\mathcal{M}_0$ the *mechanism-correct* null data-generating process supplied by the author.

The analyst reports a p-value $p$ computed under an assumed null $\mathcal{M}_0'$. The framework does **not** assume $\mathcal{M}_0' = \mathcal{M}_0$.

## 2. The four gates

**G1 — FDR control.** Apply Benjamini-Hochberg step-up to $(p_1, \dots, p_m)$ at level $\alpha$. Let $q_{(i)} = \min_{k \ge i} \frac{m}{k} p_{(k)}$.

**G2 — Out-of-sample replication.** Compute the signed effect $\hat{\theta}_A, \hat{\theta}_B$ and corresponding p-values $p_A, p_B$ in each half. Replication requires the same sign and $p_A \le \alpha$, $p_B \le \alpha$.

**G3 — Effect size.** Require $V \ge V_0$, where $V_0$ is fixed before inspection (default illustrative threshold $V_0 = 0.20$ for Cramer's V).

**G4 — Mechanism null check.** Draw $S_1, \dots, S_B$ from $\mathcal{M}_0$ via the author-supplied sampler and compute the Monte Carlo p-value

$$p_{\mathrm{mech}} = \frac{1 + \sum_{b=1}^{B} \mathbf{1}\{S_b \ge T_{\mathrm{obs}}\}}{B + 1}.$$

Pass G4 iff $p_{\mathrm{mech}} \le \alpha$.

## 3. Three propositions

**Proposition 1 (blindness of G2 and G3).** Suppose the assumed null $\mathcal{M}_0'$ underestimates the dispersion of $\mathcal{M}_0$ by a constant factor $c < 1$ while the true shift $\delta$ is constant across halves. Then the nominal statistic $\hat{\theta}/c$ is inflated identically in $D_A$ and $D_B$. G2 passes by construction, and if $m\delta$ is non-negligible, G1 and G3 may also pass, even though $\hat{\theta}$ is not extreme under $\mathcal{M}_0$.

*Illustration (pack A1).* True null $N(0, 2^2)$, assumed null $N(0, 0.5^2)$, observed shift $1.8$. Nominal statistic $3.6$ ($p \approx 0.00016$) replicates identically in both halves with $V = 0.26$. Under the correct mechanism null, $P(|N(0,2)| \ge 1.8) \approx 0.18$. Verdict: `artifact`, blocked at G4.

**Proposition 2 (necessity of G4).** Within the four-gate chain, G4 is the only gate that references $\mathcal{M}_0$ rather than $\mathcal{M}_0'$. Therefore it is the only gate capable of detecting systematic null misspecification of the type in Proposition 1.

**Proposition 3 (honest indeterminacy).** If $\mathcal{M}_0$ is not supplied, the chain must terminate in `indeterminate` whenever G1–G3 clear. Upgrading to `signal` without G4 would reintroduce exactly the false-positive class the framework is designed to prevent.

## 4. Prerequisites and boundaries

- **G4 is author-dependent.** The package validates a claimed mechanism; it cannot discover one. Mis-specifying $\mathcal{M}_0$ is an author error that no software layer can fully detect.
- **Splitting must be pre-registered.** Time-block splits are preferred over random splits when the data carry temporal drift or day-level regime effects.
- **Denominator alignment.** Numerator (outcomes) and denominator (records eligible at the decision cutoff) must use the same record set. Post-cutoff records and records without a decision-time value are excluded and counted explicitly (C5).
- **Pool freezing.** Any candidate pool or filtering rule must be frozen before outcomes are known; post-hoc pool switching is look-ahead bias (C3).
- **Negative results stay negative.** A failed gate is reported as a failure, not reframed as a partial finding.

## 5. Reproducibility

A real-world application of the same four-gate skeleton (using the author's companion
`four-gate-audit` implementation, with G2 split-half residual correlation, G3 calibrated
`V_norm` and G4 external yardstick M1–M4) is documented in
[`docs/CASE_STUDY_CRYPTO_NOTES.md`](docs/CASE_STUDY_CRYPTO_NOTES.md): 22 shortlisted notes from
`anthropics/crypto-notes`, 19/22 out of scope, G4 addendum 16/16 out of scope.

All Monte Carlo samplers accept an explicit `seed`. The six-pack benchmark and all 8 unit tests are deterministic and run in under 0.1 s on the standard library alone:

```bash
python -m unittest discover -s tests -v
python examples/run_six_pack_check.py
```

## 6. Relationship to prior work

- `statcheck` (Nuijten & Epskamp, 2015) verifies arithmetic consistency of reported p-values; GRIM/SPRITE/Carlisle test numerical consistency of summary statistics; Paperpal and editorial preflight tools check language, formatting, and citation integrity.
- This framework operates on a different layer: whether a **testing decision chain** survives a correctly specified mechanism null. The tools are complementary, not substitutes.
