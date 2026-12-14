# 9. Evidence collections 0.1.0 (proposed)

This document is part of [RFC 0004](../rfcs/0004-evidence-collections.md). It uses the [specification conventions](00-conventions.md). The collection version is independent of the run specification. Major and minor versions identify a schema family. Patches cannot change the layout or meaning of a valid collection. Implementations MUST reject versions they do not implement.

## Layout and integrity

A collection MUST be a gzip tar with a single directory containing these regular files.

| Path | Meaning |
|---|---|
| MANIFEST.json | [Manifest v1](../schemas/0.2/evidence-manifest.schema.json) covering every other file except its detached signature |
| MANIFEST.json.minisig | Optional signature over the exact outer manifest |
| collection.json | [Index](../schemas/collection/0.1/collection.schema.json) including scope, limitations and member identity |
| reviews.json | [Decision log](../schemas/collection/0.1/reviews.schema.json), empty decisions allowed |
| summary.json | [Derived counts](../schemas/collection/0.1/summary.schema.json) |
| results.csv | Derived per-case comparison |
| report.md | Derived human-readable overview |
| runs/agentcarousel-evidence-RUN_ID.tar.gz | At least two complete original 0.2.x archives |
| attachments/NAME | Optional supplementary files, one path segment per name |

Only these paths are allowed. Apply [BND-001 through BND-004 and SIG-001](05-verification.md) before interpreting contents. Reject duplicate entries, backslashes, paths escaping the root, links, devices, and special files. Limit each archive to 10,000 entries and 512 MiB of expanded file data. Process one member at a time and never expand attachments or accept nested collections. Signatures cover the manifest at their own level only. A provided outer key requires a matching signature. A minisign match reports valid_untrusted and integrity_only, pending post-quantum signing. A missing key yields absent or present_unverified, also integrity_only. The index records signature presence on members without applying the outer key to their producers. A consumer can check a member separately with its own key. No producer identity, clinical validity or compliance verdict follows from collection conformance.

## Offline verification

1. **COL-001.** Require the exact declared collection version 0.1.0. Validate all three JSON documents against the local schemas. Content outside those schemas is invalid.
2. **COL-002.** Verify each run under its declared 0.2.x schema, including its manifest, evidence, statement and semantic rules. Reject duplicate run IDs or duplicate case IDs in a run. Require exactly one index record per member, sorted by ascending run ID. Copy subject, limitations, execution mode, run ID and spec version from the member. Use the exact relative archive path shown above. Hash the original compressed bytes. Compute the run-set ID as the prefixed SHA-256 of the concatenated ASCII member digest strings, each including its sha256: prefix and one trailing LF, in index order. This identifies a set of run bytes. Use the manifest digest to distinguish revisions of the plan, review log or attachments.
3. **COL-003.** The plan describes intended groups. With no groups, report planned and unexecuted as null. Otherwise group IDs MUST be unique, each member MUST occur exactly once in the group assignments, and each planned count MUST cover its members. Groups with zero executions are allowed. Do not infer an observed configuration from a plan. Preserve unknowns and report scope limitations.
4. **COL-004.** Apply decisions in array order to a copy of the original per-run case statuses. Each decision MUST identify a member and case, name the current status as original, and supply a different revised status. Both must be passed, failed, flaky or needs_human_review. Never turn an error, timeout or unexecuted case into a pass. Keep rationale, method and available provenance with every change. These are review claims. Verification checks consistency, not the truth of a review.
5. **COL-005.** Recompute the following outputs and compare JSON values and exact CSV and Markdown bytes. Reject inconsistent outputs even when the manifest hashes match.

## Derived outputs

Count executed archives and classify a run as an error if any case has status error or timed_out. Completed means executed minus those errors. It does not imply all cases ran or passed. Planned equals the sum of group plans when known. Unexecuted equals planned minus executed. Original and reviewed are separate case histograms including zero counts for all seven statuses. Repeat for each group sorted by ID. Counts are descriptive. No weighting or common scoring threshold across configurations is implied.

CSV and Markdown use UTF-8, LF line endings and a final LF. CSV starts with the literal header below, then one row per case sorted by run ID and case ID in Unicode scalar order. Use an empty group ID when none was supplied. Double-quote every data field, doubling embedded quotes. Prefix a field with a single apostrophe if its first non-whitespace character is one of =, +, - or @.

```text
run_id,group_id,case_id,original,reviewed
```

Use this exact report template, replacing placeholders with decimal totals, the prefixed run-set ID and the word unknown for a missing plan. Replace each ␠ with one space.

```text
# Evidence collection

Run set: `{id}`

Planned: {planned}␠␠
Executed: {executed}␠␠
Completed: {completed}␠␠
Errors: {errors}

Original passing cases: {original.passed}␠␠
Reviewed passing cases: {reviewed.passed}

See collection.json for scope, configurations and limitations, summary.json for all outcomes, results.csv for cases and reviews.json for review history.
```
