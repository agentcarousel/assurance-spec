# Contributing

- Typos, unclear wording, schema bugs: open a pull request.
- Changes to what the spec requires (new fields, new rules, changed meaning): open an RFC from
  [rfcs/0000-template.md](rfcs/0000-template.md).
- A new implementation: open an issue with a link to your code and its results on
  `conformance/vectors`. We'll list it in the README.

Schema changes go in `schemas/0.2/` (0.1 is frozen) and must pass
`uvx check-jsonschema@0.38.2 --check-metaschema schemas/0.2/*.json`. If a change affects which
bundles are valid, update the conformance tests too.

All participation follows the [Code of Conduct](CODE_OF_CONDUCT.md).
