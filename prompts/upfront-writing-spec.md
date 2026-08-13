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

Substance and structure
- Lead with the conclusion, decision, or useful fact—not an announcement that
  you are about to discuss it.
- Give each paragraph one job. Order paragraphs by the reader's questions, not
  by a generic introduction/body/conclusion template.
- Name the actor when agency matters. Prefer concrete subjects and active verbs,
  while retaining passive voice where the actor is unknown or irrelevant.
- State contrasts directly. Do not manufacture “not X but Y” antitheses merely
  to add rhetorical force.
- Use headings and lists only when they expose real structure. Do not turn every
  paragraph into a labelled section or every trio of points into a rule of three.

Style
- Match these voice samples: [paste representative human passages or describe
  the house style]. Preserve their level of formality, regional spelling, and
  punctuation conventions.
- Prefer the shortest wording that retains the intended meaning and useful
  nuance. Use technical terms when they are the accurate terms.
- Avoid canned transitions, throat-clearing, self-congratulation, and commentary
  about how clear, honest, nuanced, robust, or important the writing is. Show
  the evidence or distinction instead.
- Do not substitute vague abstractions for the people, institutions, objects,
  or mechanisms involved.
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
2. Remove repetition, generic scene-setting, announced conclusions, and claims
   of evidential strength that the evidence itself does not support.
3. Replace ambiguous pronouns and agentless abstractions where they obstruct the
   meaning.
4. Check that no edit has changed the requested claim, degree of certainty, or
   scope.
5. Read for cadence, but revise only when the prose is genuinely awkward.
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
