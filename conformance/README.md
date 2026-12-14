# Conformance kit

| File | What it is |
|---|---|
| [`verify.py`](verify.py) | A verifier for [spec/05](../spec/05-verification.md), written separately from the AgentCarousel CLI from the spec text and schemas alone. It needs no network. |
| [Carousel vectors](vectors/carousel-0.1/) | Proposed RFC 0004. Rebuild with `python3 conformance/make_carousels.py`. |
| [`vectors/0.2/`](vectors/0.2/) | Test bundles for version 0.2. Each `expected.json` gives the result and the rule ids a verifier must report. |
| [`vectors/0.1-deprecated/`](vectors/0.1-deprecated/) | The frozen 0.1 tests, for verifiers that still check 0.1. They may be removed in 0.3. |
| [`make_vectors.py`](make_vectors.py) | Rebuilds `vectors/0.2/` from the bundles in [`examples/`](../examples/). |

```bash
uv run --script conformance/verify.py BUNDLE.tar.gz --minisign-pubkey KEY.pub
uv run --script conformance/verify.py --vectors conformance/vectors
```

Run `python3 conformance/make_carousels.py` to regenerate RFC 0004 vectors. The same verifier accepts a carousel archive and reports its index, review history and counts with `--json`.

## How the tests are built

Each invalid test changes one thing in a signed example bundle. When the rule is about what the
documents say (SCH, SEM, XDOC), the generator also rebuilds the in-toto statement and
`MANIFEST.json` to match and drops the signature, as anyone without the signing key could. Those
bundles pass the integrity checks and fail only on the rule being tested.
`sig-001-forged-after-signing` keeps the original signature, to show that this kind of forgery fails
once a key is checked. The signed valid vectors expect `integrity_only`, not `verified`: since
0.2.1 a minisign (Ed25519) signature counts as an integrity check only ([RFC 0002](../rfcs/0002-retire-ed25519.md)).

| Rules | Result | Meaning |
|---|---|---|
| BND-001…004, SIG-001 | `failed` | The bundle can't be trusted at all |
| BND-005, SCH-001, SEM-*, XDOC-* | `nonconformant` | The bundle is intact, but what it says breaks the spec |

## Results

| Implementation | 0.2 (24 tests) | 0.1, deprecated (19 tests) |
|---|---|---|
| `conformance/verify.py` | All pass | All pass, and it reports 0.1 as deprecated |
| AgentCarousel CLI `agc verify` 0.14.0 | Same result as `verify.py` on every test | Same result on every test |

The CLI reports rule ids for SCH, SEM, XDOC and BND-005 failures, and plain messages for integrity
failures. AgentCarousel maintains both tools, so their agreement isn't independent evidence yet
([CHARTER §11](../CHARTER.md#11-roadmap)). A verifier written by someone else is the most useful
contribution this project can get.
