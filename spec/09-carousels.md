# 9. Carousel evidence 0.1.0 (proposed)

This document is part of [RFC 0004](../rfcs/0004-evidence-carousels.md). It uses the [specification conventions](00-conventions.md). The carousel version is independent of the run specification. Major and minor versions identify a schema family. Any structural or semantic change to the index or standardized report contract MUST change the carousel schema version. Patches cannot change the layout or meaning of a valid carousel. Implementations MUST reject versions they do not implement.

## Layout and integrity

A carousel MUST be a gzip tar with a single directory named `agentcarousel-evidence` containing these regular files.

| Path | Meaning |
|---|---|
| MANIFEST.json | [Manifest v1](../schemas/0.2/evidence-manifest.schema.json) covering every other file except its detached signature |
| MANIFEST.json.minisig | Optional signature over the exact outer manifest |
| report.html | Offline, printable entry point |
| evidence/carousel.json | [Index](../schemas/carousel/0.1/carousel.schema.json) with plan, member identities, ordered reviews and summary |
| evidence/results.csv | Derived per-case comparison |
| evidence/runs/agentcarousel-evidence-NNN.tar.gz | At least two unchanged 0.2.x archives, numbered from 001 in index order, decimal padded to at least three digits |
| attachments/NAME | Optional supplementary files, one path segment per name |

Only these paths are allowed. Apply [BND-001 through BND-004 and SIG-001](05-verification.md) before interpreting contents. Reject duplicate entries, backslashes, paths escaping the root, links, devices, and special files. Limit each archive to 10,000 entries and 512 MiB of expanded file data. Process one member at a time and never expand attachments or accept nested carousels. Signatures cover the manifest at their own level only. A provided outer key requires a matching signature. A minisign match reports valid_untrusted and integrity_only, pending post-quantum signing. A missing key yields absent or present_unverified, also integrity_only. The index records signature presence on members without applying the outer key to their producers. A consumer can check a member separately with its own key. No producer identity, clinical validity or compliance verdict follows from carousel conformance.

## Offline verification

1. **CAR-001.** Require the exact declared carousel version 0.1.0. Validate the index against the local schema. Content outside those schemas is invalid.
2. **CAR-002.** Verify each run under its declared 0.2.x schema, including its manifest, evidence, statement and semantic rules. Reject duplicate run IDs or duplicate case IDs in a run. Require exactly one index record per member, sorted by ascending run ID. Copy subject, limitations, execution mode, started_at, finished_at (null when missing), run ID and spec version from the member. Use the exact relative archive path shown above. Hash the original compressed bytes. Compute the run-set ID as the prefixed SHA-256 of the concatenated ASCII member digest strings, each including its sha256: prefix and one trailing LF, in index order. This identifies a set of run bytes. Use the manifest digest to distinguish revisions of the plan, review log or attachments.
3. **CAR-003.** The plan describes intended groups. With no groups, report planned and unexecuted as null. Otherwise group IDs MUST be unique, each member MUST occur exactly once in the group assignments, and each planned count MUST cover its members. Groups with zero executions are allowed. Do not infer an observed configuration from a plan. Preserve unknowns and report scope limitations.
4. **CAR-004.** Apply decisions in array order to a copy of the original per-run case statuses. Each decision MUST identify a member and case, name the current status as original, and supply a different revised status. Both must be passed, failed, flaky or needs_human_review. Never turn an error, timeout or unexecuted case into a pass. Keep rationale, method and available provenance with every change. These are review claims. Verification checks consistency, not the truth of a review.
5. **CAR-005.** Recompute the following outputs and compare JSON values and exact CSV and HTML bytes. Reject inconsistent outputs even when the manifest hashes match.

## Derived outputs

Count executed archives and classify a run as an error if any case has status error or timed_out. Completed means executed minus those errors. It does not imply all cases ran or passed. Planned equals the sum of group plans when known. Unexecuted equals planned minus executed. Original and reviewed are separate case histograms including zero counts for all seven statuses. Repeat for each group sorted by ID. Counts are descriptive. No weighting or common scoring threshold across configurations is implied.

CSV and HTML use UTF-8, LF line endings and a final LF. CSV starts with the literal header below, then one row per case sorted by run ID and case ID in Unicode scalar order. Use an empty group ID when none was supplied. Double-quote every data field, doubling embedded quotes. Prefix a field with a single apostrophe if its first non-whitespace character is one of =, +, - or @.

```text
run_id,group_id,case_id,original,reviewed
```

## Report contract

Use the exact UTF-8 [template](../schemas/carousel/0.1/report.html) and the rendering algorithm in [render](../conformance/carousel.py), including labels, separators and empty states. Insert the ten slots marked `@@` once in order. Escape dynamic text in HTML text context, encoding ampersand, less-than, greater-than, double quote and apostrophe as `&amp;`, `&lt;`, `&gt;`, `&quot;` and `&#x27;`. Render unknown values explicitly. Do not load scripts or external resources.

1. Overview uses the supplied scope and distinct sorted start dates as recorded, without time zone conversion.
2. Results shows run counts and original and reviewed case histograms separately. Interrupted means the run error count.
3. Configurations group by equality of the entire member subject and execution mode, in first index appearance order. Show the recorded agent, provider, model, suite and mode. Planned group labels never supply missing observations.
4. Consistency compares case IDs with at least two observations per configuration. Exclude untested cases and unknown models. Count IDs with more than one distinct status before and after review.
5. Review history lists decisions in application order with method, rationale and provenance.
6. Limitations lists distinct sorted plan and member details and flags missing finish times.
7. Verification shows the run-set ID, actual detached signature presence and instructions. Presence MUST NOT imply a signature check or authenticity.

The plan and review log are publisher inputs. An omitted plan uses scope `Explicitly supplied runs`, no groups and one limitation with code `plan_unknown` and detail `No planned counts supplied.` An omitted review log has an empty decisions array. Supplementary files require explicit inclusion. The default archive contains none.
