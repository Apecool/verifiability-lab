# Findings / 核心结论

## What we tested

Can behavioral contracts, externalized from code, catch real defects in AI-generated code fragments — and do those defects have an "AI-specific" signature?

## Headline findings

### 1. Static analysis misses the bugs that matter here
L1 explicit cases (168) + L2 AST scanning found that the genuine defects were **state/timing faults in method interactions**: snapshot timing (copy vs reference) and slice basis (first N vs last N). Each method is individually correct; the fault lives in composition. Static scanning of single methods cannot see it.

### 2. The errors are sparse
After removing tester/tool errors via golden-reference meta-verification, only **2 genuine bugs** remained in the baseline — about 1% of cases. This is decisive evidence *against* the claim that AI code is riddled with a distinctive error class.

### 3. The checker itself is a source of error
7 of the flagged cases were bugs in our own tests/tools (bracket errors, treating an old marker as a permanent empty range, misreading `close` semantics). Meta-verification caught them. Lesson: a test result is only as trustworthy as the checker behind it.

### 4. Toy rules do not survive real projects
A static syntactic rule that scored 100% on self-made examples missed **all 8** SWE-bench real-project instances. We closed that route rather than rebranding it as "partial success".

### 5. A second independent sample found what injection tests missed
After removing implementation hints and giving only behavioral contracts, a "49/49 all-pass + 7/7 injected faults caught" result looked clean. Running a freshly generated second sample side-by-side (37 operations) exposed a genuine disagreement: a "terminal lock" spec that sample 1 violated and sample 2 honored. The 7 injected cases covered only copy/slice constraints — never lock behavior. Author adjudication confirmed the bug.

### 6. Aggregation creates its own gap class
When independently-correct components (6 in A1, 6 in A2) are composed into a service, interface gaps appear that no single-component check predicts — a lossy coupon/discount conversion among them. The failure taxonomy T1–T6 is fully covered across A1+A2. This is an integration problem, not an "AI wrote bad code" problem.

## Bottom line

The reusable asset is not a detector. It is a **verifiability guarantee for AI fragments**: externalized contracts + meta-verification + dual-sample comparison + differential localization, scoped to specific failure modes. See [limitations.md](limitations.md) for where it stops.
