"""Positive/negative example tables for the rules added in the July 2026
expansion (field survey of humanizer / stop-slop / avoid-ai-writing /
no-ai-slop / slopless). Each rule lands with at least one text that must flag
and one that must not — the audit value of slopless's documentation-as-code
examples, as a plain stdlib test table.

Run: python3 -m unittest discover tests
"""
import unittest

from ai_tell_checker.checker import run, scan_hidden_unicode, has_concrete_evidence


def labels(text, quick=False):
    _, findings = run(text, quick=quick)
    return [f.label for f in findings]


def has_label(text, fragment, quick=False):
    return any(fragment in lab for lab in labels(text, quick=quick))


class TestHiddenUnicode(unittest.TestCase):
    def test_zero_width_space_flags(self):
        fs = scan_hidden_unicode("plain​text here")
        self.assertTrue(any("zero-width space" in f.label for f in fs))
        self.assertTrue(all(f.severity == "P0" for f in fs))

    def test_bidi_override_flags(self):
        fs = scan_hidden_unicode("normal ‮text‬ here")
        self.assertTrue(any("RLO" in f.label for f in fs))

    def test_leading_bom_exempt(self):
        self.assertEqual(scan_hidden_unicode("﻿Ordinary draft text."), [])

    def test_zwj_in_emoji_sequence_exempt(self):
        self.assertEqual(scan_hidden_unicode("family: \U0001F468‍\U0001F469"), [])

    def test_runs_on_raw_text_through_run(self):
        # even inside a code fence, hidden unicode is flagged
        self.assertTrue(has_label("```\ncode​here\n```\nprose.", "zero-width space"))


class TestEvidenceStrength(unittest.TestCase):
    """Show-don't-tell: claims ABOUT the strength of the evidence, suppressed
    when a number/citation shares the sentence (positive/negative/suppressed
    triad, mirroring the vague-attribution tests)."""

    def test_flags_bare(self):
        for text in ("On this the evidence is unusually consistent.",
                     "The research is clear: the effect is real.",
                     "Study after study has found the same thing.",
                     "It is well-established that sleep aids memory.",
                     "There is broad consensus that the trend is real.",
                     "A growing body of evidence supports the idea."):
            _, findings = run(text)
            hit = [f for f in findings if "evidence-strength" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_suppressed_by_citation(self):
        self.assertFalse(has_label(
            "The evidence is consistent across three trials (Smith 2020; Jones 2021).",
            "evidence-strength"))

    def test_suppressed_by_digit(self):
        self.assertFalse(has_label(
            "A 2024 meta-analysis of 47 studies found consistent effects across cohorts.",
            "evidence-strength"))

    def test_modifier_sense_not_flagged(self):
        # "well-established procedure" (no "that") is the adjective sense, fine
        self.assertFalse(has_label("This is a well-established procedure in the field.",
                                   "evidence-strength"))

    def test_robust_stays_tier1_only(self):
        # "robust" is deliberately not in the evidence-strength adjective list
        self.assertFalse(has_label("The evidence is robust.", "evidence-strength"))
        self.assertTrue(has_label("The evidence is robust.", "robust"))


class TestDissolve(unittest.TestCase):
    def test_abstract_object_p1(self):
        _, findings = run("This also dissolves a debate that otherwise runs in circles.")
        hit = [f for f in findings if "dissolves-the-puzzle" in f.label]
        self.assertTrue(hit and hit[0].severity == "P1")

    def test_bare_verb_p2(self):
        _, findings = run("A better model does not dissolve any of these failure modes.")
        hit = [f for f in findings if "over-used verb" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_abstract_does_not_also_fire_bare(self):
        # "dissolves a debate" is the P1 arm only — the bare P2 rule stays silent
        self.assertFalse(has_label("This dissolves the tension nicely.", "over-used verb"))

    def test_literal_dissolving_not_flagged(self):
        for text in ("The salt dissolved in water within seconds.",
                     "Sugar dissolves into the tea as you stir."):
            self.assertFalse(has_label(text, "dissolve"), text)


class TestHardens(unittest.TestCase):
    def test_metaphor_flags_p1(self):
        for text in ("This only hardens the divide between the two camps.",
                     "The habit hardens into dogma over time.",
                     "It hardens the consensus around a bad idea.",
                     "The disagreement hardened into a fixed orthodoxy.",
                     "The essay hardens a useful distinction into a rigid binary.",
                     "Over time this hardens their position."):
            _, findings = run(text)
            hit = [f for f in findings if "hardens" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_literal_and_security_not_flagged(self):
        for text in ("Steel hardens when quenched.",
                     "The concrete hardened overnight.",
                     "We need to harden the server against attacks.",
                     "System hardening is part of the checklist.",
                     "Harden the endpoint before deploy.",
                     "The lava hardens into rock.",
                     "Hardened steel resists wear."):
            self.assertFalse(has_label(text, "hardens"), text)


class TestAbstractionAsAgent(unittest.TestCase):
    def test_volitional_verb_flags_p1(self):
        for text in ("The two are different in kind, and the difference decides "
                     "what to do about each.",
                     "That distinction decides how to spend the money.",
                     "The gap decides who gets a place.",
                     "The framing dictates what the reader sees.",
                     "This basic difference determines what to do next.",
                     "The wording chooses the winner.",
                     "The comparison tells you which to fund.",
                     "The asymmetry insists on a different remedy.",
                     "That difference decided everything."):
            _, findings = run(text)
            hit = [f for f in findings if "abstraction as agent" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_human_and_causal_subjects_not_flagged(self):
        for text in ("The committee decides what to do about each.",
                     "The head teacher decides how to spend the money.",
                     "The jury decided the case in an hour.",
                     "The parents decide what to do about each child.",
                     "The market decides which firms survive.",
                     "The algorithm decides what to show first.",
                     "The court dictates the terms.",
                     # causal "determines" is legitimate outside the agentless frame
                     "Temperature determines the rate of reaction.",
                     "The difference determines the price.",
                     "The difference matters more than the total.",
                     "The gap between the two grew wider.",
                     "A difference of opinion is healthy."):
            self.assertFalse(has_label(text, "abstraction as agent"), text)


class TestForwardAnnouncement(unittest.TestCase):
    def test_announcements_flag_p2(self):
        for text in ("Three claims here, and they are worth keeping apart "
                     "because they stand on very different evidence.",
                     "Two things follow, and they run through everything below.",
                     "Three points here.",
                     "Several questions matter more than the rest.",
                     "There are three claims here worth separating.",
                     "The argument has three parts.",
                     "The case breaks into two halves.",
                     "These are worth distinguishing.",
                     "It is worth keeping them apart.",
                     "Let me take these in turn.",
                     "Two claims are in play.",
                     "Three lessons stand out.",
                     "Four points to make, briefly."):
            _, findings = run(text)
            hit = [f for f in findings if "forward-announcing" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_ordinary_numbered_statements_not_flagged(self):
        for text in ("Two people here disagreed.",
                     "The two things here are broken.",
                     "She made three points about funding in the meeting.",
                     "Three claims were rejected by the insurer.",
                     "Two reasons were given at the hearing: cost and time.",
                     "He kept the twins apart at lunch.",
                     "The argument has merit.",
                     "Several questions were submitted in advance.",
                     "It took four steps to install.",
                     "Keep the wires apart."):
            self.assertFalse(has_label(text, "forward-announcing"), text)

    def test_repetition_is_counted_in_detail(self):
        text = ("Three claims here. Two things follow. The argument has three "
                "parts. Let me take these in turn.")
        _, findings = run(text)
        hit = [f for f in findings if "forward-announcing" in f.label]
        self.assertTrue(hit)
        self.assertIn("×4", hit[0].detail)

    def test_single_use_reports_no_count(self):
        _, findings = run("Three claims here, and the first is the weakest.")
        hit = [f for f in findings if "forward-announcing" in f.label]
        self.assertTrue(hit)
        self.assertNotIn("×", hit[0].detail)


class TestSelfQualifyingHonest(unittest.TestCase):
    def test_flags_p1(self):
        for text in ("The honest caveat travels with it.",
                     "Section 13 is honest about that.",
                     "To be honest, the launch slipped.",
                     "In all honesty, nobody read it.",
                     "Honestly, we shipped nothing."):
            _, findings = run(text)
            hit = [f for f in findings if "announced candor" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_no_double_flag_with_faux_candor(self):
        # "the honest answer is …" is the faux-candor rule's job, not this one
        self.assertFalse(has_label("The honest answer is that we shipped late.",
                                   "announced candor"))
        self.assertTrue(has_label("The honest answer is that we shipped late.",
                                  "faux-candor"))

    def test_plain_honest_not_flagged(self):
        self.assertFalse(has_label("He gave an honest account of the meeting.",
                                   "announced candor"))


class TestTravelsWithIt(unittest.TestCase):
    def test_flags_p2(self):
        _, findings = run("The honest caveat travels with it.")
        hit = [f for f in findings if "travels with it" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_carries_and_comes(self):
        self.assertTrue(has_label("The risk carries with it a real cost.", "travels with it"))
        self.assertTrue(has_label("A caveat comes with it, as always.", "travels with it"))


class TestPrecisionNaming(unittest.TestCase):
    def test_flags_p1(self):
        for text in ("and it is worth being precise about the claim",
                     "which is why it is worth naming",
                     "It bears saying that the effect is small.",
                     "Let me be precise about the scope."):
            _, findings = run(text)
            hit = [f for f in findings if "meta-rhetorical precision/naming" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_is_the_point_p2(self):
        _, findings = run("The order is the point.")
        hit = [f for f in findings if "is the point" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_is_the_point_mid_sentence_not_flagged(self):
        self.assertFalse(has_label("That is the point of the whole exercise.",
                                   "is the point"))

    def test_let_me_be_clear_stays_throat_clearing(self):
        # "clear" is the throat-clearing rule's; only "precise" is the new arm
        self.assertFalse(has_label("Let me be clear about this.",
                                   "meta-rhetorical precision/naming"))
        self.assertTrue(has_label("Let me be clear about this.", "throat-clearing"))


class TestSweepingAbsolutes(unittest.TestCase):
    """Surfacing only (P2) — a prompt to the writer, never a hard fail."""

    def test_flags_universals_p2(self):
        for text in ("Every way AI use goes wrong was described by science that predates AI.",
                     "Nothing about AI required a new theory of the human."):
            _, findings = run(text)
            hit = [f for f in findings if "sweeping-absolute" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_discharged_by_citation(self):
        self.assertFalse(has_label(
            "As Smith 2020 showed, nothing about this is genuinely new.",
            "sweeping-absolute"))

    def test_discharged_by_evidence_marker(self):
        self.assertFalse(has_label(
            "Nothing about the effect ●●● survived replication.", "sweeping-absolute"))

    def test_discharged_by_enumerated_list(self):
        self.assertFalse(has_label(
            "Not one of speed, cost, or accuracy actually improved.",
            "sweeping-absolute"))

    def test_always_never_only_in_declarative(self):
        self.assertTrue(has_label("This never works in practice.", "sweeping-absolute"))
        self.assertFalse(has_label("Does it ever always work?", "sweeping-absolute"))


class TestRestsOn(unittest.TestCase):
    def test_flags_figurative_p2(self):
        for text in ("The evidence rests on a single paper.",
                     "Her argument rests on a study nobody replicated.",
                     "The whole case rests heavily on one witness.",
                     "The conclusion rests on the assumption that users read the docs.",
                     "The theory rested on shaky data.",
                     "It rests entirely on that premise."):
            _, findings = run(text)
            hit = [f for f in findings if "rests on" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_literal_support_not_flagged(self):
        for text in ("The book rests on the table.",
                     "The roof rests on four steel columns.",
                     "Her hand rested on the rail.",
                     "The bridge rests on stone piers."):
            self.assertFalse(has_label(text, "rests on"), text)


class TestMeets(unittest.TestCase):
    def test_encounter_metaphor_flags_p2(self):
        for text in ("Almost every child in the country meets running, jumping "
                     "and throwing at school.",
                     "She meets swimming, cycling and rowing in the same term.",
                     "Children first meet reading at four.",
                     "Most pupils meet algebra before they meet ambiguity, and it shows.",
                     "Every reader meets the idea for the first time here.",
                     "Pupils meet failure early, and learn from it.",
                     "The course is where students meet complexity at last."):
            _, findings = run(text)
            hit = [f for f in findings if "meets" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_ordinary_senses_not_flagged(self):
        for text in ("The proposal meets the criteria set out in the brief.",
                     "Supply meets rising demand in the second quarter.",
                     "The committee meets during term time.",
                     "The team meets Reading at home on Saturday.",
                     "She meets her supervisor on Thursday.",
                     "The design meets every requirement.",
                     "He meets everything with a joke.",
                     "It barely meets the deadline.",
                     "The club meets in the evening.",
                     "Two roads meet at the bridge.",
                     "Where art meets science, things get interesting."):
            self.assertFalse(has_label(text, "meets"), text)


class TestCarries(unittest.TestCase):
    def test_shows_reveals_sense_flags_p2(self):
        for text in ("So sport carries more than one lesson.",
                     "The episode carries a lesson about patience.",
                     "That sentence carries real significance.",
                     "The phrase carries echoes of an older argument.",
                     "The word carries an unfortunate connotation, at least here.",
                     "His story carried a moral.",
                     "The result carries several implications for policy.",
                     "Each example carries its own meaning."):
            _, findings = run(text)
            hit = [f for f in findings if "carries" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_literal_and_idiomatic_not_flagged(self):
        for text in ("She carries a bag of books.",
                     "The scrum-half carries the ball into contact.",
                     "The offence carries a penalty of two years.",
                     "The procedure carries a risk of infection.",
                     "We carried out the analysis last week.",
                     "He carried the day in the final vote.",
                     "The cable carries the signal to the amplifier.",
                     "Her opinion carries weight in the department.",
                     "The mosquito carries the parasite.",
                     "The label carries a warning.",
                     "He carries on regardless."):
            self.assertFalse(has_label(text, "carries"), text)

    def test_carries_with_it_stays_with_travels_rule(self):
        # "carries with it" is the travels-with-it tell, not this one — one flag, not two.
        labs = labels("That policy carries with it an obvious cost.")
        self.assertTrue(any("travels with it" in lab for lab in labs))
        self.assertFalse(any("shows/reveals" in lab for lab in labs))


class TestImputedIntent(unittest.TestCase):
    def test_flags_p2(self):
        for text in ("The users were nudged through a tool engineered to trigger them.",
                     "The app was designed to manipulate the user's attention.",
                     "It was built to hook people early."):
            _, findings = run(text)
            hit = [f for f in findings if "imputed-intent" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_suppressed_by_citation(self):
        self.assertFalse(has_label(
            "A tool engineered to trigger them, per Kahneman 2011.", "imputed-intent"))

    def test_suppressed_in_quotation(self):
        # long quoted spans are stripped by the escape hatch before scanning
        self.assertFalse(has_label(
            'The regulator wrote "a system engineered to exploit inattentive users".',
            "imputed-intent"))


class TestMechanicalAdditions(unittest.TestCase):
    def test_sycophancy(self):
        self.assertTrue(has_label("You're absolutely right about the schema.",
                                  "sycophantic"))

    def test_attribution_leak(self):
        self.assertTrue(has_label("Fixes bug.\nCo-Authored-By: Claude", "attribution leak"))
        self.assertTrue(has_label("Report 🤖 Generated with Claude Code", "attribution leak"))

    def test_plain_credit_not_flagged(self):
        self.assertFalse(has_label("Thanks to Claude for early feedback.", "attribution leak"))


class TestConcreteEvidenceSuppression(unittest.TestCase):
    def test_vague_attribution_flags_bare(self):
        self.assertTrue(has_label("Studies show the approach works well.",
                                  "vague attribution"))

    def test_suppressed_by_citation(self):
        self.assertFalse(has_label("Studies show the approach works (Smith, 2020).",
                                   "vague attribution"))

    def test_suppressed_by_digit(self):
        self.assertFalse(has_label("Studies show a 40 percent drop in errors.",
                                   "vague attribution"))

    def test_gap_filler_flags_bare(self):
        self.assertTrue(has_label("She maintains a low profile these days.",
                                  "speculative gap-filler"))

    def test_gap_filler_suppressed_by_url(self):
        self.assertFalse(has_label(
            "It is believed that the fund closed, per https://example.com/report.",
            "speculative gap-filler"))

    def test_helper(self):
        self.assertTrue(has_concrete_evidence("grew 40% year on year"))
        self.assertFalse(has_concrete_evidence("many people think so"))


class TestTier1Additions(unittest.TestCase):
    def test_load_bearing_metaphor_flags(self):
        self.assertTrue(has_label("That is a load-bearing assumption in the model.",
                                  "load-bearing"))

    def test_load_bearing_construction_exempt(self):
        self.assertFalse(has_label("We removed a load-bearing wall during the reno.",
                                   "load-bearing"))

    def test_load_bearing_unhyphenated_exempt(self):
        self.assertFalse(has_label("The load bearing analysis was rerun.", "load-bearing"))

    def test_new_tier1_words(self):
        for text, lab in [
            ("A beacon for the industry.", "beacon"),
            ("This was a watershed moment.", "watershed moment"),
            ("An ever-evolving field.", "ever-evolving"),
            ("A thought leader in fintech.", "thought leader"),
            ("The tower stands as a reminder.", "stands as"),
        ]:
            self.assertTrue(has_label(text, lab), f"expected {lab!r} for {text!r}")

    def test_tier2_additions_cluster(self):
        text = "We galvanize teams and illuminate the quintessential path."
        self.assertTrue(has_label(text, "galvanize"))

    def test_tier2_single_word_not_flagged(self):
        self.assertFalse(has_label("The ceremony will commence at noon.", "commence"))


class TestStructuralAdditions(unittest.TestCase):
    def test_throat_clearing(self):
        self.assertTrue(has_label("Here's the thing: we never shipped it.",
                                  "throat-clearing"))
        self.assertTrue(has_label("Make no mistake, this was deliberate.",
                                  "throat-clearing"))

    def test_throat_clearing_truth_variant(self):
        self.assertTrue(has_label("But here's the truth: async wins.", "throat-clearing"))

    def test_antithesis_isnt_just(self):
        self.assertTrue(has_label(
            "Async isn't just a nice-to-have anymore — it's a requirement.",
            "antithesis"))

    def test_isnt_just_without_reveal_not_flagged(self):
        self.assertFalse(has_label("It isn't just the rain that ruined the trip.",
                                   "antithesis"))

    def test_faux_candor_framing(self):
        for text in ("The honest answer is that we shipped late.",
                     "The quiet truth is nobody read it.",
                     "The quietest version is often the best.",
                     "The sharpest take is that it never worked."):
            self.assertTrue(has_label(text, "faux-candor"), text)

    def test_faux_candor_bare_words_not_flagged(self):
        for text in ("The room was quiet when I walked in.",
                     "She handed me a sharp knife.",
                     "He gave an honest answer to the board.",
                     "We kept the cleanest room on the floor.",
                     "There was a sharp rise in costs."):
            self.assertFalse(has_label(text, "faux-candor"), text)

    def test_faux_candor_clean_variant(self):
        self.assertTrue(has_label("The cleanest answer is we shipped nothing.",
                                  "faux-candor"))

    def test_stated_plainly(self):
        self.assertTrue(has_label("Stated plainly, the launch failed.",
                                  "stated plainly"))
        self.assertTrue(has_label("To put it plainly, nobody used it.",
                                  "stated plainly"))

    def test_substrate_cluster(self):
        # substrate + ecosystem = 2 tier-2 words -> cluster flags
        self.assertTrue(has_label("The substrate of this ecosystem is fragile.",
                                  "substrate"))

    def test_substrate_literal_single_use_not_flagged(self):
        # lone literal use, no second tier-2 word -> stays clean
        self.assertFalse(has_label("The chip was etched onto a silicon substrate.",
                                   "substrate"))

    def test_announcement_openers_flag_p1(self):
        for text in ("Here is the gap, and it is measurable.",
                     "So the position is this.",
                     "That last point is the opportunity.",
                     "The rule is the following:"):
            _, findings = run(text)
            p1 = [f for f in findings if f.severity == "P1"]
            self.assertTrue(p1, f"expected a P1 for {text!r}")

    def test_announcement_openers_negatives(self):
        for text in ("The first point is valid, but I disagree with the second.",
                     "Here is the report you asked for.",
                     "Is this the right file?",
                     "This idea is worth exploring further.",
                     "Here is the gap in the fence."):
            for frag in ("throat-clearing", "cataphoric", "announcement pointer"):
                self.assertFalse(has_label(text, frag), f"{frag} <- {text}")

    def test_emphasis_crutch(self):
        self.assertTrue(has_label("This matters. Full stop.", "emphasis crutch"))
        self.assertTrue(has_label("Ten years of work. Let that sink in.",
                                  "emphasis crutch"))

    def test_period_word_not_flagged(self):
        self.assertFalse(has_label("The Meiji period. It reshaped Japan.",
                                   "emphasis crutch"))
        self.assertFalse(has_label("It was a period of rapid change.", "emphasis crutch"))

    def test_colon_dramatic(self):
        self.assertTrue(has_label("The best part: it learns.", "colon-dramatic"))
        self.assertTrue(has_label("We tried it. The kicker: nobody noticed.",
                                  "colon-dramatic"))

    def test_ordinary_colon_not_flagged(self):
        self.assertFalse(has_label("Note: install the dependencies first.",
                                   "colon-dramatic"))

    def test_negative_listing_run(self):
        self.assertTrue(has_label("Not a tool. Not a platform. A movement.",
                                  "negative-listing"))

    def test_single_negative_not_flagged(self):
        self.assertFalse(has_label("Not a bad outcome, all things considered.",
                                   "negative-listing"))

    def test_tailing_negation_run(self):
        self.assertTrue(has_label("No guessing. No wasted motion. It just ships.",
                                  "tailing-negation"))

    def test_aphorism_formula(self):
        self.assertTrue(has_label("Trust is the currency of leadership.", "aphorism"))
        self.assertTrue(has_label("Feedback is the lifeblood of any team.", "aphorism"))

    def test_literal_currency_not_flagged(self):
        self.assertFalse(has_label("The euro is the currency in Spain and France.",
                                   "aphorism"))

    def test_emoji_heading(self):
        self.assertTrue(has_label("## 🚀 Launch plan\n\nBody text here.",
                                  "emoji in heading"))

    def test_plain_heading_not_flagged(self):
        self.assertFalse(has_label("## Launch plan\n\nBody text here.",
                                   "emoji in heading"))


class TestAbstractionStacking(unittest.TestCase):
    LLM = ("What remains after the concession is structural rather than "
           "capability-dependent, and it gets more important as the tool "
           "improves, not less.")

    def test_flags_stacked_sentence(self):
        self.assertTrue(has_label(self.LLM, "abstraction-stacking"))

    def test_human_rewrite_clean(self):
        human = ("After removing the transient ideas, the remaining ones are "
                 "structural, i.e. they don't depend on current capabilities and "
                 "they get more important as the tool improves, not less.")
        self.assertFalse(has_label(human, "abstraction-stacking"))

    def test_single_proxy_not_flagged(self):
        # each of these trips exactly one proxy — must stay clean
        for text in ("These effects are strongly context-dependent.",
                     "We built a data-driven, user-centric dashboard.",
                     "The platform is language-agnostic by design.",
                     "What matters is that we shipped on time.",
                     "She walked rather than drove to work."):
            self.assertFalse(has_label(text, "abstraction-stacking"), text)

    def test_severity_is_p2(self):
        _, findings = run(self.LLM)
        stack = [f for f in findings if "abstraction-stacking" in f.label]
        self.assertTrue(stack and all(f.severity == "P2" for f in stack))


class TestDiscoursePointers(unittest.TestCase):
    # all advisory (P2) — softer shapes with legitimate human uses
    POS = {
        "\"the X that matters\" pointer":
            "The version that matters teaches something steadier underneath it.",
        "forward-announcing the argument":
            "Two things follow, and they run through everything below.",
        "meta-navigation pointer":
            "Two things follow, and they run through everything below.",
        "concession framing":
            "Start with the honest concession, because the argument depends on it.",
        "\"where the X sits/lies\" pointer":
            "The last point is where the opportunity sits.",
        "abstract infinitive triad":
            ("The foundation is judgement: the ability to hold onto a goal, to "
             "tell whether the answer serves it, and to keep understanding it."),
    }

    def test_positives_flag(self):
        for frag, text in self.POS.items():
            self.assertTrue(has_label(text, frag), f"{frag!r} <- {text!r}")

    def test_all_advisory_p2(self):
        for text in self.POS.values():
            _, findings = run(text)
            new = [f for f in findings if f.category == "structural"
                   and f.label not in ("rule-of-three triad",)]
            self.assertTrue(new and all(f.severity == "P2" for f in new),
                            [f"{f.severity}:{f.label}" for f in new])

    def test_negatives_clean(self):
        for text in ("The first point is valid, but I disagree with the second.",
                     "Two things happened at the party yesterday.",
                     "She has the ability to focus for hours at a time.",
                     "The part that broke was the hinge.",
                     "Everything below the waterline had rusted through."):
            for frag in ("pointer", "concession", "infinitive triad"):
                self.assertFalse(has_label(text, frag), f"{frag} <- {text}")


class TestReverseCleft(unittest.TestCase):
    def test_flags_gerund_cleft_p1(self):
        para = ("A great deal of what is sold as AI skill will not last. "
                "Conceding that openly is what earns credibility for the part "
                "that does last.")
        _, findings = run(para)
        self.assertTrue(any("reverse cleft" in f.label and f.severity == "P1"
                            for f in findings))

    def test_being_honest_variant(self):
        self.assertTrue(has_label("Being honest is what matters in the end.",
                                  "reverse cleft"))

    def test_plain_clefts_not_flagged(self):
        for text in ("Working from home is what I prefer these days.",
                     "Running the tests is what caught the bug.",
                     "Nothing is what it seems.",
                     "That is what I meant earlier."):
            self.assertFalse(has_label(text, "reverse cleft"), text)

    def test_the_part_that_does_last(self):
        self.assertTrue(has_label(
            "The specification falls out of the part that does last.",
            "the X that matters"))


class TestArgumentMetaCommentary(unittest.TestCase):
    def test_concession_gerund_pointer_p1(self):
        text = ("A great deal of what is sold as AI skill will not last, and "
                "granting that is where the argument has to begin.")
        _, findings = run(text)
        self.assertTrue(any("concession-gerund pointer" in f.label and f.severity == "P1"
                            for f in findings))
        # also trips the (advisory) argument-structure pointer
        self.assertTrue(has_label(text, "where the X sits/lies"))

    def test_faux_candor_reversed(self):
        self.assertTrue(has_label(
            "But the direction is the cleanest answer I have to that question.",
            "faux-candor"))

    def test_faux_candor_reversed_not_flagged_bare(self):
        self.assertFalse(has_label("She gave the cleanest answer on the exam.",
                                   "faux-candor"))

    def test_worth_naming_as(self):
        self.assertTrue(has_label(
            "It is worth naming as a real question rather than glossing it.",
            "worth naming as"))

    def test_worth_doing_not_flagged(self):
        self.assertFalse(has_label("It's worth doing properly and worth reading twice.",
                                   "worth naming as"))

    def test_concession_negatives(self):
        for text in ("I'm conceding that point to you.",
                     "The team is granting access to the new users.",
                     "That is where the bus stops each morning."):
            for frag in ("concession-gerund", "where the X sits/lies"):
                self.assertFalse(has_label(text, frag), f"{frag} <- {text}")


class TestMetaNarrationAndAbstraction(unittest.TestCase):
    def test_meta_rhetorical_p1(self):
        for text in ("Saying so plainly earns the credibility to defend the durable claims.",
                     "Conceding this openly buys you the standing to argue the rest."):
            _, findings = run(text)
            self.assertTrue(any("meta-rhetorical" in f.label and f.severity == "P1"
                                for f in findings), text)

    def test_meta_rhetorical_negatives(self):
        for text in ("Years of work earned her the authority to speak on it.",
                     "Admitting a mistake builds trust with the team.",
                     "Saying sorry earns you nothing at all."):
            self.assertFalse(has_label(text, "meta-rhetorical"), text)

    def test_unanchored_value_and_shape_of(self):
        text = "The lasting value comes from the shape of the task, not the model."
        self.assertTrue(has_label(text, "unanchored abstract-value subject"))
        self.assertTrue(has_label(text, "the shape of"))

    def test_anchored_value_not_flagged(self):
        self.assertFalse(has_label("The value of the house comes from its location.",
                                   "unanchored abstract-value subject"))

    def test_reshaped_not_flagged(self):
        self.assertFalse(has_label("We reshaped the task to fit the deadline.",
                                   "the shape of"))


class TestCommaAndOveruse(unittest.TestCase):
    def test_flags_pathological(self):
        essay = ("The plan was solid, and the team believed in it. We shipped "
                 "early, and users noticed. Support was ready, and docs were "
                 "live. Metrics climbed, and morale followed. Nobody panicked, "
                 "and the launch held.")
        self.assertTrue(has_label(essay, "comma-\"and\" overuse"))

    def test_occasional_use_clean(self):
        text = ("The plan was solid and the team shipped it. Users noticed the "
                "speed. Support stayed quiet. One customer wrote in, and we "
                "fixed it the same day. Everyone moved on.")
        self.assertFalse(has_label(text, "comma-\"and\" overuse"))


class TestSoftVerbOveruse(unittest.TestCase):
    def test_overuse_flags_p2(self):
        text = ("The validated tests of AI literacy point the same way: 60% to 65% "
                "of the questions cover how the technology works. Almost none of that "
                "content touches the behaviours that decide whether AI use helps or "
                "harms. Everything points to the same conclusion.")
        _, findings = run(text)
        soft = [f for f in findings if "indicate/address metaphor" in f.label]
        self.assertTrue(soft and soft[0].severity == "P2")

    def test_single_use_clean(self):
        self.assertFalse(has_label(
            "The data point to a clear trend this quarter. Everything else looked normal.",
            "indicate/address metaphor"))

    def test_two_uses_still_clean(self):
        self.assertFalse(has_label(
            "These results point to a gap. The review touches on it briefly.",
            "indicate/address metaphor"))


class TestSubstrateAndConcession(unittest.TestCase):
    def test_concession_framing(self):
        self.assertTrue(has_label(
            "Start with the honest concession, because it matters.", "concession framing"))

    def test_concede_cluster(self):
        # concede + another tier-2 word in one paragraph
        self.assertTrue(has_label(
            "I concede the ecosystem argument entirely.", "concede/concession"))

    def test_concede_single_use_clean(self):
        self.assertFalse(has_label("She refused to concede the match.",
                                   "concede/concession"))

    def test_binding_constraint_cluster(self):
        # binding constraint + another tier-2 word (crucial) in one paragraph
        self.assertTrue(has_label(
            "The binding constraint is a crucial factor here.", "binding constraint"))

    def test_binding_constraint_single_use_clean(self):
        # lone technical use, no second tier-2 word -> passes
        self.assertFalse(has_label(
            "In the model, the wage floor is the binding constraint.",
            "binding constraint"))


class TestEmDashGating(unittest.TestCase):
    BASE = "Here are some ordinary filler words to pad the draft out. " * 3

    def test_closed_emdash_p1(self):
        text = self.BASE + "It works—mostly—and the team—wisely—shipped it."
        _, findings = run(text)
        self.assertTrue(any("closed" in f.label and f.severity == "P1" for f in findings))

    def test_spaced_emdash_only_p2(self):
        text = self.BASE + "It works — mostly — and the team — wisely — shipped it."
        _, findings = run(text)
        self.assertFalse(any("closed" in f.label for f in findings))
        self.assertTrue(any("em-dash over-use (total)" in f.label and f.severity == "P2"
                            for f in findings))

    def test_few_emdashes_pass(self):
        text = ("word " * 999) + "one em-dash — spaced."
        _, findings = run(text)
        self.assertFalse(any("em-dash" in f.label for f in findings))


class TestAnaphora(unittest.TestCase):
    def test_triple_repeat_flags(self):
        text = ("Momentum builds slowly over months. Momentum compounds when you show up. "
                "Momentum dies the week you stop.")
        self.assertTrue(has_label(text, "anaphora"))

    def test_stopword_openers_exempt(self):
        text = "The cat sat down. The dog ran off. The bird flew away."
        self.assertFalse(has_label(text, "anaphora"))

    def test_two_repeats_exempt(self):
        text = "Momentum builds slowly here. Momentum compounds quickly. Then it stops."
        self.assertFalse(has_label(text, "anaphora"))


class TestRegressions(unittest.TestCase):
    def test_existing_tier1_still_flags(self):
        self.assertTrue(has_label("We delve into the details.", "delve"))

    def test_title_case_heading_flags(self):
        self.assertTrue(has_label("## Reclaim Your Focus Time\n\nBody text.",
                                  "title-case heading"))

    def test_sentence_case_heading_not_flagged(self):
        # regression: global re.I used to make [A-Z] match lowercase, flagging
        # every 3+-word heading regardless of case
        self.assertFalse(has_label("## Why async wins for teams\n\nBody text.",
                                   "title-case heading"))

    def test_escape_hatch_still_strips_quotes(self):
        quoted = 'The report said "we leverage robust seamless synergy every day" verbatim.'
        self.assertFalse(has_label(quoted, "leverage"))

    def test_clean_text_passes(self):
        _, findings = run("The build failed twice on Tuesday. Sam fixed the flaky "
                          "test and wrote up what broke.")
        self.assertEqual([f for f in findings if f.severity in ("P0", "P1")], [])


if __name__ == "__main__":
    unittest.main()
