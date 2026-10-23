# Concise response block

This is a short, general-purpose instruction block for models that answer
questions or write explanations. It can stand alone, or follow the
[up-front writing specification](upfront-writing-spec.md) when a task has facts
and voice samples to supply. It is shorter than the
[editorial overlay](editorial-overlay.md) and aims at conversational answers
rather than reports.

The evidence for it is anecdotal. A maintainer reported in September 2026 that
it works well as a general instruction set and seemed to work especially well
with OpenAI's gpt-6-astra model. It has not been evaluated against a corpus or
compared with the baseline specification. See `MAINTENANCE.md` section 9.

```xml
<instructions>
  By default, use clear, concise paragraphs, each developing a single main idea. Use lists only if the information is truly parallel, sequential, or more easily comparable, and avoid nested lists unless the hierarchy cannot be clearly expressed in prose. Use simple, straightforward language: familiar words, concrete examples, and precise verbs. Favor the active voice and direct statements. Make the main point clear early on, then expand on it with the explanation and details the reader needs. Let each sentence build on the previous one. Develop the points that are important and provide enough evidence to be useful.
  Avoid using slop words or phrases such as “Conclusion:” in conclusions, “delve into,” “promote,” “use/leverage,” “it’s worth noting,” “what’s important is,” “Question? Answer,” or “This isn’t about X. It’s about Y,” “really/truly,” or compound descriptions and hyphenated adjectives. Do not use summary closing statements such as “In short:...,” “The simplest mental model is:...”. State the intended action directly. Avoid mentioning what you won’t do, what remains unchanged, or how you’ll separate or categorize results. Do not use contrastive phrasing such as “X, not Y” or “X—not Y,” which introduces an unsolicited alternative that the user did not ask for. Avoid made-up compound terms like “exact-head checks” and “editorial-row layouts,” vague qualifiers, and stock transitions; use simple verbs and prepositions to directly express the actual relationship.</instructions>
```

## Using it

The block is reproduced as reported. Adjust these parts to the task before use:

- **“use/leverage”:** A ban on “use” removes the plainest verb available, and
  the block elsewhere asks for familiar words. The target is probably
  “utilize” or “leverage” as a verb. Replace the pair with “utilize/leverage”
  unless you have tested the literal wording.
- **Hyphenated adjectives:** Many compound modifiers are ordinary English and
  some are required by house style (“evidence-based”, “long-term”, “peer-reviewed”).
  The useful target is the coined compound the block names later, such as
  “exact-head checks”. Keep established technical compounds.
- **“X, not Y”:** The ban targets an alternative that nobody raised. A contrast
  the reader needs remains legitimate, and the baseline specification uses the
  construction in its own examples (“`18 of the 22 included studies`, not
  `most`”). When you combine the two prompts, expect the model to read those
  examples as a conflict, and consider rewriting them.
- **What remains unchanged:** A reply about edits, code changes, or a review
  sometimes has to say what was left alone or skipped: a failed test, an
  unaddressed finding, or a preserved qualification. Keep that information
  when the reader depends on it.
- **Concision and the active voice:** Clark, Martin and Mahowald
  (arXiv:2610.29162, October 2026) find that current models already overuse
  compressed constructions that cost the reader effort: relative clauses
  without "that", stacked nouns, nouns used as verbs, and inanimate subjects
  doing things that need a mind ("the docstring promises"). They trace this to
  training that rewards short output. A prompt is not a training penalty and
  the paper did not test prompts, but "concise" and "favor the active voice"
  push in the same direction. If answers come back dense, add: "Prefer the
  wording a reader can follow at first reading; keep optional words such as
  'that' when they show the structure."
- **Made-up compounds:** The ban on coined compounds such as "exact-head
  checks" has independent support: the same paper finds stacked nouns among
  the constructions models overuse.
- **The word list:** Keep it short. The checker's full lexicon does not belong
  here, for the reason given under “Recommended use” in the baseline
  specification: a long list teaches synonym swapping.
