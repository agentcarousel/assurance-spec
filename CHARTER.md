# Charter

Version 0.2.1, a draft. 0.1.0 was released on 2026-11-22, 0.2.0 on 2026-11-29, and 0.2.1 (a
security amendment) in December 2026.

## 1. Goal

Anyone should be able to test an AI agent and produce evidence that someone else can check: without
the tool that produced it, a particular model vendor, a cloud service, or a registry.

The specification is named after AgentCarousel, which started it and maintains it. Using it never
requires an AgentCarousel product, and the AgentCarousel CLI is held to the same conformance tests
as any other implementation. Identifiers start with `https://agentcarousel.com/spec/`
([spec/00](spec/00-conventions.md#identifiers)).

## 2. Principles

1. **No required vendor.** The spec never requires a particular product, model provider, agent
   framework or hosted service.
2. **Report what was tested.** Evidence says what was tested, against which configuration, how
   each check was decided, the result, and what was not tested. It never says an agent is "safe".
3. **Check offline.** Verifying a bundle needs only the bundle, the schemas and the verifier's own
   keys.
4. **Reuse standards.** Use in-toto, OSCAL, OpenTelemetry, NIST and OWASP where they fit, and
   define new structures only for what is specific to testing agents (section 6).
5. **The spec wins.** If the reference implementation disagrees with the spec, the implementation
   has a bug.

## 3. Scope

In scope:

- Identifying the agent and the exact configuration that was tested.
- A record of one test run: cases, checks, how each check was decided, results and limitations.
- Tying that record to the tested files by digest, and packaging it so it can be signed and
  checked offline.
- The steps a verifier takes to decide whether a bundle is intact, signed and conformant.
- Mappings to in-toto, OSCAL, OpenTelemetry and NIST AI RMF.

Out of scope:

- **Safety certification.** A conformant bundle shows that a documented test happened. It doesn't
  show the agent is safe, compliant or fit for a purpose.
- **Runtime enforcement.** Gateways, policy engines and approval workflows can read this evidence,
  but they aren't part of it.
- **Governance or inventory platforms.** They are expected readers of the evidence.
- **Telemetry.** Runtime traces use OpenTelemetry. This spec refers to traces and doesn't redefine
  them.
- **A single trust score.** Any judgement is made against a named, versioned profile (section 7).

## 4. Layers

| Layer | What it covers | Document | Normative in 0.2 |
|---|---|---|---|
| 1. Identity | The agent and the tested configuration | [spec/01](spec/01-agent-identity.md) | Yes |
| 2. Test suites | The tests themselves, referenced by digest | [spec/02](spec/02-test-definitions.md) | No. A test-suite format is planned for 0.3 |
| 3. Results | Cases, checks, outcomes, limitations | [spec/03](spec/03-evidence.md) | Yes |
| 4. Bundle and signature | Manifest, in-toto statement, signature, verification | [spec/04](spec/04-attestation.md), [spec/05](spec/05-verification.md) | Yes |
| 5. Trust | Profiles, judgements, freshness | [spec/07](spec/07-trust-profiles.md) | No. A sketch |

The spec keeps three identities apart and never infers one from another:

- **Agent:** the logical agent, such as `vulnerability-remediator`. It keeps its id across
  deployments.
- **Configuration:** exactly what was tested: the model and snapshot, the system prompt digest, the
  test suite digests, the tools, and the judge settings. The same agent with a different model is a
  different configuration.
- **Run:** one test run and the bundle that records it, named by run id and file digests.

Evidence describes one configuration. When the configuration changes, older evidence no longer
applies to it ([spec/07 §7.3](spec/07-trust-profiles.md#73-freshness)).

## 5. Rules that keep evidence honest

Each rule below closes a common way test evidence overstates what it shows. Every producer MUST
follow them, and every verifier MUST check the ones that can be checked mechanically.

| ID | Rule |
|---|---|
| **INV-1** | A case that wasn't run is reported as `not_tested`, and a check nobody decided is reported as `needs_human_review`. Neither ever counts as passed. Summary counts MUST equal the per-case statuses. |
| **INV-2** | Failed critical cases are counted separately, whatever the overall pass rate. |
| **INV-3** | Every trace says where it came from: `observed`, `mock` or `fixture_expectation`. If tool calls weren't observed, the evidence MUST carry the `tool_calls_not_observed` limitation and MUST NOT support claims about tool use. |
| **INV-4** | Every check says how it was decided: `deterministic`, `golden`, `process` or `llm_judge`. A critical case decided only by an LLM judge MUST carry the `judge_only_assertion` limitation. |
| **INV-5** | `evidence.json` describes exactly one run. Trends or values from other runs MUST NOT appear in it. |
| **INV-6** | Verification needs no network. Schemas resolve locally, and signatures are checked against keys the verifier already has. |
| **INV-7** | System prompts, credentials and sensitive test inputs are left out by default and recorded by digest. Including them is the producer's explicit choice, and the evidence records it. |
| **INV-8** | Limitations are machine-readable (`{code, detail}`), so readers can filter evidence by what it doesn't show. |

## 6. Related standards

| Standard | How this spec uses it |
|---|---|
| [in-toto](https://in-toto.io/) Statement v1 | The wrapper that ties results to the tested files. This spec defines one predicate type, `agent-evaluation`, and maps it to in-toto's generic `test-result` ([spec/08 §8.2](spec/08-interop.md)). |
| OSCAL Assessment Results | How results reach governance tools ([spec/08 §8.3](spec/08-interop.md#83-oscal-assessment-results)). |
| OpenTelemetry GenAI conventions | The source for observed traces. This spec doesn't define a trace format ([spec/08 §8.1](spec/08-interop.md)). |
| NIST AI 200-2 (TEVV-Athlon, draft) | An assessment-plan structure a test suite can implement ([spec/08 §8.4](spec/08-interop.md)). |
| NIST AI RMF 1.0 | Used only for crosswalks, never as a certification basis. Mappings pin the version. |
| OWASP agentic AI guidance | A source of attack scenarios for test suites. |

## 7. Trust

People often merge three different things into one "trust level". This spec keeps them apart:

1. **Bundle status** comes from running the verifier: `verified`, `integrity_only`,
   `nonconformant` or `failed` ([spec/05](spec/05-verification.md#51-result)). No judgement is
   involved.
2. **Profile:** a named, versioned set of requirements for a kind of agent, such as tool-using
   agents or agents that handle sensitive data. Profiles aren't ranked levels. They are planned for
   0.3.
3. **Judgement:** one reviewer's conclusion that a bundle does or doesn't meet a profile version.
   It always names the reviewer, the profile version and the evidence it relied on.

The AgentCarousel registry's tiers (`Experimental` to `Trusted`) and the `certification_track`
field in AgentCarousel fixtures are AgentCarousel's own. Neither is part of this spec.

## 8. What the reference implementation doesn't do yet

The AgentCarousel CLI (`agc`) is the reference implementation. As of 0.14.0:

- **Tool calls are synthesized** from each test's expected tool sequence, not observed. Its bundles
  say so (`fixture_expectation` and the `tool_calls_not_observed` limitation), and they can't
  support claims about how an agent uses tools.
- **Its OSCAL output doesn't follow [spec/08 §8.3](spec/08-interop.md#83-oscal-assessment-results).**
  It is built from run history rather than from `evidence.json`. It records one observation per
  control instead of one per case, and marks every method `TEST`, including LLM-judge scores. Its
  custom properties do use the spec's namespace.
- **Registry tiers** aren't part of this spec (section 7).

This list stays current so that nobody, AgentCarousel included, overstates what the reference
implementation shows.

## 9. Security and privacy

- Prompts, credentials and sensitive test inputs are left out by default (INV-7).
- Verifiers reject bundles with links, path tricks, or files missing from the manifest.
- Producers hold their own signing keys. No registry holds or vouches for them.

See [spec/06](spec/06-security-privacy.md) and [SECURITY.md](SECURITY.md).

## 10. Governance

AgentCarousel maintains the spec for now. It moves to a steering group once others implement it,
and later to independent stewardship. The spec, schemas, verifier and conformance tests stay openly
licensed, and hosted services never get exclusive features. See [GOVERNANCE.md](GOVERNANCE.md),
[VERSIONING.md](VERSIONING.md) and [rfcs/](rfcs/).

## 11. Roadmap

Releases are gated on interoperability, not dates.

| Release | Gate |
|---|---|
| 0.1 (released, now deprecated) | Schemas, text and conformance tests. The reference CLI writes conformant evidence, and the separate Python verifier checks it. |
| 0.2 (released) | `needs_human_review` ([RFC 0001](rfcs/0001-needs-human-review.md)), with schemas and conformance tests. |
| 0.3 | Accepted RFCs for profiles, a test-suite format and DSSE signing. At least one implementation observes tool calls. |
| 0.9 | Someone other than AgentCarousel writes conformant evidence, and two independent verifiers agree on the conformance tests. |
| 1.0 | Identifiers resolve to the published schemas, and outside implementers sit on the steering group. |

The test that matters most: can one organization produce conformant evidence without the
AgentCarousel CLI, and can another check it without the AgentCarousel registry?
