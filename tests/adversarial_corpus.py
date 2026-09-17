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


# Graphite "AI tells" batch (graphite.io/five-percent/research/ai-tells,
# September 2026). Written by a separate agent BEFORE the rules, from a
# description of each construction only. The four withdrawn candidates are kept
# so the next survey does not try them again. Ratios are the study's figures
# against pre-2022 human web articles; see MAINTENANCE.md section 10.
GRAPHITE_CANDIDATES = {
 # Shipped at P2. Gemini 3.1 Pro 'is not just a _ it is' 153x; GPT-6 Astra 'not simply' 157x.
 # The contracted form is the existing P1 antithesis, so pos[3] is caught there, not here.
 "negated.definition": dict(
   pos=[
        'This is not just a productivity app, it is a complete workflow transformation.',
        'The redesign is not simply a facelift; it is a reinvention of how users interact with their data.',
        'Our platform is not merely a marketplace. It is an ecosystem built for creators.',
        "This isn't just a discount — it's a statement about what your brand values.",
        'The update is not just a bug fix, it is a rethink of the entire onboarding experience.',
   ],
   neg=[
        'The test is not simply whether the defendant foresaw the harm; it is whether a reasonable person in his position would have foreseen it.',
        'Section 3 is not merely a definitional provision; it operates to exclude entire categories of claimant from the scheme.',
        'The distinction is not simply lexical; it tracks a substantive difference in the underlying causal mechanism.',
        'The shortfall is not simply a funding problem; departmental data show it is a distribution problem across regions.',
        'The cache is not just a performance optimisation; disabling it changes the consistency guarantees the API provides.',
        "The minister's claim is not simply misleading, it is contradicted by the department's own published figures.",
        "The appellant's submission is not merely unattractive; it is inconsistent with the statutory language in section 12(3).",
        "As one legal theorist put it, the rule is 'not simply a habit of obedience, it is a practice accepted as a standard.'",
        'This flag is not just a boolean toggle; setting it to false disables three downstream validation checks, so treat it with caution.',
        'Critics have not been merely dismissive of the argument; they have consistently misread its scope, conflating validity with soundness.',
   ]),
 # WITHDRAWN 2026-09-17: Claude Opus 5 'rather than merely' 160x, but all ten
 # negatives share the syntax of the positives. Only the aspiration of the verbs differs.
 "rather.than.merely": dict(
   pos=[
        'Our onboarding flow helps new users thrive rather than merely survive their first week.',
        'The tool empowers teams to lead rather than simply follow the market.',
        'This approach lets brands create meaning, rather than merely chase clicks.',
        'The new curriculum aims to inspire curiosity rather than simply test recall.',
        'We want customers to feel understood rather than merely served.',
   ],
   neg=[
        'The court must ask whether the claimant relied on the representation rather than merely noted it in passing.',
        'The duty is to disclose material facts rather than simply respond to the questions asked.',
        'The scheduler should back off exponentially rather than simply retrying immediately, to avoid overwhelming the upstream service.',
        "The paper treats colonial archives as contested sites of memory rather than merely repositories of fact, following Trouillot's account of silencing.",
        'Local authorities are required to assess need rather than simply apply a fixed formula, under regulation 7 of the 2015 order.',
        'The report examines why turnout fell rather than simply restating the final vote share.',
        'Validate input at the boundary rather than merely trusting the client, since requests may originate outside the app.',
        'The tribunal found that the employer had merely delayed the process rather than actively obstructed it, and dismissed the claim on that basis.',
        'Some historians read the treaty as a truce rather than merely a ceasefire, given its provision for future negotiation.',
        'The migration renames the column rather than simply dropping it, to preserve backward compatibility for existing queries.',
   ]),
 # Shipped at P2, restricted to 'feel'. Claude Opus 5 'less like a _ and more like' 105x.
 # pos[1], pos[3] and pos[4] ('is less like') are deliberately silent: every negative
 # that shares that shape is a legitimate characterisation of a mechanism.
 "feels.less.like": dict(
   pos=[
        'Using the dashboard feels less like filling in a spreadsheet and more like having a conversation with your data.',
        'The new interface is less like a filing cabinet and more like a living notebook.',
        'Onboarding here feels less like a chore and more like a warm welcome.',
        'Managing the fleet is less like herding cats and more like conducting an orchestra.',
        'The support experience is less like calling a helpdesk and more like texting a friend.',
   ],
   neg=[
        "The manuscript's marginalia suggest a reader engaging less like a passive recipient and more like an active interlocutor, a distinction Genette's theory of paratext helps to explain.",
        'On the facts found, the arrangement operated less like a genuine partnership and more like a disguised employment relationship, which is determinative under section 44.',
        'The scheme functions less like insurance and more like a tax, a distinction a select committee raised in its report.',
        'At high concurrency the lock behaves less like a mutex and more like a queue, which callers should account for when tuning timeout values.',
        'By the third reading, the bill looked less like a reform and more like a retreat, according to backbenchers on both sides of the House.',
        'Structurally, the sonnet behaves less like a single argument and more like two arguments in dialogue, an effect reinforced by the volta.',
        'In practice, the remedy operates less like specific performance and more like a mandatory injunction, and the courts have treated it accordingly.',
        'Under load, the connection pool degrades less like a hard limit and more like a soft throttle, so latency rises before requests are refused.',
        'Reviewers noted that the eligibility criteria functioned less like a gateway and more like a lottery, given the volume of comparably ranked applications.',
        'In this regime the material behaves less like a solid and more like a viscous fluid, consistent with the rheological data set out in Table 3.',
   ]),
 # Shipped at P2, bare pronoun subject only, evidence-suppressed.
 # GPT-6 Astra 'matters because' 357x; Claude Opus 5 132x. pos[2] ('matters more than')
 # is deliberately silent; negatives 6 and 7 are indistinguishable from it.
 "importance.flag": dict(
   pos=[
        'This matters because it changes how every team member spends their morning.',
        "Here's why this matters: attention is the new currency.",
        'Consistency matters more than intensity when building a habit.',
        'Why does this matter? Because your customers are already comparing you to the best.',
        'It matters because, in a crowded market, trust is the only differentiator left.',
   ],
   neg=[
        'This matters because the limitation period runs from the date of knowledge, not the date of the breach, under section 14A.',
        'This matters because the 2021 regulations altered the threshold for mandatory reporting from £10,000 to £25,000.',
        'The distinction matters because it determines whether the obligation is one of result or one of conduct, a point Zimmermann develops at length.',
        'This setting matters because it determines whether retries are idempotent, and misconfiguring it can cause duplicate writes.',
        'The delay matters because it pushed the vote past the statutory deadline set out in the 2011 Act.',
        'Timing matters more than motive for the purposes of section 239, since the provision is concerned with the effect of the transaction, not the intention behind it.',
        'Sequencing matters more than volume when disbursing emergency funding, the auditors concluded in their review.',
        'Here is why this matters for the argument: without premise two, the conclusion in section 4 no longer follows.',
        'Order matters here because migrations are applied sequentially, and reversing two of them will corrupt the schema.',
        "'This matters because people died,' the coroner said, opening the inquest.",
   ]),
 # WITHDRAWN 2026-09-17: 'without sacrificing/losing/compromising' is 2.6-22x,
 # and technical and legal prose states real tradeoffs with exactly this frame.
 "tradeoff.denial": dict(
   pos=[
        'The redesign delivers speed without sacrificing quality.',
        'You can scale your team without compromising culture.',
        "It's built to boost performance without losing the authenticity your brand is known for.",
        'We increased throughput without sacrificing flexibility.',
        'The new plan lets you grow revenue without compromising on security.',
   ],
   neg=[
        'The compiler inlines these calls without sacrificing type safety, because the checks are performed before inlining occurs.',
        'The amendment narrows the exemption without compromising the underlying protection for whistleblowers, since the reporting duty in section 2 remains unaffected.',
        "Kelsen's account attempts to explain legal validity without sacrificing the normativity of law, a project several critics regard as unsuccessful.",
        'The protocol achieves consensus without sacrificing partition tolerance, at the cost of availability during a network split, per the CAP theorem.',
        'Officials insisted the cuts could be made without compromising frontline services, a claim the union disputed within hours.',
        'The judge held that the clause could be severed without undermining the commercial purpose of the agreement, applying the test set out in an earlier authority.',
        'Enabling compression reduces bandwidth without materially increasing CPU load on modern hardware, though older devices may see a measurable cost.',
        'The reform sought to expand access without diluting academic standards, though the empirical evidence for this claim remains contested.',
        'The pilot demonstrated that waiting times could be reduced without additional beds, provided discharge planning began on admission.',
        'The revised formula redistributes funding without reducing the floor guaranteed to rural authorities, according to the published impact assessment.',
   ]),
 # WITHDRAWN 2026-09-17: 'another dimension' 117x and 'together these' 95x (GPT-6
 # Astra), but 'Together, these findings' and 'Looking ahead, the next chapter' are how
 # academic prose signposts.
 "stock.transitions": dict(
   pos=[
        'Another dimension of this shift is how teams collaborate across time zones.',
        'Looking ahead, brands will need to rethink their entire content strategy.',
        "What comes next is anyone's guess, but the momentum is undeniable.",
        'Together, these changes add up to a completely new way of working.',
        'Another dimension to consider: how this affects your bottom line.',
   ],
   neg=[
        'Another dimension to the debate concerns the standard of proof required at the second stage, which the Court of Appeal left open in an earlier case.',
        'Looking ahead to the 2027 spending review, departments have been asked to model three funding scenarios rather than one.',
        'What comes next, procedurally, is a case management conference listed for directions under CPR Part 3.',
        'Together, these three flags determine the retry policy: maximum attempts, backoff base, and jitter.',
        'Another dimension of the problem, largely unaddressed in the literature, is how translation choices affect the reception of these terms in comparative law.',
        "Looking ahead to next month's hearing, both sides have indicated they will call expert witnesses on causation.",
        'What comes next depends on whether the devolved administrations agree to the common framework by the autumn deadline.',
        'Together, these two provisions create an anomaly: a claimant may satisfy section 4 while failing section 5, with no mechanism to reconcile the two.',
        'Another dimension to the outage was a cascading failure in the retry queue, which amplified load on the already-degraded database.',
        'Looking ahead, the next chapter turns from doctrinal analysis to the empirical evidence gathered in Part III.',
   ]),
 # WITHDRAWN 2026-09-17: Gemini 3.1 Pro 32x. Every negative states the
 # consequence that justifies the intensifier; no deterministic guard tells them apart.
 "absolutely.essential": dict(
   pos=[
        'Getting this right is absolutely essential for long-term growth.',
        'Feedback is absolutely crucial to building a product people love.',
        "It's absolutely vital that your brand shows up consistently.",
        "Speed is absolutely critical in today's fast-moving market.",
        'Trust is absolutely essential — without it, nothing else works.',
   ],
   neg=[
        'Compliance with the notice period is absolutely essential; failure to comply renders the subsequent dismissal automatically unfair under section 98A.',
        'It is absolutely critical that the migration script runs with the database in read-only mode, or data loss will result.',
        'Early intervention is absolutely vital in cases of suspected neglect, and local safeguarding boards are required to act within 24 hours.',
        'Access to the primary sources was absolutely essential to this study, since the printed editions omit several key annotations.',
        "'Getting the ventilators here was absolutely critical,' the hospital director said, 'because we had run out by Tuesday.'",
        'Strict compliance with the formalities in section 2 of the relevant Act is absolutely essential; equity cannot rescue a document that fails to meet them.',
        'Calibration before each use is absolutely critical, since drift of more than 0.5% will invalidate the recorded readings.',
        'The impact assessment concluded that transitional funding was absolutely vital to prevent service collapse in the first two years.',
        'Maintaining sterile conditions is absolutely essential in this protocol, as contamination at step 3 will invalidate the entire culture.',
        'It is absolutely critical to distinguish between a condition and a warranty here, because only breach of the former entitles the innocent party to terminate.',
   ]),
}
