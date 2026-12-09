# ai-tell-checker

A linter for formulaic prose. It flags the patterns that make writing read as
machine-made or thinly evidenced: chatbot residue, unnamed authorities, stock
vocabulary and repeated sentence shapes. The rules are plain Python, with no
model in the loop and no third-party dependencies, so the same text always gets
the same findings.

It reviews the writing, not the author. People write these patterns too, and
edited model output often avoids them. On Graphite's October 2026 corpus the
default gate fails pre-2022 human articles about as often as articles by current
GPT and Claude models ([evidence](docs/evidence.md)). A finding means a sentence
deserves another look, whoever wrote it.

## Quick start

```bash
pip install -e .
python3 -m ai_tell_checker draft.md
```

The exit code is 0 when there are no P0 or P1 findings and 1 otherwise. P2
findings are advice and never fail the gate.

## What it checks

| Priority | Family | Examples |
| --- | --- | --- |
| P0 | Mechanical residue | "I hope this helps!", "Co-Authored-By: Claude" in prose, hidden zero-width characters, unfilled placeholders |
| P1 | Credibility | "Experts say …" with no number, link or citation in the same sentence |
| P1 / P2 | Vocabulary | Tiered stock words. One is advisory; three different ones in a sentence fail |
| P1 / P2 | Structure | `It's not X, it's Y`, throat-clearing openers, announced candour, a closing offer to do more |
| P2 | Runs and style | Repeated sentence skeletons, uniform sentence length, no semicolons or brackets in 600 words |

Quotations and code are masked before scanning. Two optional profiles adjust the
rules for commit messages and agent reports (`technical-agent`) and for READMEs
(`technical-docs`). The full catalogue, with the guard on each rule, is in
[docs/rules.md](docs/rules.md).

## How it is checked

- **420 unit tests**, with sentences each rule must catch and sentences it must
  leave alone.
- **`ai_tell_checker.evaluate`** scores a rule change against a corpus of real
  human before-and-after edits ([guide](docs/human-edit-corpus.md)).
- **`ai_tell_checker.provenance`** lists each rule's evidence source and the
  date it is due for review.
- **[MAINTENANCE.md](MAINTENANCE.md)** holds 14 dated review items, each with
  the evidence and what would change the decision.

Models change with every release, so a lexicon calibrated on 2024 output can be
wrong by 2026. The review dates exist because the rules decay.

## How it was built

I built it with AI coding agents, mostly Claude Code, with OpenAI's Codex for a
period and as an adversarial reviewer. I set the direction, chose which rules
went in or came out, and checked findings against real drafts. The agents wrote
most of the code and tests.

| Date (2026) | What changed, and why |
| --- | --- |
| 3 July | Extracted from a writing-review tool inside another project into this standalone, stdlib-only package. |
| 8 July | Added a knowledge file ([ai-tell-reference.md](ai-tell-reference.md)) so the same guidance works in a custom GPT. |
| 23–29 July | Expanded the rules from a survey of six open-source AI-writing tools, and from drafts that had slipped through. |
| 12–13 August | Added the first evaluation tooling, which scores rules against human edits. Recorded a hole in the quotation masking, since fixed. |
| 28 August | Worked through Simon Willison's cliché highlighter and Wikipedia's "Signs of AI writing". Codex then wrote plausible human sentences to break the new rules: it found 15 defects, and all 15 were fixed. |
| 17 September | Worked through the Graphite and Bloomberry surveys of model tells. |
| 23 October | Re-measured every rule on Graphite's corpus of 9,974 human articles and the same topics written by ten current models. The em-dash rule left the defaults, three phrases became advisory because human writers used them more than the models did, and the style thresholds were recalibrated. |
| 4 November | Ran a blind ruling exercise: an editor judged 82 sentences without seeing the checker. A single stock word read as fine in 43 of 50 sentences, so one word became advisory and only a stack of three fails. |
| 11 November | Compared the checker with the declauding skill, which it caught on 13 of 51 worked examples. Added a meaning check for revisions (`ai_tell_checker.diff`) and a structural review list (`--slots`). |

The commit history has the detail, and `MAINTENANCE.md` records the evidence for
each step.

## Usage

```bash
python3 -m ai_tell_checker draft.md            # full scan
python3 -m ai_tell_checker draft.md --quick    # return P0+P1 findings only
python3 -m ai_tell_checker draft.md --json     # machine-readable
python3 -m ai_tell_checker report.md --profile technical-agent  # commits, PRs, agent reports
python3 -m ai_tell_checker README.md --profile technical-docs   # READMEs and guides
python3 -m ai_tell_checker draft.md --slots    # headings, openings, closers for a structural review
python3 -m ai_tell_checker.diff source.md revised.md   # what a revision lost or invented
python3 -m ai_tell_checker.diff --git draft.md --ref HEAD   # committed version vs working copy
python3 -m ai_tell_checker.evaluate edits.jsonl # evaluate human before/after edits
python3 -m ai_tell_checker.mine --target new/ --reference mine/  # find overused phrases
python3 -m ai_tell_checker.provenance          # rules whose evidence is due for review
python3 -m unittest discover tests             # rule regression tests (positive/negative examples)
```

Exit code 0 if no P0/P1 findings; 1 otherwise. P2-only findings don't fail the gate.
`--slots` always exits 0. `ai_tell_checker.diff` exits 1 when a revision lost or
invented a number, name, quotation, code span or link, or changed the count of
superlatives, scope words, negations, hedges or causal connectives; each item
is a question to check against both versions, and `--waive` accepts a
deliberate change.
JSON findings include stable `rule_id` values; integrations should use those
rather than parsing human-readable labels.

For work before generation, use the ready-to-paste
[up-front writing specification](prompts/upfront-writing-spec.md), optionally
followed by the [editorial overlay](prompts/editorial-overlay.md). For short
answers and explanations, the [concise response block](prompts/concise-response-block.md)
is a shorter alternative with anecdotal support. For the structure the
checker cannot see, hand the `--slots` list and the
[structural review prompt](prompts/structural-review.md) to a reviewer that
did not write the draft.
For corpus construction and evaluation, use the
[extraction prompt](prompts/extract-human-edits.md)
and [human-edit corpus guide](docs/human-edit-corpus.md).

## Agent instructions

The root [AGENTS.md](AGENTS.md) gives Codex its repository instructions, and
[CLAUDE.md](CLAUDE.md) does the same for Claude Code. Both point to the shared
[agent workflow](docs/agent-workflow.md), which covers rule maintenance,
meaning-preserving prose review, corpus handling, and verification. Keeping the
substantive guidance in one file prevents the two agent workflows from drifting.

Those files apply to agents working inside this checkout. A different project
that invokes the installed checker should carry its own agent instructions with
that project's factual boundaries, voice requirements, and scan command.

## Library use

```python
from ai_tell_checker import run
metrics, findings = run(open("draft.md").read())
```

Pass a profile-compatible object to add register-range checks and reclassify a
default tell as `allow` (never flag) or `soft` (rate-gated) for a verified author
usage pattern. `ai_tell_checker.profiles.Profile` is the reference
implementation, with neutral defaults:

```python
from ai_tell_checker.profiles import Profile, TECHNICAL_AGENT
house = Profile(name="house", emdash_per1k_max=2.0, tier1_soft={"robust"})
metrics, findings = run(text, profile=house)
metrics, findings = run(report_text, profile=TECHNICAL_AGENT)
```

The em-dash advisory runs only when a profile sets `emdash_per1k_max`.

## Prior art and acknowledgements

Several rules in this ruleset were adapted from a July 2026 survey of the most
popular open-source AI-slop tools. Credit where it's due:

- **[seochecks-ai/slopless](https://github.com/seochecks-ai/slopless)** — the
  other deterministic linter in the field, and the source of our best
  false-positive guards: concrete-evidence suppression (a digit, URL, citation,
  or code span in the same sentence cancels a vague-attribution flag), the
  closed-vs-spaced em-dash distinction, hidden-unicode detection, and the
  function-word-gated anaphora rule.
- **[hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)** —
  throat-clearing openers, emphasis crutches (`Full stop.`, `Let that sink in`), and negative-listing runs.
- **[petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop)** — the
  colon-dramatic reveal pattern and formatting-slop tells (emoji in headings).
- **[blader/humanizer](https://github.com/blader/humanizer)** — aphorism
  formulas (`the lifeblood of`), tailing-negation runs, speculative
  gap-fillers, and the cluster-not-instance flagging philosophy.
- **[conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing)** —
  the "load-bearing"-as-metaphor Claude tell (with its construction-noun
  carve-out) and several tiered-vocabulary additions. Its taxonomy
  independently converged on the same 3-tier/P0-P1-P2 design as this tool.
- **[tbhb/vale-ai-tells](https://github.com/tbhb/vale-ai-tells)** — the
  AI-attribution-leak category ("Co-Authored-By: Claude" residue in prose).
- **[Simon Willison's LLM cliche
  highlighter](https://tools.simonwillison.net/llm-cliche-highlighter)** —
  surveyed 2026-08-28 and the source of the essayistic formula shapes (`sit with that`, `the punchline is`, `that's not nothing`, `don't take my word for it`, the whole/entire and "that's the part" pointers), the sentence-echo
  and stacked-question run detectors, and — via its "Signs of AI writing"
  group, adapted from
  [Wikipedia](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) —
  the challenges-and-outlook boilerplate, participle sentence tails,
  travel-brochure register, and the widened vague-attribution and
  didactic-hedging rules. Where this ruleset is narrower than that tool (a
  three-item floor on the negation chains and question runs, a negated
  auxiliary required for the stranded-contrast rule), `MAINTENANCE.md` §6
  records why.

- **[oaustegard/claude-skills, declauding
  v0.13.0](https://github.com/oaustegard/claude-skills/releases/tag/declauding-v0.13.0)**
  (MIT licence) — compared on 2026-11-11 and the source of the meaning-
  preservation check (`ai_tell_checker.diff`), the slot extraction for a
  structural review, the construction-reuse count, the agent-register
  profile rules, the "state the point first" and newcomer-read workflow
  steps, and the "earned when" convention. The implementations here are
  independent; `MAINTENANCE.md` §14 records what was adopted, what was
  withdrawn and why.

Rules those projects tried and reverted after false-positive audits (e.g.
wall-of-text regexes, bare vague-quantifier flagging) were deliberately left
out here on the strength of their evidence.

The published studies behind the rules, and what each one changed, are in
[docs/evidence.md](docs/evidence.md).
