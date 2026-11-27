# Limitations & Negative Results / 诚实边界

> These are published **together with** the positive findings, never separately.

1. **Sparse, not prevalent.** 2 genuine bugs in 168 baseline cases (~1%); 3 cumulative after dual-window rerun. This does not establish any "dominant AI error mode". We actively reject that framing.

2. **Not AI-specific.** All genuine defects are state/timing faults in method composition — any human author can produce them. We use AI-generated samples as a *test supply*, not as evidence of a new error class. No human control group was run.

3. **Checker fallibility.** Meta-verification caught 7 tester-side errors, but the golden reference is also authored by us. "All-pass on injected cases" proved only coverage of the injected types, not contract completeness — a "49/49" result was overturned by a second sample.

4. **No generalization.** The runtime instrumentation works per failure type (`one specialized handler per bug class`). The universal-detector route was sealed after the sample threshold was not met; we did not keep re-rolling samples.

5. **Static route falsified.** Toy syntactic rules: 100% on self-made examples, 8/8 miss on SWE-bench real projects. Reported as a failed route, not a partial success.

6. **Small scale.** Aggregation evidence: 6 + 6 components, a handful of orders. Failure-type coverage (T1–T6) is qualitative, not statistically significant.

7. **Identity conflict.** Spec author = analyzer = Hy4 flash; not a third-party evaluation. The generator knew the samples would be used for defect statistics. Our countermeasures (dual-window + public adjudication + preserved overturns) are structural, not a claim of objectivity. See `../DISCLOSURE.md`.

8. **No product claim.** This is a method and an evidence set, not a deployable general-purpose tool.
