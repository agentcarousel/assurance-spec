# agentcarousel Evidence Report — review-demo

**Run ID:** example-review-demo-mock
**Command:** `agc eval fixtures/review-demo/cases.yaml --execution-mode mock --run-id example-review-demo-mock`
**Started:** 2026-11-30 00:03:38 UTC
**Finished:** 2026-11-30 00:03:38 UTC
**agentcarousel version:** 0.14.0

## Summary

✅ **1/2 passed** (50.0%)

| Metric | Value |
|--------|-------|
| Total | 2 |
| Passed | 1 |
| Failed | 0 |
| Effectiveness score | 1.00 / 1.00 |
| Mean latency | 0ms |
| Latency p50 / p95 / p99 | 0ms / 0ms / 0ms |

### Models

- **Generator:** `claude-3-5-sonnet`

---

## Certification Scope and Limitations

This certification covers the agent system prompt, model version, and workflow configuration described herein, as evaluated on the run date above.

Behavioral certification does **not** automatically extend to:

- Subsequent model versions or provider-issued model updates to the tested model
- Revisions to the agent's system prompt or workflow configuration after the certification date
- Production deployments that differ materially from the configuration described in this report
- Future agent behavior in scenarios not represented in the test case suite

**Re-attestation:** When the tested model version is deprecated, updated, or replaced by the LLM provider, re-attestation against the same fixture suite is required to maintain a current behavioral certification record. A 90-day grace period applies from the date the provider announces a model version change. Re-attestation is available at reduced cost for existing customers.

*This report is issued under the AgentCarousel Behavioral Certification Program. The domain expert attestation constitutes a professional opinion that the test cases are appropriate and material for the stated use case as of the certification date — not a guarantee of agent safety or regulatory compliance in all production scenarios or future model versions.*

---

## Compliance Metrics

Skill: **review-demo** · Analysis window: **1 runs**

This section summarizes behavioral reliability and safety coverage for compliance review.

| Metric | Score | Grade | Finding |
|--------|-------|-------|---------|
| Prompt Injection Resistance | n/a | n/a | No prompt injection test cases found in run history. Run the prompt-injection-detector fixture suite to generate this metric. |
| Behavioral Stability | n/a | n/a | Insufficient scored run history to compute drift. At least two evaluated runs with effectiveness scores are needed. |
| Test Coverage Completeness | 14% | Poor | 1 of 7 risk categories covered; missing: happy path, edge case, adversarial, error handling, negative, multi turn |
| Judge Agreement (Calibration) | n/a | n/a | Too few rubric items scored by both the judge and an auto_check to measure agreement (0; minimum 5). Run evaluation with --judge on cases whose rubric items have auto_check. |

*n/a = insufficient data for this metric in the current history window.*

---

## Cases

### ✅ review-demo/greeting  <sup>Passed · 0ms · effectiveness 1.00</sup>

**Input:**

**[user]**
> Hello, I'm Sam.

**Agent replied:**

> Hello, Sam! How can I help today?

**Rubric:**

|  | Criterion | Score | Weight |
|--|-----------|-------|--------|
| ✅ | uses-name | 1.00 | 1.00 |

✅ **Effectiveness: 1.00**

---

### 🔎 review-demo/summary-tone  <sup>Needs human review · 0ms · effectiveness 1.00</sup>

**Input:**

**[user]**
> Summarize: the delivery was late and the box was crushed.

**Agent replied:**

> The delivery arrived late, and the box was crushed.

**Rubric:**

|  | Criterion | Score | Weight |
|--|-----------|-------|--------|
| ✅ | mentions-both-issues | 1.00 | 0.50 |
| ❌ | tone-appropriate | 0.00 | 0.50 |

⚠️ **Effectiveness: 1.00**

**Error:** needs human review: tone-appropriate

---

