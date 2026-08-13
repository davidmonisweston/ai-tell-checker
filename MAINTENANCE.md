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
