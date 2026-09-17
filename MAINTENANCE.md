# Maintenance notes

Standing items to revisit. This ruleset lints a moving target: model output
changes with every release, and a rule calibrated against 2024 output can be
wrong by 2026 in either direction. Each entry below records what we believe,
what evidence we have, and what would change our mind.

Add the date and the evidence when you act on one. Don't delete an entry —
close it with a note, so the next person can see what was already tried.

---

## 1. Em-dash rule review (opened 2026-08-04)

**Status:** resolved 2026-08-13. The rule is now P2-only and has a 200-word
measurement floor.

The old implementation gated at P1 on more than 1.0 *closed* em-dashes
(word—word) per 1,000 words, with the total rate warning at 2×. Two pieces of
evidence sat against the strong form of that rule:

- The Economist's July 2026 study (1.2m words) finds raw em-dash rate is no
  longer a general AI tell. Of ChatGPT-5.6, Claude Sonnet 5, Gemini 3.5 Flash
  and Grok 4.5, **only Claude** now exceeds human writers; ChatGPT uses markedly
  fewer than any other writer they measured. The habit was trained out between
  updates.
- Measured here on ~1,100 words of that study's own human, edited prose:
  **7.2 closed em-dashes per 1,000 words**, seven times our cap. Only one of its
  eight dashes ("Ha—great question!") is a quoted bot; the other seven are the
  publication's own. Unspaced em-dashes are ordinary British newspaper style.

**Resolution.** A rate calculated from one dash in a short paragraph was also
capable of producing an absurd P1 failure. Dash frequency now runs only on
passages of at least 200 words and always reports P2. It never affects the exit
status. The default threshold remains useful as an advisory comparison, and a
Profile can replace it with an author- or publication-specific threshold.

**Further calibration work,** roughly in order of how much it would tell us:

1. A second and third human corpus in the author's actual genre, measured with
   `metrics()["emdash_closed_per1k"]`. If edited British prose routinely sits
   above 1.0/1k, the cap is simply wrong and should move to roughly the 90th
   percentile of that corpus.
2. A re-measurement after each Claude release. If Claude's rate falls the way
   ChatGPT's did, even the advisory rule may no longer be useful.
3. Whether the *closed vs spaced* distinction still separates human from model
   output at all. That distinction is the rule's whole remaining claim, and it
   has never been measured here directly — only assumed from slopless's audit.

**Best calibration for a real user:** set `profile.emdash_per1k_max` from
their own corpus. That path already exists and needs no code change.

---

## 2. Vocabulary lists rot — review them against each new model (opened 2026-08-04)

**Status:** standing task, no end date.

`TIER1`, `TIER2` and `TIER3_WORDS` are lexicons, and lexicons decay. The
Economist study found LLMs have largely dropped "delve" and there are "not as
many tapestries" — two of our most prominent Tier-1 gates — in favour of
ordinary polysyllables offered in quantity ("significant", "increasingly",
"consequences"), rarer words ("interdependence", "reindustrialisation") and
scientific lingo ("parameter", "methodology").

**The asymmetry that governs trimming.** Recall loss and false-positive risk are
not the same problem and must not be treated the same way:

- A word models have *stopped using* (delve, tapestry) loses recall without, by
  itself, establishing that the rule now creates false positives. Keep it only
  until human-corpus evidence shows it is generating bad revision advice.
- A word that has become *common in ordinary human writing* creates false
  positives. **That** is the reason to trim or demote — move it down a tier, or
  into a Profile's `soft` set where it is rate-gated rather than flagged on
  sight.

So: trim on false-positive evidence, not on fashion. The July 2026 refresh added
"increasingly" and "consequences" to Tier-3 and removed nothing.

**Prefer a rate to a list where you can.** The register measures added in
`scan_lexical_register` — long-word density and Latinate/nominalisation density
— exist precisely because they don't rot: they catch "methodology" and
"reindustrialisation" without either word being named anywhere. When a new study
reports a vocabulary shift, ask first whether the *habit* behind it can be
measured. Individual words are the fallback, not the default.

**Review procedure** when a new frontier model ships, or a new corpus study
lands:

1. Generate a few thousand words from the new model on tasks matching the
   author's genre, and run `python3 -m ai_tell_checker --json` over it.
2. Note which existing rules no longer fire (recall loss — usually leave alone,
   per the asymmetry above) and which shapes recur that nothing catches.
3. For each candidate new tell, write the positive *and* negative examples into
   `tests/test_new_rules.py` before writing the regex. Every rule in this repo
   has both; that table is the false-positive audit.
4. Record the provenance in the rule's comment — which model, which study, which
   date — so the next reviewer can judge whether it has aged.

**Known candidates deliberately not added as words** (covered by the register
rates instead, and re-litigating them is wasted effort): parameter, methodology,
interdependence, reindustrialisation, and the "rare word / scientific lingo"
category generally.

---

## 3. Calibration data is thin (opened 2026-08-04)

Every threshold in the "register/rhythm" block of `checker.py` — sentence-length
variation, short-sentence share, comma/semicolon/parenthesis floors, long-word
and Latinate caps — is calibrated against a **single** ~1,100-word human sample
(The Economist, July 2026). The margins are wide for that reason, and all five
checks are advisory (P2).

The right fix is not better constants; it is an author profile built from the
writer's own corpus, which can range-check every one of these metrics.
If those numbers ever move to P1, they need a real human corpus behind them
first — several texts, in the genre being checked.

---

## 4. The escape hatch could not see a wrapped quote (opened 2026-08-13)

**Status:** resolved 2026-08-13 with span-preserving paired scanning.

The old `strip_escaped` implementation stripped double-quoted spans with
`r'"[^"\n]{20,}?"'`. The `\n`
exclusion means **a quotation long enough to word-wrap is not stripped at all**
— which, in hard-wrapped Markdown, is most quotations over about ten words.
This repo's own README carries a live example: the `"meets"` rule fires on
README's description of the `"meets"` rule, because the quoted example inside
it runs across a line break.

**The fix that doesn't work.** Allowing one newline inside the span —
`r'"[^"]{20,}?"'` plus a `count("\n") <= 1` guard — was tried on 2026-08-12 and
reverted. A regex cannot tell an opening quote from a closing one, and in a
document that uses quotes as inline example delimiters the pairing is
ambiguous, so the strip removes the *gap between* two examples and glues them
into a sentence nobody wrote:

```
antithesis ("it's not X — it's Y let's here's the thing: Full stop.
The best part: it learns.
```

That manufactured new findings out of the join — throat-clearing opener,
colon-dramatic reveal, negative-listing run — and took README from 24 findings
to 30 while only partly clearing what it was meant to clear. Two attempted
rescues failed as well: replacing the span with a space rather than deleting it
(stops words running together, but the fragments still form a sentence), and
refusing to strip spans containing `**` or a list marker (misses the case
above, where the glue sits between two ordinary bullet fragments).

**Resolution.** `strip_escaped` now pairs quote marks before applying the
20-character length threshold. It masks rather than deletes spans, preserving
offsets and newlines, and handles wrapped straight and typographic quotations.
It also recognizes tilde fences. Pairing before length-gating is the important
detail: short quoted examples remain visible without causing a closing quote to
be paired with the next example's opening quote.

**A narrower pattern remains useful for count gates.** Subtract quotes
inside the rule. `scan_meet_overuse` strips quoted spans of *any* length before
counting (`_QUOTED_ANY`), rather than the general 20-character floor: a count
gate over a single verb is trip-wired by a piece that quotes the tell in
fragments too short for the hatch to see. Erring towards silence is right for an
advisory count and wrong for a P1 rule, so copy this only for other count-gated
advisories.

---

## 5. Human-edit calibration (opened 2026-08-13)

**Status:** evaluation path added; confirmation remains open.

Private edit data motivated the evaluator and several narrowly guarded changes.
No raw passages, audit statistics, source subjects, repository identities, or
personal editorial profile belong in this public repository. Use synthetic
examples in tests and documentation.

Private source records must be confirmed before they are used as a calibration
baseline, and their origin must distinguish human-typed, human-directed, and
mixed human/model revisions.

---

## 6. Cliche-highlighter coverage survey (opened 2026-08-28)

**Status:** gaps closed; two deliberate deviations left open for review.

Simon Willison's LLM cliche highlighter
(<https://tools.simonwillison.net/llm-cliche-highlighter>) publishes 38
patterns in one file: 27 essayistic constructions and 11 adapted from
Wikipedia's ["Signs of AI
writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing). A
pattern-by-pattern comparison on 2026-08-28 found this ruleset fully covered 5,
partly covered 9, and had no equivalent for 24.

All 38 now have coverage. Placement followed the existing house rules: a widened
regex where a rule of the same meaning already existed (its label and `rule_id`
are unchanged), a new P1 entry where the shape is formulaic in nearly every
instance, and a new P2 entry where a writer can reasonably mean it. Three of the
gaps needed new machinery rather than a regex — `scan_sentence_echo`,
`scan_question_chain`, and the comma-chain arms of the two negative-run rules.

The comparison also turned up two defects unrelated to the survey:

- The tier-1 `underscore` pattern was `\bunderscore[sd]?\b`, which missed
  *underscoring* — the commonest form in LLM output. Now `(e|es|ed|ing)`.
- The credibility rule paired fixed subjects with fixed verbs, so "experts
  believe" flagged and "experts argue" did not. Subject and verb are now
  independent lists; concrete-evidence suppression is unchanged.

**Deliberate deviations from the source tool**, both towards silence:

1. **Stacked questions fire at three, not two.** Two consecutive questions is
   ordinary in an interview write-up, an FAQ, or a Socratic paragraph. If a
   corpus check shows runs of two are in fact rare in human prose of the kind
   this tool lints, lower it.
2. **The two negation chains need three items, not two.** "No pain, no gain"
   and "he did not ask, did not care" are ordinary English. Same test applies.

Also narrower than the source, for false-positive reasons found in testing:

- `stranded auxiliary contrast` requires the auxiliary to be **negated**. The
  source also matches un-negated auxiliaries, which is a large share of ordinary
  English clauses.
- `X is dead` fires only as a short complete sentence. The source's
  `[\w\s]{3,30} is dead` matches any mid-sentence use.
- `you already know` needs a demonstrative object or an infinitive. Without
  that guard it flagged "you already know how the parser handles trailing
  commas", which supplies its own content.
- `in the heart of` needs a place after it, not a metaphorical object.
- The participle tail is **P2, not P1**, and does not accept an indefinite
  object: "Sales rose 12%, reflecting a weaker pound" names a real cause. Only
  the definite/wh- form is advisory-flagged. Revisit if a corpus check shows
  the definite form is also usually legitimate.

**What would change our mind:** a false-positive audit over human prose in the
genres this tool is used on. The measured cost so far is small — across this
repository's own four prose documents the survey added two P2 findings (both
correctly identified colon-into-a-triple lists) and no P1 findings. That is four documents,
not a corpus.

---

## 7. Adversarial review of the coverage survey (opened 2026-08-28)

**Status:** all fifteen findings fixed the same day; two open questions below.

A second model (Codex, GPT-5.6) was asked to review the section 6 changes
adversarially and to construct plausible, well-written human sentences that trip
each new rule. It found fifteen defects, every one reproducible. The pattern in
them is worth recording: **the false positives clustered in British academic,
legal and policy register** — precisely the writing this tool is used on, and
precisely what a synthetic test table written by the rule's own author does not
probe. Adversarial FP-hunting by a second model should be a standing step when
rules are added, not a one-off.

What the review found, and what changed:

- **A P0 fired on an ordinary identifier.** "The contentReference field stores
  the parent object id" is a sentence about a database column. The bare-token
  arm added in section 6 dropped the markup punctuation that made those tokens
  unambiguous. Every arm now carries its punctuation.
- **Quadratic backtracking** in the "don't VERB it" rule: an unbounded lazy span
  made every opener rescan the tail (1.4s on 4,000 repetitions). Bounded to 80
  characters; the same input is now 0.012s at 8,000.
- **The reduced-relative fix from earlier the same day was wrong.** Inferring
  clause structure from the following token both missed "a framework *built*
  around local accountability" and broke "The report walks to school". The verb
  list now carries present-tense forms plus the intransitive pasts only: an
  intransitive verb has no passive, so its past form cannot head a reduced
  relative. **Open question:** this gives up the transitive past-tense tell
  ("the strategy pushed schools into it"). Recovering it needs part-of-speech
  tagging, which needs a dependency this project does not take. Revisit if a
  stdlib-only tagger becomes practical.
- **`scan_sentence_echo` closed a gap it should have broken.** Short sentences
  were filtered before adjacency was tested, so "A shopping cart is an object in
  the system. Fine. A chat room is an object in the system." read as two
  consecutive sentences. They are now kept in the sequence with an empty gram
  set, which ends a run.
- **A documented carve-out did not hold.** "worth naming as" double-flagged.
- **Question runs missed quoted questions** — the sentence splitter did not
  allow a closing quote between the "?" and the space.

Six rules were **demoted or narrowed because a good writer can mean them**:

| Rule | Sentence that broke it | Change |
|---|---|---|
| tier-1 bustling / garner / commendable | "the market square was bustling with shoppers" | moved to tier 2 (cluster-gated); also removes the surname hack for *Garner* |
| negative parallelism | "the duty applies not merely to ministers but also to civil servants" | P1 → P2 |
| negation comma chain | "No claimant was excluded, no application was delayed, and no payment was withheld" | split from the P1 fragment rules into its own P2 rule |
| didactic hedging | "It was worth asking whether the estimate included informal care" | *pause / consider / ask* dropped from the arm |
| announced candor | "To be clear, section 4 applies only to claims filed after 1 April" | *to be clear* dropped |
| challenges-and-outlook | "Challenges remain in estimating the prevalence of unreported offences" | *challenges remain* restricted to a bare closer |
| "evolving landscape" | "The changing landscape of local government finance requires a revised funding formula" | P1 → P2 |
| "sit with that" | "She sits with the discomfort before answering" | *sits* dropped; imperative and gerund only |
| "the punchline is" | "In this version of the joke, the punchline is deliberately withheld" | copular arm now requires *that* |

**Second open question:** the 38-pattern coverage of the source tool is
unchanged, but nine of its patterns now sit a tier lower than the tool puts
them. That is the intended posture — this tool gates a draft and the highlighter
only highlights — but if a user wants the stricter reading, that belongs in a
profile, not in the default ruleset.

**Follow-on (2026-08-28): the sentence splitter was blind to markdown.** While
revising a briefing against the tool, the second model noticed that a
`clause-chain-overload` finding reported a 67-word sentence where the real
sentence was 16 words. Cause: the sentence-boundary regex looked for a capital
immediately after the terminal punctuation, so a paragraph opening with
`**Dispositions** govern …` never split from the sentence before it. Every
sentence-level scanner shared the defect — inflated word and link counts,
merged clusters, and question runs written in quotation marks going unseen.
There is now one `_SENTENCE_SPLIT` constant that steps over closing quotes and
brackets, and over opening emphasis, blockquote markers and quotes. On the
briefing that surfaced it, the document-level P2 count fell from 29 to 26 with
no change in P0 or P1: three of the findings had been artefacts of the merge.

---

## 8. Wikipedia "Signs of AI writing" catalogue (opened 2026-08-28)

**Status:** eleven rules shipped, three candidates withdrawn, one open question.

The cliche highlighter in section 6 adapts eleven patterns from Wikipedia's
["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing).
The guide itself is much larger. This entry works the rest of it.

**Method — the adversarial pass was built into the process, not bolted on.**
For each candidate, a corpus of positives *and* adversarial negatives was
written **before** the rule, in the registers that broke section 6: British
academic, legal, policy, technical documentation and ordinary journalism. A rule
could not be made to pass by narrowing its test, because the test predated it.
A second model then attacked the batch. Both artefacts are worth keeping as a
template: the first pass killed one candidate before a line was written, and the
second found fourteen defects in what survived.

### Withdrawn before implementation

- **Copulative avoidance** ("functions as", "operates as", "represents",
  "features", "maintains", "offers", "refers to"). Every negative in the corpus
  was a legitimate sentence: "the relay operates as a fail-safe when power is
  lost", "the school operates as a charitable trust and files accounts
  accordingly". The guide is right that LLMs avoid plain "is"; no regex
  separates that from the many honest uses. Wikipedia-specific.

### Withdrawn after the review found a decisive negative

- **"natural beauty"** in the promotional rule. The statutory purpose of a
  National Park is to "conserve and enhance the natural beauty of the area",
  and an Area of Outstanding Natural Beauty is a designation. A P1 rule cannot
  own that wording, and no determiner guard separates it from brochure copy.
- **"renowned" and "groundbreaking"** in tier 2. Two tier-2 words in one
  paragraph is a P1, and "The renowned architect's groundbreaking design
  replaced a derelict bus depot with 48 council homes" is good journalism.
  The fixed phrases *diverse array* and *valuable insights* stayed.

### Also rejected, as Wikipedia-specific rather than prose defects

Canned notability language ("independent coverage", "cited/featured/profiled
in", "active social media presence", "trade publications") argues a Wikipedia
notability case; it says nothing about prose quality elsewhere. **"associated
with" / "in connection with"** are on the guide's vague-connection list and are
deliberately not implemented: in evidence writing "was associated with" is the
correct and precise term for a correlation, and flagging it would push writers
towards causal language. That is the opposite of what this tool is for.

### What the second review found in the eleven that shipped

Fourteen defects, all reproduced. The two that mattered most were both mine
being wrong about the world rather than about English:

- **The DeepSeek arm matched the wrong characters.** It flagged `【digits】`,
  which is ordinary Japanese lenticular punctuation — "設定画面で【1】を選ぶと"
  is a sentence in a manual — and missed the real export form,
  `〖85†L261-269〗`. A P0 that fires on Japanese prose is a bad rule; the
  corpus fixture was corrected too, since it encoded the same error.
- **A short quotation of a token failed a draft.** `The diagnostic message was
  "[cite_start]".` is a sentence *about* the residue. `scan_mechanical` now
  drops quoted spans of any length before scanning, the way `scan_meet_overuse`
  already did, because the general 20-character hatch is calibrated for prose
  and not for a token.

The rest: `:::writing` was only found at the start of a document (a line-anchored
arm inside a larger alternation never reached the unflattened text); the
credibility window ignored a source named in the previous sentence ("The sources
are identified in Schedule 2. Several sources confirm the dates."); "pivotal
turning point" double-flagged against tier 1; and the two new formatting
detectors mishandled tables, `1)` list markers, hard-wrapped lines, mismatched
code fences, setext headings, and treated two level-1 headings as overuse when
that is an ordinary compilation of two documents.

**Open question:** sentence-initial "Additionally," ships at P2 while "moreover"
and "furthermore" sit in tier 1 at P1. The three are the same move. Either the
new rule is too lenient or the two old entries are too strict, and the honest
answer is that neither has been tested against a human corpus. Do not settle it
by making the new one P1 to match.

**Known limitation:** the "Additionally," rule misses a paragraph that follows a
markdown heading, because structural scanning flattens the text and the heading
then sits between the full stop and the word. It is a P2 false negative, which
is the least harmful class, and fixing it means giving `scan_structural` a
notion of block boundaries.

---

## 9. Concise response block (opened 2026-09-16)

A maintainer supplied a short instruction block for models that answer
questions, reporting that it works well in general and seemed to work
especially well with OpenAI's gpt-6-astra. It is recorded in
`prompts/concise-response-block.md` as reported, with usage notes.

**Evidence:** one maintainer's impression, one model family, no corpus and no
comparison with `prompts/upfront-writing-spec.md`. Treat it as a candidate.

**Known conflicts with existing guidance:** it bans “use”, hyphenated
adjectives, and every “X, not Y” construction. The first contradicts its own
request for familiar words, the second catches established compounds, and the
third catches contrasts the baseline specification itself relies on. The usage
notes suggest narrower readings, but those readings are untested.

**What would settle it:** draft the same set of tasks with the baseline
specification, with this block, and with both, on at least two model families.
Scan the outputs with the checker and have a human editor rate accuracy and
readability blind. Record whether the literal “use” and hyphen bans degrade
wording, and whether combining the prompts produces conflicting behaviour.
Do not add any of the block's phrases to the ruleset on this evidence alone.
