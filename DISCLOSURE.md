# Disclosure / 身份披露

> This file is the authoritative statement of roles. It ships with every public artifact.

## Roles / 角色

| Role | Model / 主体 | Responsibility |
|---|---|---|
| Sample generator / 样本生成者 | **GLM-5.3** (Z.ai) | Produced all code samples, verbatim, single-pass, no human revision |
| Spec author / 出题方 | **Hy4 flash** | Authored task specs and collection prompts |
| Analyzer & adjudicator / 分析与裁定 | **Hy4 flash** | Contract design, testing, classification, and final adjudication |

**Spec author = analyzer = Hy4 flash. This is not an independent third-party evaluation.** / **出题方 = 分析者 = Hy4 flash，非第三方独立评测。**

Generator ≠ analyzer (GLM-5.3 produced the code; Hy4 flash analyzed it). / **生成者 ≠ 分析者。**

## Why credibility does not rest on "objectivity" / 可信度为何不靠"客观"

We know the obvious objection: if one model writes the specs and judges the results, it can steer the conclusion. We accept it, and compensate structurally rather than rhetorically:

1. **Dual-window comparison** — the same tasks were re-generated in a fresh window by the same generator (GLM-5.3), and the two independent samples were run side-by-side over 37 identical operations. This surfaced a real disagreement (`verdicts/`, `data/results/dual-window-diff.json`) that contract testing had missed.
2. **Author adjudication trail** — when the two samples disagreed on a "terminal lock" behavior, the author ruled on the spec's intent and logged the ruling. The log is public, including the reasoning.
3. **Overturned claims are preserved** — a "49/49 all-pass" result was later shown to be an artifact of injected test cases covering only two constraint types. We did not delete the old conclusion; we added a correction banner and an index of which conclusion is currently valid (`verdicts/valid-conclusion-index.md`).
4. **Negative results ship too** — static rules missed 8/8 real-project bugs; the universal-detector route was sealed; the checker itself produced 7 false alarms. See `docs/limitations.md`.
5. **The generator knew the samples would be used for defect statistics** — this is an inherent condition of the collection design (the collection prompt is itself a research tool). We record it rather than hide it, and it weakens (not strengthens) any claim of objectivity.

## What we do NOT claim / 我们不主张

- That the errors found are "AI-specific" — they are integration/state-timing faults that any author can produce.
- Any human control group — we did not run one.
- Statistical significance — sample sizes are small (6–60 fragments, 6 components); this is qualitative coverage, not a prevalence study.
- That this is a product — it is a set of methods and evidence for a narrow verifiability guarantee.
