# ai-tell-checker

A deterministic, stdlib-only linter for formulaic, unsupported, and
machine-residue patterns in prose. No LLM is in the loop and there are no
third-party dependencies, so every finding is reproducible and auditable.

This tool reviews writing; it does **not** determine whether a person or a model
wrote it. Human prose can match these patterns, and well-directed or edited model
output may not. Findings are revision prompts, not evidence of authorship.

The package is self-contained and ships a generic default ruleset with no
author-specific calibration. It can be installed directly with
`pip install -e .`.

## What it catches

- **Mechanical (P0):** production residue such as chatbot artifacts ("I hope
  this helps!"), sycophancy
  ("You're absolutely right"), cutoff disclaimers, chat-tool citation-markup
  leaks, AI-tool URL tracking params and attribution leaks ("Co-Authored-By:
  Claude"), unfilled placeholders, hidden zero-width/bidi unicode
  (obfuscation or copy/paste residue), and reasoning-chain artifacts. These
  indicate an unfinished or contaminated draft, not the authorship of the rest.
- **Credibility (P1):** unsourced vague attribution (an unnamed authority —
  experts, critics, analysts, observers, scholars — plus a reporting verb)
  and speculative gap-fillers,
  suppressed when a digit, URL, citation, or code shares the sentence. These are
  substantive evidence problems and are deliberately not labelled machine
  fingerprints.
- **Tiered vocabulary (P1/P2):** Tier-1 words flagged on sight (delve, leverage,
  robust, seamless, utilize, …; `high-leverage` is exempted as an established
  adjective; plus the historically Claude-associated
  "load-bearing" metaphor, with a construction-noun carve-out); Tier-2 words flagged only when
  2+ appear in the same paragraph (harness, foster, empower, crucial,
  ecosystem, substrate, "binding constraint", …); Tier-3 words and boilerplate
  phrases flagged only by density.
- **Run detectors (P2):** consecutive sentences built on the same skeleton
  ("A shopping cart is an object in the system. A chat room is an object in
  the system."), three or more consecutive questions, and three or more
  sentences opening on the same word. All are scoped to a single paragraph,
  since a paragraph break ends a run.
- **Structural (P1/P2):** antithesis ("it's not X — it's Y"), hedge-stacked
  predictions, "let's" transition openers, throat-clearing openers ("here's the
  thing:"), emphasis crutches ("Full stop."), colon-dramatic reveals ("The best
  part: it learns."), announcement/cataphoric/meta-rhetorical openers that
  narrate the argument instead of making it ("So the position is this.",
  "That last point is the opportunity.", "Saying so plainly earns the
  credibility to …"), evidence-strength claims that tell the reader how strong
  the evidence is instead of showing it ("the evidence is unusually consistent",
  "study after study", "there is broad consensus that" — suppressed when a
  number or citation shares the sentence), vague evidence synthesis that counts
  sources but omits their shared finding ("three studies point the same way"),
  ambiguous research quantifiers ("only two studies … and most fail"),
  unbounded claims about what studies exist "anywhere", conclusions about
  prevalence or evidence quality that contradict the review limitations stated
  in the same paragraph, reader-directed interpretations ("Read it for
  absences"), unclear evidence counts and vague backward references,
  announced candor ("the honest caveat",
  "to be honest") and meta-rhetorical precision/naming ("it is worth being
  precise", "which is why it is worth naming"), first-person non-reliance codas
  that perform caution instead of stating its consequence, self-confirming
  mechanism codas ("which reads as the mechanism working exactly as this
  section describes"), vague internal cross-references, the "dissolves the puzzle/tension"
  and "hardens the divide / into dogma" metaphor reflexes (literal and security
  "hardening" left alone), abstraction-as-agent ("the difference decides what to
  do" — a relation in the agent slot of a verb that needs a mind; human,
  institutional and causal subjects left alone), abstract subjects on volitional
  verbs ("the report wants the reader to infer it" — verbs of stating and showing
  are exempt, and so are institutional subjects), clauses summed up by a
  trailing demonstrative ("…, and that is the constraint" → "The constraint is
  that …"), definition-last inversion ("A label with no provision attached is
  the failure to avoid"), sentences carrying two of those constructions at once
  (scored per sentence, raised to P1), negative-listing runs ("Not a X. Not a Y."), aphorism
  formulas ("the lifeblood of"), list-label periods, title-case headings, emoji
  in headings, rule-of-three triad density, generic future-narrative closers,
  social endorsement closers, cross-sentence antithesis restatements,
  draft-process self-reference, negation chains written as one comma run
  ("No fluff, no filler, no jargon."), the challenges-and-outlook wrap-up
  ("despite these challenges", "time will tell"), travel-brochure register
  ("hidden gem", "breathtaking"), the essayistic formula shapes ("sit with
  that", "you already know the answer", "the punchline is", "that's not
  nothing", "don't take my word for it", "don't call it X — call it Y"),
  advisory pointer and cadence shapes ("that's the whole point", "that's the
  part", "the only X I trust", "turns out", "X is dead", the colon into a
  triple, the stranded negated auxiliary, participle sentence tails),
  and em-dash frequency. Em-dashes are advisory P2
  only and are not measured below 200 words; punctuation is strongly dependent
  on model version, genre, region, and house style.
- **Stylometric (P2):** type-token ratio (vocabulary diversity), paragraph-length
  uniformity, sentence-length uniformity (coefficient of variation, plus a
  "no short sentences" check), punctuation *scarcity* (the one signal that runs
  opposite to the rest — few commas, no semicolons, hardly any parentheses,
  nobody quoted; cluster-gated at 2+ signals), long-word and
  Latinate/nominalisation density (Orwell's "pretentious diction", measured as a
  rate so it survives the vocabulary moving on), repeated sentence openers
  (anaphora, gated against function words),
  abstraction-stacking (a sentence combining 2+ of: pseudo-cleft "What … is",
  coined hyphenate "capability-dependent", "X rather than Y" contrast — the
  cluster is the tell, each scaffold alone is ignored), discourse-pointer and
  meta-navigation shapes ("the version that matters", "runs through everything
  below", "the honest concession", abstract infinitive triads), forward-
  announcement of the argument ("Three claims here", "Two things follow", "The
  argument has three parts", "worth keeping them apart", "take these in turn" —
  reported with an occurrence count, since one signpost is ordinary writing and
  one per paragraph is the tell), clause-chain overload in long sentences,
  mixed physical-metaphor clusters over abstractions, unanchored “the
  difference” comparisons, comma-"and" overuse (a second independent clause
  appended in most sentences), and advisory claim-shapes surfaced for review — bare
  "dissolve", "rests on" (LLM-ism for "is based on", guarded against the literal
  support sense), "meets" for "encounters/tries" ("meets budgeting and
  forecasting at work") and "carries" for "shows/reveals" ("carries more than one
  lesson"), both guarded against their literal and idiomatic senses ("meets the
  criteria", "carries the ball"), two abstractions "meeting" each other
  ("whether ambition meets the reality of limited time" — the
  bare-noun idiom "where art meets science" and the satisfy sense are left
  alone), figurative "meet" in bulk (counted rather than flagged per instance,
  at three or more uses, with the literal senses subtracted first),
  abstract subjects on physical verbs ("the strategy
  reaches 37% of branches", "the survey died with the programme" — "reached
  capacity"-style idioms excluded), bare-pronoun reference (a clausal ", which
  is what makes this hard", a bare pronoun with two or more competing
  antecedents, and sentence-initial "This means …" openers, count-gated at 3
  since one is ordinary English), pseudo-clefts ("What this system lacks is
  …" — advisory, because it is sometimes the clearest form),
  "… is the point", "travels/comes with it", imputed-intent
  overclaim ("engineered to trigger", "designed to manipulate" — suppressed by an
  in-sentence citation), sweeping-absolute hyperbole ("every way", "nothing
  about", declarative "always/never" — discharged by a citation, ● marker, or an
  enumerated list), and a P1 escalation when unsupported human/cognitive causal
  claims stack multiple absolutes such as “never” and “cannot”.
- **Escape hatch:** backtick and tilde fenced code, inline code, blockquotes, and
  balanced long double-quoted spans are masked before scanning. Masking preserves
  offsets and newlines, handles wrapped quotations, and cannot glue unrelated
  prose together. The 20-character quotation floor remains deliberate; where a
  count-gated rule needs more protection, it can exclude shorter quotations too.

Rules decay: models change with every release, and a lexicon calibrated against
2024 output can be wrong by 2026. Maintenance history and standing review items
— including the em-dash rule, the vocabulary lists, and the thinness of our calibration data — are tracked in
[MAINTENANCE.md](MAINTENANCE.md), with what would change our mind on each.

## Usage

```bash
python3 -m ai_tell_checker draft.md            # full scan
python3 -m ai_tell_checker draft.md --quick    # return P0+P1 findings only
python3 -m ai_tell_checker draft.md --json     # machine-readable
python3 -m ai_tell_checker.evaluate edits.jsonl # evaluate human before/after edits
python3 -m unittest discover tests             # rule regression tests (positive/negative examples)
```

Exit code 0 if no P0/P1 findings; 1 otherwise. P2-only findings don't fail the gate.
JSON findings include stable `rule_id` values; integrations should use those
rather than parsing human-readable labels.

For work before generation, use the ready-to-paste
[up-front writing specification](prompts/upfront-writing-spec.md), optionally
followed by the [editorial overlay](prompts/editorial-overlay.md). For short
answers and explanations, the [concise response block](prompts/concise-response-block.md)
is a shorter alternative with anecdotal support.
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
usage pattern.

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
  throat-clearing openers, emphasis crutches ("Full stop.", "Let that sink
  in"), and negative-listing runs.
- **[petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop)** — the
  colon-dramatic reveal pattern and formatting-slop tells (emoji in headings).
- **[blader/humanizer](https://github.com/blader/humanizer)** — aphorism
  formulas ("the lifeblood of"), tailing-negation runs, speculative
  gap-fillers, and the cluster-not-instance flagging philosophy.
- **[conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing)** —
  the "load-bearing"-as-metaphor Claude tell (with its construction-noun
  carve-out) and several tiered-vocabulary additions. Its taxonomy
  independently converged on the same 3-tier/P0-P1-P2 design as this tool.
- **[tbhb/vale-ai-tells](https://github.com/tbhb/vale-ai-tells)** — the
  AI-attribution-leak category ("Co-Authored-By: Claude" residue in prose).
- **[Simon Willison's LLM cliche
  highlighter](https://tools.simonwillison.net/llm-cliche-highlighter)** —
  surveyed 2026-08-28 and the source of the essayistic formula shapes ("sit
  with that", "the punchline is", "that's not nothing", "don't take my word
  for it", the whole/entire and "that's the part" pointers), the sentence-echo
  and stacked-question run detectors, and — via its "Signs of AI writing"
  group, adapted from
  [Wikipedia](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) —
  the challenges-and-outlook boilerplate, participle sentence tails,
  travel-brochure register, and the widened vague-attribution and
  didactic-hedging rules. Where this ruleset is narrower than that tool (a
  three-item floor on the negation chains and question runs, a negated
  auxiliary required for the stranded-contrast rule), `MAINTENANCE.md` §6
  records why.

Rules those projects tried and reverted after false-positive audits (e.g.
wall-of-text regexes, bare vague-quantifier flagging) were deliberately left
out here on the strength of their evidence.

### The Economist study (July 2026)

["How to spot AI writing"](https://www.economist.com/culture/2026/07/30/how-to-spot-ai-writing)
compared 55,940 sentences and 1.2m words of *The Economist*'s own prose against
ChatGPT-5.6, Claude Sonnet 5, Gemini 3.5 Flash and Grok 4.5 rewriting the same
articles, with CNN/NYT/Washington Post journalism and 1950–2022 bestseller
fiction as further human controls. It is the largest human-baselined comparison
this ruleset draws on, and it supplies:

- **Sentence-length variation, punctuation scarcity, long-word and Latinate
  density** — the four register signals listed above. Thresholds are calibrated
  against ~1,100 words of the study's own human prose (CV 0.61, 20% short
  sentences, 48.9 commas/1k, 11.6 parens/1k, 16.4% long words, 3.1% Latinate),
  with wide margins on the AI side of it. That is a single human sample, so all
  four are advisory and an author profile should override them with
  the author's own corpus values.
- **A vocabulary refresh** — the study finds LLMs have largely dropped "delve"
  and "tapestry" (those Tier-1 gates stay as historical revision prompts, but
  they are now low-recall) in favour of ordinary polysyllables offered in
  quantity: "significant", "increasingly", "consequences", plus rare words and
  scientific lingo. Rather than chase the moving word list, the register rates
  above measure the habit itself.
- **An em-dash recalibration** — raw em-dash rate is no longer a general AI
  tell. Only Claude exceeded human writers in that comparison, while ChatGPT
  used markedly fewer dashes. The study's own human prose also scores 7.2
  closed em-dashes/1k, because unspaced dashes are ordinary British newspaper
  style. Consequently, this linter now reports dash frequency only as P2, only
  on passages of 200+ words, and never uses it to fail a draft. A profile can
  still calibrate the advisory threshold to an author or publication.
- **Confirmation** of the antithesis ("not X but Y"), "not only… but also" and
  rule-of-three rules. Usefully, the study's rule-of-three chart puts *The
  Economist itself* second-highest of all corpora measured — which is why that
  rule is density-gated here rather than flagged on sight.
