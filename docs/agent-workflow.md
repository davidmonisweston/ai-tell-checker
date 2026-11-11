# Agent workflow

This is the shared repository guidance for Claude Code and Codex. The root
`CLAUDE.md` and `AGENTS.md` both point here so that the two agents receive the
same substantive instructions.

## What this project is

`ai-tell-checker` is a deterministic, standard-library-only prose linter. It
finds production residue, unsupported claim shapes, formulaic constructions,
and advisory style or register patterns. It does not identify who or what wrote
a passage. Never describe a finding or a clean result as evidence of human or
model authorship.

The priority levels have distinct meanings:

- P0: production residue or draft contamination that should normally be fixed.
- P1: credibility or strong revision findings that affect the command's exit
  status.
- P2: advisory observations that require editorial judgement and do not fail a
  draft.

The goal is better, more accurate writing, not a zero-finding score. In
particular, do not flatten a writer's voice, remove justified terminology, or
change meaning merely to clear P2 findings.

## Orient before changing anything

Read the relevant source and tests before editing. Use these documents according
to the task:

- `README.md` for the public behaviour and command-line interface.
- `MAINTENANCE.md` for open evidence questions, resolved experiments, and the
  review procedure for changing model-linked rules.
- `ai-tell-reference.md` for the rule catalogue and examples.
- `prompts/upfront-writing-spec.md` before asking a model to draft prose.
- `prompts/editorial-overlay.md` for an optional concise analytical register.
- `prompts/concise-response-block.md` for a short instruction block aimed at
  conversational answers; read its usage notes before pasting it.
- `docs/human-edit-corpus.md` and `prompts/extract-human-edits.md` when building
  or evaluating a human-edit corpus.

Inspect `git status` before editing and preserve unrelated or pre-existing work.
Do not edit generated packaging metadata such as `*.egg-info` by hand.

## Maintaining the checker

- Support Python 3.9 and later. Keep runtime code in the Python standard library
  unless the user explicitly approves a new dependency.
- Treat `rule_id` as a public, stable interface. Integrations consume it, so do
  not rename or reuse an identifier silently. A display label may change without
  changing the identifier if the rule's meaning is unchanged.
- Add both positive and negative regression examples for every new or broadened
  rule. Prefer narrow syntactic or contextual guards to large word lists and
  broad regular expressions.
- **Write the negatives before the rule, and write them in the register the
  tool is used on.** A test table written after the fact, by the rule's own
  author, tests what the author already believes. Two rounds of adversarial
  review in August 2026 found twenty-nine defects that way, almost all of them
  false positives in British academic, legal and policy prose. See
  `tests/adversarial_corpus.py` for the template and `MAINTENANCE.md`
  sections 7 and 8 for what it caught. A rule that cannot survive a plausible,
  well-written sentence in that register does not ship, or ships at P2.
- Record the rule's evidence, model or corpus, and date in a nearby comment or
  in `MAINTENANCE.md`, and add or update its entry in
  `ai_tell_checker/provenance.py`. Model habits decay; do not present old
  observations as permanent facts. `python3 -m ai_tell_checker.provenance`
  lists the rules whose review date has passed.
- Find candidates by measurement, not by collecting published lists:
  `python3 -m ai_tell_checker.mine --target <model output> --reference <human
  prose>` ranks the phrases one corpus overuses. A ratio is a candidate, not a
  rule; it still needs negatives in the target register.
- Require stronger evidence and false-positive controls for a generic P1 rule
  than for an advisory P2 rule. Put author-specific preferences in an overlay or
  profile instead of the default ruleset.
- Preserve escape-hatch behaviour for code, quotations, and blockquotes. Rules
  should inspect the text a reader would treat as the author's prose.
- Keep JSON output backward-compatible. Automations should use `rule_id`, not
  parse human-readable messages.
- Do not market changes as defeating AI detectors or making text look human.
  Explain them in terms of clarity, evidence, residue removal, or a documented
  editorial preference.

This is a public repository. Do not add personal names, private organisations,
source-repository names, project details, absolute local paths, private contact
details, or passages copied from non-public material. For corpus work, keep the
raw corpus outside this repository and publish only generic synthetic examples.
Exclude unconfirmed edits from a claimed human baseline, and preserve the
distinction between `human_typed`, `human_directed`, `mixed_human_model`, and
`unknown` origins in private evaluation data, and record `draft_origin`
(`model_generated` or `model_edited_human`) where it is known: model-edited
text leaves a different trace from generated text.

Before committing, inspect the complete diff for identifying information and
confirm that ignored local settings, audit outputs, and environment files have
not been staged.

## Drafting and revising prose

Before generation, combine the up-front writing specification with the task's
facts, audience, output contract, house style, and a few verified voice samples.
Add the editorial overlay when its preferences apply. Do not feed the model the
entire rule lexicon: that encourages synonym swapping instead of sound writing.

When revising an existing document:

1. Establish which claims, qualifications, citations, terminology, voice
   features and positions taken must be preserved.
2. State the draft's main point in one sentence of your own. If you cannot, or
   most of the draft does not bear on that point, the problem is above the
   sentence level and no sentence edit will fix it. Say so, get the point from
   the author where it is theirs to give, and rebuild from it rather than
   polishing sentences.
3. Run the checker and inspect findings in context.
4. Fix P0 residue first, then investigate P1 credibility findings. Treat P2 as
   prompts for judgement rather than mandatory edits.
5. Review the structure the checker cannot see. Run
   `python3 -m ai_tell_checker draft.md --slots` and hand the list to a
   reviewer that did not write the draft, with
   `prompts/structural-review.md`.
6. Compare the revised passage with the original, claim by claim, before
   accepting it. Check meaning, factual scope, degree of certainty, and the
   stance the author took. Run `python3 -m ai_tell_checker.diff SOURCE
   REVISION` (or `--git path --ref HEAD`) first: it reports numbers, names,
   quotations, code and links that were lost or invented, and changes in
   superlatives, scope words, negations, hedges and causal claims. Then read
   both versions. A lower finding count is not an acceptable trade for a
   substantive error.
7. When the document describes something that has just changed (a README or
   guide updated after a code change), ask a reader who has not seen the old
   version, such as a fresh agent with no access to this conversation, to read
   the current text and list every phrase that leans on something the text
   does not say ("here", "now", "upright", a fix explained where the behaviour
   should be). Fix each point or say why it stands. If no independent reader
   is available, do the read yourself and report that it was not independent.

Every rule in `ai-tell-reference.md` added since November 2026 carries an
"Earned when" line: the case in which the flagged shape carries a claim and
should stay. Check it before deleting a flagged phrase.

Step 6 matters most when a model makes the fixes. Model revisions shift meaning
even when told to correct grammar only, turn argued positions into neutral
surveys, and narrow stylistic variation (Abdulhai et al., arXiv:2603.18161;
Sourati et al., *Nature Human Behaviour*, 2026). Prefer edits that remove the
flagged construction to rewrites of the whole passage, and keep the author's
wording wherever the finding does not require changing it.

For commit messages, pull-request descriptions, code-review replies and
agent reports, use the technical register profile. It turns off the spelling
advisory, allows `robust`, and flags at P2 the `gated on` jargon, flat-certainty
adverbs ("provably", "quietly"), court vocabulary for what code does
("verdict", "carve-out"), checking claims with no result beside them
("re-derived", "mutation-checked") and coinages such as "unwired":

```bash
python3 -m ai_tell_checker path/to/report.md --profile technical-agent
```

For READMEs, guides and other reference documentation, use `technical-docs`.
It adds one rule to the technical-agent set: documentation that describes the
change rather than the thing ("we now use", "the previous implementation").
A pull-request description should describe the change, so that rule is not in
`technical-agent`:

```bash
python3 -m ai_tell_checker README.md --profile technical-docs
```

Use the JSON interface for automation:

```bash
python3 -m ai_tell_checker path/to/draft.md --json
```

Exit status 1 means the scan found at least one P0 or P1 item; it does not mean
the checker crashed. P2-only results exit successfully.

## Verification

For Python or rule changes, run:

```bash
python3 -m unittest discover tests -q
python3 -m py_compile ai_tell_checker/*.py
git diff --check
```

For documentation or prompt changes, also scan the changed prose where useful:

```bash
python3 -m ai_tell_checker path/to/changed-file.md --json
```

Review any finding rather than rewriting automatically. Report the checks run,
their outcome, and any unresolved risk. Do not claim completion if relevant
tests were skipped or failed.

## Scope of these instructions

These files are discovered while an agent works inside this checkout. They do
not automatically govern an agent working in a different project that merely
invokes this checker. A downstream project should include its own root
`AGENTS.md` and/or `CLAUDE.md` describing when to use the installed command,
which writing specification or overlay applies, and which facts and voice rules
must be preserved.
