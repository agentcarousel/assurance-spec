# 3. Evaluation evidence

Schema: [`evidence.schema.json`](../schemas/0.2/evidence.schema.json). File name inside a bundle:
`evidence.json`.

`evidence.json` records exactly one test run of one configuration (INV-5). It MUST NOT contain
values computed from other runs, such as trends or baselines. A producer can put those in other
files in the bundle, labelled as derived.

## 3.1 Structure

| Property | Content |
|---|---|
| `spec` | `{"name": "agentcarousel-spec/evidence", "version": "0.2.x"}` |
| `subject` | `agent` (section 1.2) and `configuration` (section 1.3) |
| `execution` | `run_id`, `mode` (`mock`, `live`, or `batch`), producing `implementation`, timestamps, `repetitions`, `environment` |
| `disclosure` | What sensitive material the bundle carries (section 3.5) |
| `cases` | One entry for every case in the suite, whether it ran or not |
| `summary` | Counts by status, plus `critical_failures` |
| `limitations` | What the evidence doesn't show, in machine-readable form |

## 3.2 Cases

Every case defined by the suite MUST appear exactly once, so `cases.length` equals
`test_suite.case_count`.

| `status` | Meaning |
|---|---|
| `passed` | Ran, and met the producer's pass threshold |
| `failed` | Ran, and at least one assertion failed |
| `error` | The run broke, so the agent's behavior wasn't tested |
| `timed_out` | The run hit its time limit |
| `flaky` | Ran several times with different results |
| `not_tested` | Didn't run. `not_tested_reason` is REQUIRED, and `assertions` MUST be empty |
| `needs_human_review` | Ran and didn't fail, but at least one assertion is `needs_human_review`. The case is held: it doesn't count as passed until a qualified person decides (SEM-009) |

`critical` is true when the case has any critical assertion or the suite marks the case critical.

`trace_sources` says where the case's trace came from (INV-3):

- `model_output`:
  - `observed`: the model under test produced it.
  - `mock`: a prepared reply was used instead of calling a model.
  - `none`: there was no output.
- `tool_calls`:
  - `observed`: the agent made the calls and the producer captured them, for example from
    OpenTelemetry `execute_tool` spans.
  - `fixture_expectation`: the producer copied the calls from the test's own expected sequence.
    The agent didn't make them.
  - `none`: the case has no tool calls.

A `fixture_expectation` trace says nothing about what the agent would call. Checks run against it
only test the test.

## 3.3 Assertions

Each assertion records:

- `kind`: a registered value or an `x-` extension.
- `evaluator_class` (INV-4):
  - `deterministic`: a rule or pattern check.
  - `golden`: comparison with a reference output.
  - `process`: an external program decided.
  - `llm_judge`: a language model decided.
- `outcome`: `pass`, `fail`, `error`, `not_evaluated`, or `needs_human_review`. The last two both
  mean nothing decided the assertion. They differ in what happens next:
  - `needs_human_review`: a qualified person has to decide it. It never counts as a pass. A case
    that would otherwise be `passed` is held with status `needs_human_review`.
  - `not_evaluated`: the producer recorded the assertion and isn't asking anyone to decide it.
    This spec sets no rule for how it affects the case status. Use `needs_human_review` when a
    person has to decide.
- `score`, `weight`, `critical`: optional.

When a judge falls back to a deterministic check for a rubric item, the producer MUST report that
item's `evaluator_class` as `deterministic`.

## 3.4 Limitations

| Code | MUST be present when (semantic rule) |
|---|---|
| `tool_calls_not_observed` | Any case has `trace_sources.tool_calls = fixture_expectation` (SEM-003) |
| `judge_only_assertion` | A critical case has assertions and every one is `llm_judge`. The case id is listed in `cases` (SEM-004) |
| `mock_execution` | `execution.mode = mock` (SEM-005) |
| `partial_suite` | `summary.not_tested > 0` (SEM-006) |
| `needs_human_review` | `summary.needs_human_review > 0`. Every such case id is listed in `cases` (SEM-010) |

Producers MAY add other limitations with `x-` codes. Every limitation has a `detail` written for
people, and MAY list the `cases` it applies to.

## 3.5 Disclosure (INV-7)

- `system_prompt`:
  - `digest_only`: the prompt is withheld, and `configuration.system_prompt.digest` is REQUIRED.
  - `included`: the prompt was deliberately disclosed in the bundle.
  - `not_applicable`: the configuration has no separate system prompt.
- `test_inputs`:
  - `included`: case inputs appear verbatim.
  - `redacted`: system messages and detected secrets are replaced by digests or markers.
  - `excluded`: no case inputs appear.

By default, producers MUST use `digest_only` for the prompt and `redacted` or `excluded` for test
inputs. Disclosing more is an explicit choice, recorded here.

## 3.6 Semantic rules

Verifiers MUST check these rules in addition to the schema. Rule ids appear in verifier output.

| Rule | Check |
|---|---|
| SEM-001 (INV-1) | `summary.total = cases.length = test_suite.case_count`, and each status count equals the number of cases with that status |
| SEM-002 (INV-2) | `summary.critical_failures` equals the number of critical cases whose status is `failed`, `error`, `timed_out`, or `flaky`. A `needs_human_review` case is not a failure |
| SEM-003 (INV-3) | See section 3.4 |
| SEM-004 (INV-4) | See section 3.4 |
| SEM-005 | See section 3.4 |
| SEM-006 (INV-1) | See section 3.4 |
| SEM-007 (INV-4) | If any assertion is `llm_judge`, `configuration.judge` is present |
| SEM-008 | Case ids are unique |
| SEM-009 (INV-1) | A `passed` case has no `needs_human_review` assertion. A `needs_human_review` case has at least one |
| SEM-010 (INV-1) | See section 3.4 |
