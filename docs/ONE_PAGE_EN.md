# One-page introduction (for distribution)

## English

**Pangkeng Denoising — Four-Gate Null-Misspecification Control under Multiple Testing**

Most false discoveries are not caused by bad arithmetic. They are caused by testing a real-looking pattern against the wrong null distribution.

When the null is systematically misspecified, a bias of the same direction and magnitude appears in both halves of the data. Benjamini-Hochberg correction can pass. Out-of-sample replication can pass — the bias replicates by construction. A large enough effect size can pass. Yet the finding is an artifact.

This framework adds a fourth, mechanism-based check:

1. **G1** Benjamini-Hochberg FDR across the tested family
2. **G2** Out-of-sample replication in two disjoint halves
3. **G3** Pre-set effect-size threshold (Cramer's V)
4. **G4** Monte Carlo check against the author-specified mechanism null

Verdicts: `signal`, `noise`, `artifact`, or `indeterminate` — when the mechanism is not supplied, the framework refuses to call a result a signal.

A deterministic six-pack benchmark reports 5/5 artifact specificity, 0/1 pure-null false alarm, and 1/1 true-signal sensitivity. A five-checker pre-submission self-check covers capacity, support, pool range, null shape, and time-window alignment.

In a real-world case study, the framework was applied to 22 shortlisted notes from Anthropic's 222 research notes: 19/22 were out of scope for integration, including a "perfect-looking" early-warning result blocked only by G4 mechanism mismatch, and an outcome-aware LLM classification blocked by G2. The full audit is public at `github.com/pangkeng123/crypto-notes-four-gate-audit`.

The package complements `statcheck`, GRIM/SPRITE, and editorial preflight tools; it operates on a different layer — the validity of the testing decision chain rather than arithmetic or formatting.

**Use case:** authors preparing a quantitative manuscript who want to know whether their finding survives a correctly specified null, before submission. Python 3.10+, standard library only, open source.

*Author: pangkeng123 · Independent researcher · Repository: https://github.com/pangkeng123/pangkeng-denoising*

---

## 中文对照（一页简介）

**胖坑降噪 —— 零分布误设下的多重检验四关控制**

多数假发现不是算错，是用错了零分布。

当零分布被系统性误设，同一方向、同一幅度的偏差会同时出现在数据的两半：BH 校正可能过，样本外复现**天然就过**，效应量也可能过 —— 但它是假象。

本框架补上第四关，要求作者明确给出数据生成机制：

1. **G1** BH 多重校正
2. **G2** 两半样本外复现（方向与显著性）
3. **G3** 预设效应量阈值（Cramér's V）
4. **G4** 机制零分布的 Monte Carlo 核对

判定只给四类：`signal` / `noise` / `artifact` / `indeterminate`。不提供机制时，拒绝把结果升级为「真信号」。

六包基准测试：5/5 假象识别、纯零对照 0 误报、真信号阳性对照 1/1 不误杀。投稿前五条自查：容量、支持集、候选池范围、零分布形状、时段口径。

真实案例：对 Anthropic 222 篇研究笔记中筛出的 22 篇做四关自审，19/22 被判定与诊断链机制不同构；其中前 3 门全过的事前预警结论因机制错配被 G4 拦下，LLM 事后分类的实证计数被 G2 拦下。完整审计公开于 `github.com/pangkeng123/crypto-notes-four-gate-audit`。

与 statcheck、GRIM、Paperpal 互补：它们查算术、数字一致性与期刊规范，本包查**检验决策链是否经得起正确零分布**。

**适用对象**：投稿前想确认自己的发现不是零分布误设假象的量化作者。Python 3.10+，零第三方依赖，开源。

*作者：pangkeng123 · 独立研究者 · 仓库：https://github.com/pangkeng123/pangkeng-denoising*
