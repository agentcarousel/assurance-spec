# 0. Conventions

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**,
**SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** are to be interpreted as described in
BCP 14 ([RFC 2119], [RFC 8174]) when, and only when, they appear in all capitals.

## Terms

| Term | Meaning |
|---|---|
| Producer | Software that runs a test and writes a bundle. |
| Verifier | Software that checks a bundle: is it intact, is it signed by a key the verifier trusts, and does it follow this spec? |
| Consumer | Whoever relies on a verified bundle: a person, a governance tool, an assessor. |
| Bundle | A `.tar.gz` with one top-level directory holding `MANIFEST.json`, the files it lists, and optionally a signature ([section 4](04-attestation.md)). |
| Configuration | Exactly what was tested: model, system prompt, test suite files, tools, judge settings ([section 1.3](01-agent-identity.md#13-configuration-identity)). |
| Case | One test in the suite. Each case has a status such as `passed` or `failed` ([section 3.2](03-evidence.md#32-cases)). |
| Assertion | One check inside a case, with its own outcome ([section 3.3](03-evidence.md#33-assertions)). |
| Held case | A case with status `needs_human_review`: nothing failed, but a person still has to decide at least one check. It doesn't count as passed. |
| Limitation | A machine-readable note about what the evidence doesn't show, such as `mock_execution` ([section 3.4](03-evidence.md#34-limitations)). |
| Statement | `attestation.intoto.json`, an [in-toto](https://in-toto.io/) Statement v1. It names the tested files by digest and carries the predicate. |
| Predicate | The part of the statement that holds the test result. Its type, `predicateType`, is a URL that names the format, for example `https://agentcarousel.com/spec/predicates/agent-evaluation/v0.2`. |

## Identifiers

Every identifier in this spec starts with `https://agentcarousel.com/spec/` (see
[`../schemas/BASE_URI`](../schemas/BASE_URI)). Identifiers are names. Verifiers MUST NOT fetch them
(INV-6) and use local copies of the schemas instead. The website serves a page or a schema at each
one so that a person who looks it up can see what it names.

## Digests

In evidence documents and the manifest, a digest is the lowercase hex SHA-256 of the exact bytes,
prefixed with `sha256:`. In in-toto statements, digests use the in-toto form,
`{"sha256": "<hex>"}`.

## Extensions

Objects that allow extensions accept properties whose names begin with `x-`. Consumers MUST
ignore extensions they don't understand. An extension MUST NOT change the meaning of a standard
property.

[RFC 2119]: https://www.rfc-editor.org/rfc/rfc2119
[RFC 8174]: https://www.rfc-editor.org/rfc/rfc8174
