# RFC 0004 — Simplified carousel evidence

- **Status** Open for comment
- **Author** AgentCarousel
- **Comment period** 2026-12-14 through 2026-12-29 inclusive, extended if needed to allow 14 full days after publication of this revision
- **Affects** Charter sections 3–4, carousel index 0.1 and HTML report, verification, conformance vectors

## Summary and motivation

Carouseling an agent produces multiple run records. A buyer comparing configurations needs to see the runs, skipped work and subsequent review decisions together. A custom summary and checksums alone cannot establish how each verdict was obtained. This proposal adds an optional delivery format to layer 4 of the charter. It leaves the meaning and representation of individual runs unchanged.

## Specification

The normative proposal is [Carousel evidence](../spec/09-carousels.md), including one [index schema](../schemas/carousel/0.1/carousel.schema.json) and an [offline report template](../schemas/carousel/0.1/report.html). A carousel declares its own version and embeds unmodified 0.2.x archives. The [valid vector](../conformance/vectors/carousel-0.1/valid/) combines two mock evaluations, a skipped attempt, mixed signature presence and a reviewed case.

## Honesty and compatibility

INV-1 and INV-2 apply to the original bundles. A review can change a derived case outcome only. Original critical failures remain in the member evidence. INV-3, INV-4 and INV-8 preserve provenance, evaluator and limitation records. INV-5 keeps aggregates outside evidence.json. Verification stays offline under INV-6. Under INV-7, carousel producers must separately review attachments, plans and review text for disclosure. Existing disclosures still apply to the original bytes.

A legacy integrity checker can hash the outer manifest without understanding these semantics. Consumers MUST require explicit carousel conformance before relying on aggregates. Existing single-run verifiers and schemas need no changes to read the embedded archives.

## Conformance vectors

The carousel vectors cover index completeness, unsupported versions, duplicate runs, altered members, recursion, duplicate files, planning counts, invalid review targets and transitions, and falsified derived artifacts. The reference verifier recomputes the index, CSV and HTML independently of the producing CLI.

## Alternatives and open questions

Combining multiple configurations into evidence.json violates INV-5. Attaching a report to one arbitrarily selected run gives that run special status and provides no portable verification rules for the others. A remote registry would violate offline verification. This draft therefore uses one self-contained archive.

Feedback is invited on a future signature envelope and reviewer identity credentials. Neither is a prerequisite for this integrity-only format. Record objections and resolutions here before acceptance.
