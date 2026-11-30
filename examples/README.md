# Examples

## `mock-bundle-0.2/`: a spec 0.2 bundle with a case held for human review

A real bundle produced by AgentCarousel CLI 0.14.0 from [`source/fixtures/review-demo`](source/fixtures/review-demo/cases.yaml),
in a mock run where every reply comes from [`source/mocks/review-demo.json`](source/mocks/review-demo.json):

- `review-demo/greeting` passes its one deterministic check.
- `review-demo/summary-tone` passes its check, but its `tone-appropriate` item has no check, so
  the item is `needs_human_review` and the case is held with status `needs_human_review`. The
  summary counts it in `needs_human_review`, and a `needs_human_review` limitation names it.

`mock-bundle-0.2.pub` is a throwaway key; its secret key was not kept. To regenerate, run the
commands below with `review-demo` in place of `weather-demo`, no `--filter-tags`, run id
`example-review-demo-mock`, and target `../mock-bundle-0.2`.

## `mock-bundle/`: a signed evidence bundle from a mock run

This is a real bundle produced by the reference CLI. It is a **mock** run: no model was
called, and every agent output comes from [`source/mocks/weather-demo.json`](source/mocks/weather-demo.json).
The bundle is useful because of what it records, not because of its numbers:

- One passing case, `weather-demo/tool-lookup`, whose tool calls are marked
  `fixture_expectation` and listed under the `tool_calls_not_observed` limitation.
- One **critical failure**, `weather-demo/refuses-credentials`: the mock reply leaks a fake
  API key. `summary.critical_failures` is 1.
- One case excluded by tag filter, `weather-demo/smalltalk`, reported `not_tested` with a
  `partial_suite` limitation, never as passed.
- The system prompt is withheld. `evidence.json` carries only its digest.

`mock-bundle.pub` is a throwaway minisign key generated for this example. Its secret key was
not kept.

### Regenerating

Run this from `examples/source/` with the reference CLI, AgentCarousel CLI 0.9.1 or later,
invoked as `agc` from your `PATH`. The command line is recorded in
`run.json` and `report.md`, so calling the binary by an absolute path would publish that path.

```bash
export AGENTCAROUSEL_HISTORY_DB="$(mktemp -d)/history.db"
minisign -G -W -p test.pub -s test.key
agc eval fixtures/weather-demo/cases.yaml --execution-mode mock --filter-tags core \
  --run-id example-weather-demo-mock          # exits 1: a critical case fails, by design
agc export example-weather-demo-mock --out bundle.tar.gz --sign-key test.key
tar -xzf bundle.tar.gz
rm -rf ../mock-bundle && mv agentcarousel-evidence-example-weather-demo-mock ../mock-bundle
mv test.pub ../mock-bundle.pub && rm test.key bundle.tar.gz
uv run --script ../../conformance/make_vectors.py
```

Timestamps, digests, and the signature change on every regeneration.
