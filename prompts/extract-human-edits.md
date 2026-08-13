# Prompt: extract LLM-draft to human-edit examples

Run the prompt below in a Claude session rooted in each repository. Use the
same prompt for both so their JSONL results can be combined.

```text
Audit this repository for real examples where an LLM-drafted documentation or
prose passage was subsequently edited by the human maintainer.

This is a read-only research task except for two new, untracked output files:
  writing-edit-audit.jsonl
  writing-edit-audit.md
Do not commit them and do not modify any existing file.

Use Git history, current diffs, commit messages, attribution trailers, and any
repository-local session/history artifacts that are safe to inspect. Do not
infer human authorship merely because prose sounds human. Exclude source code,
generated files, vendored material, dependency files, secrets, credentials,
personal data, and third-party quotations.

Find atomic before/after edit pairs. Preserve enough surrounding prose to make
each edit intelligible, but keep each example focused. Classify every pair as:
  style_only
  meaning_only
  mixed
  correction
  structure
  deletion
  uncertain

For style_only and mixed examples, also tag zero or more tendencies:
  throat_clearing
  canned_transition
  repetition
  overclaiming
  vague_attribution
  excessive_abstraction
  nominalisation
  metaphor
  antithesis
  choppy_rhythm
  uniform_rhythm
  excessive_heading
  excessive_list
  punctuation
  verbosity
  tone
  word_choice
  other

Write one valid JSON object per line to writing-edit-audit.jsonl using:

{
  "schema_version": 1,
  "example_id": "<stable repo-local ID, e.g. docs-001>",
  "repository": "<repo name>",
  "source_path": "<relative path>",
  "before_revision": "<commit/hash or working-tree reference>",
  "after_revision": "<commit/hash or working-tree reference>",
  "before": "<exact text>",
  "after": "<exact text>",
  "classification": "<one class above>",
  "tendencies": ["<tags>"],
  "authorship_evidence": "<what supports the LLM-then-human interpretation>",
  "authorship_confidence": "high|medium|low",
  "human_edit_confirmed": false,
  "edit_origin": "human_typed|human_directed|mixed_human_model|unknown",
  "meaning_preserved": null,
  "rationale": "<brief description of the edit>",
  "checker_before": [],
  "checker_after": [],
  "notes": ""
}

If this ai-tell-checker repository is locally available, run its JSON checker
against the before and after text and populate checker_before/checker_after with
the finding labels. Otherwise leave those arrays empty. Do not reject examples
merely because the current checker misses them; missed improvements are
especially valuable.

In writing-edit-audit.md, provide:
1. counts by classification, tendency, confidence, and source file;
2. high-confidence style_only examples most suitable for calibration;
3. useful misses where the human improved prose but the checker did not react;
4. possible false positives where the checker preferred the LLM draft or
   continued to flag the human revision;
5. a short checklist asking me to confirm or reject every medium/low-confidence
   authorship attribution.

Aim for quality over volume. Split compound rewrites into atomic pairs when
possible. Do not manufacture an “original” from memory or from the final text.
If no trustworthy before/after state exists, report that limitation rather than
guessing.
```

After reviewing each candidate, set `human_edit_confirmed` to `true` only where
you can confirm the provenance. Set `meaning_preserved` at the same time when
you can judge it. The evaluator ignores unconfirmed records by default.
