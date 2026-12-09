# The evidence behind the rules

The published research the ruleset draws on, and what each study changed. `MAINTENANCE.md` has the figures and the open questions.

## The Economist study (July 2026)

["How to spot AI writing"](https://www.economist.com/culture/2026/07/30/how-to-spot-ai-writing)
compared 55,940 sentences and 1.2m words of *The Economist*'s own prose against
ChatGPT-5.6, Claude Sonnet 5, Gemini 3.5 Flash and Grok 4.5 rewriting the same
articles, with CNN/NYT/Washington Post journalism and 1950–2022 bestseller
fiction as further human controls. It is the largest human-baselined comparison
this ruleset draws on, and it supplies:

- **Sentence-length variation, punctuation scarcity, long-word and Latinate
  density** — the four register signals listed above. Thresholds were first
  set against ~1,100 words of the study's own human prose (CV 0.61, 20% short
  sentences, 48.9 commas/1k, 11.6 parens/1k, 16.4% long words, 3.1% Latinate),
  and recalibrated in October 2026 on 2,203 human articles from Graphite's
  corpus (below). All four are advisory, and an author profile should override
  them with the author's own corpus values. The study's comma finding no
  longer holds for current models, which use more commas than people do.
- **A vocabulary refresh** — the study finds LLMs have largely dropped "delve"
  and "tapestry" (those Tier-1 gates stay as historical revision prompts, but
  they are now low-recall) in favour of ordinary polysyllables offered in
  quantity: "significant", "increasingly", "consequences", plus rare words and
  scientific lingo. Rather than chase the moving word list, the register rates
  above measure the habit itself.
- **An em-dash recalibration** — raw em-dash rate is no longer a general AI
  tell. In July 2026 only Claude exceeded human writers, while ChatGPT used
  markedly fewer dashes; the study's own human prose scores 7.2 closed
  em-dashes/1k, because unspaced dashes are ordinary British newspaper style.
  This linter then made dash frequency P2 only. Claude Opus 5.5 (September
  2026) dropped the habit too, so since October 2026 the advisory runs only
  when a profile sets a cap.
- **Confirmation** of the antithesis ("not X but Y"), "not only… but also" and
  rule-of-three rules. Usefully, the study's rule-of-three chart puts *The
  Economist itself* second-highest of all corpora measured — which is why that
  rule is density-gated here rather than flagged on sight.

## Current-model research (October 2026)

The October 2026 update rests on newer evidence than the July surveys, and on
a measurement rather than a list. `MAINTENANCE.md` sections 11 and 12 have
the figures.

- **[Graphite, "AI Tells: Opus 5.5 Update"](https://graphite.io/five-percent/research/ai-tells-opus-5-5-update)**
  (1 October 2026) compares 9,974 pre-2022 human web articles with articles on
  the same topics by ten models, including Claude Opus 5.5, GPT-6 Astra and
  Gemini 3.1 Pro, and publishes the corpus. Running this checker over it showed
  that current models now use fewer em-dashes and more commas than human
  writers, and are more lexically diverse; that four rules fired more on human
  articles than on any current model; and that the default gate fails human
  articles about as often as current GPT and Claude ones. The em-dash advisory
  left the defaults, three rules were demoted, the register thresholds were
  recalibrated, and the importance-flag, "is more than a X" and "adds another
  layer" shapes were added.
- **[Clark, Martin and Mahowald, "Why is AI-generated language so hard to understand?"](https://arxiv.org/abs/2610.29162)**
  (October 2026) finds nine current models overuse constructions that slow
  readers down: inanimate subjects doing what needs a mind, rare word pairings,
  relative clauses without "that", nouns as verbs and noun stacks. None became
  a rule, since each is also ordinary English somewhere; they shape the
  writing specification and appear as calibration metrics.
- **[Waterloo News, "What is Claudish?"](https://uwaterloo.ca/news/media/q-and-experts-what-claudish)**
  (September 2026) documents coding-agent jargon; "gated on" is flagged in the
  technical-agent profile.
- **[Thelwall and Kousha](https://arxiv.org/abs/2604.07565)**,
  **[Juzek, Ming and Hernandez (LREC 2026)](https://aclanthology.org/2026.lrec-1.484/)**,
  **[Shan, Lee and Hao (EMNLP 2026)](https://arxiv.org/abs/2608.27855)** and
  **[Abdulhai et al.](https://arxiv.org/abs/2603.18161)** supplied, in turn,
  the "moreover" demotion, the method behind `ai_tell_checker.mine`, the
  evaluator's split between model-generated and model-edited drafts, and the
  stance check in the revision workflow.
