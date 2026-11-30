# 4. Bundles and attestation

## 4.1 Bundle layout

A bundle is a `.tar.gz` with exactly one top-level directory. That directory MUST contain:

| File | Schema | Notes |
|---|---|---|
| `MANIFEST.json` | [`evidence-manifest.schema.json`](../schemas/0.2/evidence-manifest.schema.json) | Lists every other file except its own signature |
| `evidence.json` | [`evidence.schema.json`](../schemas/0.2/evidence.schema.json) | Section 3 |
| `attestation.intoto.json` | [`agent-evaluation-statement.schema.json`](../schemas/0.2/agent-evaluation-statement.schema.json) | Section 4.2 |

It MAY contain:

- `MANIFEST.json.minisig`: a detached signature over `MANIFEST.json` (section 4.3).
- Any other files listed in the manifest, such as producer-native run records, reports, or OSCAL
  Assessment Results.

Other files are informative. They don't change what `evidence.json` means.

## 4.2 In-toto statement

`attestation.intoto.json` is an [in-toto](https://in-toto.io/) Statement v1. It names the tested files and carries
the test result as its predicate:

- `predicateType`: `https://agentcarousel.com/spec/predicates/agent-evaluation/v0.2`
- `subject`: the tested files, as in-toto recommends for test results:
  - one subject per `configuration.test_suite.files[*]`, named by its `path`
  - one subject for `configuration.system_prompt`, when present, named by its `path` or
    `system-prompt`
  - each subject's `digest.sha256` equals the hex of the corresponding configuration digest
- `predicate`:
  - `run_id`, `evaluated_at`, and `producer`
  - copies of `agent`, `configuration`, `summary`, and `limitations` that MUST equal those in
    `evidence.json`
  - `evidence_documents`: the digests of `evidence.json` and, optionally, other evidence documents

The predicate MUST NOT contain the digest of `MANIFEST.json`, because the manifest already lists the
statement and the digests would go in a circle. Each file vouches for the next:

```
signature → MANIFEST.json → attestation.intoto.json → evidence.json → tested artifacts
```

Consumers that only understand in-toto's generic `test-result/v0.1` predicate can map this one as
described in [section 8.2](08-interop.md).

## 4.3 Signatures

This version defines one kind of signature: a [minisign] signature over the exact bytes of
`MANIFEST.json`, stored next to it as `MANIFEST.json.minisig`.

- Both the legacy (`Ed`) and prehashed (`ED`) minisign algorithms are allowed.
- Through the chain above, the signature covers the statement and the evidence.

Without a signature, a bundle can only be checked for integrity. Signing keys belong to the
producer. Verifiers get public keys through their own trust policy, never from a URL in the bundle.

Planned for 0.3, through an RFC: a DSSE envelope around the statement, signed with Ed25519 or
ECDSA-P256 keys or with Sigstore keyless signing, so standard in-toto tools can verify the
statement on its own.

[minisign]: https://jedisct1.github.io/minisign/
