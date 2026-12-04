# Versioning

- **Versions follow Semantic Versioning.** Before 1.0, a minor release (0.x) MAY break
  compatibility, and the CHANGELOG lists every break.
- **Schema identifiers carry the minor version**, for example `…/schemas/0.2/…`. A patch release
  (0.2.x) only clarifies text or fixes schema bugs that no conformant document could have relied
  on. A patch release MAY also lower what a verifier reports for a security reason,
  for example from `verified` to `integrity_only`, through an RFC. It never makes a conformant
  document nonconformant.
- **Documents declare their version** in `spec.version` in `evidence.json` and in the suffix of the
  in-toto `predicateType`. Verifiers MUST reject versions they don't implement, and MUST NOT guess.
- **After 1.0**, a feature stays deprecated for at least one minor release and six months before it
  is removed.

## Deprecated versions

| Version | Deprecated in | What it means |
|---|---|---|
| 0.1 | 0.2.0 | Producers MUST write 0.2. Verifiers MAY still check 0.1 bundles and SHOULD say the version is deprecated. The 0.1 schemas stay published at their identifiers and won't change. The conformance kit keeps its 0.1 tests in `conformance/vectors/0.1-deprecated/` and may drop them in 0.3. |

To move a 0.1 bundle to 0.2, export the same run again with a producer that writes 0.2 (for the
AgentCarousel CLI, version 0.14.0 or later).

Documents that use `https://assurance-spec.invalid/`, a placeholder base used before 0.1.0, are not
any version of this spec, and verifiers MUST reject them.
