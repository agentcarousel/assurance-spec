# 6. Security and privacy

## 6.1 Disclosure defaults (INV-7)

Producers MUST, by default:

- withhold system prompts and record only their digests (`disclosure.system_prompt = digest_only`);
- replace system messages in recorded case inputs with digests, and remove detected credentials
  (`disclosure.test_inputs = redacted`);
- withhold derived artifacts that reproduce prompt text, such as suggested prompt rewrites.

Disclosing more MUST require an explicit producer action, and the result MUST be recorded in
`disclosure`. Publishing a bundle to any registry follows the same defaults.

Test suites built on real personal data, protected health information or customer content SHOULD
NOT be used for evidence that will be shared. Synthetic data is RECOMMENDED.

## 6.2 Bundle handling

Verifiers treat bundles as untrusted input. Section 5, step 1, lists the archive checks. Verifiers
also MUST:

- bound decompressed size and file count;
- never execute bundle content;
- never dereference URIs found in bundles.

## 6.3 Keys

Producers hold their own signing keys. A registry or hosted service MUST NOT be required to hold
or vouch for producer keys. Key distribution and revocation are the relying party's trust policy.
A future RFC may standardize how to find keys. Verification will never depend on it.

Ed25519 is not post-quantum, so minisign signatures count as an integrity check only
([RFC 0002](../rfcs/0002-retire-ed25519.md)). Bundles carry no trusted timestamp, so a relying
party SHOULD treat every Ed25519-signed bundle, whatever its date, as integrity-only until it is
signed again with a post-quantum key.

## 6.4 Threats this specification does not address

- A dishonest producer. A producer can run a weak suite honestly, or fake a run. A signature shows
  who signed, not that the content is true. Independent re-runs and reviewer judgements
  ([section 7](07-trust-profiles.md)) are the answer.
- Suite overfitting: an agent tuned to pass a known suite. Holdout suites and rotation belong in
  profiles.
- Behavior in production. Evidence describes behavior under test. Runtime monitoring is out of
  scope.

## 6.5 Reporting vulnerabilities

See [`../SECURITY.md`](../SECURITY.md).
