# One-page introduction — community distribution version

> Shortened entry point for open-science / research-methodology communities.
> Keeps the same methodological claims and boundaries as
> [`ONE_PAGE_EN.md`](ONE_PAGE_EN.md); changes only the entry hook and the primary
> case-study link.

## English

**Pangkeng Denoising — Four-Gate Null-Misspecification Control under Multiple Testing**

> **Try it in 30 seconds**
> ```bash
> pip install -e .
> python examples/run_six_pack_check.py
> ```
> Deterministic synthetic benchmark (seeds fixed, `n_sim=2000`): **5/5 null-misspecification artifacts blocked, 0/1 pure-null false alarm, 1/1 true signal preserved**. Python 3.10+, standard library only.

Most false discoveries are not caused by bad arithmetic. They are caused by testing a real-looking pattern against the wrong null distribution.

When the null is systematically misspecified, a bias of the same direction and magnitude appears in both halves of the data. Benjamini-Hochberg correction can pass. Out-of-sample replication can pass — the bias replicates by construction. A large enough effect size can pass. Yet the finding is an artifact.

This framework adds a fourth, mechanism-based check:

1. **G1** Benjamini-Hochberg FDR across the tested family
2. **G2** Out-of-sample replication in two disjoint halves
3. **G3** Pre-set effect-size threshold (Cramer's V)
4. **G4** Monte Carlo check against the author-specified mechanism null

Verdicts: `signal`, `noise`, `artifact`, or `indeterminate` — when the mechanism is not supplied, the framework refuses to call a result a signal. A five-checker pre-submission self-check covers capacity, support, pool range, null shape, and time-window alignment.

**Real-world case study:** applied to 22 shortlisted notes from Anthropic's 222 research notes, 19/22 were out of scope for integration into the author's diagnostic chain — including a "perfect-looking" early-warning result blocked only by G4 mechanism mismatch, and an outcome-aware LLM classification blocked by G2. Per-gate evidence and the full write-up are in [`docs/CASE_STUDY_CRYPTO_NOTES.md`](CASE_STUDY_CRYPTO_NOTES.md) and [`examples/case_study_22.json`](../examples/case_study_22.json) in this repository; the underlying published English audit is at `github.com/pangkeng123/crypto-notes-four-gate-audit`.

**Boundary (stated explicitly):** the 22-note audit used the companion implementation `pangkeng123/four-gate-audit` (G2 split-half residual `r > 0.20`, G3 calibrated `V_norm`, G4 external yardstick M1–M4); this package is the Monte Carlo reference implementation. They share the four-gate skeleton and the G4 principle, but the case study is **not** a line-by-line reproduction by this package. It is a self-audit of the author's own shortlist, not an evaluation of the 222 notes' mathematical correctness; the 22 were selected by relevance, not sampled, so no conclusion generalises to the full repository.

Complements `statcheck`, GRIM/SPRITE, and editorial preflight tools on a different layer: the validity of the testing decision chain, not arithmetic or formatting.

**Use case:** authors preparing a quantitative manuscript who want to know whether their finding survives a correctly specified null, before submission.

*Author: pangkeng123 · Independent researcher · Repository: https://github.com/pangkeng123/pangkeng-denoising*

---

## 中文对照（社区分发版）

**胖坑降噪 —— 零分布误设下的多重检验四关控制**

> **30 秒跑通**
> ```bash
> pip install -e .
> python examples/run_six_pack_check.py
> ```
> 确定性合成基准（固定随机种子，`n_sim=2000`）：**5/5 零分布误设假象被拦下，纯零对照 0 误报，真信号阳性对照 1/1 不误杀**。Python 3.10+，零第三方依赖。

多数假发现不是算错，是用错了零分布。

当零分布被系统性误设，同一方向、同一幅度的偏差会同时出现在数据的两半：BH 校正可能过，样本外复现**天然就过**，效应量也可能过 —— 但它是假象。

本框架补上第四关，要求作者明确给出数据生成机制：

1. **G1** BH 多重校正
2. **G2** 两半样本外复现（方向与显著性）
3. **G3** 预设效应量阈值（Cramér's V）
4. **G4** 机制零分布的 Monte Carlo 核对

判定只给四类：`signal` / `noise` / `artifact` / `indeterminate`。不提供机制时，拒绝把结果升级为「真信号」。投稿前五条自查：容量、支持集、候选池范围、零分布形状、时段口径。

**真实案例**：对 Anthropic 222 篇研究笔记中筛出的 22 篇做四关自审，19/22 被判定与诊断链机制不同构；其中前 3 门全过的事前预警结论因机制错配被 G4 拦下，LLM 事后分类的实证计数被 G2 拦下。逐门证据与全文在本仓库 [`docs/CASE_STUDY_CRYPTO_NOTES.md`](CASE_STUDY_CRYPTO_NOTES.md) 和 [`examples/case_study_22.json`](../examples/case_study_22.json)，底层已发布英文审计见 `github.com/pangkeng123/crypto-notes-four-gate-audit`。

**口径边界（明写）**：22 篇审计用的是配套实现 `pangkeng123/four-gate-audit`（G2 分半残差 r>0.20、G3 校准 V_norm、G4 外部标尺 M1–M4），本包是 Monte Carlo 参考实现；共享四关骨架与 G4 原则，但案例**不是本包逐行复现的输出**。它是作者对自己 shortlist 的自审，不是对 Anthropic 222 篇定理正确性的评价；22 篇按相关度挑选而非抽样，结论不可外推至全部 222 篇。

与 statcheck、GRIM、Paperpal 互补：它们查算术、数字一致性与期刊规范，本包查**检验决策链是否经得起正确零分布**。

**适用对象**：投稿前想确认自己的发现不是零分布误设假象的量化作者。

*作者：pangkeng123 · 独立研究者 · 仓库：https://github.com/pangkeng123/pangkeng-denoising*
