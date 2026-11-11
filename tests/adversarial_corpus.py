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


# October 2026 batch. Sources: Graphite "AI Tells: Opus 5.5 Update" (1 October
# 2026), Clark, Martin & Mahowald, arXiv:2610.29162 (21 October 2026), and the
# "Claudish" vocabulary described by Waterloo News (8 September 2026). Written
# BEFORE any rule, in the registers this tool is used on. Graphite ratios are
# against pre-2022 human web articles; model-to-model ratios are not evidence
# of a prose defect and were not used. See MAINTENANCE.md section 12.
OCTOBER_2026_CANDIDATES = {
 # Shipped at P2. Opus 5.5 'is more than a _ it' 98x. The clause after the
 # comparison must restate the subject as a noun phrase, the comparison noun
 # must not be a quantity, and a number or citation in the sentence suppresses
 # it, so a measured comparison or a sourced legal recharacterisation is silent.
 "more.than.a": dict(
   pos=["Mentoring is more than a perk, it is a retention strategy.",
        "The festival is more than a weekend of music; it is a celebration of the town.",
        "This is more than a tool — it's a new way of working.",
        "A garden is more than a hobby. It is a quiet act of hope."],
   neg=["The house is more than a mile from the station; it is reached by one bus route.",
        "The penalty is more than a formality; it is a criminal sanction under section 3 of the 1998 Act.",
        "The delay was more than a week; it ran to eleven working days.",
        "The building is more than a century old, and it shows.",
        "The award is more than a token, though it falls short of full compensation.",
        "The call takes more than a second, so it is moved to a worker thread."]),
 # Shipped as a widening of the existing P2 importance flag. Opus 5.5
 # 'why _ matters' 92x. Only a headline or sentence-initial "Why X matters"
 # that is not a question, and "here's why X matters".
 "why.x.matters": dict(
   pos=["## Why governance matters\n\nBoards set budgets.",
        "Why sleep matters for teenagers.",
        "Here's why the deadline matters: the grant lapses.",
        "Here is why consistency matters."],
   neg=["The committee asked why the delay mattered.",
        "It is unclear why timing matters to the outcome in this cohort.",
        "Why does the order matter? Migrations apply in sequence.",
        "The witness explained why the timing mattered to her.",
        "Why timing matters is the subject of Part III, which draws on 2019 to 2023 data."]),
 # Shipped at P2. Opus 5.5 'adds another layer' 27x. Only the abstract
 # objects fire; a literal, security or regulatory layer is left alone.
 "another.layer": dict(
   pos=["The twist adds another layer of complexity to the story.",
        "Local folklore adds another layer of meaning to the walk.",
        "This adds another layer of nuance."],
   neg=["The contractor adds another layer of insulation to the loft.",
        "Defence in depth adds another layer of protection between the internet and the database.",
        "Each coat adds another layer of varnish.",
        "The regulation adds another layer of reporting for small firms."]),
 # WITHDRAWN 2026-10-23: Opus 5.5 'can help you' 8x, 'is especially helpful'
 # 12x, 'makes it easier' 6x. The negative below is plain-English public
 # service guidance, which is what the tool should encourage.
 "helpfulness": dict(
   pos=["This app can help you stay on track. It makes it easier to plan, "
        "and it is especially helpful for busy families."],
   neg=["The calculator can help you estimate your bill. Filing early makes it "
        "easier to correct mistakes. This is especially helpful if you are "
        "self-employed."]),
 # WITHDRAWN from tier 2 on 2026-10-23: Opus 5.5 'dependable' 23x, 'steady'
 # 11x, 'thoughtful' 9x, 'meaningful' 8x. Two tier-2 words in a paragraph is a
 # P1, and "meaningful vote" and "steady state" are terms of art. "meaningful"
 # and "dependable" went into tier-3 density instead, which no single use trips.
 "evaluative.adjectives": dict(
   pos=["The service is dependable, thoughtful and meaningful."],
   neg=["The Commons was promised a meaningful vote on the deal.",
        "The reactor reached a steady state after forty minutes.",
        "A dependable bus service matters more to rural voters than a new road."]),
 # WITHDRAWN 2026-10-23: Graphite's superlative figures ('perhaps the most',
 # 'the most powerful', 'one of the best') compare Opus 5.5 with GPT-6 Astra,
 # not with human writing. Against human articles in the same corpus 'perhaps
 # the most' is about 8x, but academic prose uses it freely (neg[0]).
 "superlatives": dict(
   pos=["It is perhaps the most powerful tool on the market."],
   neg=["Perhaps the most important finding is that attendance fell in both arms.",
        "It is one of the best-preserved Roman villas in Britain."]),
 # WITHDRAWN 2026-10-23 (Clark et al.: inanimate subjects with animate verbs,
 # all nine frontier models above the human rate). Every ingestive or biting
 # verb is also a British idiom with an abstract subject.
 "animate.verb.physical": dict(
   pos=["The whole conversation is eating its own tail.",
        "This asymmetry bites in the puzzle patterns."],
   neg=["Inflation eats into real wages.",
        "The tax bites at 100,000 pounds.",
        "The restriction bites only on new claims.",
        "Rent swallows a third of take-home pay.",
        "The cap starts to bite in the second year.",
        "The handler swallows the exception and logs it."]),
 # WITHDRAWN 2026-10-23 for the technical-agent profile. Human developer prose
 # gives software minds as a matter of course.
 "code.subject.mental.verb": dict(
   pos=["The docstring promises they are skipped.",
        "The parser wants a list here.",
        "The fallback hopes the cache is warm."],
   neg=["The compiler knows the type at this point.",
        "The linter thinks the import is unused.",
        "The function expects two arguments.",
        "The scheduler decides which job runs next.",
        "The API promises at-least-once delivery.",
        "The handler refuses connections once the pool is full."]),
 # Shipped at P2 in the technical-agent profile only ("Claudish"). The
 # compound "X-gated" arm was withdrawn before implementation: voltage-gated
 # and ligand-gated channels, clock gating and gated imaging are terms of art.
 "gated.on": dict(
   pos=["Deployment is gated on CI.",
        "Merging is gated on two approvals.",
        "The release stays gated on the security review."],
   neg=["Voltage-gated sodium channels open on depolarisation.",
        "The estate is a gated community.",
        "The car park is gated at night.",
        "Access is gated behind single sign-on.",
        "The clock is gated off when the core is idle."]),
 # WITHDRAWN 2026-10-23: "byte-identical" is the precise term for two files
 # that match exactly.
 "byte.identical": dict(
   pos=["The fix keeps the output byte-identical."],
   neg=["The rebuilt archive is byte-identical to the release tarball."]),
}


# Found 2026-10-23 by running the default ruleset over the Graphite parallel
# corpus (MAINTENANCE.md section 12): the sentence-echo rule fired on a third
# of clean human articles, against under 7% of model articles, largely because
# a repeated proper name looks like a repeated sentence frame. Negatives
# written before the guard; the positive is the rule's original example.
ECHO_PROPER_NAMES = dict(
  pos=["A shopping cart is an object in the system. A chat room is an object "
       "in the system."],
  neg=["The Addiction Medicine Dual Diagnosis Clinic opened in 2019. Patients "
       "at the Addiction Medicine Dual Diagnosis Clinic wait about two weeks.",
       "Keto Low Carb Flatbread takes ten minutes. This Keto Low Carb "
       "Flatbread also keeps for a week in the fridge.",
       "The Department for Work and Pensions published the figures on Monday. "
       "The Department for Work and Pensions said the series would be revised."])


# Graphite phrases withdrawn as stand-alone rules on 2026-09-17 and reinstated
# on 2026-10-23 as tier-3 phrases, which fire only on a repeat (2+) or a
# cluster of three distinct phrases. A single use, the case the withdrawal
# protected, stays silent.
TIER3_REINSTATED = dict(
  pos=["Looking ahead, brands must adapt. Looking ahead, teams must too.",
       "We coach rather than simply train. What comes next is growth. "
       "Looking ahead, we scale."],
  neg=["Looking ahead, the next chapter turns from doctrinal analysis to the "
       "empirical evidence gathered in Part III.",
       "The migration renames the column rather than simply dropping it.",
       "What comes next depends on whether the administrations agree."])


# Written 2026-11-04, before the rules, from a blind ruling exercise: one
# editor ruled 82 sentences Tell / Fine / Unsure without seeing the checker
# (MAINTENANCE.md section 13). Positives restate the shapes ruled Tell;
# negatives restate the shapes ruled Fine, plus the register traps a regex for
# each shape would plausibly hit. All sentences are synthetic.
RULING_SET_2026_11 = {
 # Physical objects given speech or memory. Text-bearing objects may record or
 # state; showing verbs are conventional for evidence and stay silent.
 "object.speaks": dict(
   pos=["The soil remembers every army that crossed this valley.",
        "The bones tell a story of hard labour and poor diet.",
        "Over the last century the ground has talked back.",
        "The hills say otherwise.",
        "These stones whisper of a forgotten kingdom."],
   neg=["The pottery shows that the villages traded with the coast.",
        "The inscription records a victory over the Moabites.",
        "The rock layers record a long dry period.",
        "The Rolling Stones say they will tour again next year.",
        "Pilgrims avoided the land said to be cursed.",
        "The stones remembered as the oldest in the circle were moved in 1920.",
        "If these walls could talk, they would tell of three centuries of trade.",
        "Survivors told the inquiry that the walls had cracked.",
        "The bones were found beneath the chapel floor."]),
 # A second clause that repeats the first clause's subject as "it". Dummy
 # "it" (weather, time, extraposition, cleft) and clauses whose first subject
 # is a person are the negatives.
 "and.it": dict(
   pos=["Beneath the floor there is a stone slab, and it is enormous.",
        "The theory is influential, and it has critics.",
        "The report was published in May, and it frames the rest of the debate.",
        "The city was burned, and it did not recover."],
   neg=["The trust surveyed 40 schools, and most reported staff shortages.",
        "The bill was delayed, and it is unclear whether it will return.",
        "The review was thorough, and it is likely that the board will accept it.",
        "Ministers delayed the vote, and it was not until March that the bill passed.",
        "The meeting overran, and it took a further hour to agree the minutes.",
        "The roads were closed, and it was raining heavily.",
        "We wrote to the council, and it replied within a week.",
        "She sent the manuscript to the press, and it accepted the book in a month.",
        "The ledger, the seal and it were all lost in the fire."]),
 # Ideas given rivalry or a shared physical space. "Agree", "share an
 # assumption", "frame" and "competing" as an adjective are ordinary.
 "ideas.compete": dict(
   pos=["Two theories compete to explain the decline.",
        "Several answers compete, and most scholars now combine them.",
        "Rival explanations vie for attention in the literature.",
        "The tradition and the critical reading share a place in modern accounts."],
   neg=["Scholars favour one of two competing theories.",
        "The idea frames the rest of the report.",
        "The two accounts agree on the date of the fire.",
        "Both theories share an assumption about rational choice.",
        "Theories of how firms compete remain contested.",
        "The models compete on price and range."]),
 # A correction split into short sentences. The same contrast joined in one
 # sentence, or with a semicolon, was ruled Fine.
 "split.reversal": dict(
   pos=["It is easy to read the letter as a confession. It is not. It is a petition.",
        "Many assume the decline began in the 1980s. It did not. It began a decade earlier.",
        "This is not a funding problem. It is a leadership problem.",
        "He was not a soldier. He was a clerk.",
        "Was it a revolt? Not exactly. It was a strike."],
   neg=["The scheme was not cheap, but it was quick.",
        "Critics called the ruling radical. It was not; it applied a principle "
        "the court had used since 1932.",
        "He was not a soldier, and he was never paid as one.",
        "The ruling was not unanimous. The vote was five to two.",
        "It is not clear whether the bill will return. It may be reintroduced "
        "in the autumn.",
        "She did not reply. She had already left for Leeds.",
        "Did it work? Not really. The pilot ended after a term."]),
 # Tier-1 stock words: one in a sentence was ruled Fine in 43 of 50 cases, so
 # a single word is advisory; three or more in one sentence fail the gate.
 # Two was ruled fine ("boasts a thriving arts scene"), so the gate is three.
 "tier1.stack": dict(
   pos=["Nestled among rolling hills, the retreat boasts a vibrant range of experiences.",
        "This comprehensive guide serves as a beacon for new teachers."],
   neg=["She attended the local comprehensive before going to Durham.",
        "The results were robust to changes in the sample and the controls.",
        "The review was comprehensive. The bridge design was robust.",
        "The hotel boasts an indoor pool, a spa and a restaurant with views over the bay.",
        "The town boasts a thriving arts scene and a rich culinary heritage."]),
}


# Written 2026-11-11, before the rules, from a comparison with the declauding
# skill's register (v0.13.0, MIT licence; MAINTENANCE.md section 14). The
# negatives come first and are in the registers this tool is used on: British
# policy and charity prose, ordinary email between colleagues, and technical
# documentation. The "agent.*" entries run under --profile technical-agent and
# the "docs.*" entry under --profile technical-docs; the rest are default rules.
# WITHDRAWN entries keep the sentence that stopped them.
DECLAUDING_2026_11 = {
 # Repairs a defect: "\b" after "!" cannot match before a space, so the rule
 # only ever fired on "Great question!The…". The rule's meaning is unchanged.
 "chatbot.exclaim": dict(
   pos=["Great question! The scheduler retries three times.",
        "Certainly! Here is the revised paragraph.",
        "Thanks for the draft. Great question! The answer is in annex B."],
   neg=["She said “Great question!” and moved on.",
        "It was certainly the right call for the trust.",
        "Certainly, the board will want to see the figures first.",
        "The panel discussed what makes a great question in an interview."]),
 # A chatbot's closing offer to do more. The object has to be generic ("any
 # of these", "this", "further"): an offer about a named thing is ordinary
 # email between colleagues.
 "chatbot.offer": dict(
   pos=["Would you like me to expand on any of these points?",
        "Let me know if you'd like me to elaborate on this.",
        "Want me to give more examples?",
        "Should I continue?",
        "Do you want me to break this down further?",
        "I hope that is useful. Would you like me to go into more detail?"],
   neg=["Would you like me to send the board papers before Tuesday?",
        "Let me know if you'd like to meet on Tuesday.",
        "Let me know if you'd like me to continue as treasurer next year.",
        "Would you like me to expand the pilot to the Leeds schools?",
        "Would you like me to expand on the budget section before the meeting?",
        "Should I continue to copy the finance team into these updates?",
        "Do you want me to book the room for Thursday?",
        "The trustees asked whether we would like them to continue the grant."]),
 # WITHDRAWN before implementation: "Here is an overview of" opens ordinary
 # briefing notes.
 "chatbot.overview": dict(
   pos=["Here is an overview of the key considerations."],
   neg=["Here is an overview of the programme for new trustees, with dates."]),
 # Flat-certainty adverbs (technical-agent profile). Silent when the sentence
 # carries a number or a reference, and on instructions to write plainly.
 "agent.flat_certainty": dict(
   pos=["The retry is provably safe.",
        "The flag was quietly dropped in the refactor.",
        "The handler plainly cannot reach this branch."],
   neg=["The retry is provably safe; the proof is in section 4 of the design note.",
        "Write error messages plainly, without jargon.",
        "State the limitation plainly in the README.",
        "The service fails silently when the cache is cold.",
        "The cache is deliberately small.",
        "The proposal was rejected outright by the maintainers."]),
 # Court vocabulary for program behaviour (technical-agent profile).
 # "refuses" is left out: "connection refused" is the protocol's own word.
 "agent.juridical": dict(
   pos=["That is the carve-out the header check honours.",
        "The linter's verdict is final.",
        "A caller without standing gets an empty list back.",
        "The ruling here is that empty strings are invalid."],
   neg=["The server refuses connections on port 22.",
        "Ruling out the cache took an afternoon.",
        "The client honours the Retry-After header.",
        "The account has standing orders for rent and utilities.",
        "The job has been standing idle since Monday."]),
 # Compressed claims about checking (technical-agent profile). Silent when a
 # number sits beside them. "byte-identical" stays unflagged (section 12).
 "agent.verification": dict(
   pos=["The rewrite is mutation-checked.",
        "I re-derived the threshold.",
        "The bug is root-caused.",
        "Both paths were hand-verified."],
   neg=["I re-measured the latency after the fix: p95 fell from 420 ms to 180 ms.",
        "We re-checked the figures against the published accounts for 2024.",
        "The output is byte-identical to the previous release.",
        "The results were cross-checked against the ONS series."]),
 # A thing named by what was not done to it (technical-agent profile).
 "agent.privative": dict(
   pos=["Three of the paths are unguarded.",
        "The hook is unwired.",
        "Two ungated endpoints remain."],
   neg=["The hook is not registered in settings.json.",
        "The race detector reports guarded and unguarded reads separately.",
        "The unguarded-read warning comes from the race detector."]),
 # Documentation that describes the change rather than the thing (technical-
 # docs profile only: a pull-request description should describe the change).
 "docs.diff_anchored": dict(
   pos=["We now use a queue instead of polling.",
        "The previous implementation stored sessions in memory.",
        "The parser has been updated to accept tabs.",
        "This flag was added to fix the Windows path bug."],
   neg=["Sessions are stored in Redis and expire after 24 hours.",
        "Update the parser to accept tabs by setting allow_tabs.",
        "The previous section explains how to install the package.",
        "The old town hall now houses the county archive.",
        "Add the flag to handle Windows paths."]),
 # Headings that withhold or grade. Statement headings and plain question
 # headings are good practice in reports and stay silent.
 "heading.coy": dict(
   pos=["## What the cache is actually for",
        "## The real problem",
        "## Why it really failed",
        "## The actual question"],
   neg=["## What we found",
        "## How to apply",
        "## Why the pilot ended early",
        "## Real-terms funding per pupil",
        "## Actual and budgeted spend, 2024-25",
        "## What the evidence shows",
        "## Is the scheme actually working?",
        "Funding is actually lower than in 2010, in real terms."]),
 # A bold list label that the item then repeats.
 "list.label_restates": dict(
   pos=["- **Speed:** The speed is better.\n- **Cost:** Costs are lower.",
        "* **Attendance**: attendance rose by two points.",
        # Added after the first run: the declauding register's own specimen
        # (entry 29) has no bold, so the rule was widened to a plain label.
        "- Performance: Performance has been enhanced through optimised algorithms."],
   neg=["- **Cost:** £4,200 a year.\n- **Duration:** two terms.",
        "- **Eligibility:** schools with more than 30% of pupils on free school meals.",
        "- **Note:** notebooks are provided on the day.",
        # Added after the first run over README.md, where the rule matched by
        # backtracking the label "Tiered" to "Tier".
        "- **Tiered vocabulary (P1/P2):** Tier-1 words are flagged on sight.",
        "- Cost: \u00a34,200 a year.",
        "- Monday: Monday's session runs from 9am to noon.",
        # Added after a run over ai-tell-reference.md: a glossary definition.
        "- **Colon into a triple:** a colon opening onto three or more items."]),
 # RULED A POSITIVE after the first run: "- Venue: the venue is step-free and
 # has a hearing loop." was written as a negative, fired, and on rereading is
 # the shape itself ("- Venue: step-free, with a hearing loop"). Kept here so
 # the decision is visible; it is advisory (P2).
 "list.label_restates.reruled": dict(
   pos=["- Venue: the venue is step-free and has a hearing loop."], neg=[]),
 # One construction used twice in a document. High-base-rate shapes (", which"
 # clauses, participle tails, ", and it") are excluded from the count.
 "reuse": dict(
   # Corrected after the first run: the "turns out" rule reads only a
   # sentence-initial use, so the original second use ("The next morning,
   # turns out…") was not a second match of that rule.
   pos=["Turns out the cache was cold. We restarted it. Turns out the queue "
        "was full as well."],
   neg=["The council published the plan, which runs to 80 pages. It also "
        "published the budget, which was approved in March.",
        "Turns out the cache was cold. The queue was also full."]),
}
