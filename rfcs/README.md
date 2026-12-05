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
| [0002: Retire Ed25519 ahead of post-quantum signatures](0002-retire-ed25519.md) | Open for comment until 2026-12-18. Ships in 0.2.1 |
| [0003: Post-quantum signatures (ML-DSA-87)](0003-post-quantum-signatures.md) | Open for comment until at least 2026-12-19. Ships in 0.3.0 once implemented |

## Planned RFCs (0.3)

| Topic | Notes |
|---|---|
| Assurance profiles and dimensions | Depends on observed tool calls. See spec/07 |
| Test-suite format | Combine AgentCarousel fixtures and TEVV-Athlon plans. See spec/02 |

Adopted without an RFC: the name **AgentCarousel Specification** and the identifier base
`https://agentcarousel.com/spec/` (2026-11-19).
