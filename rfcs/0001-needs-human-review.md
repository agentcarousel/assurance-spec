# RFC 0001: `needs_human_review` assertion outcome and case status

- **Status:** open for comment, and already in release 0.2.0. It shipped, and AgentCarousel CLI
  0.14.0 adopted it, before the 14-day comment period in [GOVERNANCE.md](../GOVERNANCE.md) ended.
  Comments are still welcome and will be answered here.
- **Author(s):** AgentCarousel
- **Comment period:** 2026-11-29 to 2026-12-13
- **Affects:** spec/03 §3.2, §3.3, §3.4, §3.6; spec/04 §4.2; spec/05 step 7; `schemas/0.2/`

## Summary

Adds `needs_human_review` as an assertion `outcome` and a case `status`, a matching
`summary.needs_human_review` count, a registered `needs_human_review` limitation, and two semantic
rules (SEM-009, SEM-010). An assertion that no check or judge decided is marked as needing a human,
and a case containing one cannot be reported as passed until a human decides.

## Motivation

In 0.1, an assertion nobody decided is `not_evaluated`, and §3.2 does not say how it affects the
case. Producers could report such a case as `passed`. A clinical-scribe run showed the risk: two
rubric criteria had automated checks that covered only part of the criterion. Their checks passed,
and a reader could not tell from the evidence that a human still had to judge them. Producers
worked around it with an `x-` limitation, which verifiers ignore.

## Specification

- **Assertion outcome** `needs_human_review`: no check or judge decided the assertion, and a
  qualified human must. It MUST NOT count as a pass.
- **Case status** `needs_human_review`: executed, the producer did not fail the case, and at least
  one assertion is `needs_human_review`. A case the producer would otherwise report as `passed` MUST
  be reported as `needs_human_review` instead.
- **Summary**: `needs_human_review` is REQUIRED and counts cases with that status (SEM-001).
- **Limitation** `needs_human_review`: MUST be present when `summary.needs_human_review > 0`, listing
  every such case (SEM-010).
- **SEM-009**: a `passed` case has no `needs_human_review` assertion; a `needs_human_review` case
  has at least one. A producer that scores cases by a weighted threshold may hold a case that also
  carries a low-weight `fail` assertion, as it may already report such a case as `passed`.
- **SEM-002** is unchanged in substance: a `needs_human_review` case is not a failure.
- `not_evaluated` stays valid.

## Honesty rules

INV-1 (nothing untested is reported as passed) now covers assertions nobody decided, as well as
cases nobody ran.

## Compatibility

New schema identifiers `schemas/0.2/` and `predicateType` `…/agent-evaluation/v0.2`. 0.1
documents stay valid under 0.1. A 0.1 verifier rejects 0.2 documents as an unsupported version, as
VERSIONING.md requires, and a 0.1 document cannot carry the new values.

## Conformance vectors

All under `conformance/vectors/0.2/`:

- `valid/signed-review-bundle` and `valid/unsigned-review-bundle`: a bundle with a held case.
- `invalid/sem-009-passed-with-needs-review`: a `passed` case containing a `needs_human_review`
  assertion.
- `invalid/sem-010-needs-review-unlabelled`: a held case without the limitation.
- `invalid/sch-001-needs-review-declared-0.1`: a document that declares 0.1 and uses the new values.

## Alternatives considered

- Keep `not_evaluated` and define its case effect in prose only. Rejected: a reader of the evidence
  could not tell "recorded, not decided" from "a human must decide".
- An `x-` limitation only. Rejected: verifiers cannot check it.

## Open questions

- Should a reviewer's later decision be recorded in a follow-up document that references the
  original bundle, rather than by re-exporting?
