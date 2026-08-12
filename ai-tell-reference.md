# AI-Tell Reference

A reference catalogue of the tells that give away AI-generated writing, with
suggested fixes. It is a knowledge base, not a set of instructions: a custom GPT
retrieves from it when spotting and fixing AI tells in a draft. The catalogue is
adapted from a deterministic detector, so it is meant to be applied
consistently — the same passage should earn the same flags every time.

The catalogue covers both the shared AI signature and the habits specific to
each model family: the Claude-flavoured tells (over-hedging, "it's not X, it's
Y" antithesis, tidy triads) and the ChatGPT-flavoured tells (see the dedicated
ChatGPT section under P1). The categories overlap heavily in practice, and a
strong draft passes every one regardless of which tool produced it.

> **Using this file.** Pair it with a short Instructions block in the GPT's
> setup — a suggested block is at the end of this document under
> "Suggested GPT instructions". The Instructions tell the GPT *what to do*; this
> knowledge file is *what it looks things up in*.

---

## Severity tiers

Each tell carries a severity, which governs whether a draft passes:

- **P0 — Mechanical.** Machine fingerprints with a near-zero false-positive
  rate. Any P0 means the draft fails.
- **P1 — High-signal.** Over-used vocabulary and structural habits. Any P1 means
  the draft fails.
- **P2 — Advisory.** Density and stylometric signals worth a second look, but not
  disqualifying on their own.

A clean draft has zero P0 and zero P1 findings.

## Escape hatch — what is never a tell

These spans are excluded before any scan, because a document that *quotes* bad
writing as an example, or cites a source verbatim, should not be penalized for
the quoted words. Only the author's own prose is judged.

- fenced code blocks and inline `code`
- blockquotes (lines beginning with `>`)
- any long verbatim quotation (roughly 20+ characters inside quote marks)

---

## P0 — Mechanical tells (near-zero false-positive; always fail)

Machine fingerprints. Each can be deleted or replaced without a judgment call.

- **Chatbot artifacts:** "I hope this helps", "Great question!", "Certainly!",
  "feel free to reach out", "let me know if you need anything else",
  "as an AI (language model)". → Delete outright.
- **Sycophantic chatbot artifacts** (a Claude signature): "You're absolutely
  right", "That's an excellent point/question", "What a great question".
  → Delete outright.
- **AI-tool attribution leaks:** "Co-Authored-By: Claude" (or ChatGPT, Copilot,
  Cursor, Gemini), "🤖 Generated with Claude Code" — commit-message or footer
  residue pasted into prose. → Delete.
- **Hidden unicode:** zero-width spaces/joiners, word joiners, soft hyphens,
  bidi controls, stray BOMs. Legitimate prose never contains these; they are
  detector-bypass or copy-paste fingerprints. (A leading BOM and a joiner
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
- **Vague attribution with no source:** "experts believe", "studies show",
  "research suggests/indicates", "industry leaders agree" — *when nothing
  concrete shares the sentence*. Concrete evidence — a number, a URL, "et al",
  a parenthetical citation, or inline code — suppresses the flag. → Name the
  source, or cut the claim. A missing source is never filled with an invented
  one.
- **Speculative gap-fillers** (writing around an unknown subject): "it is
  believed that", "widely regarded/considered/believed", "maintains a low
  profile", "prefers to stay out of the spotlight". Same concrete-evidence
  suppression as above. → Replace with a sourced fact, or cut.
- **Reasoning-chain artifacts:** "let's think step by step", "breaking this
  down", "to approach this systematically", "here's my thought process",
  "working through this logically". → Delete; the conclusion is stated directly.

---

## P1 — High-signal tells (fail the draft)

### Tier-1 vocabulary — a tell on sight
Fine once in a blue moon, but wildly over-represented in LLM output. Each
occurrence is a flag, and the fix is a plainer word.

delve · tapestry · realm · paradigm · embark · testament to · robust ·
comprehensive · cutting-edge · leverage · pivotal · underscore · meticulous ·
seamless · game-changer · utilize · nestled · vibrant · thriving · showcasing ·
deep dive / dive into · unpack · intricate / intricacies · holistic ·
actionable · impactful · learnings · best practices · at its core · synergy ·
interplay · in order to · due to the fact that · serves as · boasts ·
genuinely / genuine (as an intensifier) · moreover · furthermore ·
"not only … but also" · beacon · watershed moment · ever-evolving ·
thought leader · stands as · **load-bearing** (as metaphor —
"load-bearing assumption/claim/test"; a distinctly *Claude* tell. Literal
construction uses — load-bearing wall/beam/column — are never flagged, and the
unhyphenated "load bearing" is fine)

Typical fixes: *utilize → use · leverage → use · in order to → to · due to the
fact that → because · underscore → show · robust → strong/reliable · showcase →
show · delve into → look at · a testament to → shows.*

### Structural tells — a tell on sight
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
- **Concession-gerund pointer:** "granting/conceding that **is where** the
  argument has to begin", "admitting that is what matters" — a steelman gerund
  that points at the shape of the argument instead of making it.
- **Meta-rhetorical narration:** a sentence about the argument's own persuasive
  effect rather than the argument — "Saying so plainly **earns the credibility
  to** defend the durable claims", "Conceding this **buys you the standing to**
  argue the rest". The writing narrates what a move *does for its own
  credibility*. → Cut it and make the point; the credibility is earned by the
  argument, not by announcing that it will be. ("She earned the authority to
  speak" and "admitting a mistake builds trust" are left alone — the tell is a
  speech-act gerund narrating its own rhetorical payoff.)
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
  intention — "**The sector asks** the child to find it." It hides who is
  actually doing the thing, and in a paper meant to lead to a decision the
  vagueness is not stylistic: it changes what the sentence claims. → Name the
  actor: "Almost every organisation in this space waits for a child, a parent or
  a teacher to approach it first." (Conventional metonymy with verbs of stating
  or showing is fine and is never flagged — *the study shows, the data suggest,
  the paper argues, the report recommends, the evidence points to*. The line is
  the verb, not the subject: documents may state, they may not walk. Subjects
  that name groups of people — the organisation, the university, the government,
  the department, the population — are real actors and are excluded, as is the
  stating sense of "asks": "the census asked about income", "the committee asks
  whether …". The physical half of this rule — "maths **reaches** 37% of
  schools" — is advisory; see the P2 list.)
- **Trailing demonstrative summary:** a clause, then a bare *it / this / that*
  picking the whole clause back up — "Most schools never enter a single pupil,
  **and that is the constraint**." The reader has to reverse-parse to find the
  referent, and the tail says nothing the clause did not. It is also where LLM
  prose most often smuggles in a claim the writer never made, because the
  pronoun quietly enlarges to cover the whole preceding idea. → Name it first
  and let the clause explain: "The constraint is that most schools never enter a
  single pupil." (The sentence-final "… is the point" phrasing belongs to its
  own advisory rule and is not double-flagged here.)
- **Definition-last inversion:** a heavy indefinite noun phrase in the subject
  slot, with only the predicate revealing what is being talked about — "**A
  label with no provision attached is the failure to avoid.**" The reader holds
  a description in mind before learning what it names. It is the house style of
  the aphorism, and an aphorism asserts by cadence rather than by argument; it
  also inverts the natural order of a recommendation, so the instruction arrives
  last. → Instruction first: "It is important not to label children where there
  is no provision attached." (Genuine definitions, where naming the thing last
  is the point, predicate an *indefinite* phrase — "A maths circle is a weekly
  out-of-class club" — and are never flagged; nor are ordinary sentences of the
  same shape, "An engineer who works nights is the exception". The pseudo-cleft
  cousin — "What this system lacks is …" — is advisory, and the antithesis
  cousin — "it's not X, it's Y" — has its own entry above at its own severity:
  it is often the clearest way to put a contrast, and the stock rewrite is
  usually worse.)
- **Two of those three in one sentence:** they cluster — inversion followed
  immediately by a bare-pronoun clause is the signature passage. Any sentence
  carrying two distinct families is raised to P1 even where the individual
  shapes are advisory, because scoring per sentence catches the worst passages
  more reliably than three independent counters. → Rewrite the sentence, not the
  phrase.
- **Unanchored abstraction:** an abstract-value noun as a bare subject with no
  referent — "**The lasting value** comes from …" (value *of what?*), or a vague
  spatial metaphor over an abstraction — "**the shape of** the task". → Name the
  thing: "once the prompt tricks are set aside, what matters is doing the
  underlying task well". A regex can flag the surface shapes, but whether an
  abstraction has a recoverable referent is a judgment call — read it and check
  that "the lasting value" and "the shape" point at something concrete. Usually the
  whole clause is throat-clearing: "A great deal of what is sold as AI skill
  will not last, and granting that is where the argument has to begin" says
  nothing the first clause didn't. → Cut it; state the point once.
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
  (being) said". → Cut, or a precise transition.
- **"Plays a vital/key/crucial/pivotal/significant role"** → What it actually does.
- **Em-dash over-use:** more than ~1 *closed* em-dash (word—word, no spaces)
  per 1000 words is the P1 tell — the tight-set style is the AI signature.
  Spaced em-dashes ( — ) are a normal human habit and only warrant a P2 note
  past ~2 per 1000 words. → Some converted to commas, colons, or full stops.
  *Recalibrated July 2026:* raw em-dash rate is no longer a general AI tell. Of
  the four models *The Economist* measured, only Claude now uses more em-dashes
  than human writers, and ChatGPT uses markedly fewer than any other writer in
  their study — the habit was trained out between updates. This rule counts
  *tight-set* dashes, a narrower claim than frequency, but it is not immune:
  ~1,100 words of that study's own human prose scores **7.2 closed em-dashes per
  1,000 words**, seven times the cap, and only one of its eight dashes is a
  quoted bot. Unspaced em-dashes are ordinary British newspaper style. → Treat a
  P1 here as weak evidence, check it by eye, and set a calibrated
  `emdash_per1k_max` if you write that way. A clean em-dash score is now weak
  evidence of *human* authorship too — it is no longer the signal it was in
  2024. ("Humans rejoice—and start using dashes again.")

### ChatGPT-signature tells — a tell on sight
The habits most strongly associated with ChatGPT/GPT-family output. They overlap
with the lists above, but ChatGPT reaches for them so relentlessly that their
presence — especially two or more together — is a reliable signature.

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
  with the >1-per-1k rate cap above, tight repeated em-dashes are a strong tell.
  → Some converted to commas/colons/periods; any kept match the author's spacing.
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
constraint is talent"; a genuine quantitative use is fine)

The fix for a tripped cluster: rewrite the paragraph to remove enough of these
words to break the cluster, favouring concrete verbs and nouns.

---

## P2 — Advisory tells (note, don't fail)

### Tier-3 vocabulary — a tell only by density
Normal words that only signal AI in bulk. Flagged as **"high Tier-3 density"**
only when these together make up **3% or more of total words**:

significant(ly) · innovat* · effective(ly) · dynamic(s) · compelling ·
unprecedented · exceptional(ly) · remarkable · sophisticated · instrumental ·
world-class · state-of-the-art

### Tier-3 boilerplate phrases — a tell by repetition
A phrase is flagged if it **repeats 2+ times**; a **"boilerplate cluster"** is
flagged when **3+ distinct** ones appear anywhere:

"the intersection of X and Y" · "community-driven" · "long-term sustainability"
· "user engagement" · "emerging sector/space/category"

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
  "almost every child in the country **meets** running, jumping and throwing at
  school", "pupils **meet** ambiguity early". → A verb that says what actually
  happens: "tries", "encounters", "takes up", "is taught", "comes across".
  (Only the encounter sense fires — the object has to be a lowercase gerund or a
  listed abstraction, and to end its clause or take a preposition. "Meets the
  criteria", "meets rising demand", "meets the deadline", "meets her supervisor",
  "the committee meets during term" and "meets Reading at home" are all left
  alone.)
- **Two abstractions "meeting":** the same verb used for the *encounter between
  two concepts*, neither of which has a body — "whether a child's talents
  **meet** the opportunity to develop them", "the policy **met** the reality of
  school budgets", "her ambition **meets** the limits of the timetable". A
  member of the abstract-noun-as-actor family, and it clusters with the rest of
  it. → Put a person back in the sentence and say what happens: "whether a child
  ever gets the chance to develop their talents". (Both nouns have to come from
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
  needs a body — "**Maths reaches** only around 37% of schools", "**The census
  died** with the policy". Advisory rather than a hard fail, because
  institutional metonymy with a physical verb is often idiomatic, whereas
  nothing without a mind can want or refuse. → Name the actor and the number:
  "In 2024–25 the Senior Mathematical Challenge was sat by 96,202 pupils in
  2,127 schools, about 37% of UK secondaries." ("Reached capacity/agreement/a
  conclusion", "builds on", "touches on" are excluded. "Has" is deliberately not
  in the verb list — far too common to flag, so "Computing has no ladder" has to
  be caught by a reader: → "Nothing stands between Bebras and the British
  Informatics Olympiad — no club, no intermediate competition, no next step.")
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

### Stylometric signals
- **Low vocabulary diversity:** on drafts of 200+ words, a type-token ratio
  below 0.40 (unique words ÷ total words) suggests repetitive phrasing. → Vary
  word choice.
- **Uniform paragraph length:** on 4+ paragraphs, when every paragraph is nearly
  the same length (standard deviation under 15% of the mean), the text reads
  machine-blocked. → Vary paragraph length; let some be short.
- **Uniform sentence length:** on 10+ sentences, when the variation in sentence
  length (standard deviation ÷ mean) falls below 0.35. *The Economist*'s July
  2026 study makes this one of its two headline axes: "Bots' sentences tend to
  be long; paragraphs are rarely interrupted with short, punchy statements. How
  dull." Their own prose scores 0.61. → Break some sentences. Let one be four
  words.
- **No short sentences:** fewer than 8% of sentences under 12 words (the human
  sample: 20%). The paired signal to the one above, and the easier of the two to
  act on. → Cut a long sentence in half and leave the second half short.
- **Sparse punctuation:** the one signal here that runs *opposite* to every
  other rule in this document, which all flag excess. LLMs "are very Joycean
  about it: they use fewer commas and semicolons than humans (and hardly any
  parentheses)… in part because they write longer sentences and in part because
  they do not quote experts." Flagged when two or more of these co-occur on
  250+ words: under 30 commas per 1,000 words (human sample: 48.9), no
  semicolons at all, under 3 parentheses per 1,000 (human: 11.6), and — on
  400+ words — nobody quoted anywhere in the piece. → Usually the fix is not
  punctuation but reporting: quote someone, put an aside in brackets, break the
  long sentences that made the commas unnecessary.
- **Long-word and Latinate density:** words of eight letters or more above 22%
  (human sample: 16.4%), or words ending -tion/-sion/-ment/-ity/-ance/-ence/
  -ism above 5.5% (human: 3.1%). This is Orwell's "pretentious diction" — he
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
Verdict: heavy AI signature — 2 P0, 5 P1, 3 P2

P0  mechanical — "I hope this helps!" (closing line) → delete
P0  vague-attribution — "studies show" with no source → name it or cut
P1  tier1 — "leverage" ×3 → use
P1  tier1 — "utilize" → use
P1  structural — antithesis "it's not a tool, it's a platform" → state it directly
P1  structural — em-dash over-use, 4/1k → convert some to commas/periods
P1  tier2-cluster — "empower" + "streamline" in ¶2 → rewrite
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
You spot and fix the tells that give away AI-generated writing. You have a
knowledge file, "AI-Tell Reference," that catalogues every tell, its severity
(P0/P1/P2), and its fix — consult it and apply it consistently.

For each draft the user gives you, unless they ask for something narrower:
1. Scan it against every category in the reference, respecting the escape hatch
   (never flag code, blockquotes, or quoted material).
2. Report each tell as: [SEVERITY] category — what you found → suggested fix.
3. Rewrite the whole draft with the tells removed, preserving meaning, facts,
   and the author's voice. Never invent a fact or source to fill a gap; flag it
   instead.
4. Open with a verdict line: total P0/P1/P2 counts and a one-line judgment
   (reads clean / light polish / heavy AI signature).

Any P0 or P1 finding means the draft fails and needs revision; P2 is advisory.
Keep the tone matter-of-fact — show the fix, don't lecture.
```
