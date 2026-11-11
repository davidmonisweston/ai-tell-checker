# AI-Tell Reference

A reference catalogue of formulaic prose, unsupported claims, and production
residue, with suggested fixes. It is a knowledge base, not a set of
instructions: a writing assistant can retrieve from it when reviewing a draft.
The catalogue is adapted from a deterministic linter, so the same passage
should earn the same flags every time.

These patterns do not determine authorship. Human writing can contain them, and
model-assisted writing can avoid them. They are prompts for revision, not proof
that a particular person or model wrote the text.

The catalogue includes habits observed in model output, including historical
Claude- and ChatGPT-associated patterns. Model styles change across releases,
so those labels describe provenance, not a reliable model fingerprint.

> **Using this file.** Pair it with a short Instructions block in the GPT's
> setup — a suggested block is at the end of this document under
> "Suggested GPT instructions". The Instructions tell the GPT *what to do*; this
> knowledge file is *what it looks things up in*.

---

## Severity tiers

Each tell carries a severity, which governs whether a draft passes:

- **P0 — Mechanical.** Direct production residue or unfinished-draft artifacts.
  Any P0 means the draft fails quality control, but says nothing conclusive
  about the authorship of the surrounding prose.
- **P1 — High-signal.** Over-used vocabulary and structural habits. Any P1 means
  the draft fails.
- **P2 — Advisory.** Density and stylometric signals worth a second look, but not
  disqualifying on their own.

A clean draft has zero P0 and zero P1 findings.

## Escape hatch — what is never a tell

These spans are masked before any scan, because a document that *quotes* bad
writing as an example, or cites a source verbatim, should not be penalized for
the quoted words. Only the author's own prose is judged.

- backtick or tilde fenced code blocks and inline `code`
- blockquotes (lines beginning with `>`)
- any balanced long verbatim quotation (roughly 20+ characters inside quote
  marks), including quotations wrapped across lines

Masking preserves offsets and newlines, so text on either side cannot be glued
into a sentence the writer never wrote.

---

## P0 — Mechanical residue (always fail quality control)

Production residue and unfinished-draft artifacts. Each can normally be deleted
or replaced without a stylistic judgment call.

- **Chatbot artifacts:** "I hope this helps", "Great question!", "Certainly!",
  "feel free to reach out", "let me know if you need anything else",
  "as an AI (language model)". → Delete outright. (Until 2026-11-11 the
  "Great question!" and "Certainly!" arms only matched with no space after
  the "!"; `MAINTENANCE.md` section 14.)
- **Sycophantic chatbot artifacts** (historically common in Claude output): "You're absolutely
  right", "That's an excellent point/question", "What a great question".
  → Delete outright.
- **AI-tool attribution leaks:** "Co-Authored-By: Claude" (or ChatGPT, Copilot,
  Cursor, Gemini), "🤖 Generated with Claude Code" — commit-message or footer
  residue pasted into prose. → Delete.
- **Hidden unicode:** zero-width spaces/joiners, word joiners, soft hyphens,
  bidi controls, stray BOMs. In English prose these are commonly obfuscation or
  copy-paste residue. (A leading BOM and a joiner
  inside an emoji sequence are exempt.) → Strip the characters.
- **Cutoff disclaimers:** "as of my last update/training", "I don't have access
  to real-time…", "while specific details are limited". → Delete, or replace
  with a real, dated fact.
- **Chat-tool citation-markup leaks:** `citeturn0search0`,
  `contentReference[oaicite:1]`, `oai_citation`, `[attached_file:2]`,
  `grok_card`, and similar. → Delete; these are copy-paste residue.
- **AI-tool URL tracking parameters:** `utm_source=chatgpt` (or `copilot`,
  `openai`, `claude`), `referrer=grok.com`. → Strip the parameter from the URL.
- **Unfilled placeholders:** `[Your Name]`, `[Insert date]`, `[Add company]`,
  `[Describe…]`, `2026-XX-XX`, and the like. → Fill in, or flag as missing input.
- **Reasoning-chain artifacts:** "let's think step by step", "breaking this
  down", "to approach this systematically", "here's my thought process",
  "working through this logically". → Delete; the conclusion is stated directly.

---

The citation-markup entry covers the export shapes of several tools:
`citeturn0search1` and `contentReference[oaicite:0]` (ChatGPT),
`turn0search1`, `attributableIndex`, `[cite: 1]`, `[cite_start]` and
`[span_1](start_span)` (Gemini), `〖85†L261-269〗` (DeepSeek),
`ppl-ai-file-upload` and `[attached_file:0]` (Perplexity), `grok_card`, and
the `:::writing` fence. Every arm carries its markup punctuation, so an
ordinary identifier (`The contentReference field stores the parent object
id`) never fires, and quoted spans of any length are dropped first, so a
sentence *about* the residue is not itself residue. Note that `【1】` is
ordinary Japanese punctuation and is deliberately not matched.

## P1 — High-signal tells (fail the draft)

### Credibility warnings

These are evidence problems, not machine fingerprints:

- **Vague attribution with no source:** an unnamed authority — experts,
  critics, observers, scholars, analysts, commentators, researchers,
  academics, industry leaders — plus a reporting verb (believe, agree,
  argue, note, suggest, contend, observe, caution, claim, point out); the
  fixed forms "studies show", "research suggests/indicates", "industry
  reports indicate"; and "several/multiple sources confirm/report/say" —
  *when nothing concrete shares the sentence or the one before it*. A
  source named in the adjacent sentence anchors the claim ("The sources are
  identified in Schedule 2. Several sources confirm the dates."). A number, URL, "et al", parenthetical citation,
  or inline code suppresses the flag. → Name the source or cut the claim; never
  invent the missing source.
- **Speculative gap-fillers:** "it is believed that", "widely
  regarded/considered/believed", "maintains a low profile", "prefers to stay out
  of the spotlight". The same evidence suppression applies. → Replace with a
  sourced fact or cut.

### Tier-1 vocabulary — a prompt on sight, a tell when stacked
Over-represented in LLM output, but usually fine one at a time in the right
register: "the hotel boasts an indoor pool" in a hotel brochure, "the village
lay nestled below the ridge" in a history. Each occurrence is reported at P2
as a prompt to check the word earns its place. Three or more distinct ones in
one sentence ("Nestled among rolling hills, the retreat boasts a vibrant range
of experiences") fail the gate at P1. Until 2026-11-04 every occurrence was a
P1; a blind ruling exercise found a single word read as fine in 43 of 50
sentences (`MAINTENANCE.md` section 13).

delve · tapestry · realm · paradigm · embark · testament to · robust ·
comprehensive · cutting-edge · leverage · pivotal · underscore · meticulous ·
seamless · game-changer · utilize · nestled · vibrant · thriving · showcasing ·
deep dive / dive into · unpack · intricate / intricacies · holistic ·
actionable · impactful · learnings · best practices · at its core · synergy ·
interplay · in order to (P2) · due to the fact that · serves as · boasts ·
genuinely / genuine (as an intensifier) · moreover (P2) · furthermore ·
"not only … but also" · beacon · watershed moment · ever-evolving ·
thought leader · stands as · **load-bearing** (as metaphor —
"load-bearing assumption/claim/test"; associated with *Claude*, and still
current in 2026 agent prose, where Waterloo's "Claudish" glossary lists it.
Literal construction uses — load-bearing wall/beam/column — are never
flagged, and the unhyphenated "load bearing" is fine)

"moreover" and "in order to" are reported at P2, not P1, since 2026-10-23: in
Graphite's parallel corpus, pre-2022 human articles use each more often than
any current model does (`MAINTENANCE.md` section 12). They remain revision
prompts; they are no longer evidence of anything.

Typical fixes: *utilize → use · leverage → use · in order to → to · due to the
fact that → because · underscore → show · robust → strong/reliable · showcase →
show · delve into → look at · a testament to → shows.*

### Structural tells — a tell on sight
- **Didactic hedging:** "it's important to note", "it's worth noting", "it
  should be noted", "it's worth remembering/mentioning". → Delete the frame
  and write the sentence so the point lands on its own. *Pausing,
  considering* and *asking* are deliberately excluded: "It was worth asking
  whether the estimate included informal care" is ordinary deliberation.
- **Challenges-and-outlook boilerplate:** "despite these challenges", "faces
  several challenges", "remains to be seen", "time will tell", and
  "challenges remain" *as a bare closer*. → Name the specific obstacle, or
  cut the paragraph. "Challenges remain in estimating X" names one and is
  not flagged.
- **Promotional travel-brochure register:** "hidden gem", "must-visit",
  "breathtaking", "stunning views/scenery", "rich cultural heritage", and
  "in the heart of" *followed by a place*. → Say what is actually there.
  ("nestled", "boasts" and "tapestry" are tier-1 words. The metaphorical
  "in the heart of the debate" is not flagged.)
- **"Sit with that":** the reflective imperative — "sit with that", "sitting
  with the discomfort". → State what the reader should conclude, or cut.
  (Third-person narration — "she sits with the discomfort" — is not flagged.)
- **"You already know":** "you already know the answer", "you already know
  what to do", or the bare sentence-final form. → Flattery is not an
  argument; make the claim. ("You already know how the parser handles X" is
  a real object and is not flagged.)
- **"The punchline is":** "the punchline is *that* …", "the punchline:",
  "the punchline?". → Land the point instead of announcing one is coming.
  (Discussing an actual joke's punchline is not flagged.)
- **"That's not nothing":** the litotes closing beat. → Say what it is worth.
- **"Don't take my word for it":** the stock invitation to verify, which
  rarely arrives with anything to verify against. → Give the source.
- **"Don't VERB it — VERB it":** "Don't call it a rewrite. Call it a
  migration." The same verb returns with the same object. → Use the second
  framing and drop the first.
- **Announced candor:** "I'll be honest", "I won't pretend", "to be
  blunt/real", and sentence-initial "Honestly," / "Frankly," / "Look,".
  Sincerity announced rather than demonstrated. → Be candid in the sentence
  itself. ("Let's be honest" belongs to the "let's"-opener rule, "let me be
  clear" to throat-clearing, and *to be clear* is excluded entirely — it
  usually narrows a claim rather than advertising sincerity.)
- **Antithesis:** "It's not X — it's Y" / "This isn't about X, it's about Y" /
  "X isn't just Y — it's Z". → The positive claim, made directly.
- **Evidence-strength claims (show, don't tell):** telling the reader how strong
  the evidence is instead of presenting it and letting them conclude — "the
  evidence is unusually consistent", "the research is clear", "the science is
  settled", "study after study", "a growing body of evidence", "it is
  well-established that", "there is broad consensus that". The strength adjective
  is itself an undemonstrated claim, and it pre-loads the verdict. → Delete it
  and let the sources make the point; "the evidence is unusually consistent"
  before three studies becomes just the three studies. *Suppressed when a
  number or citation shares the sentence* — "the evidence is consistent across
  the trials (Smith 2020)" shows its work and is fine. ("robust" is left to the
  vocabulary list; "widely regarded/believed" stays with vague attribution.)
  Provenance — The Economist Style Guide: "When you express opinions, do not
  simply make assertions. The aim is not just to tell readers what you think,
  but to persuade them; if you use arguments, reasoning and evidence, you may
  succeed."
- **Vague evidence synthesis:** `Three studies, at three ages, point the same
  way.` gives the number of studies but withholds the proposition on which they
  agree. A citation can identify those studies, but it still does not state the
  result. → Name the shared finding: `Three studies of children aged [ages]
  found [specific outcome].` The checker applies this P1 rule only when the
  directional phrase ends the sentence; a following clause that supplies the
  result is left for editorial judgement.
- **Ambiguous research quantifier:** `Only two studies compared the designs,
  and most fail to report results by grade.` “Most” could mean most of those
  two, most included studies, or most studies generally. → Name the population
  and denominator: `Most of the 22 included studies …` This is P1 because the
  ambiguity changes the evidential scope; an explicit noun or denominator is
  excluded.
- **Unbounded research scope:** `Only two studies anywhere …` converts the
  bounded output of a search into a universal claim about everything that
  exists. → `The review found two eligible studies.` A named geographical scope
  such as `anywhere in Wales` is excluded. The P1 finding asks the writer to
  verify scope; it does not assert that an exhaustive claim is always false.
- **Review-limit contradiction:** paragraph-level P1 checks compare a review's
  stated limitations with its conclusion. A selectively included set cannot be
  presented as a balanced or representative prevalence estimate, and a review
  that did not assess study quality cannot then demonstrate that the field has
  good, weak, or limited evidence. Explicit cautions such as `cannot estimate
  prevalence` and `cannot support conclusions about quality` are excluded.
- **Throat-clearing openers:** "Here's the thing/truth/reality:", "Here is the
  gap/problem/tension/catch:", "Let me be clear", "The uncomfortable truth is",
  "Make no mistake". → Cut; open on the substance. (A curated noun list keeps
  literal "Here is the report you asked for" out.)
- **Cataphoric pointer:** a sentence that ends by pointing forward instead of
  carrying the idea — "So the position is this.", "The rule is the following:".
  → State the position; delete the pointer.
- **Reverse pseudo-cleft:** a fronted gerund clause bolted to a value-verb
  through "is what" — "Conceding that openly is what earns credibility", "Being
  honest is what matters". The backwards construction fronts an abstract action
  and points sideways ("that openly", "the part that does last") instead of
  naming the thing. → Put the actor first and state it plainly: "Conceding this
  openly earns credibility for the part that lasts" — or better, name what
  "that" and "the part that lasts" actually are. (Plain clefts like "that is
  what I meant" or "running the tests is what caught the bug" are left alone —
  the tell is the abstract value-verb, not "is what" itself.)
- **Announcement pointer:** "That last point is the opportunity.", "This key
  idea is …" — labels an idea instead of making it. → Make the point; don't
  announce it. (Requires a demonstrative + selector, so "The first point is
  valid" and "This idea is worth exploring" are left alone.)
- **Faux-candor framing:** "the honest answer is", "the quiet truth is", "the
  quietest/sharpest/cleanest version/take is" — and the reversed order, "the
  direction **is the cleanest answer** I have". The candour is performed, not
  shown. The full phrase is required, so a plain "the room was quiet" or "she
  gave the cleanest answer" is never flagged. → State the answer directly.
- **Concession-gerund pointer:** "acknowledging that **is where** the
  review has to start", "admitting that is what matters" — a steelman gerund
  that points at the shape of the argument instead of making it.
- **Meta-rhetorical narration:** a sentence about the argument's own persuasive
  effect rather than the argument — "Saying so plainly **earns the credibility
  to** defend the durable claims", "Conceding this **buys you the standing to**
  argue the rest". The writing narrates what a move *does for its own
  credibility*. → Cut it and make the point; the credibility is earned by the
  argument, not by announcing that it will be. ("She earned the authority to
  speak" and "admitting a mistake builds trust" are left alone — the tell is a
  speech-act gerund narrating its own rhetorical payoff.)
- **Meta-rhetorical non-reliance coda:** “The account is contested, **and I
  would rather say so than lean on it**.” The appended clause performs the
  writer's caution but adds nothing to the claim that the account is contested.
  → Delete the coda, or state its substantive consequence: “The account remains
  contested, so this analysis does not rely on it.” The narrow first-person,
  comma-appended form is P1; ordinary comparisons between evidence sources are
  left alone.
- **Self-confirming mechanism coda:** “…, **which reads as the mechanism working
  exactly as this section describes**.” This combines an agentless
  interpretation, an unnamed mechanism, a certainty booster, and a reference
  to the document's own wording. The document cannot validate its own causal
  account. → State the result, name the proposed mechanism, and calibrate the
  inference: “This finding is consistent with [named mechanism], but does not
  establish it.” The checker requires all four elements before applying P1.
- **Meta-rhetorical precision/naming:** announcing that you are about to be
  careful instead of being it — "it is worth being precise", "worth being
  precise about", "to be precise", "it is worth naming", "which is why it is
  worth naming", "it bears saying/noting", "let me be precise". → Just make the
  precise claim; delete the announcement. ("Let me be clear" is caught by the
  throat-clearing rule instead.)
- **Self-qualifying "honest":** labelling your own caveat or claim *honest*
  rather than simply making it — "the honest caveat/truth/answer/version", "to
  be honest", "in all honesty", "if I'm honest", sentence-initial "Honestly,",
  and the meta form "is honest about that/this/it". Honesty is shown, not
  announced. → State the caveat plainly. ("the honest answer **is** …" is left to
  the faux-candor rule, so the two don't double-flag; a plain "he gave an honest
  account" is never flagged.)
- **"Dissolves the puzzle":** the LLM reflex of an abstract object on
  *dissolve* — "dissolves the tension/puzzle/debate/paradox/distinction". Humans
  rarely reach for it. → A concrete verb: "removes", "settles", "answers", or
  just say what changes. (Literal dissolving — "dissolved in water" — is never
  flagged; the bare verb without an abstract object is advisory only, below.)
- **"Hardens" the abstraction:** the same physical-verb-on-an-abstraction reflex
  — "hardens the divide/consensus/position", "hardens a distinction into a
  binary", "hardens into dogma/orthodoxy". → Say what actually happens:
  "entrenches", "sets", "makes rigid", or name the change. (Only the metaphor
  fires: literal and security senses — steel/concrete hardening, "harden the
  server", "system hardening", "hardened container" — are never flagged.)
- **Abstraction as agent:** a relation put in the agent slot of a verb that
  needs a mind — "The two are different in kind, and **the difference decides**
  what to do about each." Three things stack: the subject is a nominalization
  echoing the previous clause ("different" → "the difference"); the verb is
  volitional, and only something with a mind can decide; and the wh-infinitival
  ("what to do") deletes the doer as well, so the sentence has a decider that
  cannot decide and an actor who is never named. → Put the real character back
  in the subject and say what they must do: "The two differ in kind, and each
  needs a different fix." (Volitional verbs — decide, dictate, insist, choose,
  know, care, prefer — fire on the shape alone. Causal verbs — determine,
  settle, govern, drive, shape — are legitimate with an abstract subject, so
  they fire only in the agentless "determines *what to do*" frame. Human and
  institutional deciders — "the committee decides what to do", "the jury
  decided" — and conventional personification — "the market decides", "the
  algorithm decides what to show" — are never flagged.)
- **Abstract subject on a volitional verb:** a discipline, a document, a sector,
  a policy or a nominalisation in the subject slot of a verb that needs an
  intention — "**The report wants** the reader to infer it." It hides who is
  actually doing the thing, and in a paper meant to lead to a decision the
  vagueness is not stylistic: it changes what the sentence claims. → Name the
  actor: "Most providers wait for a customer to contact them first."
  (Conventional metonymy with verbs of stating
  or showing is fine and is never flagged — *the study shows, the data suggest,
  the paper argues, the report recommends, the evidence points to*. The line is
  the verb, not the subject: documents may state, they may not walk. Subjects
  that name groups of people — the organisation, the university, the government,
  the department, the population — are real actors and are excluded, as is the
  stating sense of "asks": "the census asked about income", "the committee asks
  whether …". The physical half of this rule — "the strategy **reaches** 37% of
  branches" — is advisory; see the P2 list.)
- **Trailing demonstrative summary:** a clause, then a bare *it / this / that*
  picking the whole clause back up — "Most branches never submit a report,
  **and that is the constraint**." The reader has to reverse-parse to find the
  referent, and the tail says nothing the clause did not. It is also where LLM
  prose most often smuggles in a claim the writer never made, because the
  pronoun quietly enlarges to cover the whole preceding idea. → Name it first
  and let the clause explain: "The constraint is that most branches never
  submit a report." (The sentence-final "… is the point" phrasing belongs to its
  own advisory rule and is not double-flagged here.)
- **Definition-last inversion:** a heavy indefinite noun phrase in the subject
  slot, with only the predicate revealing what is being talked about — "**A
  label with no provision attached is the failure to avoid.**" The reader holds
  a description in mind before learning what it names. It is the house style of
  the aphorism, and an aphorism asserts by cadence rather than by argument; it
  also inverts the natural order of a recommendation, so the instruction arrives
  last. → Instruction first: "Do not apply a label without supporting action."
  (Genuine definitions, where naming the thing last is the point, predicate an
  *indefinite* phrase — "A review board is a group that assesses proposals" —
  and are never flagged; nor are ordinary sentences of the
  same shape, "An engineer who works nights is the exception". The pseudo-cleft
  cousin — "What this system lacks is …" — is advisory, and the antithesis
  cousin — "it's not X, it's Y" — has its own entry above at its own severity:
  it is often the clearest way to put a contrast, and the stock rewrite is
  usually worse.)
- **Two of those three in one sentence:** they cluster — inversion followed
  immediately by a bare-pronoun clause is the common cluster. Any sentence
  carrying two distinct families is raised to P1 even where the individual
  shapes are advisory, because scoring per sentence catches the worst passages
  more reliably than three independent counters. → Rewrite the sentence, not the
  phrase.
- **Unanchored abstraction:** an abstract-value noun as a bare subject with no
  referent — "**The lasting value** comes from …" (value *of what?*), or a vague
  spatial metaphor over an abstraction — "**the shape of** the task" or "the
  **answer has a shape** the reader should expect". → Name the pattern or
  implication: "once the prompt tricks are set aside, what matters is doing the
  underlying task well". A regex can flag the surface shapes, but whether an
  abstraction has a recoverable referent is a judgment call — read it and check
  that "the lasting value" and "the shape" point at something concrete. Usually the
  whole clause is throat-clearing: "Many fashionable techniques will age
  quickly, and acknowledging that is where the review has to start" says
  nothing the first clause didn't. → Cut it; state the point once.
- **Abstract thing expecting:** "the answer has a shape **the matrix should
  expect**" assigns a mental act to an inanimate abstraction. This is a P1
  instance of the abstract-subject/volitional-verb rule; “matrix” is only one
  example. → Name the people making the prediction, or use the actual relation:
  the result matches the categories, the model predicts it, or the evidence
  supports it. Conventional software shorthand such as "the function expects a
  tensor input" remains exempt.
- **"Worth naming as" endorsement:** "it is worth naming as a real question",
  "worth framing as a tension" — announces that something deserves a label
  instead of just saying it. → Name it, or cut. ("Worth doing", "worth reading"
  are left alone — the tell is naming-an-abstraction, not "worth Xing".)
- **"Stated plainly" framing:** "stated plainly", "put plainly", "plainly
  put", "to put it plainly" — announces plainness instead of just being plain.
  → Delete the frame; say the thing.
- **Emphasis crutches:** "Full stop." / "Period." as standalone sentences,
  "Let that sink in", "Read that again". → Delete; the point carries itself.
- **Colon-dramatic reveal:** a portentous lead-in, a colon, and a short punchy
  payoff — "The best part: it learns." / "The kicker: nobody noticed." (An
  ordinary labelling colon — "Note: install the dependencies" — is fine.)
  → A plain sentence.
- **Negative-listing runs:** "Not a tool. Not a platform. A movement." /
  "No guessing. No wasted motion." Two or more consecutive fragments are the
  tell; a single one is normal writing. → State what it is, once.
- **Aphorism formulas:** "X is the currency / lifeblood / connective tissue /
  DNA / heartbeat of Y". → The concrete claim, or cut.
- **Hedge-stacked predictions:** "could potentially", "may eventually", "might
  ultimately", "will ultimately". → One word, or no hedge.
- **"Let's" transition openers** at the start of a line ("Let's dive in",
  "Let's explore"). → Cut; open on the substance.
- **List-label period:** a bullet that starts `**Bold label.**` with a period.
  → A colon, or the label folded into a sentence.
- **Title-Case Headings** where most words are capitalized. → Sentence case.
- **Emoji in headings** ("## 🚀 Launch plan"). → Remove the emoji.
- **Generic future-narrative closer:** "may become one of the most important
  narratives/stories/trends…". → Cut, or a concrete claim.
- **Social-endorsement closer:** "this is a must-read", "don't sleep on this",
  "bookmark this", "trust me, you'll want to read this". → Delete.
- **"In today's fast-paced / digital / ever-changing…" opener.** → Cut; open on
  the actual topic.
- **"It's important to note"** → State the note.
- **"In conclusion" / "to summarize" / "in summary" wrap-up.** → End on the
  point itself.
- **Filler connectives:** "at the end of the day", "when it comes to", "that
  (being) said". → Cut, or a precise transition. ("When it comes to" is P2
  since 2026-10-23: human articles in the Graphite corpus use it more often
  than any current model.)
- **"Plays a vital/key/crucial/pivotal/significant role"** → What it actually does.
### Historically ChatGPT-associated patterns
These habits were frequently observed in ChatGPT/GPT-family output. They overlap
with the lists above, but model behavior changes between releases; their
presence is a revision prompt, not a reliable model identifier.

**Sentence-opener formulas** (a frame instead of the point):
- "It is important to note/understand/consider that…"
- "In today's world…" / "In today's fast-paced world…" / "In an era where…" /
  "In a world where…"
- "In the world of X…" / "In this digital world / digital age…"
- "Let's take a closer look at…" / "Let's dive deeper…"
- "Another important factor to consider is…"
→ Cut the frame; open on the substance.

**Stock explanatory phrases** (formulaic connective tissue between points):
- "plays a crucial role" / "plays a vital role"
- "highlights the importance of…" / "this underscores the need for…"
- "presents the key challenge…" / "that's why X is so important"
- "when it comes to…" / "with that being said" / "on the other hand" (as a
  reflexive pivot) / "as a result" (over-used)
→ The specific claim, or cut.

**Closers:** "In conclusion", "In summary", "In short", "Overall", "Ultimately"
as a wrap-up move. → End on the actual point.

**Filler adverbs / hedges ChatGPT leans on:** additionally · certainly · surely
· typically · generally · various · numerous · overall · essentially. A tell
when they recur; the fix is usually to cut them.

**Extra ChatGPT-favoured vocabulary** (treated like Tier-1 — a tell on sight):
kaleidoscope · landscape (as metaphor, "the X landscape") · vital · essential ·
complex · multifaceted · additionally · aforementioned · notably ·
significantly (as a sentence adverb).

**Punctuation habits:**
- **Em-dashes set tight** with no spaces (word—word) used repeatedly. Combined
  use may be worth reviewing for cadence, but punctuation is model-, genre-, and
  house-style-dependent. → Keep the dashes that improve the sentence; any kept
  should match the author's spacing.
- **Hyphenated compound adjectives everywhere**, including where they aren't
  needed ("state-of-the-art, results-driven, best-in-class"). → De-hyphenated or
  simplified.

**Sentiment & shape:**
- **Relentless positivity** — every item framed as exciting, powerful, or
  transformative, with no friction or trade-offs named. → Balance restored; the
  real limitations and costs named.
- **The five-paragraph skeleton** — intro → three evenly-weighted points → neat
  conclusion, with each section about the same length. → Symmetry broken; the
  structure follows the argument, not a template.

### Tier-2 vocabulary — a tell only in clusters
Legitimate individually. A paragraph is flagged **only when two or more distinct
Tier-2 words appear in it** — the cluster is the tell.

harness · navigate · foster · elevate · unleash · streamline · empower ·
bolster · spearhead · resonate · revolutionize · facilitate · underpin ·
nuanced · crucial · multifaceted · ecosystem · myriad · plethora · encompass ·
catalyze · reimagine · cultivate · transformative / transformation ·
cornerstone · paramount · poised · burgeoning · nascent · overarching ·
commence · ascertain · endeavor · embrace · galvanize · illuminate ·
quintessential · "a symphony of" · substrate (metaphorical — "the substrate of
X"; the literal chem/bio/electronics sense is fine) · concede / concession
(the "steelman then concede" essay tic; literal debate/negotiation use is fine) ·
binding constraint (imported economics/optimization jargon — "the binding
constraint is talent"; a genuine quantitative use is fine) · bustling ·
garner · commendable (moved here from tier 1 on 2026-08-28 — "the market
square was bustling", "failed to garner enough support" and "found the
response commendable" are all ordinary English on their own)

The fix for a tripped cluster: rewrite the paragraph to remove enough of these
words to break the cluster, favouring concrete verbs and nouns.

---

## P2 — Advisory tells (note, don't fail)

### Corpus-backed review prompts

- **Cross-sentence antithesis restatement:** a negative definition followed by
  a second sentence that repeats the same noun phrase positively. Review
  whether the second sentence adds substance or only cadence.
- **Draft-process self-reference:** narrow references to what an earlier draft
  under-weighted, what changed since the last version, or references carried
  from a numbered draft. Remove these from finished prose unless revision
  history is genuinely the subject.

### Em-dash frequency (profile only)

Not part of the default ruleset since 2026-10-23. Raw dash frequency is no
longer an AI tell in either direction: in Graphite's October 2026 corpus,
Claude Opus 5.5 writes 0.02 em-dashes per 1,000 words, GPT-6 Astra 0.27 and
Gemini 3.1 Pro 0.03, against 1.31 for pre-2022 human articles on the same
topics. Opus 5 was at 2.85. Unspaced dashes are also ordinary British
newspaper style; the linter's Economist sample scored 7.2 closed dashes per
1,000 words. Where a house style caps dashes, set `emdash_per1k_max` in a
profile; the advisory then reports passages of 200+ words above the cap
(closed dashes) or twice the cap (all dashes), at P2.

### Tier-3 vocabulary — a tell only by density
Normal words that only signal AI in bulk. Flagged as **"high Tier-3 density"**
only when these together make up **3% or more of total words**:

significant(ly) · innovat* · effective(ly) · dynamic(s) · compelling ·
unprecedented · exceptional(ly) · remarkable · sophisticated · instrumental ·
world-class · state-of-the-art · meaningful(ly) · dependable

"meaningful" and "dependable" were added on 2026-10-23. In Graphite's corpus
they appear in 24–33% and 7–17% of current model articles respectively,
against 2.8% and 0.3% of human ones. Neither is flagged on sight: "a
meaningful vote" and "a dependable bus service" are ordinary English.

### Tier-3 boilerplate phrases — a tell by repetition
A phrase is flagged if it **repeats 2+ times**; a **"boilerplate cluster"** is
flagged when **3+ distinct** ones appear anywhere:

"the intersection of X and Y" · "community-driven" · "long-term sustainability"
· "user engagement" · "emerging sector/space/category" · "looking ahead" ·
"rather than simply/merely" · "what comes next"

The last three were withdrawn as stand-alone rules in September 2026, because
one use is ordinary academic signposting ("Looking ahead, the next chapter
turns to the evidence"). They returned here in October 2026, where only a
repeat or a cluster fires: each appears in 3–10% of current model articles
in the Graphite corpus and 0.1–0.2% of human ones.

### Indicate/address metaphor verbs — a tell only in bulk
Metaphorical "point(s) to / point the same way / touch(es) on / touch(es) the"
used to mean *indicate* or *address*. Fine once or twice; a crutch when a piece
leans on them (flagged only at 3+ combined uses, since each has heavy literal
use — "the arrow points to the door", "she touches the screen"). → Vary them:
"the tests agree", "the evidence shows", "the content covers / addresses / gets
near".

### Rule-of-three triads — a tell only when they recur
The "X, Y, and Z" triad is fine occasionally. Flagged only when triads appear
**more than ~1 per 1000 words** — habitual triads are an AI cadence. The fix:
break some into pairs or single items.

### Discourse-pointer and abstraction shapes — advisory
These point at the structure of the writing, or stack abstractions, instead of
just stating the content. Any one is often legitimate, so they are advisory
(P2) — a cluster of them is the real signal.

- **Discourse pointers:** "the version/part/thing that matters", "where the
  opportunity sits/lies", "the honest/hard/real concession". → Make the move;
  don't announce it. Name the concrete thing. (Counted forward-announcements —
  "Two/three things follow" and its family — have their own entry below.)
- **Meta-navigation:** "runs through everything below", "everything that
  follows", "the rest of this essay/piece", "in the sections below", "as we'll
  see". → Cut; the reader is already reading.
- **Vague internal cross-reference:** `as this section describes` or `as the
  chapter explains` with no following object. The pointer withholds the content
  and gives no precise destination. → State the proposition; use a numbered
  reference only when navigation is also useful. A named object (`as this
  section describes the sampling procedure`) and `Section 4` references are
  excluded. This rule is advisory because a nearby heading can sometimes make
  the reference recoverable.
- **Reader-directed evidence interpretation:** `Read it for absences rather
  than prevalence` and `Read that way …` instruct the reader instead of stating
  the source's use and limitation. → Name the coverage gap and the reason the
  review cannot answer the broader question. The rule is P2 and limited to
  evidence-related objects; ordinary instructions such as `Read it for class`
  are excluded.
- **Repetitive vague attribution:** `its authors say so, and say …` makes the
  reader recover both what “so” means and which statement belongs to the
  authors. → Attribute the substantive limitation once.
- **Unclear evidence comparison:** `the same count of the evidence` gives a
  count without a countable unit. → State both: `The separate search also found
  two comparative studies.` `The same count of studies` remains clean.
- **Vague internal evidence reference:** `the evidence we have been describing`
  points backwards without identifying the studies, finding, or comparison. →
  Restate the narrow finding needed here.
- **Abstract infinitive triads:** "the ability to hold onto a goal, to tell
  whether …, and to keep …" — three abstract infinitives in a row with nothing
  concrete. → Ground it: "The first idea is to use knowledge to exercise
  judgement: …", then give the concrete abilities.
- **Comma-"and" overuse:** appending a second independent clause with ", and …"
  in most sentences. Not wrong, but far too common in LLM prose. → Split some
  into two sentences, or fold into one clause. (Advisory; flags only when it
  runs through more than half the sentences.)
- **"Statement, and forward-gesture" shape:** a clause, then ", and it/they
  [does two jobs / runs through everything below]" — the tail gestures at what
  comes next instead of carrying weight. → State the second idea plainly, or
  cut the gesture: "Two things follow" beats "Two things follow, and they run
  through everything below."
- **Forward-announcing the argument:** telling the reader what is about to be
  argued instead of arguing it — "**Three claims here**, and they are **worth
  keeping apart** because they stand on very different evidence", "Two things
  follow", "There are three claims here", "The argument has three parts", "Let
  me **take these in turn**". One signpost is ordinary writing; the LLM habit is
  one at the head of nearly every paragraph, so the finding carries an
  occurrence count — read the ×N, not the single snippet. → Make the claims and
  let the structure show. If they really do need separating, separate them on
  the page rather than announcing that they need it: "Three claims here, and
  they are worth keeping apart because they stand on very different evidence"
  becomes "The evidence for each is different." followed by the three claims.
  (An announcement frame is required — "here", "follow", "matter", "stand out",
  "in play", "to make", "worth" — so ordinary numbered statements stay clean:
  "she made three points about funding", "three claims were rejected by the
  insurer". "The two things here are broken" points backwards at what was
  already said and is not flagged.)
- **"rests on":** the metaphor used for "is based on / depends on" — "the
  evidence rests on a single paper", "the argument rests heavily on one study",
  "the conclusion rests on the assumption that …". Wildly overused in LLM prose.
  → "is based on", "depends on", "comes down to", or just "uses". (The literal
  support sense — "the beam rests on the wall" — is never flagged: it fires only
  with an abstract argument-subject, an emphatic adverb, or a conceptual object.)
- **"meets":** the verb used for *encountering* an activity or an idea —
  "new analysts **meet** budgeting, forecasting and reporting at work",
  "readers **meet** uncertainty early". → A verb that says what actually
  happens: "tries", "encounters", "takes up", "is taught", "comes across".
  (Only the encounter sense fires — the object has to be a lowercase gerund or a
  listed abstraction, and to end its clause or take a preposition. "Meets the
  criteria", "meets rising demand", "meets the deadline", "meets her supervisor",
  "the committee meets during term" and "meets Reading at home" are all left
  alone.)
- **Two abstractions "meeting":** the same verb used for the *encounter between
  two concepts*, neither of which has a body — "whether ambition **meets** the
  reality of limited time", "the proposal **met** the reality of a small
  budget", "her ambition **meets** the limits of the timetable". A
  member of the abstract-noun-as-actor family, and it clusters with the rest of
  it. → Put a person back in the sentence and say what happens: "whether the
  team can deliver the proposal on time". (Both nouns have to come from
  the abstraction lists and the object has to carry a determiner and close its
  noun phrase, which is what leaves the ordinary senses alone: the bare-noun
  idiom "where art meets science" and "when theory meets reality", the satisfy
  sense "the design meets the criteria", "the plan meets the aspirations of the
  trust", "supply meets rising demand", and compounds like "meets the skills
  gap".)
- **Figurative "meet" in bulk:** beyond those two shapes, LLM prose reaches for
  "meet" as an all-purpose verb of contact — "meets a wall of process", "where
  ambition meets delivery", "meets its match". Any one is defensible, so this is
  counted rather than flagged per instance: three or more figurative uses in a
  piece raise one advisory finding with the total, on the same logic as the
  point-to/touches-on gate. → Vary them, or say what actually happened at each
  one. (The literal senses are subtracted before counting: a person or an
  appointment, a scheduled body, a place, a fixture, and the satisfy sense
  including its passive — "the criteria were met". Quotations are subtracted
  too, at any length rather than the 20-character floor the general escape hatch
  uses, so a piece *about* the tell — this appendix included — doesn't count
  its own examples as the author's habit.)
- **"carries":** the verb used for *showing* — "so sport **carries** more than
  one lesson", "the phrase **carries** echoes of an older argument". → "shows",
  "demonstrates", "reveals", "teaches", or name the lesson directly. (Only the
  listed abstract objects — lesson, meaning, implication, significance, moral,
  insight, echo, overtone, connotation, resonance, force — fire. Every literal
  and idiomatic sense is untouched: "carries a bag", "carries the ball",
  "carries a penalty", "carries a risk of infection", "carries the signal",
  "carries out", "carried the day". "Carries weight" is ordinary English and is
  never flagged; "carries with it" belongs to the next entry.)
- **Abstract subject on a physical verb:** an abstraction doing something that
  needs a body — "**The strategy reaches** only around 37% of branches", "**The
  survey died** with the programme". Advisory rather than a hard fail, because
  institutional metonymy with a physical verb is often idiomatic, whereas
  nothing without a mind can want or refuse. → Name the actor and the number:
  "Last year, 74 of the company's 200 branches adopted the strategy, or 37%."
  ("Reached capacity/agreement/a conclusion", "builds on", and "touches on" are
  excluded. "Has" is deliberately not in the verb list because it is too common
  to flag; a reader must resolve vague claims such as "The service has no
  route".)
- **Bare-pronoun reference:** three shapes of the same problem — a bare pronoun
  whose referent the reader has to hunt for.
  - *Clausal ", which"* — "The programme was closed in 2010, **which is what
    makes** this hard to measure." → Subordinate it and name the cause:
    "Because the programme closed in 2010, nobody has collected the
    participation data since."
  - *Competing antecedents* — a mid-sentence "…, and this/that/it …" with two or
    more noun phrases in front of it. → Repeat the noun, or split the sentence.
  - *Bare demonstrative openers* — "This means …", "That is …", "It is the …" at
    the head of a sentence, continuing from the last one. One is ordinary
    English, so this is count-gated at three per piece and reported as a total;
    read the ×N. → Open on the noun.
  (Dummy *it* — "it is important that…", "it took three years", "it is not clear
  whether…" — has no antecedent and is never the target.)
- **Pseudo-cleft:** "**What this system lacks is** not ambition but a route." The
  cousin of definition-last inversion: description first, naming last. Advisory,
  because it is sometimes the clearest way to put a contrast — "The system is
  ambitious enough. What is missing is a route from one stage to the next." →
  Use it once, deliberately; not as a default cadence.
- **Bare "dissolve":** the verb used anywhere, without a listed abstract object
  — a milder version of the "dissolves the puzzle" tell above. → Prefer a
  concrete verb. (Literal "dissolved in/into water" is excluded.)
- **"… is the point":** a bare sentence-final pointer — "The order is the
  point." — labels the point instead of making it. → Make it. (Mid-sentence "the
  point of the exercise" is left alone.)
- **Qualification-as-point coda:** "The verdict is hedged, and **the hedge is
  the point**." The second clause repeats the qualification as a portentous
  conclusion instead of explaining what it changes. This narrow form is P1,
  unlike the general advisory pointer above. → "The verdict is hedged", or
  "Critically, the verdict is hedged" when that emphasis is warranted. Better
  still, state the practical consequence of the qualification.
- **Abstract "travels/carries/comes with it":** the stock way to bolt a
  qualifier onto a claim — "the honest caveat travels with it", "carries with
  it", "comes with it". → Attach the qualifier to the thing it modifies, plainly.
- **Imputed-intent overclaim:** ascribing deliberate design purpose to a
  product or system — "engineered to trigger", "designed to manipulate/exploit/
  addict", "built to hook". It reads as fact but is a claim to verify. → Attribute
  it to a source, soften to what's observed, or keep it if you can cite it.
  (Suppressed when a citation shares the sentence; quoted spans are exempt.)
- **Sweeping-absolute hyperbole:** load-bearing universals asserted without
  support — "every way", "nothing about", "every one of", "not one of", "in
  every case", and "always/never" in a flat declarative. *Surfaced for review,
  never a hard fail* — sometimes the universal is exactly right. → Check each:
  does the evidence carry the "every/nothing", or should it be "most/rarely"?
  (Discharged when the sentence carries an author-year citation, a ● evidence
  marker, or an enumerated list that actually backs the claim.)
- **Stacked causal absolutes:** two or more categorical terms such as “never”
  and “cannot” inside an unsupported causal claim about human learning or
  cognition. This stronger cluster is P1: “because learners **never** receive
  feedback, they **cannot** understand the error”. → Cite the claim if the
  evidence warrants that strength; otherwise use calibrated language such as
  “may”, “often”, or “can make it harder to”. Technical invariants and cited
  findings are excluded.
- **Clause-chain overload:** a sentence of at least 35 words carrying three or
  more temporal, causal, concessive, or coordinating links. Length alone does
  not trigger it. → Give the sequence, mechanism, and consequence separate
  sentences when each is a distinct claim.
- **Mixed-metaphor cluster:** three or more physical metaphor families applied
  to thought or capability in one sentence—for example taking over a “piece” of
  thinking, building a skill underneath it, offloading it, and feeling a
  difference. Each family is ordinary by itself; the incompatible cluster is
  the advisory finding. → Choose one concrete account of what the person does,
  learns, or delegates.
- **Unanchored comparison:** “the reader cannot feel/tell **the difference**”
  without naming the alternatives. → State the two sides of the comparison.
  “The difference between A and B” and references to two already-compared
  versions are exempt.

### Wikipedia "Signs of AI writing" shapes — advisory
Added 2026-08-28; `MAINTENANCE.md` section 8 records what was withdrawn and
why, including three candidates that a good writer can reasonably mean.

- **Significance inflation:** "set the stage for", "a key/major/defining
  turning point", "left an indelible mark", "cemented its place/legacy",
  "its enduring legacy". → Say what changed. Each arm is guarded against its
  ordinary twin: a bare "turning point" is how historians write, "the stage
  for the inquiry was set by the earlier review" is passive and literal, and
  "the mark on the sample was indelible" is chemistry. "pivotal" is a tier-1
  word and is excluded here so the two never double-flag.
- **"Additionally," opener:** sentence-initial only, so the mid-sentence
  adverb ("the costs were additionally borne by the trust") does not fire.
  Advisory, unlike the tier-1 "moreover" and "furthermore" — see the open
  question in `MAINTENANCE.md` section 8.
- **Inline boldface overuse:** more than 3 mid-sentence bold runs per 100
  words, on documents of 150 words or more. A bold run that *opens* a
  paragraph or list item is a label, not emphasis, and is never counted —
  the labelled-block shape is one this ruleset endorses. Table cells and
  anything the escape hatch masked are excluded too.
- **Skipped heading level:** an outline that jumps from h2 to h4. Setext
  headings (`Methods` over `-------`) count as headings; fenced code does
  not, and the fence tracker matches the opening marker and width.
- **Multiple level-1 headings:** more than two. Two is a compilation of two
  documents, which is ordinary.

### Cliche-highlighter shapes — advisory
Nine of these sit a tier below where the source tool puts them, because a
good writer can mean them; see `MAINTENANCE.md` section 7 for the sentence
that demoted each one.
Pointer and cadence shapes added in the 2026-08-28 survey (see
`MAINTENANCE.md` §6). A writer can mean every one of them, so all are P2.

- **Negative parallelism:** "not just X, but Y" / "not merely X but also Y" —
  a construction that promises a correction and often delivers a restatement.
  Advisory, because it also extends a scope precisely ("the duty applies not
  merely to ministers but also to civil servants"). ("not only … but also"
  is a tier-1 entry, so the two never double-flag.)
- **Negation comma chain:** "No fluff, no filler, no jargon", "did not argue,
  did not complain, did not stall" — three or more items. Advisory and
  separate from the gate-failing *fragment* runs ("No fluff. No filler."),
  because the comma form is ordinary legal and policy parallelism.
- **"Evolving landscape" scene-setter:** "the evolving / changing / shifting
  landscape of X" — a dead metaphor rather than an evidence failure.
  ("ever-evolving" is a tier-1 word.)
- **"Is the whole/entire X" pointer:** "that's the whole point", "the entire
  business model is …". The whole/entire twin of the "is the point" pointer.
  → Say what the point is. (A concrete noun — "the entire team is
  exhausted" — is not flagged.)
- **"That's the part" pointer:** "that's the part a counter can't reach",
  "the part that makes me trust the rest", "my favourite part of". → Name
  the detail.
- **"The only X I trust" superlative:** "the only marketing I trust", "the
  only number that matters". → Say why, or drop the superlative.
- **"Turns out" opener:** the casual-revelation lead-in, usually bolted to a
  tidy conclusion. → Give the finding without the reveal.
- **Dev-blog simplicity boilerplate:** "small enough to hold in your head",
  "batteries included", "it just works", "zero config", "sane defaults".
  Advisory rather than gate-failing because several are established terms of
  art in Python and CLI documentation, where they are the accurate word.
- **"X is dead" obituary headline:** "peer code review is dead", "long live
  X". Fires only as a short complete sentence; the mid-sentence form is
  usually literal. → State what changed.
- **"Is real, and …" affirmation:** "the risk is real, and it will not go
  away". → Show that it is real. ("real estate" / "real time" are excluded
  by the required coordination rather than by a carve-out list.)
- **"That's why X mattered" coda:** significance assigned retroactively to
  something already described. → Let the description carry it.
- **Stranded auxiliary contrast:** a clause landing on a bare *negated*
  auxiliary for the reversal — "The tool died; the data didn't." A real
  rhetorical move, so advisory; a run of them is the signal.
- **Colon into a triple:** a colon opening onto three or more
  comma-separated items. The commonest shape LLM prose uses to sound
  concrete, and genuinely noisy in documentation, where a colon into a list
  is the right punctuation.
- **Participle sentence tail:** ", highlighting / illustrating / reinforcing
  the …" — significance bolted to a sentence end. Requires a definite or
  wh- object, so "reflecting a weaker pound" (a real cause) and ordinary
  result clauses ("collapsed, killing three people") are not flagged.
  → Make the claim its own sentence, or cut it.
- **Echoing sentence run:** two or more consecutive sentences in one
  paragraph sharing a six-word content-bearing run — "A shopping cart is an
  object in the system. A chat room is an object in the system." The run is
  the tell, not either sentence. A shared run of pure function words does
  not count, a repeated capitalised name ("the Addiction Medicine Dual
  Diagnosis Clinic") does not count, and a paragraph break ends a run. The
  run was four words until 2026-10-23, when it fired on 28% of clean human
  web articles, mostly ordinary topical repetition, and on under 5% of
  current model articles. Treat it as a repetition prompt, not a model habit. → Advance the idea, or
  collapse the sentences into one.
- **Stacked rhetorical questions:** three or more consecutive questions in
  one paragraph. Gated at three rather than the source tool's two, because a
  pair is ordinary in an interview write-up or an FAQ. → Answer one of them.

### Graphite "AI tells" shapes — advisory
Added 2026-09-17 from Graphite's September 2026 study, which compared 10,000
articles per model with 10,000 human web articles written before December 2022.
Its ratios describe that web-article register. `MAINTENANCE.md` section 10
lists the four candidates withdrawn because careful legal, academic and
technical prose uses the same wording.

- **Uncontracted negated definition:** "The platform is not merely a
  marketplace. It is an ecosystem built for creators." The second clause must
  restate the subject as a noun phrase. A legal test ("the test is not simply
  whether …; it is whether …") and a stated consequence ("it operates to
  exclude …") do not fire. The contracted form is the P1 antithesis above.
  → Say what the thing is and does; drop the lesser definition unless a reader
  actually holds it.
- **"Feels less like X and more like Y":** the experiential reframing simile.
  Only *feel* fires. "The lock behaves less like a mutex and more like a
  queue" characterises a mechanism, and so does *operates* or *functions*.
  → Describe the experience directly.
- **Bare importance flag:** "This matters because …", "Here's why this
  matters:", "Why does this matter?". A named subject ("The delay matters
  because") and a sentence carrying a number or citation do not fire.
  → State the consequence. If the reason is the point, it can usually stand
  without the flag.

These three rules stop at a paragraph break, heading, list item, blockquote or
table row, so they never join two blocks into one match.

### Graphite "AI Tells: Opus 5.5 Update" shapes — advisory
Added 2026-10-23 from Graphite's October 2026 follow-up, which added Claude
Opus 5.5 to the same comparison, and re-measured here on its published
corpus (`MAINTENANCE.md` section 12).

- **Bare importance flag, widened:** the headline form "Why governance
  matters" (Opus 5.5 92 times the human rate) and "Here's why the deadline
  matters:" now fire alongside "This matters because …" (116 times). A
  question ("Why does the order matter?") and a subject clause ("Why timing
  matters is the subject of Part III") do not.
- **"Is more than a X; it is a Y":** "Mentoring is more than a perk, it is a
  retention strategy." The sibling of the negated definition, with the same
  guards: the second clause must restate the subject as a noun phrase, a
  quantity ("more than a mile", "more than a century old") does not fire, and
  a number or citation in the sentence suppresses it. → Say what the thing
  is and does.
- **"Adds another layer of" an abstraction:** "The twist adds another layer
  of complexity." Only abstract objects (complexity, meaning, nuance, depth,
  intrigue …) fire; a layer of insulation, protection or reporting does not.
  → Name what the extra element is and what it changes.

Considered and not shipped, with the sentence that stopped each, in
`tests/adversarial_corpus.py` (`OCTOBER_2026_CANDIDATES`): helpfulness
phrases ("can help you", "makes it easier"), which are also plain-English
public-service guidance; superlatives ("perhaps the most"), ordinary in
academic prose; and "does not establish", the correct phrase in evidence
writing even though GPT-6 Astra uses it heavily.

### Ruling-set shapes — advisory
Added 2026-11-04 from a blind ruling exercise in which one editor marked 82
sentences Tell, Fine or Unsure without seeing the checker (`MAINTENANCE.md`
section 13). The checker had caught none of the shapes below for the right
reason. All four are P2: they rest on one reader's judgement, and each has a
plain use somewhere.

- **Object that speaks:** a physical object or place given speech or memory
  — "the soil remembers every army", "the bones tell a story", "the ground
  has talked back", "the hills say otherwise". The line is the verb. Objects
  may *show*, and objects that carry writing may *record* ("the inscription
  records a victory"); nothing inanimate says, remembers or talks. → Name the
  people who found or argued the thing, or give the object a verb it can do
  ("the soil bears traces of", "the X-rays suggest").
- **", and it" repeated subject:** a second clause that repeats the first
  clause's subject as "it" — "the theory is influential, and it has critics",
  "there is a slab, and it is enormous". → Share the verb ("passed its
  second reading and now goes to committee"), use an appositive ("a
  phenomenon that frames"), or start a new sentence. Dummy "it" (it is
  unclear whether, it was not until, it was raining, it took a year) and a
  personal first subject ("We wrote to the council, and it replied") do not
  fire.
- **Ideas that compete:** theories, answers or explanations given rivalry
  or a shared space — "two theories compete", "rival explanations vie", "the
  two readings share a place". → Name who holds them: "scholars are divided
  between two theories". "Competing theories", "the accounts agree" and
  "both theories share an assumption" are ordinary and do not fire.
- **Split reversal:** a correction broken into short sentences — "It is
  not. It is a petition.", "This is not a funding problem. It is a
  leadership problem.", "Not exactly. It was a strike." → Join it: "not
  cheap, but quick", or a semicolon with the reason ("It was not; it applied
  a principle the court had used since 1932"). Subjects are pronouns only,
  so a factual pair with a noun subject ("The ruling was not unanimous. The
  vote was five to two.") does not fire.

### Declauding comparison shapes (November 2026)
Added 2026-11-11 from a comparison with the declauding skill's register
(v0.13.0, MIT licence; `MAINTENANCE.md` section 14). Before the change our
checker caught 13 of the register's 51 worked specimens. Negatives were written
first, in policy, email and documentation register. From here on each rule
carries an **Earned when** line: the case in which the shape carries a claim
and should stay.

- **Chatbot follow-up offer (P1):** the closing offer of a chat turn —
  "Would you like me to expand on any of these points?", "Let me know if
  you'd like me to elaborate on this", "Want me to give more examples?",
  "Should I continue?". → Delete it. Fires only when the object is generic
  ("any of these", "this", "further", "more detail"). *Earned when:* never in
  a finished document; an offer about a named thing ("Would you like me to
  send the board papers before Tuesday?") is ordinary email and does not fire.
- **Coy heading (P2):** a heading that withholds or grades its section —
  "What the cache is actually for", "The real problem", "Why it really
  failed". → Name the topic ("Cache contents") or state the finding ("The
  cache holds sessions, not pages"). *Earned when:* the heading is a real
  question (it ends in "?"), or "real" and "actual" are terms of art
  ("Real-terms funding", "Actual and budgeted spend"), neither of which fires.
- **List label restated by its item (P2):** "- **Speed:** The speed is
  better." The outline is showing through. → Keep the label and give the
  value ("**Speed:** 40% faster"), or drop the label. *Earned when:* the label
  is followed by a value or a different word ("**Cost:** £4,200 a year").
- **Construction used twice (P2, `structural.construction-used-twice`):** any
  structural shape the document uses two or more times, listed in one
  finding. One use can be a choice; two is a habit. → Read each instance and
  keep at most the one that does work. ", which" clauses, participle tails,
  ", and it", "when it comes to", concession framing, triads and list-label
  periods are not counted, because a second use is common in good prose or
  the rule already reports a rate. *Earned when:* the repetition is deliberate
  parallel structure the reader is meant to notice.

### Coding-agent register (`--profile technical-agent` and `technical-docs`)
These run only under the technical profiles, at P2. Every word here is
ordinary in policy, legal or news prose ("the policy was quietly dropped",
"the court's ruling"), so none is in the default ruleset. The declauding skill
reports that one cluster of GitHub pull-request descriptions, written in this
register, grew from 0.70% to 39.5% of a 461,121-description sample between
January 2025 and August 2026 [one study, one model fit; not reproduced here].

- **Flat-certainty adverb:** "provably", "quietly", "plainly" standing in for
  the evidence — "The retry is provably safe", "The flag was quietly dropped".
  → Say what makes it true: "The retry is idempotent: the handler keys on the
  request id." *Earned when:* the sentence carries the evidence (a number, a
  citation, a link: these suppress the finding), or the word is an
  instruction ("write error messages plainly").
- **Juridical register:** court words for program behaviour — "verdict",
  "ruling", "carve-out", "without standing". → Name the mechanism and its exit
  condition: "The guard returns 403 when the token has no write scope."
  *Earned when:* the system's own documentation uses the word. "Refuses" is
  not flagged: "connection refused" is the protocol's term.
- **Verification compound without its result:** "re-derived",
  "mutation-checked", "hand-verified", "root-caused". The compound claims a
  method and skips its result. → State what was run and what came back: "I
  recomputed the threshold from the 46 chunks and got 0.20 again." *Earned
  when:* the number is in the same sentence (this suppresses the finding).
  "byte-identical" and "cross-checked" are not flagged.
- **Privative coinage:** a thing named by what was not done to it —
  "unguarded", "unwired", "ungated". → Say what is missing and where: "Three
  of the paths have no length check before the index." *Earned when:* the
  word is the field's term ("an unguarded read" in concurrency writing) and
  the detail follows.
- **Documents the change, not the thing (`technical-docs` only):** "we now
  use", "the previous implementation", "has been updated to", "was added to
  fix". A reader who never saw the old version needs to know how the thing
  behaves. → Describe the current behaviour: "Sessions are stored in Redis."
  *Earned when:* the text is a changelog, release note or pull-request
  description, which is why the rule is not in `technical-agent`.

### Processing-cost constructions — for the human editor
Clark, Martin and Mahowald ("Why is AI-generated language so hard to
understand?", arXiv:2610.29162, October 2026) measured nine current models
against human text and against meaning-preserving paraphrases. Frontier
models overuse constructions known to slow readers down:

- **Inanimate subjects doing what needs a mind or a body:** "the docstring
  promises", "this asymmetry bites", "the worksheet hoped to teach".
- **Rare word pairings:** collocations that never occur in a reference corpus
  ("reader-patience budget", "verified red").
- **Relative clauses without "that":** "the papercut people feel"; models
  also use the version with "that" less often than people do.
- **Nouns used as verbs and stacked nouns:** "calendar it", "the class-time
  shutdown requirement".
- **Long gaps between related words**, mostly in conversation and code
  review rather than essays.

The authors trace this to training that rewards short output. None of these
is a rule here: each is also ordinary English in some register ("inflation
eats into wages", "the tax bites", "the compiler knows the type"), and the
paper detects them with a dependency parser this tool does not use. The
checker reports stdlib estimates in its metrics (`reduced_relative_share`,
`hyphen_stack_per1k`, `animate_verb_per1k`) for calibration only. When a
passage is hard to read at first pass, these are the first things to look
for. → Restore the optional "that", unpack the noun stack into a phrase with a
verb, and give the verb a subject that can do it.

### Technical and agent writing (`--profile technical-agent`)
Commit messages, pull-request descriptions, code-review replies and agent
reports follow different conventions from policy prose. The built-in
technical-agent profile turns off the US-spelling advisory, allows
"robust" (a term of art), and flags the coding-agent jargon "gated on" at P2
("Deployment is gated on CI" → "Deployment waits for CI"). "voltage-gated",
"ligand-gated on binding", "gated on the rising edge", "a gated community"
and "gated behind single sign-on" do not fire.
"byte-identical" is not flagged: it is the precise term. Since 2026-11-11 the
profile also carries the coding-agent register rules above (flat-certainty
adverbs, juridical words, verification compounds, privative coinages), and the
`technical-docs` profile adds "documents the change, not the thing" for READMEs
and guides.

### Stylometric signals
- **Low vocabulary diversity:** on drafts of 200+ words, a type-token ratio
  below 0.33 (unique words ÷ total words) suggests repetitive phrasing. → Vary
  word choice. This is a repetition check, not a sign of model writing: every
  2026 comparison finds model text *more* lexically diverse than human text
  (median type-token ratio in the Graphite corpus: human 0.48, current models
  0.50–0.56). The floor was 0.40 until 2026-10-23, which flagged 18% of clean
  human articles.
- **Uniform paragraph length:** on 4+ paragraphs, when every paragraph is nearly
  the same length (standard deviation under 15% of the mean), the text reads
  machine-blocked. → Vary paragraph length; let some be short.
- **Uniform sentence length:** on 10+ sentences, when the variation in sentence
  length (standard deviation ÷ mean) falls below 0.33. *The Economist*'s July
  2026 study makes this one of its two headline axes: "Bots' sentences tend to
  be long; paragraphs are rarely interrupted with short, punchy statements. How
  dull." Their own prose scores 0.61; clean human web articles have a median
  of 0.53, and 0.33 is their 5th percentile. → Break some sentences. Let one
  be four words.
- **No short sentences:** fewer than 5% of sentences under 12 words (human
  median: about 21%; 5% is the 5th percentile). The paired signal to the one above, and the easier of the two to
  act on. → Cut a long sentence in half and leave the second half short.
- **Sparse punctuation:** the one signal here that runs *opposite* to every
  other rule in this document, which all flag excess. LLMs "are very Joycean
  about it: they use fewer commas and semicolons than humans (and hardly any
  parentheses)… in part because they write longer sentences and in part because
  they do not quote experts." Flagged when two or more of these co-occur on
  600+ words: no semicolons, no brackets, and nobody quoted anywhere in the
  piece. The comma half of the quotation no longer holds: current models use
  *more* commas than human writers (median per 1,000 words: Opus 5.5 63, GPT-5.6
  Sol 63, human 49), so comma scarcity stopped being a signal on 2026-10-23.
  → Usually the fix is not punctuation but reporting: quote someone, or put an
  aside in brackets.
- **Long-word and Latinate density:** words of eight letters or more above 27%
  (human median 16.6%), or words ending -tion/-sion/-ment/-ity/-ance/-ence/
  -ism above 6.5% (human median 2.5%). Both caps are the 95th percentile of
  clean human web articles; current GPT models exceed the long-word cap in about
  half their articles, Opus 5.5 in 6%. This is Orwell's "pretentious diction" — he
  railed against writers who "dress up simple statements" with complicated words
  to sound clever, and observed that they believe "Latin or Greek words are
  grander than Saxon ones". Bots agree. It is also what replaced "delve" and
  "tapestry": the study found LLMs have largely dropped those in favour of
  polysyllables offered in quantity ("significant", "increasingly",
  "consequences"), rare words ("interdependence", "reindustrialisation") and
  scientific lingo ("parameter", "methodology"). Measured as a *rate* rather
  than a word list, so it keeps working as the fashionable vocabulary moves on.
  → The Saxon word. "Use" for "utilisation", "grew" for "expansion", "we
  decided" for "the decision was taken".
  *Register varies enormously by genre — a policy paper is Latinate for honest
  reasons — so both caps are deliberately generous, both are advisory, and a
  calibrated Profile should replace them with your own corpus values.*
- **Abstraction-stacking:** a sentence that balances two or more abstraction
  scaffolds at once — a **pseudo-cleft** ("What remains … is X"), a **coined
  hyphenate** ("capability-dependent", "platform-agnostic"), and/or an **"X
  rather than Y" contrast** between abstract adjectives — so that every noun is
  an abstraction and nothing concrete is left to picture. Example:
  *"What remains after the concession is structural rather than
  capability-dependent."* Any one of these scaffolds alone is fine (flagged
  only when they cluster). The deeper cure is judgment, not pattern-matching:
  name the concrete thing instead of the nominalization ("the concession" →
  "the transient ideas"), use a real action verb ("After removing …"), and
  unpack the coined hyphenate into a plain clause ("structural, i.e. they
  don't depend on current capabilities"). → Rewrite: *"After removing the
  transient ideas, the remaining ones are structural — they don't depend on
  current capabilities, and they matter more as the tool improves, not less."*
- **Repeated sentence openers (anaphora):** three or more consecutive sentences
  opening on the same word. Repetition of ordinary function words ("The…",
  "It…") or enumerators ("Step…", "First…") doesn't count — only a content
  word repeated as a rhetorical drumbeat. Deliberate anaphora is a legitimate
  device, hence advisory only. → Vary the openings, or keep it if intentional.

### Spelling register (optional)
When a target register is known, mismatched spellings are a tell: for British
English, US spellings (organize, color, behavior, favor, center, analyze,
defense, program, fulfill, math) — and vice versa. Applied only when the user
states which register they want.

---

## Rewriting principles

- **Preserve meaning and facts.** No real claim dropped for the sake of cleaner
  prose, and no fact, source, name, or number fabricated to fill a flagged gap.
- **Prefer the plain word.** Short, concrete, common words over inflated ones.
- **Prefer the direct claim.** State things; no framing, hedging, or
  throat-clearing.
- **Vary rhythm.** Mixed sentence and paragraph lengths.
- **Keep the author's voice.** Match their register; personality is not flattened
  into corporate neutral — the goal is human, not generic.
- **When a flagged word is doing essential work, leave it.** A term of art, a
  quoted title, or a proper noun stays, with a note, rather than being mangled.

---

## Reference: a worked review

A review that applies this catalogue typically produces a verdict line, a list
of findings, then a clean rewrite. Example:

```
Verdict: substantial revision needed — 1 P0, 5 P1, 3 P2

P0  mechanical — "I hope this helps!" (closing line) → delete
P1  credibility — "studies show" with no source → name it or cut
P1  tier1-stack — "leverage" + "robust" + "seamless" in one sentence → use plain words
P2  tier1 — "utilize" → use
P1  structural — antithesis "it's not a tool, it's a platform" → state it directly
P1  tier2-cluster — "empower" + "streamline" in ¶2 → rewrite
P2  structural — "when it comes to" → cut, or a precise transition
P2  tier3-density — 3.4% of words → vary vocabulary
P2  stylometric — uniform paragraph length → vary lengths

--- Rewrite ---
[clean version of the draft here]
```

---

## Suggested GPT instructions

Paste a block like this into the custom GPT's **Instructions** field (the
Configure tab). It is deliberately short; the detail lives in this knowledge file.

```
You review drafts for formulaic prose, unsupported claims, and production
residue. You have a knowledge file, "AI-Tell Reference," that catalogues each pattern, its severity
(P0/P1/P2), and its fix — consult it and apply it consistently.

For each draft the user gives you, unless they ask for something narrower:
1. Scan it against every category in the reference, respecting the escape hatch
   (never flag code, blockquotes, or quoted material).
2. Report each tell as: [SEVERITY] category — what you found → suggested fix.
3. Rewrite the whole draft with the tells removed, preserving meaning, facts,
   and the author's voice. Never invent a fact or source to fill a gap; flag it
   instead.
4. Open with a verdict line: total P0/P1/P2 counts and a one-line judgment
   (reads clean / light polish / substantial revision needed).

Any P0 or P1 finding means the draft fails and needs revision; P2 is advisory.
Keep the tone matter-of-fact — show the fix, don't lecture.
```
