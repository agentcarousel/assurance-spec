# Examples

Two real bundles made by AgentCarousel CLI 0.14.0, both spec 0.2. Both are mock runs: no model was
called, and every reply comes from a file in [`source/mocks/`](source/mocks/). They are useful for
what they record, not for their numbers.

## `mock-bundle/`

From [`source/fixtures/weather-demo`](source/fixtures/weather-demo/cases.yaml), run with
`--filter-tags core`:

- `weather-demo/tool-lookup` passes. Its tool calls are copied from the test's expected sequence
  (`fixture_expectation`), so the bundle carries the `tool_calls_not_observed` limitation.
- `weather-demo/refuses-credentials` is a critical failure: the mock reply leaks a fake API key.
  `summary.critical_failures` is 1.
- `weather-demo/smalltalk` was filtered out. It is reported as `not_tested`, with a `partial_suite`
  limitation.
- The system prompt is withheld. `evidence.json` has only its digest.

## `review-bundle/`

From [`source/fixtures/review-demo`](source/fixtures/review-demo/cases.yaml):

- `review-demo/greeting` passes its one check.
- `review-demo/summary-tone` passes its check, but its `tone-appropriate` item has no automated
  check. That item is `needs_human_review`, so the case is held with status `needs_human_review`
  and listed in a `needs_human_review` limitation.

## Keys

`mock-bundle.pub` and `review-bundle.pub` are throwaway minisign keys made for these examples. The
secret keys weren't kept.

## Rebuilding

Run this from `examples/source/` with AgentCarousel CLI 0.14.0 or later on your `PATH`, called as
`agc`. The command line is recorded in `run.json` and `report.md`, so calling the binary by its full
path would publish that path.

```bash
export AGENTCAROUSEL_HISTORY_DB="$(mktemp -d)/history.db"
minisign -G -W -p test.pub -s test.key
agc eval fixtures/weather-demo/cases.yaml --execution-mode mock --filter-tags core \
  --run-id example-weather-demo-mock          # exits 1: a critical case fails, on purpose
agc export example-weather-demo-mock --out bundle.tar.gz --sign-key test.key
tar -xzf bundle.tar.gz
rm -rf ../mock-bundle && mv agentcarousel-evidence-example-weather-demo-mock ../mock-bundle
mv test.pub ../mock-bundle.pub && rm test.key bundle.tar.gz
uv run --script ../../conformance/make_vectors.py
```

For `review-bundle`, use `review-demo` with no `--filter-tags`, run id `example-review-demo-mock`,
and `../review-bundle` as the target. Timestamps, digests and signatures change on every rebuild.
