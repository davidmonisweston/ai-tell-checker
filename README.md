# ai-tell-checker

A deterministic, stdlib-only detector for AI writing tells. No LLM in the loop, no
third-party dependencies — every number is computed in Python so results are
reproducible and auditable.

**Designed to be extracted into its own repository.** This directory has no
dependency on anything else in the parent project; it can be copied out wholesale,
`pip install -e .`'d, and published on its own. It ships a generic default ruleset
(no author-specific calibration) — for corpus-calibrated register checking against
a specific writer's voice, see the sibling `tools/voice_calibration` package, which
consumes this one but is not required to use it.

## What it catches

- **Mechanical (P0):** chatbot artifacts ("I hope this helps!"), sycophancy
  ("You're absolutely right"), cutoff disclaimers, chat-tool citation-markup
  leaks, AI-tool URL tracking params and attribution leaks ("Co-Authored-By:
  Claude"), unfilled placeholders, hidden zero-width/bidi unicode
  (detector-bypass fingerprints), unsourced vague attributions and speculative
  gap-fillers — suppressed when a digit, URL, citation, or code shares the
  sentence — and reasoning-chain artifacts. Near-zero false-positive rate.
- **Tiered vocabulary (P1/P2):** Tier-1 words flagged on sight (delve, leverage,
  robust, seamless, utilize, …, plus the Claude-signature "load-bearing"
  metaphor, with a construction-noun carve-out); Tier-2 words flagged only when
  2+ appear in the same paragraph (harness, foster, empower, crucial,
  ecosystem, substrate, "binding constraint", …); Tier-3 words and boilerplate
  phrases flagged only by density.
- **Structural (P1/P2):** antithesis ("it's not X — it's Y"), hedge-stacked
  predictions, "let's" transition openers, throat-clearing openers ("here's the
  thing:"), emphasis crutches ("Full stop."), colon-dramatic reveals ("The best
  part: it learns."), announcement/cataphoric/meta-rhetorical openers that
  narrate the argument instead of making it ("So the position is this.",
  "That last point is the opportunity.", "Saying so plainly earns the
  credibility to …"), evidence-strength claims that tell the reader how strong
  the evidence is instead of showing it ("the evidence is unusually consistent",
  "study after study", "there is broad consensus that" — suppressed when a
  number or citation shares the sentence), announced candor ("the honest caveat",
  "to be honest") and meta-rhetorical precision/naming ("it is worth being
  precise", "which is why it is worth naming"), the "dissolves the puzzle/tension"
  and "hardens the divide / into dogma" metaphor reflexes (literal and security
  "hardening" left alone), abstraction-as-agent ("the difference decides what to
  do" — a relation in the agent slot of a verb that needs a mind; human,
  institutional and causal subjects left alone), abstract subjects on volitional
  verbs ("the sector asks the child to find it" — verbs of stating and showing
  are exempt, and so are institutional subjects), clauses summed up by a
  trailing demonstrative ("…, and that is the constraint" → "The constraint is
  that …"), definition-last inversion ("A label with no provision attached is
  the failure to avoid"), sentences carrying two of those constructions at once
  (scored per sentence, raised to P1), negative-listing runs ("Not a X. Not a Y."), aphorism
  formulas ("the lifeblood of"), list-label periods, title-case headings, emoji
  in headings, rule-of-three triad density, generic future-narrative closers,
  social endorsement closers, em-dash over-use (closed word—word dashes gate at
  P1; spaced ones only warn at 2× the cap — but see the recalibration note
  below: raw em-dash rate is no longer a general tell).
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
  one per paragraph is the tell), comma-"and" overuse (a second independent clause appended in
  most sentences), and advisory claim-shapes surfaced for review — bare
  "dissolve", "rests on" (LLM-ism for "is based on", guarded against the literal
  support sense), "meets" for "encounters/tries" ("meets running, jumping and
  throwing at school") and "carries" for "shows/reveals" ("carries more than one
  lesson"), both guarded against their literal and idiomatic senses ("meets the
  criteria", "carries the ball"), two abstractions "meeting" each other
  ("whether a child's talents meet the opportunity to develop them" — the
  bare-noun idiom "where art meets science" and the satisfy sense are left
  alone), figurative "meet" in bulk (counted rather than flagged per instance,
  at three or more uses, with the literal senses subtracted first),
  abstract subjects on physical verbs ("maths
  reaches 37% of schools", "the census died with the policy" — "reached
  capacity"-style idioms excluded), bare-pronoun reference (a clausal ", which
  is what makes this hard", a bare pronoun with two or more competing
  antecedents, and sentence-initial "This means …" openers, count-gated at 3
  since one is ordinary English), pseudo-clefts ("What this system lacks is
  …" — advisory, because it is sometimes the clearest form),
  "… is the point", "travels/comes with it", imputed-intent
  overclaim ("engineered to trigger", "designed to manipulate" — suppressed by an
  in-sentence citation), and sweeping-absolute hyperbole ("every way", "nothing
  about", declarative "always/never" — discharged by a citation, ● marker, or an
  enumerated list).
- **Escape hatch:** fenced code, inline code, blockquotes, and long double-quoted
  spans are stripped before scanning, so quoted material and code aren't flagged.
  Two known limits, both tracked in `MAINTENANCE.md`: a quoted span must sit on
  one line (a quotation long enough to word-wrap is not stripped), and the
  20-character floor leaves short quoted fragments in place. Where that matters
  a rule handles its own quotes — the figurative-"meet" gate subtracts
  quotations at any length, since a piece *about* a tell quotes it in fragments
  too short for the general hatch.

Rules decay: models change with every release, and a lexicon calibrated against
2024 output can be wrong by 2026. Standing review items — the em-dash rule, the
vocabulary lists, and the thinness of our calibration data — are tracked in
[MAINTENANCE.md](MAINTENANCE.md), with what would change our mind on each.

## Usage

```bash
python3 -m ai_tell_checker draft.md            # full scan
python3 -m ai_tell_checker draft.md --quick    # P0+P1 only, skips tier-3/stylometric
python3 -m ai_tell_checker draft.md --json     # machine-readable
python3 -m unittest discover tests             # rule regression tests (positive/negative examples)
```

Exit code 0 if no P0/P1 findings; 1 otherwise. P2-only findings don't fail the gate.

## Library use

```python
from ai_tell_checker import run
metrics, findings = run(open("draft.md").read())
```

Pass a `profile` (see `voice_calibration.Profile`) to add register-range checks and
reclassify any default tell as `allow` (never flag) or `soft` (rate-gated) for a
verified author usage pattern.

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
  four are advisory and a `voice_calibration.Profile` should override them with
  the author's own corpus values.
- **A vocabulary refresh** — the study finds LLMs have largely dropped "delve"
  and "tapestry" (those Tier-1 gates stay, being near-zero-false-positive, but
  they are now low-recall) in favour of ordinary polysyllables offered in
  quantity: "significant", "increasingly", "consequences", plus rare words and
  scientific lingo. Rather than chase the moving word list, the register rates
  above measure the habit itself.
- **An em-dash recalibration** — raw em-dash rate is no longer a general AI
  tell. Only Claude now exceeds human writers; ChatGPT uses markedly fewer than
  anyone in the study. Our P1 gate counts *tight-set* dashes (word—word), a
  narrower claim than frequency, but it is not immune: the study's own human
  prose scores 7.2 closed em-dashes/1k against our cap of 1.0, since unspaced
  dashes are ordinary British newspaper style. Treat a P1 there as weak
  evidence and calibrate `emdash_per1k_max` if you write that way. The default
  is left unchanged — one confounded sample (the article is partly *about*
  em-dashes) is not grounds to move a gate.
- **Confirmation** of the antithesis ("not X but Y"), "not only… but also" and
  rule-of-three rules. Usefully, the study's rule-of-three chart puts *The
  Economist itself* second-highest of all corpora measured — which is why that
  rule is density-gated here rather than flagged on sight.
