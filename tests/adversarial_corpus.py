# -*- coding: utf-8 -*-
"""Adversarial corpus for the Wikipedia "Signs of AI writing" batch.

Kept in the repository because the DISCIPLINE is the point, not the fixtures.
Every entry was written BEFORE the rule it tests, so a rule could not be made
to pass by narrowing its test. The negatives are drawn from the registers that
produced the false positives recorded in MAINTENANCE.md section 7: British
academic, legal, policy, technical documentation and ordinary journalism.

Two entries are marked WITHDRAWN or CORRECTED. Those records are deliberately
not deleted — they are why the ruleset does not contain a rule, or why it
contains a different one than the first attempt.

The executable assertions live in tests/test_new_rules.py; this file is the
statement of intent that produced them. Use it as the template when adding
rules: write the negatives first, in the register the tool is actually used on.
"""

CANDIDATES = {
 "markup.gemini": dict(
   pos=["The population grew sharply[cite: 1] over the decade.",
        "[cite_start]The figure comes from the 2021 census.",
        "See the note [span_1](start_span) for detail.",
        "The rate fell [span_12](end_span) in the same period."],
   neg=["Please cite: the census, the ONS bulletin, and the local return.",
        "The span of the bridge is 41 metres.",
        "Use `[cite]` as the shortcode in the template.",
        "The <span> element carries the class."]),
 # CORRECTED 2026-08-28 after review: the original fixtures were wrong about
 # the world, not merely about the rule. 【1】 is ordinary Japanese lenticular
 # punctuation; the DeepSeek export form uses tortoise-shell brackets with a
 # dagger and a line range. The old positives are kept as negatives.
 "markup.deepseek": dict(
   pos=["The claim was repeated〖85†L261-269〗.",
        "Two sources agree〖12†L4〗on the date."],
   neg=["The result【1】was replicated twice.",
        "設定画面で【1】を選ぶと、詳細設定が開きます。",
        "The Japanese title 【教育】 appears on the cover.",
        "The bracket 【 is a lenticular bracket used in CJK typesetting."]),
 "markup.fence": dict(
   pos=[":::writing\nThe draft begins here."],
   neg=["Use ::: for a fenced div in Pandoc.", "The C++ scope operator is ::."]),
 "copulative": dict(
   pos=["The panel functions as a court of appeal in all but name.",
        "The trust operates as a single employer across the region."],
   neg=["The valve functions as designed under load.",
        "The relay operates as a fail-safe when power is lost.",
        "The school operates as a charitable trust and files accounts accordingly."]),
 "significance": dict(
   pos=["The reforms set the stage for a decade of change.",
        "It was a key turning point for the sector.",
        "She left an indelible mark on the profession.",
        "The Act cemented its place in the constitutional settlement."],
   neg=["The 1944 Act was a turning point for secondary education.",
        "The stage for the inquiry was set by the earlier review.",
        "Concrete was set in place before the frost.",
        "The mark on the sample was indelible under UV light."]),
 "promo.vocab": dict(
 # WITHDRAWN 2026-08-28: "renowned" and "groundbreaking" are ordinary
 # journalistic adjectives, and two tier-2 words in one paragraph is a P1.
 # "The renowned architect's groundbreaking design replaced a derelict bus
 # depot with 48 council homes" is good journalism. Only the fixed phrases
 # survive, and they are cluster-gated.
   pos=["The report offered valuable insights across a diverse array of settings."],
   neg=["The renowned physicist joined the panel in 1998.",
        "The trial was described as groundbreaking by its authors.",
        "The renowned architect's groundbreaking design replaced a derelict "
        "bus depot with 48 council homes.",
        "A diverse array of schools took part in the pilot."]),
 "promo.nature": dict(
   pos=["The region is celebrated for its natural beauty and must-see coastline."],
   neg=["Natural beauty is a contested category in landscape aesthetics.",
        "The Area of Outstanding Natural Beauty covers 38 square miles."]),
 "insights": dict(
   # SHIPPED CLUSTER-GATED, so a single use is deliberately not flagged; the
   # harness records that as an expected non-fire rather than a miss. Rationale:
   # "The insights were valuable enough to change the design" is ordinary, and
   # the last batch taught that a lone ordinary word must not fail a gate.
   pos_cluster_only=["The interviews offered valuable insights into teacher workload."],
   pos=["The renowned study offered valuable insights and a diverse array of them."],
   neg=["The insights were valuable enough to change the design.",
        "Her insight into the mechanism was the paper's contribution."]),
 "additionally": dict(
   pos=["Additionally, the sample was small.", "Additionally, funding was withdrawn."],
   neg=["The costs were additionally borne by the trust.",
        "Funding was additionally constrained by the settlement."]),
 "vague.sources": dict(
   pos=["Several sources confirm the figure.", "Several publications reported the change."],
   neg=["Several sources were consulted, listed in Annex B (ONS 2024; DfE 2025).",
        "The report draws on several sources of administrative data."]),
 # Both fixtures are padded past INLINE_BOLD_MIN_WORDS (150), which is a
 # documented floor: a rate on a short passage is noise. The negative is the
 # shape this ruleset endorses — a bold lead-in labelling each block.
 "format.bold": dict(
   pos=[("The **review** looked at **forty** trials and found the **effect** was "
         "**small** but **real**, which **matters** because the **policy** rests "
         "on it. The **sample** was **broad** and the **method** was "
         "**pre-registered**, so the **result** is **credible**. " * 3)
        + ("Filler sentence to carry the word count without adding emphasis. " * 12)],
   neg=[("**Domain knowledge** is the foundation, because it sets a limit on "
         "everything else. Working-memory constraints disappear for knowledge "
         "already held in long-term memory, and that released capacity is what "
         "allows a person to evaluate an answer rather than merely follow it. "
         "\n\n**Dispositions** govern how a person uses the tool, and they are "
         "the hardest of the three to teach. Calibrated reliance means trust "
         "proportioned to where the tool is actually reliable. Agency means "
         "directing the tool rather than following it, and abstention means "
         "declining to use it when using it would cost the learning. "
         "\n\n**Verification** is the last of the three, and the one most "
         "often assumed rather than taught in any of the frameworks we read.")]),
 "format.heading": dict(
   pos=["## Section\n\n#### Skipped a level\n\nText."],
   neg=["## Section\n\n### Sub\n\n#### Sub-sub\n\nText.",
        "# Title\n\n## One\n\n## Two\n\nText."]),
}
