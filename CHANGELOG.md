# Changelog

## [Unreleased]

## [0.2.1] (draft): security amendment

### Security
- **Moving to post-quantum signatures** ([RFC 0002](rfcs/0002-retire-ed25519.md)). Until 0.3,
  a minisign (Ed25519) signature counts as an integrity check only, so 0.2 bundles can't reach
  `verified`. A missing or mismatched signature still
  fails SIG-001. Updated: spec/04 §4.3, spec/05 step 5 and §5.1, spec/06 §6.3.
- `verify.py` reports a matching minisign signature as `valid_untrusted` and the result as
  `integrity_only`. The signed vectors (`signed-mock-bundle`, `signed-review-bundle`, and the
  0.1 `signed-mock-bundle`) now expect `integrity_only`.

### Changed
- VERSIONING.md lets a patch release lower what a verifier reports for a security reason,
  through an RFC, without making any conformant document nonconformant.
- The planned 0.3 signing RFC moves from Ed25519, ECDSA-P256 and Sigstore keyless to ML-DSA-87.
- The schemas don't change; documents still declare `0.2.x`.

## [0.2.0] — 2026-11-29 (draft)

### Added
- `needs_human_review` ([RFC 0001](rfcs/0001-needs-human-review.md)): an assertion outcome and a
  case status for checks a person still has to decide. A held case never counts as passed.
  `summary.needs_human_review` is required, and a `needs_human_review` limitation lists the held
  cases.
- Rules SEM-009 (a case's status agrees with its assertions) and SEM-010 (the limitation lists every
  held case).
- `schemas/0.2/` and `predicateType` `https://agentcarousel.com/spec/predicates/agent-evaluation/v0.2`.
  Verifiers pick schemas by the version a bundle declares.
- A full set of 0.2 conformance tests in `conformance/vectors/0.2/`, built from two new example
  bundles made with AgentCarousel CLI 0.14.0: `examples/mock-bundle` (a critical failure, an untested
  case, synthesized tool calls) and `examples/review-bundle` (a held case).
- A glossary in spec/00.

### Deprecated
- Version 0.1. Producers must write 0.2. Verifiers may still check 0.1 and should say it is
  deprecated; `verify.py` now does. The 0.1 schemas stay published and frozen. The 0.1 tests moved
  to `conformance/vectors/0.1-deprecated/`, and the 0.1 example bundle was removed (it is in the
  v0.1.0 tag).

### Changed
- RFC 0001 was adopted, and 0.2.0 released, before its 14-day comment period ended. Comments are
  still open until 2026-12-13 and will be answered in the RFC. A change they require will ship in a
  later release.
- The CHARTER roadmap gate for 0.2 (profiles, a test-suite format, DSSE signing, observed tool
  calls) now applies to 0.3.
- The CHARTER and README were rewritten in plainer language. Product history was removed, and the
  CHARTER's reference implementation section now lists only what the CLI doesn't do yet.
- spec/08 §8.2 lists `needs_human_review` cases under `WARNED` when mapping to in-toto
  `test-result`.

## [0.1.0] — 2026-11-22 (draft)

First tagged release. Draft: nothing is stable before 1.0 (see [VERSIONING.md](VERSIONING.md)).

### Changed
- Reference implementation status refers to AgentCarousel CLI 0.10.1, the current release, which
  agrees with `conformance/verify.py` on all 19 vectors.
- The name **AgentCarousel Specification** and the identifier base are adopted; the planned RFC on
  the final name and identifier hosting is dropped.
- Mentions of in-toto link to https://in-toto.io/.
- Licensed under MIT throughout (`LICENSE`). Replaces Apache-2.0 OR MIT for schemas, code and
  test vectors, and CC BY 4.0 for the specification prose.
- Named the **AgentCarousel Specification**, replacing the working codename.
- Identifiers moved to the base `https://agentcarousel.com/spec/`: schema `$id`s,
  `predicateType` `https://agentcarousel.com/spec/predicates/agent-evaluation/v0.1`, and
  `spec.name` `agentcarousel-spec/evidence`. The provisional base `https://assurance-spec.invalid/`,
  emitted only by AgentCarousel CLI 0.9.0, is retired; documents that use it are an unsupported
  draft. The example bundle and conformance vectors were regenerated with AgentCarousel CLI 0.9.1.

### Added
- Architecture and technical charter v0.1, with honesty invariants INV-1 to INV-8.
- Specification prose: identity, test definitions (informative), evidence, attestation,
  verification, security and privacy, trust and freshness (sketch), and interoperability mappings.
- JSON Schemas (2020-12): agent, evidence, evidence manifest, agent-evaluation predicate, and
  statement.
- Governance, versioning, RFC process, security policy, and contribution guide.
- Conformance kit: a separate Python verifier (`conformance/verify.py`, with pure-Python minisign
  `Ed`/`ED` verification), 19 valid and invalid vectors with expected rule ids, and a generator.
- Signed example bundle from a mock run of the reference CLI (`examples/mock-bundle`).
- CI: metaschema check, vectors, example verification, and vector freshness.
