# AgentCarousel Specification

A file format for the results of testing an AI agent, and the rules for checking those results.

A test tool runs an agent against a test suite and writes an evidence bundle: a `.tar.gz` that says
what was tested, which model, prompt and test files were used, how each check was decided, what
passed, what failed, and what was not tested. Anyone can then check the bundle on their own
machine, with no network access and without the tool that wrote it.

**Status:** version 0.2.0, a draft. Anything can still change before 1.0. Version 0.1 is
deprecated (see [VERSIONING.md](VERSIONING.md)).

[RFC 0004](rfcs/0004-evidence-collections.md) proposes a separate collection format for multiple original run bundles. It is under review.

## What a bundle contains

```
agentcarousel-evidence-<run>/
├── MANIFEST.json             # SHA-256 of every other file
├── MANIFEST.json.minisig     # optional signature over MANIFEST.json
├── evidence.json             # the run: what was tested, each case's result, what wasn't shown
├── attestation.intoto.json   # an in-toto statement that points at the tested files
└── …                         # anything else the tool wants to include
```

## Try it

You need [uv](https://docs.astral.sh/uv/).

```bash
# Check the example bundle and its signature
uv run --script conformance/verify.py examples/mock-bundle --minisign-pubkey examples/mock-bundle.pub

# Run the conformance tests
uv run --script conformance/verify.py --vectors conformance/vectors
```

## Read the spec

- [spec/00-conventions.md](spec/00-conventions.md): terms used throughout. Start here.
- [spec/03-evidence.md](spec/03-evidence.md): what goes in `evidence.json`.
- [spec/04-attestation.md](spec/04-attestation.md): the bundle layout and signatures.
- [spec/05-verification.md](spec/05-verification.md): the steps a verifier runs.
- The rest: [agent identity](spec/01-agent-identity.md), [test suites](spec/02-test-definitions.md),
  [security and privacy](spec/06-security-privacy.md), [trust and freshness](spec/07-trust-profiles.md)
  (a sketch), and [mappings to other standards](spec/08-interop.md).
- [schemas/0.2/](schemas/0.2/): JSON Schema 2020-12.
- [CHARTER.md](CHARTER.md): goals, scope and roadmap.

## Implementations

| Implementation | What it does | Conformance tests |
|---|---|---|
| [AgentCarousel CLI](https://github.com/agentcarousel/agentcarousel) | Writes bundles (`agc export`) and checks them (`agc verify`). Writes 0.2 from version 0.14.0. | Agrees with `verify.py` on all of them |
| [`conformance/verify.py`](conformance/) | A separate verifier in Python | Passes all of them |

AgentCarousel maintains both, so their agreement doesn't count as independent evidence yet. If you
write a tool that produces or checks these bundles, open an issue and we'll list it.

## License

[MIT](LICENSE) for everything here: text, schemas, code and test data.
