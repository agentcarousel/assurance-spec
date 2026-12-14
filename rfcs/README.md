# RFC process

1. Copy `0000-template.md` to `NNNN-short-title.md`, using the next free number, and open a pull
   request.
2. The RFC stays open for public comment for at least 14 days. Implementers' objections are
   answered in the RFC text.
3. Maintainers (Stage 1) or the steering group (Stage 2) record the decision in the RFC header:
   `accepted`, `rejected`, or `postponed`, with a rationale.
4. An accepted RFC is merged together with its schema changes and conformance vectors. A normative
   change without vectors is not accepted.

## RFCs

| RFC | Status |
|---|---|
| [0001: `needs_human_review`](0001-needs-human-review.md) | In 0.2.0. Open for comment until 2026-12-13; changes from comments go in a later release |

[RFC 0004 — Multi-run evidence collections](0004-evidence-collections.md) is open for comment through 2026-12-28.

## Planned RFCs (0.3)

| Topic | Notes |
|---|---|
| Assurance profiles and dimensions | Depends on observed tool calls. See spec/07 |
| Test-suite format | Combine AgentCarousel fixtures and TEVV-Athlon plans. See spec/02 |
| DSSE-native signing and key discovery | Ed25519, ECDSA-P256, and Sigstore keyless |

Adopted without an RFC: the name **AgentCarousel Specification** and the identifier base
`https://agentcarousel.com/spec/` (2026-11-19).
