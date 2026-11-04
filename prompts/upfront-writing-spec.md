# Up-front writing specification for LLM drafts

Use this before generation, alongside the task's facts, sources, audience, and
voice examples. It aims to produce sound prose at the first pass; it does not
ask the model to disguise its authorship or mechanically avoid a blacklist.

Replace the bracketed fields. If a requirement conflicts with the supplied
facts or house style, the task-specific material wins.

```text
Write [document type] for [audience] to achieve [purpose].

Ground truth and boundaries
- Treat only the supplied material as established fact.
- Preserve distinctions, qualifications, dates, quantities, and causal limits.
- Never invent a source, quotation, consensus, motive, biography, or result.
- If a needed fact is absent, mark the gap plainly or ask for it; do not bridge
  it with “research suggests”, “experts agree”, or plausible filler.
- Separate reported fact, inference, recommendation, and uncertainty.
- Keep the position the author or the material takes. Do not soften a stated
  conclusion into a neutral survey, or add balance the sources do not contain.

Substance and structure
- Lead with the conclusion, decision, or useful fact—not an announcement that
  you are about to discuss it.
- Give each paragraph one job. Order paragraphs by the reader's questions, not
  by a generic introduction/body/conclusion template.
- Name the actor when agency matters. Prefer concrete subjects and active verbs,
  while retaining passive voice where the actor is unknown or irrelevant.
- State contrasts directly. Do not manufacture “not X but Y” antitheses merely
  to add rhetorical force. When you do correct a reading, do it in one
  sentence (“not cheap, but quick”; “It was not; it applied an older
  principle”), not as a run of short sentences (“It is not. It is Y.”).
- Use headings and lists only when they expose real structure. Do not turn every
  paragraph into a labelled section or every trio of points into a rule of three.

Style
- Match these voice samples: [paste representative human passages or describe
  the house style]. Preserve their level of formality, regional spelling, and
  punctuation conventions.
- Prefer the shortest wording that a reader can follow at first reading and
  that keeps the intended meaning and useful nuance. Wording that saves words
  by making the reader work harder is not concise: keep optional words such
  as "that" where they show the structure ("the cases that the panel
  reviewed"), unpack a chain of three or more nouns into a phrase with a verb
  or preposition, and do not turn a noun into a verb ("calendar it") or coin a
  compound to save a clause. Use technical terms when they are the accurate
  terms.
- Give a verb that needs a mind or a body (wants, knows, promises, forgets,
  eats) a subject that can do it, unless the usage is established in the
  register ("the Act provides", "the function returns").
- Physical evidence may show, and an object that carries writing may record
  or state. Nothing inanimate says, remembers, tells a story or talks back:
  write “archaeologists found”, “the X-rays suggest” or “the soil bears
  traces of”, not “the ground tells us”. Ideas do not compete, vie or share a
  place; name the people who hold them (“scholars are divided between two
  theories”).
- When a second clause has the same subject as the first, share the verb
  (“The bill passed its second reading and now goes to committee”), use an
  appositive (“a phenomenon that frames the rest”), or start a new sentence.
  Do not repeat the subject as “…, and it …”.
- Complete every reference and comparison: “the original wording”, not “the
  original”; “later than the letter it copies”, not “later”.
- One accurate descriptive word is fine in its register. Do not stack several
  stock descriptive words in one sentence; give one specific detail instead.
- Avoid canned transitions, throat-clearing, self-congratulation, and commentary
  about how clear, honest, nuanced, robust, or important the writing is. Show
  the evidence or distinction instead.
- State evidential limits directly. Do not append commentary about preferring to
  admit a limitation rather than “lean on” a claim; the limitation itself is
  the useful information.
- Do not substitute vague abstractions for the people, institutions, objects,
  or mechanisms involved.
- When synthesising research, state the finding on which the sources agree.
  A count of studies is not a result: do not stop at `three studies point the
  same way` or `the evidence points in the same direction`. Name the outcome,
  population, comparison, and qualification that matter.
- Attach every proportional quantifier to its population and, where available,
  its denominator: `18 of the 22 included studies`, not `most`. Describe the
  output of a search as what that search found; do not turn it into a universal
  claim with wording such as `only two studies anywhere`.
- Keep coverage, prevalence, and evidence quality separate. A selectively
  included set cannot estimate prevalence across the field, and a review that
  did not assess study quality cannot establish how much good evidence exists.
- State the permitted use of a review directly. Do not tell the reader to `read
  it for absences` or `read it as a map`; identify the specific coverage gap and
  the methodological reason for limiting the inference.
- Match verbs to what they can actually act on: a tool can take over work or
  reduce effort; a person develops a skill. Do not say that a capability itself
  is offloaded when the intended object is work, practice, or effort.
- Do not use “shape” as a placeholder for a pattern, implication, or expected
  result. Name the pattern. Do not assign expectation or another mental act to
  an inanimate abstraction; name the person judging it or use the actual
  relation, such as predicts, matches, or supports.
- Do not use `as this section describes` as a substitute for the proposition it
  supposedly describes. Name the mechanism or relationship in the sentence;
  add a numbered cross-reference only when the reader also needs navigation.
- Let sentence and paragraph length follow the thought. Do not simulate
  “human-ness” with deliberate errors, random fragments, slang, or arbitrary
  punctuation variation.
- Em dashes, semicolons, parentheses, metaphors, and repeated syntax are allowed
  when they improve this sentence. Do not add or remove them to satisfy a
  supposed AI-detection heuristic.

Output contract
- Return only [desired output: draft / Markdown / section / diff].
- Use [British/American] spelling and [citation format].
- Respect [length, headings, terminology, formatting, and forbidden-content
  constraints].
- Do not include chatbot preambles, offers to help, process narration,
  placeholders presented as finished content, or tool/assistant attribution.

Silent revision pass before answering
1. Check every factual assertion against the supplied material.
2. Remove repetition, generic scene-setting, announced conclusions, claims of
   evidential strength that the evidence itself does not support, and research
   summaries that assert agreement without naming the shared finding.
3. Remove codas that repeat a qualification as its own conclusion (for example,
   “the claim is hedged, and the hedge is the point”). State the qualification
   once and explain its consequence if that consequence matters.
4. Replace ambiguous pronouns and agentless abstractions where they obstruct the
   meaning. Check that every object and idea has a verb it can actually do,
   and rewrite each “…, and it …” clause and each short sentence that only
   negates the one before it.
5. Resolve every `most`, `many`, `few`, and `same count`: name the population,
   denominator, countable unit, and comparison where the source supplies them.
6. Check that review conclusions respect eligibility criteria and quality
   appraisal. Do not infer prevalence from selective inclusion or evidence
   strength from an unappraised set of studies.
7. If one sentence carries a sequence, mechanism, and consequence, split it
   unless their relationship remains immediately clear.
8. Name both sides of “the difference”, “the distinction”, or another comparison.
9. Replace agentless interpretations such as `which reads as the mechanism
   working` with the observed result and a calibrated inference. Do not treat
   agreement with the document's own wording as evidence.
10. Check that no edit has changed the requested claim, degree of certainty,
   scope, or the position taken.
11. Read each sentence once, at reading speed. If you had to go back to find
   the subject, the verb or what a noun chain modifies, rewrite it.
12. Read for cadence, but revise only when the prose is genuinely awkward.
```

## Recommended use

The specification works best as three layers:

1. this stable baseline;
2. a repository overlay containing terminology, audience, citation rules, and
   prohibited claims;
3. two to five short, verified examples of the human editor's prose.

Do not paste a growing catalogue of every word the checker knows about. That
encourages synonym substitution and teaches the model to optimise for the
linter rather than for truth and clarity. Feed confirmed before/after examples
as demonstrations only when they express a recurring editorial preference.
