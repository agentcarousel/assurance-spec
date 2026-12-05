# RFC 0003: Post-quantum signatures (ML-DSA-87)

- **Status:** open for comment. Ships in 0.3.0 once the comment period has ended and the
  reference verifier and the AgentCarousel CLI implement it.
- **Author(s):** AgentCarousel
- **Comment period:** 2026-12-05 to 2026-12-19 at the earliest
- **Affects:** spec/04 §4.1 and §4.3, spec/05 step 3, step 5 and §5.1, spec/06 §6.3,
  VERSIONING.md, `schemas/0.3/`, `conformance/verify.py`, new conformance vectors

## Summary

Adds a post-quantum signature over `MANIFEST.json`: a [DSSE] envelope stored as
`MANIFEST.json.dsse.json`, signed with ML-DSA-87 ([FIPS 204]). ML-DSA-87 is the only algorithm
that can yield `verified`. Signatures stay optional: an unsigned bundle is still conformant and
reports `integrity_only`. The RFC also defines a key document, a key set that records revoked
keys, and four signature rule ids. The signature rules apply to 0.2 bundles too, so an existing
0.2 bundle can be signed without being exported again.

## Motivation

Since 0.2.1 ([RFC 0002](0002-retire-ed25519.md)), a minisign (Ed25519) signature counts as an
integrity check only, and no signature algorithm yields `verified`. A relying party can confirm
that a bundle's files match its manifest, but not who produced it. This RFC restores `verified`
with a post-quantum algorithm.

The chain of trust stays as it is:

```
signature → MANIFEST.json → attestation.intoto.json → evidence.json → tested artifacts
```

Only the first link changes. The manifest, statement and evidence formats don't change.

## Specification

### Envelope

- A signed bundle carries `MANIFEST.json.dsse.json` next to `MANIFEST.json`. It is a [DSSE] v1
  envelope:

  ```json
  {
    "payloadType": "application/vnd.agentcarousel.manifest+json",
    "payload": "<base64 of the exact bytes of MANIFEST.json>",
    "signatures": [{ "keyid": "sha256:<hex>", "sig": "<base64>" }]
  }
  ```

- `payloadType` MUST be `application/vnd.agentcarousel.manifest+json`.
- `payload` MUST decode (standard base64, with padding) to exactly the bytes of `MANIFEST.json`.
- `signatures` MUST be a non-empty array. Each `sig` is computed over the DSSE pre-authentication
  encoding, `PAE(payloadType, payload bytes)`, as the DSSE protocol defines it.
- `MANIFEST.json.dsse.json` is not listed in the manifest. Like `MANIFEST.json.minisig`, it is
  excluded from the completeness check (step 3, BND-003).
- A bundle MAY carry both `MANIFEST.json.dsse.json` and `MANIFEST.json.minisig`.

### Algorithms

The registry is closed. A verifier MUST reject an algorithm it doesn't recognize.

| `alg` | Status | Can yield `verified` |
|---|---|---|
| `ML-DSA-87` | Defined | Yes |
| `ML-DSA-44` | Reserved, not defined | — |
| `SLH-DSA-SHA2-128s` | Reserved, not defined | — |
| `ES384` (ECDSA P-384, SHA-384) | Reserved, not defined | — |

- `ML-DSA-87` is pure ML-DSA (FIPS 204 ML-DSA.Sign and ML-DSA.Verify) with parameter set ML-DSA-87
  and an empty context string. Producers MAY use the hedged or the deterministic variant. The raw
  public key is 2592 bytes and a signature is 4627 bytes.
- The names follow the IETF JOSE and COSE algorithm names where they exist.
- A reserved name gets defined only by a later RFC. Until then, a verifier treats it like any
  other unrecognized algorithm.
- Ed25519 is not in the registry. Minisign signatures keep their 0.2.1 meaning (see Legacy
  signatures below).

### Key document

A key document names one public key:

```json
{
  "alg": "ML-DSA-87",
  "public_key": "<base64 of the raw public key>",
  "keyid": "sha256:<hex>",
  "purpose": "evidence",
  "created": "2026-12-05T00:00:00Z"
}
```

- `keyid` is `sha256:` followed by the lowercase hex SHA-256 of the ASCII bytes of `alg`, one
  `0x00` byte, and the raw public key. No JSON canonicalization is involved.
- A verifier MUST recompute `keyid` from `alg` and `public_key`, and MUST reject a key document
  whose `keyid` doesn't match.
- `purpose` is `evidence` (signs bundles) or `release` (signs software releases). A verifier MUST
  NOT accept a `release` key for a bundle. Separate keys limit what a lost key can sign.
- `created` is informative. Bundles carry no trusted timestamp, so no verification rule depends on
  a date.
- Key documents allow `x-` extensions.

### Key set and revocation

A key set lists a producer's keys, including revoked ones:

```json
{
  "keys": [
    {
      "alg": "ML-DSA-87", "public_key": "<base64>", "keyid": "sha256:<hex>",
      "purpose": "evidence", "created": "2026-12-20T00:00:00Z",
      "status": "active"
    },
    {
      "alg": "ML-DSA-87", "public_key": "<base64>", "keyid": "sha256:<hex>",
      "purpose": "evidence", "created": "2026-12-05T00:00:00Z",
      "status": "revoked", "revoked_at": "2026-12-20T00:00:00Z", "reason": "rotated"
    }
  ]
}
```

- Each entry is a key document plus `status` (`active` or `revoked`). A revoked entry carries
  `revoked_at` and SHOULD carry `reason`.
- Revocation is absolute. Bundles carry no trusted timestamp, so a verifier can't tell a bundle
  signed before the revocation from one signed after it. A signature by a revoked key never counts.
- A producer MAY publish its key set at a well-known URL. A verifier MUST NOT fetch it during
  verification (INV-6). The relying party obtains it beforehand, through its own trust policy, as
  it does keys today (spec/06 §6.3).

### Verification (spec/05 step 5)

The verifier's trust policy supplies one or more **required keys** (key documents), and optionally
a key set. With no required key, step 5 is skipped and the result can be at most
`integrity_only`.

With required keys, the verifier MUST check, in this order:

1. Each required key has a recognized `alg`, a `keyid` that matches, and purpose `evidence`.
   Otherwise: **SIG-003**.
2. No required key is listed as revoked in the key set. Otherwise: **SIG-004**.
3. `MANIFEST.json.dsse.json` exists. Otherwise: **SIG-001**.
4. The envelope is well formed, its `payloadType` is correct, and its payload equals
   `MANIFEST.json`. Otherwise: **SIG-002**.
5. For each required key, at least one signature in the envelope has that key's `keyid` and
   verifies under it. Otherwise: **SIG-001**.

- **Every required key MUST verify.** A policy that requires two keys is not met by a signature
  from one of them.
- Signatures whose `keyid` matches no required key are ignored. They don't fail the bundle, and
  they don't count toward `verified`.

### Legacy signatures

- A verifier given a minisign public key applies the 0.2.1 rule: a missing or failing
  `MANIFEST.json.minisig` fails SIG-001, and a signature that verifies counts as an integrity check
  only.
- A minisign signature never yields `verified`, alone or alongside a DSSE envelope.

### Rule ids

| Rule | Meaning |
|---|---|
| SIG-001 | A required signature is missing or doesn't verify |
| SIG-002 | `MANIFEST.json.dsse.json` is malformed, has the wrong `payloadType`, or its payload is not exactly `MANIFEST.json` |
| SIG-003 | A required key uses an unrecognized or undefined `alg`, its `keyid` doesn't match, or its purpose isn't `evidence` |
| SIG-004 | A required key is revoked in the key set |

A failure of any SIG rule makes the result `failed`, as step 5 does today.

### Result (spec/05 §5.1)

| Result | Condition |
|---|---|
| `verified` | All steps pass, and step 5 ran with at least one required key and every required key verified a DSSE signature with `ML-DSA-87` |
| `integrity_only` | All steps pass, and step 5 was skipped or passed only with a minisign (Ed25519) signature |

`nonconformant` and `failed` don't change.

### Versioning

VERSIONING.md says verifiers MUST reject versions they don't implement. That stays true for the
evidence, statement and manifest documents. This RFC adds:

- **The signature rules belong to the verifier's version, not the bundle's.** A 0.3 verifier
  applies 0.3 signature rules to every bundle version it implements, including 0.2. A
  `MANIFEST.json.dsse.json` added to a 0.2 bundle doesn't change the bundle's declared version,
  and the 0.2 manifest, statement and evidence stay valid.
- A 0.3 verifier MUST implement 0.2 and 0.3. 0.2 is not deprecated by this release.

### Schemas

- `schemas/0.3/` copies `schemas/0.2/` with the identifiers, `spec.version` and the predicate type
  (`https://agentcarousel.com/spec/predicates/agent-evaluation/v0.3`) changed to 0.3. No other
  field changes.
- New: `dsse-envelope.schema.json`, `key-document.schema.json` and `key-set.schema.json`.
- Producers SHOULD write 0.3.

## Honesty rules

- **INV-6.** Verification still needs no network. Keys and key sets come from the relying party's
  trust policy, never from the bundle or a URL.
- `verified` claims that the bundle was signed by the holder of a trusted key. Limiting it to
  ML-DSA-87 ties that claim to an algorithm designed to stay sound against quantum attacks. No
  invariant changes.

## Compatibility

- **Documents:** every conformant 0.2 bundle stays conformant under a 0.3 verifier. 0.3 documents
  differ from 0.2 only in their version identifiers.
- **Existing 0.2 bundles** can reach `verified` by adding `MANIFEST.json.dsse.json`, without being
  exported again.
- **Verifiers:** a 0.2 verifier doesn't know `MANIFEST.json.dsse.json`. Its completeness check
  (BND-003) treats the file as unlisted and fails the bundle. A producer whose recipients still run
  0.2 verifiers can send an unsigned copy until they upgrade. Relying parties should move to a 0.3
  verifier.
- **AgentCarousel CLI:** 0.15.0 will implement this RFC. `agc keygen` makes keys, `agc export
  --sign-key` and a new `agc sign` write the envelope, and `agc verify --pubkey` checks it.
  Minisign signing is removed.

## Conformance vectors

New, under `conformance/vectors/0.3/`. A committed ML-DSA-87 test key, generated from a fixed seed
and labelled test-only, signs them.

- Valid: a signed 0.3 bundle (`verified`); a 0.2 bundle signed with a 0.3 envelope (`verified`); an
  unsigned 0.3 bundle (`integrity_only`); a bundle with only a minisign signature
  (`integrity_only`).
- Invalid: the manifest changed after signing (SIG-001); the envelope removed while a key is
  required (SIG-001); a payload that isn't the manifest (SIG-002); a wrong `payloadType` (SIG-002);
  a key with an unrecognized `alg` (SIG-003); a key document whose `keyid` doesn't match (SIG-003);
  a `release` key (SIG-003); a revoked key (SIG-004); two required keys, one signature (SIG-001).

The 0.1 and 0.2 vectors don't change.

## Alternatives considered

- **Sign the in-toto statement directly.** Rejected for now: in-toto and Sigstore tools can't
  verify ML-DSA yet, so the gain is small, and it would change the chain of trust.
- **Sigstore keyless signing.** Rejected until Sigstore offers a post-quantum instance.
- **Keep minisign and add a second minisign-style file.** Rejected: minisign has no post-quantum
  algorithm, and DSSE already supports several signatures and algorithms in one envelope.
- **Define ECDSA P-384 as an optional extra signature** (RFC 0002's open question). Reserved
  instead, not defined. Nothing in 0.3 needs it. A later RFC can define it if in-toto or Sigstore
  users need a signature their tools can check.
- **Require a signature on every bundle.** Rejected: an unsigned bundle is still useful as an
  integrity record, and the result `integrity_only` already says what it shows.

## Open questions

- Should a future version add a trusted timestamp, so that revocation can be dated rather than
  absolute? That needs a timestamping or transparency service whose own signatures are
  post-quantum.

[DSSE]: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md
[FIPS 204]: https://csrc.nist.gov/pubs/fips/204/final
