# 2. Test suites (informative)

This version doesn't define a format for test suites. Evidence names a suite by `test_suite.id`,
`version` and `case_count`, plus the digest of every file in it. A verifier that has the suite
files can confirm the evidence came from them.

A test-suite format is planned for 0.3, through an RFC. Two existing formats will feed it:

- AgentCarousel fixtures: a YAML format with cases, input messages, expected outputs
  (`contains`, `regex`, `json_path`, `golden_diff`, and similar), expected tool sequences with
  `strict`, `subsequence`, or `unordered` ordering, and weighted rubrics with optional
  deterministic `auto_check`s and `critical` items. The schema is published in the AgentCarousel
  repository.
- TEVV-Athlon assessment plans, from the NIST AI 200-2 draft. These organize testing as goals → metrology
  blocks → events. A test suite implements events. A plan maps to an OSCAL Assessment Plan.

What the format should be able to do. These are inputs to the RFC, not requirements on producers
today:

1. Deterministic assertions can express every security-critical expectation without an LLM judge.
2. Prohibited tool calls and authorization boundaries are expressed directly, not only as
   negative output matches.
3. Each case can be marked critical.
4. Expected tool behavior is checked against observed tool calls (INV-3).
5. Human-approval requirements and failure or recovery behavior can be expressed.
