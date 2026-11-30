Redaction policy

Before a run is stored, and again whenever a stored run is read for display,
export, or upload, agentcarousel replaces recognisable credentials with
[REDACTED] in trace outputs, tool-call arguments and results, and case error
messages. Detected shapes: OpenAI, Anthropic and OpenRouter `sk-` keys, Google
`AIza` API keys, GitHub tokens (`ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_`,
`github_pat_`), AWS access key ids, `Bearer` authorization values, and API keys
passed as URL query parameters (`key`, `api_key`, `apikey`, `access_token`,
`token`).

Redaction is pattern-based and best effort: credentials in other formats are not
detected. System prompts are replaced by their SHA-256 digest unless the export
was made with --include-prompt; other case inputs and agent outputs are included
as recorded.
