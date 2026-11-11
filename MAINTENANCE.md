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
measurement floor. **Updated 2026-10-23: removed from the default ruleset;
it now runs only when a profile sets `emdash_per1k_max`.** See the note at the
end of this section.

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

**2026-10-23: calibration item 2 came true, and the rule left the defaults.**
The July claim that "only Claude now exceeds human writers" no longer holds.
Graphite's parallel corpus (October 2026; section 12) puts Claude Opus 5.5 at
0.019 em-dashes per 1,000 words, measured here over all 9,974 topics, against
1.31 for the pre-2022 human articles on the same topics. Opus 5 was at 2.85.
GPT-6 Astra (0.27), GPT-5.6 Sol (0.23) and Gemini 3.1 Pro (0.03) are all below
the human rate too. On the clean human subset, the old default cap flagged
13.3% of human articles and 0.0% of Opus 5.5 ones. A default that mostly
flags people is not a revision prompt worth keeping, so the advisory now runs
only through a profile. Item 3 above (closed versus spaced) is moot for the
default ruleset and stays open only for house-style profiles.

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

**2026-10-23:** the first trim on that evidence. "moreover" and "in order to"
moved from P1 to P2 (rule ids unchanged) because the Graphite corpus shows
human articles using each more often than any current model; "delve",
"tapestry" and "underscore" lost recall in the same corpus but stay, per the
asymmetry. "meaningful" and "dependable" joined Tier-3, and three Graphite
phrases joined the Tier-3 phrases. Section 12 has the figures. The review
procedure now has two tools: `python3 -m ai_tell_checker.mine` ranks the
phrases a model corpus overuses against a reference corpus, so step 2 below no
longer depends on someone else's published list, and
`python3 -m ai_tell_checker.provenance` lists rules whose recorded evidence is
due for review.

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

**2026-10-23: partly addressed.** The thresholds were recalibrated on 2,203
clean pre-2022 human web articles from the Graphite corpus (section 12), at
about the 5th or 95th human percentile, so each flags roughly one human
article in twenty. That is many texts, but one genre, and not the policy and
academic register this tool is mostly used on. The author profile is still
the right fix; the defaults are now at least measured.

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

**Resolved 2026-10-23 against a human corpus.** Per 1,000 words in the
Graphite corpus (all 9,974 topics):

| | human | GPT-6 Astra | GPT-5.6 Sol | Opus 5.5 | Gemini 3.1 Pro |
|---|---|---|---|---|---|
| moreover | 0.019 | 0.000 | 0.001 | 0.001 | 0.009 |
| furthermore | 0.020 | 0.000 | 0.000 | 0.000 | 0.549 |
| Additionally, | 0.061 | 0.000 | 0.000 | 0.001 | 0.257 |

"moreover" is commoner in human articles than in any current model's, which
matches Thelwall and Kousha (arXiv:2604.07565), so it moved to P2.
"furthermore" stays at P1: it is now a Gemini habit, 27 times the human rate,
though GPT and Claude have dropped it. "Additionally," stays at P2; it too is
mainly Gemini's. The three are the same move in English, but not in current
models.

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

---

## 10. Graphite and Bloomberry tell surveys (opened 2026-09-17)

**Status:** three advisory rules shipped, four candidates withdrawn, the
Bloomberry catalogue recorded without new rules.

### Sources and what their evidence is

**Graphite, "AI tells"** (<https://graphite.io/five-percent/research/ai-tells>,
September 2026). A frequency study. It compared 10,000 human articles from
Common Crawl, all published before 30 November 2022, with 10,000 articles from
each of nine models (GPT-4.1, GPT-5, GPT-5.6 Sol, GPT-6 Astra, Claude Opus 4,
4.6 and 5, Gemini 2.5 Pro and 3.1 Pro). The models wrote from summaries of the
human articles, under a system prompt asking for "a professional yet friendly
tone". A tell needed at least twice the human rate. The page does not say
whether rates are per article or per token. Some published figures compare two
models rather than a model with the human baseline ("every single", "single
most", "may provide"); those are not evidence of a prose defect and were not
used. The underlying dataset is linked from the page as a Google Drive folder
and has not been examined here.

Two cautions carry over to any rule taken from it. The baseline is web
articles, which is not the register this tool is used on. And the study itself
reports that eleven established tells fell by 41 to 86% across model versions,
and that 65% of tells are unique to one model family.

**Bloomberry, "AI Sentence DNA"**
(<https://www.bloomberry.ai/research/ai-writing-patterns>, version 1.0, June
2026, CC BY 4.0; technical report PDF and a 141-entry JSON sample). An
inventory, not a frequency study. It counts 7,622 entries from the vendor's
own production blocklists, regex surface-form expansions, and 612 entries
collected from published lists (Kobak et al. 2025, Wikipedia's "Signs of AI
writing", Slopwash, Embryo, and a 300-word ChatGPT list). Apart from the
Kobak ratios it cites, it publishes no frequencies, and its hook patterns were
drawn from LinkedIn-style social posts. The report says that single entries
are not diagnostic and that formal academic and business writers score high
without model involvement.

### Coverage on 2026-09-17

Each phrase was probed in a neutral sentence. Of 39 Graphite phrases, 3 were
already flagged ("furthermore", "additionally", "comprehensive"). Of 93
Bloomberry phrases and hooks probed, 27 were already flagged. Most Bloomberry
misses come from sources already worked in sections 6 and 8, or from the
LinkedIn hook register.

### Shipped, all P2

Positives and negatives for seven candidates were written by a separate agent
before any rule existed. They are in `tests/adversarial_corpus.py` under
`GRAPHITE_CANDIDATES`.

- **Uncontracted negated definition** ("is not simply X; it is a Y"). The
  second clause must restate the subject with an article, which excludes a
  legal test ("it is whether") and a consequence ("it operates to"). Known
  cost, accepted at P2: doctrinal recharacterisation such as "The duty is not
  merely contractual; it is a statutory obligation" fires.
- **"Feels less like X and more like Y."** Restricted to *feel*. Every
  negative for "is / behaves / operates / functions less like" was a
  legitimate characterisation, so those forms stay silent.
- **Bare importance flag** ("This matters because", "Here's why this
  matters:", "Why does this matter?"). Bare pronoun subject only, suppressed by
  concrete evidence. Known cost: an ordinary cohesive "This matters because
  the burden lies with the applicant" still fires.

### Withdrawn before implementation

- **"rather than merely / simply"** (Claude Opus 5, 160x). All ten negatives
  had the same syntax; only the grandeur of the verbs differed.
- **Tradeoff denial**, "without sacrificing / losing / compromising"
  (2.6–22x). Technical and legal prose states real tradeoffs in this frame.
- **Stock transitions**, "another dimension", "together, these", "looking
  ahead", "what comes next" (28–117x). "Together, these findings" and
  "Looking ahead, the next chapter" are ordinary academic signposting.
- **"absolutely essential / crucial / vital / critical"** (Gemini 3.1 Pro,
  32x). The negatives state the consequence that justifies the intensifier,
  and no deterministic guard separates them.

Also not attempted: the evaluative adjectives ("dependable", "deliberate",
"profound", "immense", "incredibly"). They are single words tied to one model
version each, which section 2 says decays fastest, and "deliberate" is a legal
term of art.

### What the second review found

A second agent attacked the three shipped rules. Four defects were fixed:
the negated-definition rule missed a spaced en dash, the British house form;
"Here's why this matters" missed a typographic apostrophe; both the negated
definition and the "feels" rule could join a heading or list item to the next
block, because structural scanning flattens all whitespace; and a restated
noun phrase double-flagged with `cross-sentence antithesis restatement`. The
three rules now scan text flattened within blocks only
(`checker._flatten_blocks`).

**Open defect, found in passing and not fixed here:** the existing P1
antithesis patterns (`it'?s not`, `isn'?t just`) accept only a straight
apostrophe, so "It’s not a tool, it’s a partner." with typographic
apostrophes does not fire. Fixing it raises P1 findings on text that passes
today, so it needs its own change and negatives.

**Also observed:** the tier-1 `serves as / stands as` and `in order to`
entries fire at P1 on "The hall serves as a polling station" and "The council
cut fees in order to attract shoppers". Both are recorded choices, not
defects, but they are the plainest P1 false positives the probe sentences
produced.

**What would change our mind:** the Graphite dataset. If its per-article
counts show "matters because" or the negated definition at similar rates in
the human articles most like policy or academic prose, demote or withdraw the
rule. If "rather than merely" or "absolutely essential" turn out to be rare
there, reconsider them with a density gate.

**Checked 2026-10-23 (section 12).** On 2,164 clean human articles from the
Graphite corpus, the importance flag fires on 0.1% and the negated definition
on 0.0%, against 1-14% and 1-7% of model articles, so both stay. "rather than
simply/merely" appears in 0.1% of human articles and 3-10% of current model
ones, so it returned with the repetition gate of the Tier-3 phrases, along
with "looking ahead" and "what comes next". "absolutely essential" was not
re-measured. "in order to" moved to P2 (section 2); "serves as / stands as"
stays at P1, since current models use it at least as often as the human
articles do (human 4.2%, Opus 5.5 6.9%, Gemini 3.1 Pro 18.1%).

---

## 11. Processing-cost constructions (opened 2026-10-23)

**Status:** metrics added; no rule. Open.

Clark, Martin and Mahowald, "Why is AI-generated language so hard to
understand?" (arXiv:2610.29162, 21 October 2026), compare nine current models
(Claude Sonnet 5, Opus 5, Opus 5.5 and Fable 5; GPT-5.6 Luna, Terra and Sol;
GLM-5; Kimi K2.5; data collected September 2026) with human text and with
round-trip translations that keep the meaning and change the wording.
Against both, models overuse constructions known to slow readers down:
inanimate subjects with verbs that need a living one ("the docstring
promises", "this asymmetry bites"), word pairs a reference corpus never
contains, relative clauses without "that", nouns used as verbs ("calendar
it"), stacked nouns, and long dependencies. The effects are largest in chat
and agentic coding and smallest in single-shot essays, which are closest to
this tool's documents. A length-penalty fine-tune reproduced the shift, so the
authors trace it to training that rewards short output. Opus 5.5 scored lower
than Opus 5 on 19 of 21 comparisons. Their human baselines are subtitles,
StackExchange and US school essays, not this tool's register.

**Probe before any change:** of 26 example sentences from the paper, the
checker caught none of the constructions they illustrate.

**What shipped:** calibration-only metrics, no findings. `lexical_density`,
`relative_bare`, `relative_that`, `reduced_relative_share`,
`hyphen_stack_per1k` and `animate_verb_per1k` (rules.py, "Processing-cost
measures"). They are surface proxies for what the paper measures with a
dependency parser and a classifier, and they undercount. On the Graphite
corpus (section 12) the relative-clause and animate-verb proxies are zero for
the median article from every source, so they are too sparse to separate
anything at article level; lexical density is the only one with a clear
gap (median human 0.57, current models 0.60-0.65).

**Withdrawn before implementation, with the sentence that stopped each**
(`tests/adversarial_corpus.py`, `OCTOBER_2026_CANDIDATES`):

- An ingestive or biting verb on an abstract subject. "Inflation eats into
  real wages", "the tax bites at £100,000", "rent swallows a third of
  take-home pay" and "the handler swallows the exception" are all ordinary.
- A code noun with a mental verb, for the technical profile. "The compiler
  knows the type" and "the linter thinks the import is unused" are how human
  developers write.

Because no code-subject rule survived, the escape hatch still masks inline
code to spaces rather than a placeholder word. Revisit that if a rule ever
needs to see a code span in subject position.

**Writing guidance changed instead.** `prompts/upfront-writing-spec.md` no
longer asks for "the shortest wording" without qualification: it asks for the
shortest wording a reader can follow at first reading, and names the
constructions. `prompts/concise-response-block.md` carries a usage note on
concision and the active voice. The paper tested a training penalty, not
prompts, so this is a precaution rather than a measured effect.

**What would change our mind:** a stdlib way to see clause structure (section
7's open question), or a human corpus in the target register showing one of the
proxies separates model from human text at document level.

---

## 12. Current-model research and the Graphite corpus audit (opened 2026-10-23)

**Status:** acted on; several items open.

### Sources

- **Graphite, "AI Tells: Opus 5.5 Update"** (1 October 2026,
  graphite.io/five-percent/research/ai-tells-opus-5-5-update). The September
  study (section 10) plus Claude Opus 5.5, released 22 September 2026: 9,974
  topics, each with a pre-2022 human web article and an article from each of
  ten models written from a GPT-4.1 summary of it. The corpus is downloadable
  from the page (the page states no licence; nothing from it is in this
  repository). Graphite reports Opus 5.5's em-dash rate down 99% from Opus 5,
  "this matters" at 116 times the human rate, "why _ matters" 92, "is more than
  a _ it" 98, "adds another layer" 27, consecutive versions sharing only
  19-46% of their tells, and Claude moving towards human word distributions
  while GPT moves away. Graphite is a marketing firm; the study is not
  peer-reviewed, and its "mannered prose" score is judged by Opus 5.
- **Clark, Martin & Mahowald**, arXiv:2610.29162 (section 11).
- **Waterloo News, "What is Claudish?"** (8 September 2026): coding-agent
  jargon such as "gated on", "load-bearing", "X-gated", "byte-identical".
- **Thelwall & Kousha**, arXiv:2604.07565: LLMs avoid "moreover" and "thus".
- **Juzek, Ming & Hernandez**, LREC 2026: automated overuse metrics; the
  model for `ai_tell_checker.mine`.
- **Shan, Lee & Hao**, arXiv:2608.27855 (EMNLP 2026): generated text is more
  lexically diverse than human text; model *editing* mainly lowers lexical
  density. Open models only.
- **Abdulhai et al.**, arXiv:2603.18161, and **Sourati et al.**, *Nature
  Human Behaviour* (2026): model revisions shift meaning and stance and narrow
  stylistic variation. Older models.
- **Rudnicka & Juzek**, arXiv:2608.06589: each model has its own style, and the
  2024 and 2026 model generations differ.

### What the corpus audit found

The default ruleset was run over the Graphite corpus: 3,000 random topics,
then all 2,164 topics whose human article passed a cleanliness filter (lines
end in sentence punctuation, no repeated lines). About 78% of human articles
are scraped pages with navigation and repeated headlines, so the clean subset
is the one quoted here. Per-1,000-word rates are over all 9,974 topics. The
figures were measured before the review fixes at the end of this section,
which only narrowed P2 rules and so cannot raise any gate rate.

1. **The gate does not separate human from current-model writing, and was
   never meant to.** Before this change, 47.0% of clean human articles failed
   the gate (any P0/P1), against 48.2% for GPT-6 Astra, 48.9% for GPT-5.6 Sol,
   54.0% for Opus 5.5, 84.8% for Gemini 3.1 Pro and 91.7% for GPT-4.1. After
   it, 40.5% of human articles fail and model rates are unchanged to within
   1.6 points. A finding is a revision prompt; this is the measured reason
   never to read one as evidence of authorship.
2. **Em-dashes reversed** (section 1): human 1.31 per 1,000 words, Opus 5.5
   0.02, Astra 0.27, Gemini 3.1 Pro 0.03. Removed from the defaults.
3. **Commas reversed:** median per 1,000 words, human 49, Opus 5.5 63, Sol 63,
   Astra 49. The comma signal left the sparse-punctuation rule; semicolons and
   brackets are still scarcer in model text (human articles with neither:
   29%; current models: 70-88%), so that rule now needs 600 words.
4. **Lexical diversity reversed:** median type-token ratio, human 0.48,
   current models 0.50-0.56. The TTR rule is a repetition check, and its floor
   moved from 0.40 (17.3% of human articles flagged) to 0.33 (5.2%).
5. **Four P1 or P2 rules fired more on human articles than on any current
   model:** "in order to" (human 7.6%, current models at most 0.6%), "when it
   comes to" (6.5% against at most 6.1%), "moreover" (1.3% against at most
   0.7%), and the sentence-echo run (32.9% against at most 5.4%). The first
   three moved to P2 with their rule ids unchanged. The echo rule had a defect
   (a repeated proper name counted as a repeated frame) and a 4-word run that
   mostly caught topical repetition; with a name guard and a 6-word run it
   fires on 6.5% of human articles.
6. **Register thresholds recalibrated** to about the human 5th or 95th
   percentile: long words 22% → 27%, Latinate 5.5% → 6.5%, sentence-length CV
   0.35 → 0.33, short sentences 8% → 5%. Human medians match the Economist
   sample (section 3). Advisory findings per clean human article fell from
   3.80 to 2.67; per current-model article from 4.5-5.8 to 3.5-4.6.
7. **New or widened rules, all P2**, chosen by ratio and checked for human
   rate: the importance flag now catches "Why X matters" (Astra and Opus 5.5
   2.2-2.6% → 13.5% of articles; human 0.1%); "is more than a X; it is a Y"
   (models 0.0-3.6%, human 0.0%); "adds another layer of" an abstraction
   (models up to 2.9%, human 0.1%); "meaningful" and "dependable" in Tier-3
   density; "looking ahead", "rather than simply/merely" and "what comes next"
   as Tier-3 phrases.
8. **Recall loss, kept by the section 2 asymmetry:** "delve" 0.000 per 1,000
   words in Astra, Sol and Opus 5.5; "genuinely" fell from 0.61 (Opus 5) to
   0.07 (Opus 5.5), still seven times the human rate; "underscore" is now
   mainly a GPT-5/Astra habit.
9. **Not shipped:** helpfulness phrases ("can help you" 8.2% of Opus 5.5
   articles against 4.7% human, a weak ratio, and plain-English guidance uses
   them); superlatives; "does not establish" (Astra 4.5% of articles, human
   0.0%, but the correct phrase in evidence writing); "byte-identical".

### Other changes in the same update

- **Technical-agent profile** (`--profile technical-agent`, `profiles.py`):
  spelling advisory off, "robust" allowed, "gated on" at P2. "X-gated" was
  withdrawn before implementation ("voltage-gated", clock gating). Rate-gating
  "robust" was the first attempt; review showed the 0.6-per-1,000 soft gate
  still fails a 40-word commit message on one use.
- **Provenance table** (`provenance.py`) keyed by `rule_id`, with source,
  models, date observed and review date. 105 of 202 rules had recorded
  evidence when it was added; the rest show as undocumented.
- **Candidate miner** (`mine.py`) for the section 2 review procedure.
- **Evaluator:** `draft_origin` (`model_generated` or `model_edited_human`),
  results by origin, and before-to-after drift in six style metrics, because
  generated and edited text leave different traces (Shan et al.) and model
  revisions drift (Abdulhai et al.).
- **Revision workflow:** `docs/agent-workflow.md` now asks for a claim-by-claim
  and stance comparison before accepting a model-made revision.

### Open

- The clean human subset is web journalism, blogs and marketing from before
  2022, not policy or academic prose. Repeat the audit on a human corpus in the
  target register before any threshold moves again, and before anything moves
  to P1.
- Human writing is absorbing model style (Sourati et al.; Deng on Claudish), so
  a pre-2022 baseline flatters human prose by a growing margin. Date every
  calibration sample.
- Several advisory rules still fire on a third or more of clean human articles
  with little or no separation: rule-of-three density (human 60%, models
  60-92%), sweeping absolutes (32% against 21-52%), and clause-chain overload
  (16% against under 5% for current models). The last is a readability check
  rather than a model tell, so its human rate is not by itself a defect, but
  all three deserve the section 7 treatment.
- The audit scripts lived outside the repository. If this is repeated, add a
  small, data-free harness under `tools/`.
- A numbered list marker ("1. Why timing matters") counts as concrete evidence
  for the suppressible rules, so it silences them. Stripping the marker before
  the evidence check would change several older rules; not done here.
- The older P1 trailing-demonstrative rule fails "The bridge was more than a
  crossing; it was the only route to the hospital", a good sentence. Found by
  the review below; it predates this update and needs its own negatives.

### What the second review found

A second agent attacked the batch after it was written, as sections 7 and 8
require, and reproduced eleven defects; none failed a human draft at P1 under
the default ruleset. All were fixed with regression tests in
`tests/test_research_2026.py` (`TestAdversarialReview`):

- The "Why X matters" arm fired on subject clauses ("Why consent matters to
  the analysis is disputed") and on the noun ("Why procedural matters now
  dominate the docket"), and missed list items and "Here's why the vote
  matters to us all."
- "is more than a X" missed the past tense, let "a pound a day" and "a
  fortnight at sea" through, accepted "They are …" after a full stop, and
  double-flagged a P1 trailing-demonstrative sentence.
- "adds another layer of interest" is finance; the rule also lacked
  evidence suppression.
- In the technical-agent profile, rate-gating "robust" still failed a short
  commit message at P1 (now allowed outright), and "gated on" fired on
  "ligand-gated" and on clock edges.
- The hyphen-stack metric backtracked quadratically on long hyphen chains
  (0.87s on one 15,000-character token); it is now linear.
- Smaller: punctuation scarcity read rounded rates (one semicolon in 24,000
  words read as none), lexical density split curly-apostrophe contractions,
  and the miner raised tracebacks on a missing file or a malformed `--ngram`.

Accepted, not fixed: a six-word echo run misses short frame echoes ("The real
question is who decides. The real question is who pays."), and the name guard
hides echoes between Title Case or all-caps sentences.


## 13. Blind ruling exercise (opened 2026-11-04)

### What was done

One editor ruled 82 sentences Tell, Fine or Unsure without seeing what the
checker did with them. Fifty tested ten tier-1 words (`boasts`, `nestled`,
`embark`, `beacon`, `tapestry`, `realm`, `robust`, `comprehensive`,
`vibrant`, `serves as`),
five sentences each across registers from hotel brochures to history
narration. Thirty-two tested four sentence shapes the editor had flagged by
ear while revising long-form history scripts. Fourteen of the shape
sentences came from those scripts and the rest were written for the
exercise. The ruling workbook and the private sentences stay outside this
repository; the fixtures here are synthetic restatements.

### What it found

- **Tier-1 words.** 43 Fine, 5 Unsure, 2 Tell, and both Tells were about
  something else in the sentence (a loosely joined ", and" clause; an
  abstraction "nestled" in a strategy). The checker failed 49 of the 50 at
  P1. The editor marked several overclaims ("a beacon of hope") as poor
  writing but not tells.
- **Shapes.** 17 Tells; the checker flagged one, and only because the
  sentence contained "boast". Objects that say, remember or tell a story;
  ", and it" clauses repeating the subject; ideas that compete or share a
  place; and corrections split into short sentences were the consistent
  Tells. "The pottery shows", "the inscription records", "the idea frames"
  and contrasts joined in one sentence were Fine.

### What changed (checker 1.3.0)

- A single tier-1 word is P2 with its `rule_id` unchanged. Three or more
  distinct tier-1 words in one sentence fail at P1 as `lexical.tier1.stack`.
  Two was tried first and failed a sentence ruled Fine ("The town boasts a
  thriving arts scene"), so the threshold is three. Stacking itself was not
  ruled on: the exercise's only stacked sentence was the worked example.
- Four P2 shapes: object that speaks, ", and it" repeated subject, ideas
  that compete, split reversal. Fixtures in `tests/adversarial_corpus.py`
  (`RULING_SET_2026_11`) were written before the rules; tests in
  `tests/test_ruling_set_2026_11.py`.
- `prompts/upfront-writing-spec.md` gained the matching drafting
  instructions, so a model is told the principle before drafting and the
  checker tests for it afterwards.

Scored against the 82 rulings after the change: the checker catches 11 of
the 17 shape Tells (was 0 for the right reason), and no sentence ruled Fine
fails the gate except one holiday-let sentence caught by the older
travel-brochure boilerplate rule, which this exercise did not revisit.

### Open

- **One reader.** Every rule here rests on one editor's rulings. Have a
  second reader rule the Unsure rows and a fresh set before any of these
  moves to P1. Provenance review date: 2027-05.
- **Stacking** needs its own ruling set: two, three and four stock words in
  one sentence, in and out of register.
- **Ambiguous quantifiers.** ", and most now combine them" was ruled a Tell
  where "most" could point at either of two plural nouns, and Fine where it
  could only mean the 40 schools just surveyed. A rule would need plural-noun
  counting the competing-antecedent scanner does not yet do.
- **Vague referents.** "the original what?", "later than what?": a
  comparison or noun left without its object. Ruled very AI-like; no rule
  yet.
- **Disagreement with an existing rule.** "The policy reaches only a third of
  eligible families" was ruled Fine, but the abstract-subject physical-verb
  rule flags "reaches" at P2. Not changed on one ruling.
- **Not measured on a corpus.** The four shapes have not been run over the
  Graphite parallel corpus (section 12); do that before relying on their
  rates.

---

## 14. Declauding comparison (opened 2026-11-11)

**Status:** one defect fixed, four default rules and five profile rules
shipped, two tools and two workflow steps added, four candidates withdrawn.
Open: none of the new rules has been measured on a corpus.

### What was compared

The declauding skill (`oaustegard/claude-skills`, release
`declauding-v0.13.0`, 9 November 2026, MIT licence) keeps a 56-entry register
of staged and flat-certainty prose, a regex linter, a source-versus-rewrite
diff, and a model review of headings, openings and closers. Nothing was
copied: the rules, fixtures, prompt and tools here are written for this
repository. The skill's own linter was not run, because external code was
not executed in the session that did the comparison.

Each worked "was:" specimen in the register was run through this checker one
sentence at a time. It flagged 13 of 51. It covered entries 48-51, which the
skill took from the cliche highlighter this repository had already worked
(section 6), and almost nothing in entries 3-7 or 34-47.

### What changed (checker 1.4.0)

- **Defect:** The P0 chatbot rule wrapped "great question!" and "certainly!"
  in a trailing `\b`, which cannot match between "!" and a space. Both arms
  fired only on "Great question!The…". Each arm now carries its own boundary;
  the `rule_id` and meaning are unchanged.
- **Default rules**, fixtures in `tests/adversarial_corpus.py`
  (`DECLAUDING_2026_11`), written before the rules; tests in
  `tests/test_declauding_2026_11.py`:
  - chatbot follow-up offer, P1, generic objects only;
  - coy heading, P2;
  - list label restated by its item, P2;
  - construction used twice, P2: one finding listing every structural shape
    the document uses two or more times, with high-base-rate shapes excluded
    (`REUSE_EXCLUDED` in `checker.py`).
- **Profile rules**, P2. `technical-agent` gained flat-certainty adverbs,
  juridical register, verification compounds without their result, and
  privative coinages. A new `technical-docs` profile carries those plus
  "documents the change, not the thing". Profiles may now guard an advisory
  (`advisory_guards`): the flat-certainty and verification rules are silent
  when a number, citation or link shares the sentence, which keeps the
  section 12 decision on "byte-identical" in spirit. Repeated profile
  advisories now report a count.
- **`python3 -m ai_tell_checker.diff`** compares a source with its revision.
  It reports numbers, names, quotations, code and link targets that were lost
  or invented, and changes in the count of superlatives, scope words,
  negations, hedges and causal connectives. It puts step 6 of the review
  workflow into code. The skill reports that embedding similarity scored the
  lossy rewrite higher than the faithful one in three cases, so no similarity
  score is used.
- **`--slots`** lists headings, the opening sentence, paragraph closers and
  one-sentence paragraphs; `prompts/structural-review.md` is the reviewer's
  instruction. It covers staged shapes that the regular expressions miss:
  aphoristic closers, drum-roll paragraphs and contents-list openings.
- **Workflow** (`docs/agent-workflow.md`): state the draft's point before the
  sentence pass; review the slots with an independent reader; run the diff
  before the claim-by-claim read; and give documentation that describes a
  change to a reader who never saw the old version.
- **Earned when:** Each new entry in `ai-tell-reference.md` says when its
  shape carries a claim and should stay. The older entries do not yet have
  this line; their guards are described in prose.

After the change, the 51 specimens score 13 under the default ruleset (the
new default rules target headings, lists and closing offers, which the
one-sentence specimens do not contain) and 21 under `technical-docs`. The
skill's human control file (`tests/sample-clean.md`) still raises one P2 and
nothing at P0 or P1 under both.

### Corrected or widened after the first run

- The reuse positive first used "The next morning, turns out…", which the
  sentence-initial "turns out" rule does not read.
- The list-label rule matched "**Tiered vocabulary:** Tier-1 words" in
  README.md by backtracking the label to "Tier"; it now captures the whole
  first word. It was widened to unbolded labels after the skill's own
  specimen ("- Performance: Performance has been enhanced") missed. It was
  then narrowed after it matched a glossary definition in this repository's
  reference ("**Colon into a triple:** a colon opening…"). "A" and "an" are
  no longer allowed before the repeated word.
- "- Venue: the venue is step-free and has a hearing loop" was written as a
  negative, fired, and on rereading is the shape itself. It is kept as a
  positive with that note.

### Withdrawn before implementation, with the sentence that stopped each

- **"Here is an overview of"** as chatbot residue: "Here is an overview of
  the programme for new trustees, with dates."
- **"Let me know if you'd like"** on its own: "Let me know if you'd like to
  meet on Tuesday." Only the offer to expand or continue fires.
- **"refuses"** in the juridical rule: "The server refuses connections on
  port 22." "Connection refused" is the protocol's term.
- **"outright", "demonstrably", "vacuously", "silently", "deliberately"** as
  flat-certainty adverbs: "The proposal was rejected outright by the
  maintainers", "demonstrably false", "vacuously true for an empty list",
  "fails silently when the cache is cold", "the cache is deliberately small".
- **"uncapped", "unbuilt"** as privative coinages: field terms ("an uncapped
  retry count", "unbuilt targets").
- **"The one X that" and "What X means" headings:** "The one school that
  stayed open", "What 'disadvantaged' means in this report".

Not attempted, because section 11 or section 12 already withdrew them on
negatives the skill does not answer: copula avoidance, editorialising
adjectives, vague time phrases, noun stacks, distant verbs and verbed nouns.
The staged shapes the skill itself sends to a model (aphoristic closers,
dressed metaphor, drama line breaks, fragment runs) go to the slot review,
not to a regex.

### Open

- **No corpus measurement:** None of the new rules has been run over the
  Graphite parallel corpus (section 12) or a human corpus in this tool's
  register. Do that before any of them moves up a tier. Provenance review
  date: 2027-05.
- **The 0.70%-to-39.5% figure** is the skill's report of another project's
  pull-request corpus and one clustering fit; it has not been reproduced here.
  The profile rules rest on it only as far as their P2 placement allows.
- **The diff's name and number checks** are presence checks. A name moved
  between sentences, or a number attached to a different noun, is not seen.
  Counts see a change in quantity, not in which claim a word now qualifies.
- **The reuse count** has not been measured on long human documents. If it
  fires on most of them, raise `REUSE_MIN` or widen `REUSE_EXCLUDED`.
- **Earned-when lines for the older rules** remain to be written.
