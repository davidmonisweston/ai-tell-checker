# The rule catalogue

Every rule family the checker runs by default, with examples and the guards that keep each one quiet on ordinary prose. The README has the short version.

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
- **Tiered vocabulary (P1/P2):** Tier-1 words (delve, leverage, robust,
  seamless, utilize, …; `high-leverage` is exempted as an established
  adjective; plus the Claude-associated "load-bearing" metaphor, with a
  construction-noun carve-out) are reported at P2 one at a time and fail the
  draft (P1, `lexical.tier1.stack`) only when three or more distinct ones land
  in the same sentence. In a blind ruling exercise a single stock word read as
  fine in 43 of 50 sentences (`MAINTENANCE.md` section 13). Tier-2 words flagged only when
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
  triple, the stranded negated auxiliary, participle sentence tails), and the
  October 2026 Graphite shapes ("Why governance matters", "is more than a
  perk, it is a strategy", "adds another layer of complexity"), and three
  shapes from the November 2026 declauding comparison: a chatbot's closing
  offer to do more ("Would you like me to expand on any of these points?",
  P1, only with a generic object, so "Would you like me to send the board
  papers?" passes), headings that withhold or grade their section ("What the
  cache is actually for", P2), and bold list labels that the item repeats
  ("**Speed:** The speed is better", P2). A construction the document uses
  twice is reported once more as `structural.construction-used-twice` (P2),
  because a repeat is a habit rather than a choice. Em-dash
  frequency is no longer in the default ruleset: current models use fewer
  dashes than human writers, so it runs only when a profile sets a house-style
  cap.
- **Stylometric (P2):** type-token ratio (a repetition check; model text is
  more lexically diverse than human text, not less), paragraph-length
  uniformity, sentence-length uniformity (coefficient of variation, plus a
  "no short sentences" check), punctuation *scarcity* (the one signal that runs
  opposite to the rest — no semicolons, no brackets, nobody quoted, on 600+
  words; cluster-gated at 2+ signals), long-word and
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

- **Register profiles:** `--profile technical-agent` (commit messages,
  pull-request descriptions, agent reports) turns off the spelling advisory,
  allows "robust", and adds P2 rules for "gated on", flat-certainty adverbs
  ("provably", "quietly"), court vocabulary for code ("verdict", "carve-out"),
  checking claims with no result beside them ("re-derived",
  "mutation-checked"; silent when a number shares the sentence) and coinages
  such as "unwired". `--profile technical-docs` (READMEs and guides) adds
  documentation that describes the change rather than the thing ("we now
  use", "the previous implementation"). None of these run by default: every
  word in them is ordinary in policy, legal or news prose.

- **Calibration-only metrics:** lexical density and stdlib estimates of three
  constructions current models overuse (relative clauses without "that",
  hyphen-led noun stacks, inanimate subjects with verbs that need a mind),
  reported in `--json` output and never as findings.

Rules decay: models change with every release, and a lexicon calibrated against
2024 output can be wrong by 2026. Maintenance history and standing review items
— including the em-dash rule, the vocabulary lists, and the thinness of our calibration data — are tracked in
[MAINTENANCE.md](MAINTENANCE.md), with what would change our mind on each.
`python3 -m ai_tell_checker.provenance` lists each rule's evidence source and
the date it is due for review.

This is a linter, not a detector, and the measurements say so plainly: on
Graphite's October 2026 corpus, the default gate fails pre-2022 human web
articles about as often as articles by current GPT and Claude models (see
MAINTENANCE.md section 12). A finding means the sentence is worth another
look, whoever wrote it.
