# Maintenance notes

Standing items to revisit. This ruleset detects a moving target: model output
changes with every release, and a rule calibrated against 2024 output can be
wrong by 2026 in either direction. Each entry below records what we believe,
what evidence we have, and what would change our mind.

Add the date and the evidence when you act on one. Don't delete an entry —
close it with a note, so the next person can see what was already tried.

---

## 1. The em-dash rule needs a review (opened 2026-08-04)

**Status:** left in place, deliberately, on weak evidence. Revisit.

`checker.run` gates at P1 on more than 1.0 *closed* em-dashes (word—word) per
1,000 words, with the total rate warning at 2×. Two pieces of evidence now sit
against the strong form of that rule:

- The Economist's July 2026 study (1.2m words) finds raw em-dash rate is no
  longer a general AI tell. Of ChatGPT-5.6, Claude Sonnet 5, Gemini 3.5 Flash
  and Grok 4.5, **only Claude** now exceeds human writers; ChatGPT uses markedly
  fewer than any other writer they measured. The habit was trained out between
  updates.
- Measured here on ~1,100 words of that study's own human, edited prose:
  **7.2 closed em-dashes per 1,000 words**, seven times our cap. Only one of its
  eight dashes ("Ha—great question!") is a quoted bot; the other seven are the
  publication's own. Unspaced em-dashes are ordinary British newspaper style.

**Why it was left alone anyway.** That sample is confounded — the article is
partly *about* em-dashes and shows them off — and one text is not grounds to
move a gate that catches real Claude output today.

**What would settle it,** roughly in order of how much it would tell us:

1. A second and third human corpus in the author's actual genre, measured with
   `metrics()["emdash_closed_per1k"]`. If edited British prose routinely sits
   above 1.0/1k, the cap is simply wrong and should move to roughly the 90th
   percentile of that corpus.
2. A re-measurement after the next Claude release. This rule is now
   substantially a *Claude* detector; if Claude's rate falls the way ChatGPT's
   did, the P1 severity is no longer justified and it should drop to P2
   alongside the other advisory shapes.
3. Whether the *closed vs spaced* distinction still separates human from model
   output at all. That distinction is the rule's whole remaining claim, and it
   has never been measured here directly — only assumed from slopless's audit.

**Cheapest interim fix for a real user:** set `profile.emdash_per1k_max` from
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

- A word models have *stopped using* (delve, tapestry) loses recall but stays
  near-zero-false-positive. **Keep it.** When it does appear it is still a tell,
  and it costs nothing to leave in.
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

The right fix is not better constants; it is a `voice_calibration.Profile` built
from the author's own corpus, which can range-check every one of these metrics.
If those numbers ever move to P1, they need a real human corpus behind them
first — several texts, in the genre being checked.
