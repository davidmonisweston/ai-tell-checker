# Human-edit corpus

This corpus records real passages drafted with an LLM and then edited by a
human. Its purpose is to test whether the linter responds in the same direction
as an editor. It is not a dataset for proving who authored arbitrary prose.

To mine candidate pairs consistently, run the
[human-edit extraction prompt](../prompts/extract-human-edits.md) in each source
repository.

## Evidence standard

The useful unit is an atomic before/after pair. Git history may suggest that a
draft came from an LLM, but prose style alone is never authorship evidence.
Candidates therefore remain excluded from the default evaluation until the
editor sets `human_edit_confirmed` to `true`.

Keep meaning-only edits in the corpus: they provide a negative control because
a style linter need not react to them. Mark mixed edits honestly rather than
pretending that wording and meaning can always be separated.

Do not add secrets, personal information, generated/vendor content, or
third-party quotations. A repository can keep its raw corpus private and share
only aggregate evaluation results.

## JSONL schema, version 1

Store one JSON object per line. The evaluator requires the fields below; the
remaining fields shown are recommended audit context.

```json
{
  "schema_version": 1,
  "example_id": "example-repo-001",
  "repository": "example-repo",
  "source_path": "docs/decision.md",
  "before_revision": "abc1234",
  "after_revision": "def5678",
  "before": "The exact LLM-drafted passage.",
  "after": "The exact human-edited passage.",
  "classification": "style_only",
  "tendencies": ["verbosity", "excessive_abstraction"],
  "authorship_evidence": "Commit trailer and maintainer confirmation.",
  "authorship_confidence": "high",
  "human_edit_confirmed": true,
  "edit_origin": "human_typed",
  "meaning_preserved": true,
  "rationale": "Names the actor and removes an empty lead-in.",
  "checker_before": [],
  "checker_after": [],
  "notes": ""
}
```

Allowed classifications are `style_only`, `meaning_only`, `mixed`,
`correction`, `structure`, `deletion`, and `uncertain`. Authorship confidence
is `high`, `medium`, or `low`.

`edit_origin` is optional for schema-version-1 compatibility and defaults to
`unknown`. New records should use `human_typed`, `human_directed`,
`mixed_human_model`, or `unknown`. Do not train a keystroke-level voice profile
on `human_directed` or `mixed_human_model` examples.

`draft_origin` records where the `before` text came from: `model_generated`
(the default, and what this corpus has always held), `model_edited_human` (a
human draft that a model revised), or `unknown`. Keep the two model origins
apart. A model editing human prose leaves a different trace from a model
generating it: Shan, Lee and Hao (arXiv:2608.27855, EMNLP 2026) find editing
mainly lowers lexical density, while generation raises entropy and lexical
diversity. `meaning_preserved`, when present, must be a boolean.

`example_id` is also optional for compatibility. The evaluator generates a
deterministic ID when it is absent, but new audits should supply a short stable
ID so adjudication can refer to a record without quoting private prose.

The `checker_before` and `checker_after` fields are documentary snapshots. The
evaluator deliberately reruns the installed checker instead of trusting those
possibly stale values.

## Running the evaluation

```bash
python3 -m ai_tell_checker.evaluate writing-edit-audit.jsonl
python3 -m ai_tell_checker.evaluate writing-edit-audit.jsonl --json
python3 -m ai_tell_checker.evaluate writing-edit-audit.jsonl --include-unconfirmed
python3 -m ai_tell_checker.evaluate repo-one.jsonl repo-two.jsonl --json
python3 -m ai_tell_checker.evaluate repo-one.jsonl repo-two.jsonl \
  --include-unconfirmed --minimum-confidence high
```

The default excludes unconfirmed records. The report shows rules removed by
human edits, rules introduced by human edits (possible false-positive
candidates), per-rule count changes, gate-level direction, editorial tendency
counts, and style edits to which the checker did not react. It also breaks
results down by `draft_origin/edit_origin`, counts records marked
`meaning_preserved: false`, and reports the mean before-to-after change in
sentence-length variation, lexical density, Latinate and long-word share,
comma rate and type-token ratio. Large drift from a model-made revision is a
reason to reread it for voice and stance, not a defect in itself.
The confidence filter is useful for exploring an audit before confirmation; it
does not turn an unconfirmed attribution into confirmed evidence.

These are directional measurements, not precision and recall. True
precision/recall requires annotating which rule, if any, each edit was expected
to remove or preserve. Add that annotation only after reviewing enough corpus
examples to define it consistently.
