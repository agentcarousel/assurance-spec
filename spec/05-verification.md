# 5. Verification procedure

A verifier needs only the bundle, the schemas for the version the bundle declares (for example
[`schemas/0.2/`](../schemas/0.2/)), and optionally a public key it already trusts. It MUST NOT use
the network (INV-6). Each step names the rule id to report when it fails.

1. **Unpack safely (BND-001).** Reject the bundle if it has more than one top-level directory, any
   absolute path, any `.` or `..` path segment, a symbolic or hard link, a device file, or a path
   that escapes the top-level directory.
2. **Manifest (BND-002).** Parse `MANIFEST.json` and validate it against the manifest schema.
3. **Completeness (BND-003).** The set of regular files, excluding `MANIFEST.json` and
   `MANIFEST.json.minisig`, MUST equal the set of manifest `path`s.
4. **Integrity (BND-004).** Each file's SHA-256 MUST equal its manifest entry.
5. **Signature (SIG-001).** If the verifier has a trusted key, `MANIFEST.json.minisig` MUST exist
   and verify, including the global signature over the trusted comment. A signature that is
   missing or doesn't verify fails this step. Since 0.2.1, a minisign (Ed25519) signature that
   verifies counts as an integrity check only, pending post-quantum signatures
   ([§4.3](04-attestation.md#43-signatures), [RFC 0002](../rfcs/0002-retire-ed25519.md)). The
   verifier MUST NOT report `verified` on the strength of it, and SHOULD say why. If the
   verifier has no key, skip this step and do not report the result as authenticated.
6. **Required documents (BND-005).** `evidence.json` and `attestation.intoto.json` MUST be present
   and listed.
7. **Schemas (SCH-001).** Validate `evidence.json` and `attestation.intoto.json` against the
   schemas of the version they declare (`spec.version` and the `predicateType` suffix), resolving
   `$ref`s locally only. A verifier picks the schemas by that declaration and MUST reject a version
   it doesn't implement. Version 0.1 is deprecated: a verifier MAY still check 0.1 bundles and
   SHOULD say in its output that the version is deprecated. A 0.1 document can't carry
   `needs_human_review`, because the 0.1 schemas don't allow it.
8. **Semantics (SEM-001 … SEM-010).** Apply the rules in [03-evidence.md §3.6](03-evidence.md#36-semantic-rules).
9. **Cross-document consistency (XDOC-001 … XDOC-003).**
   - XDOC-001: `predicate.evidence_documents` contains `evidence.json`, and every listed digest
     equals the file's actual digest.
   - XDOC-002: `predicate.agent`, `configuration`, `summary`, and `limitations` equal those in
     `evidence.json`. `predicate.run_id` equals `execution.run_id`.
   - XDOC-003: the statement subjects are exactly the suite files plus the system prompt, if
     present, with digests matching the configuration.

## 5.1 Result

| Result | Condition |
|---|---|
| `verified` | All steps pass, and step 5 ran with a trusted key and a signature algorithm this version trusts. 0.2.1 trusts none, so a 0.2 bundle can't reach `verified` until a 0.3 signature is added to it |
| `integrity_only` | All steps pass, and step 5 was skipped or passed only with an Ed25519 (minisign) signature |
| `nonconformant` | Steps 1–5 pass, but a schema, semantic, or cross-document rule fails |
| `failed` | Any of steps 1–5 fails |

`verified` means the bundle is intact, was signed by the key holder, and follows this spec's
honesty rules. It doesn't mean the agent is safe or that the tests were good enough. Those are
questions for profiles and reviewers ([section 7](07-trust-profiles.md)).
