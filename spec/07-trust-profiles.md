# 7. Trust, profiles, and freshness (sketch, not normative)

This section describes where the spec is heading, so that today's bundles don't conflict with it.
The normative text will come through RFCs, planned for 0.3.

## 7.1 Three separate things

1. **Bundle status** comes from running the verifier: `verified`, `integrity_only`,
   `nonconformant` or `failed` ([section 5.1](05-verification.md#51-result)).
2. **Profile:** a named, versioned set of requirements for a kind of agent, such as
   informational agents, tool-using agents, agents that handle sensitive data, agents that act on
   their own, or agents that run critical systems. Profiles aren't ranked levels. A profile might
   say which checks must be deterministic, how much of each threat category the suite must cover,
   whether tool calls must be `observed`, and how many configuration changes old evidence can
   survive.
3. **Judgement:** one reviewer's conclusion that a bundle meets, partly meets or doesn't meet a
   profile version, or that the evidence is insufficient or stale. A judgement names the reviewer,
   the profile version, the evidence digests it relied on, and any exceptions. A consumer can
   always apply a stricter policy.

## 7.2 Dimensions

Separate scores are planned for areas such as reliability, security, authorization, tool safety
and data protection. Each score will have to cite the cases behind it. Today the spec defines no
scores on purpose: authorization and tool safety can't be measured honestly until tool calls are
observed (INV-3).

## 7.3 Freshness

Evidence is stale for a deployed configuration when anything in the configuration
([section 1.3](01-agent-identity.md#13-configuration-identity)) differs from what the evidence
records: a new model snapshot, an edited prompt, a new tool, or a changed suite.

Calendar age alone is a policy choice, not a freshness rule. Anyone tracking re-testing SHOULD key
it on configuration digests.

## 7.4 Registries

A registry is an optional index of bundles and judgements. Verification never needs one (INV-6),
and being listed isn't a judgement. A registry SHOULD:

- re-run verification when it receives a bundle;
- refuse to promote runs with `not_tested` or `needs_human_review` cases unless a profile allows
  it;
- mark entries stale when a newer configuration is published for the same agent.
