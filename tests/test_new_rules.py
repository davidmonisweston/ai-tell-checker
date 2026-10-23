"""Positive/negative example tables for the rules added in the July 2026
expansion (field survey of humanizer / stop-slop / avoid-ai-writing /
no-ai-slop / slopless). Each rule lands with at least one text that must flag
and one that must not — the audit value of slopless's documentation-as-code
examples, as a plain stdlib test table.

Run: python3 -m unittest discover tests
"""
import unittest

from ai_tell_checker.checker import (
    EMDASH_PER1K_DEFAULT_MAX,
    has_concrete_evidence,
    run,
    scan_hidden_unicode,
    strip_escaped,
)
from ai_tell_checker.profiles import Profile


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


class TestVagueEvidenceSynthesis(unittest.TestCase):
    def test_flags_unnamed_shared_finding(self):
        for text in (
            "Three studies, at three ages, point the same way.",
            "Several trials point in the same direction.",
            "Four analyses point the same way (Smith 2020; Jones 2021).",
        ):
            _, findings = run(text)
            hit = [f for f in findings if "vague evidence synthesis" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_named_finding_is_clean(self):
        for text in (
            "Three studies found lower recall after tool use.",
            "Three studies point in the same direction: recall fell after tool use.",
            "Several trials point the same way, with lower scores in every age group.",
        ):
            self.assertFalse(has_label(text, "vague evidence synthesis"), text)

    def test_literal_direction_is_clean(self):
        self.assertFalse(has_label(
            "The arrows in three papers point the same way.",
            "vague evidence synthesis",
        ))


class TestReviewScopeAndInterpretation(unittest.TestCase):
    def test_bare_quantifier_after_bounded_count_is_p1(self):
        text = ("The review reports that only two studies compared the designs, "
                "and that most fail to report results by grade.")
        hit = next(f for f in run(text)[1]
                   if f.label.startswith("ambiguous research quantifier"))
        self.assertEqual(hit.severity, "P1")

    def test_explicit_quantifier_population_is_clean(self):
        for text in (
            "Two of the 22 studies compared the designs, and most of the 22 did not report results by grade.",
            "Only two studies compared the designs, and most studies reported results by grade.",
        ):
            self.assertFalse(has_label(text, "ambiguous research quantifier"), text)

    def test_unbounded_anywhere_claim_is_p1(self):
        hit = next(f for f in run("Only two studies anywhere compared the designs.")[1]
                   if f.label.startswith("unbounded research scope"))
        self.assertEqual(hit.severity, "P1")

    def test_bounded_search_or_geography_is_clean(self):
        for text in (
            "The review found only two eligible studies.",
            "Only two studies anywhere in Wales compared the designs.",
        ):
            self.assertFalse(has_label(text, "unbounded research scope"), text)

    def test_reader_directions_are_advisory(self):
        for text in (
            "Read it for absences rather than for prevalence.",
            "Read that way it is unusually useful.",
            "Read the review as a map of the field.",
        ):
            hit = next(f for f in run(text)[1]
                       if f.label.startswith("reader-directed evidence interpretation"))
            self.assertEqual(hit.severity, "P2", text)

    def test_ordinary_read_instruction_is_clean(self):
        self.assertFalse(has_label(
            "Read it for class before Friday.",
            "reader-directed evidence interpretation",
        ))

    def test_repetitive_author_attribution_is_advisory(self):
        text = "Its authors say so, and say the estimate should be treated cautiously."
        hit = next(f for f in run(text)[1]
                   if f.label.startswith("repetitive vague attribution"))
        self.assertEqual(hit.severity, "P2")

    def test_direct_author_attribution_is_clean(self):
        self.assertFalse(has_label(
            "The authors say that the estimate should be treated cautiously.",
            "repetitive vague attribution",
        ))

    def test_unclear_count_and_internal_reference_are_advisory(self):
        text = "The search arrived at the same count of the evidence we have been describing."
        findings = run(text)[1]
        for fragment in ("unclear evidence comparison", "vague internal evidence reference"):
            hit = next(f for f in findings if f.label.startswith(fragment))
            self.assertEqual(hit.severity, "P2")

    def test_explicit_count_and_noun_are_clean(self):
        text = "The separate search also found two comparative studies."
        self.assertFalse(has_label(text, "unclear evidence comparison"))
        self.assertFalse(has_label(text, "vague internal evidence reference"))


class TestReviewLimitContradictions(unittest.TestCase):
    def test_quality_conclusion_after_no_appraisal_is_p1(self):
        for text in (
            "The review did not assess study quality. Overall, it demonstrates how little good evidence exists.",
            "It appraises no study's quality. Thus, the field has weak evidence.",
        ):
            hit = next(f for f in run(text)[1]
                       if f.label == "quality conclusion despite no quality appraisal")
            self.assertEqual(hit.severity, "P1", text)

    def test_correct_quality_limitation_is_clean(self):
        for text in (
            "The review did not assess study quality, so it cannot support conclusions about evidential strength.",
            "The review did not assess study quality. Overall, it cannot tell us how much good evidence exists.",
        ):
            self.assertFalse(has_label(text, "quality conclusion despite"), text)

    def test_representative_conclusion_after_selective_inclusion_is_p1(self):
        for text in (
            "The review excluded studies reporting only benefits. It therefore provides a balanced estimate of effects.",
            "Its inclusion criteria required negative effects. The review shows the prevalence of harm.",
        ):
            hit = next(f for f in run(text)[1]
                       if f.label.startswith("representative conclusion from"))
            self.assertEqual(hit.severity, "P1", text)

    def test_correct_prevalence_limitation_is_clean(self):
        for text in (
            "The review excluded studies reporting only benefits, so it cannot estimate the prevalence of harm.",
            "The review excluded studies reporting only benefits. It is not a balanced estimate of effects.",
        ):
            self.assertFalse(has_label(text, "representative conclusion from"), text)


class TestMetaRhetoricalNonReliance(unittest.TestCase):
    def test_stance_coda_is_p1(self):
        for text in (
            "The account is contested, and I would rather say so than lean on it.",
            "The claim is uncertain, I'd rather acknowledge that than rely on it.",
            "The explanation is disputed, and I would rather concede this than depend on it.",
        ):
            hit = next(f for f in run(text)[1]
                       if f.label == "meta-rhetorical non-reliance coda")
            self.assertEqual(hit.severity, "P1", text)

    def test_substantive_or_reported_preference_is_clean(self):
        for text in (
            "The account remains contested, so this analysis does not rely on it.",
            "I would rather rely on the measured outcome than on the forecast.",
            "She would rather say so than lean on it.",
        ):
            self.assertFalse(has_label(text, "meta-rhetorical non-reliance"), text)


class TestVagueInternalCrossReference(unittest.TestCase):
    def test_content_free_reference_is_p2(self):
        for text in (
            "The system behaved as this section describes.",
            "The result followed precisely as the chapter explains.",
        ):
            hit = next(f for f in run(text)[1]
                       if f.label.startswith("vague internal cross-reference"))
            self.assertEqual(hit.severity, "P2", text)

    def test_specific_destination_or_content_is_clean(self):
        for text in (
            "The result follows the sampling procedure described in section 4.",
            "The result is consistent with the account that Section 4 explains.",
            "The system behaved as this section describes the process.",
        ):
            self.assertFalse(has_label(text, "vague internal cross-reference"), text)

    def test_full_self_confirming_cluster_is_p1(self):
        text = ("Germane load was lower in both conditions, which reads as the "
                "mechanism working exactly as this section describes.")
        hit = next(f for f in run(text)[1]
                   if f.label.startswith("self-confirming mechanism coda"))
        self.assertEqual(hit.severity, "P1")

    def test_cluster_requires_all_components(self):
        for text in (
            "The result reads as the proposed mechanism working.",
            "The valve is working exactly as this section describes.",
            "The result supports the mechanism described in section 4.",
        ):
            self.assertFalse(has_label(text, "self-confirming mechanism coda"), text)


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

    def test_worth_being_honest_is_announced_candor(self):
        self.assertTrue(has_label(
            "Worth being honest about this risk.",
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

    def test_qualification_as_point_coda_is_p1(self):
        for text in ("The verdict is hedged, and the hedge is the point.",
                     "The conclusion was cautious. Hedging was the point."):
            _, findings = run(text)
            hit = [f for f in findings if "qualification-as-point" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_qualification_coda_has_one_owner(self):
        _, findings = run("The verdict is hedged, and the hedge is the point.")
        self.assertTrue(any("qualification-as-point" in f.label for f in findings))
        self.assertFalse(any(f.label == '"is the point" pointer' for f in findings))

    def test_literal_hedge_uses_are_clean(self):
        for text in ("The hedge is the point at which the paths divide.",
                     "The portfolio uses a hedge against currency risk.",
                     "Hedging is the point of the exercise."):
            self.assertFalse(has_label(text, "qualification-as-point"), text)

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


class TestStackedCausalAbsolutes(unittest.TestCase):
    def test_human_causal_stack_is_p1(self):
        text = ("Because learners never receive feedback, they cannot understand "
                "which part of the method failed.")
        _, findings = run(text)
        hit = [f for f in findings if "stacked causal absolutes" in f.label]
        self.assertTrue(hit and hit[0].severity == "P1")

    def test_quick_mode_keeps_p1_stack(self):
        self.assertTrue(has_label(
            "When a skill never develops, the learner cannot recognise the gap.",
            "stacked causal absolutes", quick=True))

    def test_stronger_rule_owns_the_sentence(self):
        _, findings = run(
            "Because learners never receive feedback, they cannot understand the error.")
        self.assertTrue(any("stacked causal absolutes" in f.label for f in findings))
        self.assertFalse(any("sweeping-absolute" in f.label for f in findings))

    def test_technical_and_cited_absolutes_are_clean(self):
        for text in ("If the checksum fails, the file is never written and cannot be opened.",
                     "Smith 2020 found that learners never recovered and could not proceed."):
            self.assertFalse(has_label(text, "stacked causal absolutes"), text)


class TestClauseAndMetaphorClusters(unittest.TestCase):
    def test_long_clause_chain_is_advisory(self):
        text = ("The review becomes unreliable when a team automates the final check "
                "before its staff understand the method, because subtle errors then "
                "pass unnoticed, and nobody can explain why the published result "
                "differs from the evidence supplied at the start.")
        _, findings = run(text)
        hit = [f for f in findings if "clause-chain overload" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_length_or_links_alone_are_not_enough(self):
        long_but_linear = ("The report describes the revised collection method in careful "
                           "detail, including its sampling frame, response categories, "
                           "quality controls, publication schedule, regional breakdowns, "
                           "archiving arrangements, and procedures for correcting errors.")
        short_but_linked = "If the alarm sounds before dawn, leave because smoke spreads quickly."
        for text in (long_but_linear, short_but_linked):
            self.assertFalse(has_label(text, "clause-chain overload"), text)

    def test_mixed_abstract_metaphors_cluster(self):
        text = ("The system takes over a piece of reasoning after the analyst has built "
                "the skill beneath it, so the effort is offloaded and nobody can feel "
                "the difference.")
        _, findings = run(text)
        hit = [f for f in findings if "mixed-metaphor cluster" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_one_or_two_metaphor_families_are_clean(self):
        for text in ("The analyst built the skill through practice.",
                     "The tool offloads routine work after the analyst has built expertise."):
            self.assertFalse(has_label(text, "mixed-metaphor cluster"), text)

    def test_unanchored_difference_is_advisory(self):
        _, findings = run("The reader cannot feel the difference.")
        hit = [f for f in findings if "unanchored comparison" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_anchored_difference_is_clean(self):
        for text in ("The reader cannot tell the difference between A and B.",
                     "After comparing both versions, she cannot tell the difference."):
            self.assertFalse(has_label(text, "unanchored comparison"), text)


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
        for text in ("An analyst meets budgeting, forecasting and reporting at work.",
                     "She meets swimming, cycling and rowing in the same term.",
                     "New hires first meet reporting at work.",
                     "Most readers meet uncertainty early, and it shows.",
                     "Every reader meets the idea for the first time here.",
                     "Analysts meet failure early, and learn from it.",
                     "The course is where readers meet complexity at last."):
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


class TestAbstractionsMeet(unittest.TestCase):
    def test_two_abstractions_meeting_flags_p2(self):
        for text in ("The question is whether ambition meets the reality of limited time.",
                     "The policy met the reality of a small budget.",
                     "Her ambition meets the limits of the timetable.",
                     "The idea meets the world as it is, not as we wish it were.",
                     "Their aspirations met the circumstances they were born into.",
                     "Skills meet the opportunity to use them, or they decay.",
                     "The theory meets a harder reality in the classroom."):
            _, findings = run(text)
            hit = [f for f in findings if "abstractions" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_ordinary_and_idiomatic_senses_not_flagged(self):
        for text in ("Where art meets science, things get interesting.",
                     "When theory meets reality, the theory usually loses.",
                     "The design meets the criteria set out in the brief.",
                     "The plan meets the aspirations of the trust.",
                     "The course meets the skills gap employers keep naming.",
                     "Supply meets rising demand in the second quarter.",
                     "She meets her supervisor on Thursday.",
                     "Two roads meet at the bridge."):
            self.assertFalse(has_label(text, "abstractions"), text)


class TestMeetOveruse(unittest.TestCase):
    def test_three_figurative_uses_flag_p2(self):
        text = ("The reform meets a wall of process at every turn. Ambition "
                "meets delivery somewhere in the middle. And the argument "
                "meets its match in the funding formula.")
        _, findings = run(text)
        hit = [f for f in findings if "figurative \"meet\"" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2", text)
        self.assertIn("×3", hit[0].detail)

    def test_two_uses_below_threshold(self):
        text = ("The reform meets a wall of process at every turn. Ambition "
                "meets delivery somewhere in the middle.")
        self.assertFalse(has_label(text, "figurative \"meet\""), text)

    def test_quoted_examples_do_not_count(self):
        # A piece about the tell quotes it in fragments far too short for the
        # general 20-character escape hatch; none of them is the writer's habit.
        text = ('The verb to watch is "meets": "meets its match", "where '
                'ambition meets delivery", "meets a wall of process".')
        self.assertFalse(has_label(text, "figurative \"meet\""), text)

    def test_literal_senses_do_not_count(self):
        text = ("The committee meets on Tuesdays. She met her supervisor "
                "afterwards, and the team meets Reading at home on Saturday. "
                "The design meets the criteria, the bid met every requirement, "
                "and the deadline was met. Supply meets rising demand. "
                "They met with the head, then met again in the evening.")
        self.assertFalse(has_label(text, "figurative \"meet\""), text)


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
        # long quoted spans are masked by the escape hatch before scanning
        self.assertFalse(has_label(
            'The regulator wrote "a system engineered to exploit inattentive users".',
            "imputed-intent"))


class TestMechanicalAdditions(unittest.TestCase):
    def test_sycophancy(self):
        self.assertTrue(has_label("You're absolutely right about the schema.",
                                  "sycophantic"))

    def test_attribution_leak(self):
        findings = run("Fixes bug.\nCo-Authored-By: Claude")[1]
        hit = next(f for f in findings if "attribution leak" in f.label)
        self.assertEqual((hit.severity, hit.category), ("P0", "mechanical"))
        self.assertTrue(has_label("Report 🤖 Generated with Claude Code", "attribution leak"))

    def test_plain_credit_not_flagged(self):
        self.assertFalse(has_label("Thanks to Claude for early feedback.", "attribution leak"))


class TestConcreteEvidenceSuppression(unittest.TestCase):
    def test_vague_attribution_flags_bare(self):
        findings = run("Studies show the approach works well.")[1]
        hit = next(f for f in findings if "vague attribution" in f.label)
        self.assertEqual((hit.severity, hit.category), ("P1", "credibility"))

    def test_suppressed_by_citation(self):
        self.assertFalse(has_label("Studies show the approach works (Smith, 2020).",
                                   "vague attribution"))

    def test_suppressed_by_digit(self):
        self.assertFalse(has_label("Studies show a 40 percent drop in errors.",
                                   "vague attribution"))

    def test_gap_filler_flags_bare(self):
        findings = run("She maintains a low profile these days.")[1]
        hit = next(f for f in findings if f.label == "speculative gap-filler")
        self.assertEqual((hit.severity, hit.category), ("P1", "credibility"))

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

    def test_cross_sentence_antithesis_restatement_is_advisory(self):
        text = ("The approved plan is not a different plan from the practical one. "
                "It is the practical one, adjusted after review.")
        hit = next(f for f in run(text)[1]
                   if f.label == "cross-sentence antithesis restatement")
        self.assertEqual(hit.severity, "P2")

    def test_distinct_cross_sentence_contrast_is_not_restatement(self):
        self.assertFalse(has_label(
            "The winner is not a student. It is a teacher.",
            "cross-sentence antithesis restatement"))

    def test_draft_process_self_reference_is_advisory(self):
        for text in ("The previous draft over-claimed demand.",
                     "References carried over from draft.",
                     "This explains what changed since the last version."):
            hit = next(f for f in run(text)[1]
                       if f.label == "draft-process self-reference")
            self.assertEqual(hit.severity, "P2", text)

    def test_substantive_reference_to_previous_paper_is_clean(self):
        self.assertFalse(has_label(
            "The previous paper found a six-point difference.",
            "draft-process self-reference"))

    def test_high_leverage_adjective_is_not_tier1(self):
        self.assertFalse(has_label("That is a high-leverage tactic.", "leverage"))
        self.assertTrue(has_label("We leverage the existing network.", "leverage"))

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
        para = ("Many fashionable techniques will age quickly. "
                "Acknowledging that openly is what earns confidence in the "
                "remaining advice.")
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
        text = ("Many fashionable methods will age quickly, and acknowledging "
                "that is where the discussion must begin.")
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

    def test_abstract_answer_has_a_shape(self):
        for text in ("The answer has a shape the reader should recognise.",
                     "This conclusion takes a familiar shape."):
            _, findings = run(text)
            hit = [f for f in findings if "answer has a shape" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_literal_or_precise_shapes_are_clean(self):
        for text in ("The answer has the shape of a triangle.",
                     "The result has a rectangular shape.",
                     "The sculpture has a strange shape."):
            self.assertFalse(has_label(text, "answer has a shape"), text)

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
        text = ("The quarterly reports point the same way: 60% to 65% of orders "
                "arrive within two days. Almost none of the analysis touches the "
                "cause of the remaining delays. Everything points to the same "
                "conclusion.")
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
    """The em-dash advisory is profile-only since 2026-10-23 (MAINTENANCE.md
    section 1); these tests exercise it through a profile with the old default
    cap. tests/test_research_2026.py covers the default-off behaviour."""
    BASE = "Here are some ordinary filler words to pad the draft out. " * 20
    PROFILE = Profile(emdash_per1k_max=EMDASH_PER1K_DEFAULT_MAX)

    def test_closed_emdash_is_advisory(self):
        text = self.BASE + "It works—mostly—and the team—wisely—shipped it."
        _, findings = run(text, profile=self.PROFILE)
        self.assertTrue(any("closed" in f.label and f.severity == "P2" for f in findings))

    def test_spaced_emdash_only_p2(self):
        text = self.BASE + "It works — mostly — and the team — wisely — shipped it."
        _, findings = run(text, profile=self.PROFILE)
        self.assertFalse(any("closed" in f.label for f in findings))
        self.assertTrue(any("em-dash frequency (total)" in f.label and f.severity == "P2"
                            for f in findings))

    def test_short_passage_is_not_rate_gated(self):
        _, findings = run("A careful writer uses one closed—dash in a short paragraph.",
                          profile=self.PROFILE)
        self.assertFalse(any("em-dash" in f.label for f in findings))

    def test_few_emdashes_pass(self):
        text = ("word " * 999) + "one em-dash — spaced."
        _, findings = run(text, profile=self.PROFILE)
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


class TestAbstractSubject(unittest.TestCase):
    """An abstract noun in the agent slot of a verb that needs a body or an
    intention. Volitional verbs fire at P1 (nothing without a mind can want);
    physical verbs are advisory, since institutional metonymy is often
    idiomatic."""

    def test_volitional_flags_p1(self):
        for text in ("The report wants the reader to infer it.",
                     "The policy wants customers to renew.",
                     "The framework refuses to specify the next step.",
                     "The strategy decided against a regional launch.",
                     "The intervention knows nothing about the accounts it selects."):
            _, findings = run(text)
            hit = [f for f in findings if "volitional verb" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_abstract_subject_cannot_expect(self):
        for text in ("The answer has a shape the matrix should expect.",
                     "The framework expects agreement."):
            _, findings = run(text)
            hit = [f for f in findings if "volitional verb" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_relation_noun_cannot_expect(self):
        _, findings = run("The answer should expect a qualification.")
        hit = [f for f in findings if "abstraction as agent" in f.label]
        self.assertTrue(hit and hit[0].severity == "P1")

    def test_conventional_software_expect_and_properties_are_clean(self):
        for text in ("The model expects a tensor input.",
                     "The function should expect three arguments.",
                     "The matrix should contain four rows."):
            self.assertFalse(has_label(text, "volitional verb"), text)

    def test_physical_flags_p2(self):
        for text in ("The strategy reaches only around 37% of branches.",
                     "The initiative died with the programme.",
                     "The programme waits for a customer to make the first move.",
                     "Economics walks away from the problem entirely."):
            _, findings = run(text)
            hit = [f for f in findings if "physical verb" in f.label]
            self.assertTrue(hit and hit[0].severity == "P2", text)

    def test_stating_verbs_exempt(self):
        # conventional metonymy: documents may state, they may not walk
        for text in ("The study shows a fall in orders.",
                     "The data suggest otherwise.",
                     "The paper argues for a different route.",
                     "The report recommends a regional launch.",
                     "The evidence points to a fall in orders.",
                     "The report notes that orders fell.",
                     "The census asked about household income.",
                     "The committee asks whether the scheme still works."):
            self.assertFalse(has_label(text, "abstract subject"), text)

    def test_human_and_institutional_subjects_exempt(self):
        # -tion/-ment/-ity nouns naming groups of people are real actors
        for text in ("The organisation decided to close its London office.",
                     "The association wants a meeting before the deadline.",
                     "The university refuses to release the figures.",
                     "The government wants residents to register online.",
                     "The department decided to close the census.",
                     "The population wants lower taxes.",
                     "The charity waits for donations each December.",
                     # conventional personification, exempted by the sibling
                     # abstraction-as-agent rule — the two must agree
                     "The market decides which firms survive.",
                     "The economy wants growth.",
                     "Most organisations in this market wait for a customer to "
                     "contact them first."):
            self.assertFalse(has_label(text, "abstract subject"), text)

    def test_ordinary_idioms_exempt(self):
        for text in ("The system reached capacity at 4pm on Tuesday.",
                     "The negotiation reached agreement on Friday.",
                     "The argument builds on earlier work.",
                     "The paper touches on funding.",
                     "The bus reached the depot."):
            self.assertFalse(has_label(text, "abstract subject"), text)

    def test_named_rewrite_is_clean(self):
        self.assertEqual(
            [f for f in run("Last year, 74 of 200 branches adopted the strategy, "
                            "or 37%.")[1] if f.severity in ("P0", "P1")], [])


class TestBarePronounReference(unittest.TestCase):
    """A clause picked up by a bare it/this/that whose referent is the whole
    preceding clause or one of several competing noun phrases."""

    def test_trailing_demonstrative_p1(self):
        for text in ("Most schools never enter a single pupil, and that is the constraint.",
                     "The programme closed in 2010, and that is why nobody counts entries.",
                     "Entries fell again, and that's what the review found."):
            _, findings = run(text)
            hit = [f for f in findings if "trailing demonstrative" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_copula_first_rewrite_clean(self):
        # the preferred fix — name the thing first, then the clause
        self.assertFalse(has_label(
            "The constraint is that most schools never enter a single pupil.",
            "trailing demonstrative"))
        self.assertFalse(has_label(
            "The constraint is that most schools never enter a single pupil.",
            "definition-last"))

    def test_is_the_point_stays_with_its_own_rule(self):
        # carve-out: the sentence-final pointer rule owns this phrasing alone
        labs = labels("Nobody enters anyone, and that is the point.")
        self.assertTrue(any("is the point" in l for l in labs))
        self.assertFalse(any("trailing demonstrative" in l for l in labs))

    def test_clausal_which_p2(self):
        _, findings = run("The programme was closed in 2010, which is what makes "
                          "this hard to measure.")
        hit = [f for f in findings if "clausal" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_competing_antecedents_p2(self):
        _, findings = run("The school entered the pupil for the challenge, and this "
                          "matters more than the label.")
        hit = [f for f in findings if "competing antecedents" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_dummy_it_exempt(self):
        for text in ("It is important that someone collects the data.",
                     "It took three years to close the programme.",
                     "It is not clear whether the census continued.",
                     "Nobody collected the data, and it is not clear whether anyone will.",
                     "She wrote a paper, and it was published."):
            self.assertFalse(has_label(text, "pronoun"), text)
            self.assertFalse(has_label(text, "demonstrative"), text)

    def test_bare_demonstrative_openers_count_gated(self):
        two = ("The census ended. This means nobody counts entries. "
               "Entries fell after that.")
        self.assertFalse(has_label(two, "bare demonstrative openers"))
        three = ("The census ended. This means nobody counts entries. "
                 "That is the whole difficulty. It is the same gap again.")
        hit = [f for f in run(three)[1] if "bare demonstrative openers" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2" and "×3" in hit[0].detail)

    def test_demonstrative_determiner_not_an_opener(self):
        # "This report was written" is a determiner, not a bare pronoun
        self.assertFalse(has_label(
            "He read the report. This report was written in 2019. "
            "That report was ignored. This paper replaced it.",
            "bare demonstrative openers"))


class TestDefinitionLastInversion(unittest.TestCase):
    def test_flags_p1(self):
        for text in ("A label with no provision attached is the failure to avoid.",
                     "A metric that nobody collects is the real problem here.",
                     "An intervention arriving after the exam is the question nobody asks."):
            _, findings = run(text)
            hit = [f for f in findings if "definition-last" in f.label]
            self.assertTrue(hit and hit[0].severity == "P1", text)

    def test_glossary_definition_exempt(self):
        # naming the thing last is the point of a gloss, and the predicate is
        # indefinite, so the rule never reaches it
        for text in ("A maths circle is a weekly out-of-class club for able pupils.",
                     "A weekly club run by volunteers is a good model."):
            self.assertFalse(has_label(text, "definition-last"), text)

    def test_ordinary_indefinite_subjects_exempt(self):
        for text in ("An engineer who works nights is the exception.",
                     "A study published in 2019 is the source for that figure."):
            self.assertFalse(has_label(text, "definition-last"), text)

    def test_pseudo_cleft_advisory(self):
        _, findings = run("What this system lacks is not ambition but a route.")
        hit = [f for f in findings if "pseudo-cleft" in f.label]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_questions_not_pseudo_clefts(self):
        for text in ("What is the point of the scheme?",
                     "What matters is whether the child is entered?"):
            self.assertFalse(has_label(text, "pseudo-cleft"), text)

    def test_cataphoric_pointer_keeps_its_own_sentence(self):
        labs = labels("What matters here is this.")
        self.assertTrue(any("cataphoric" in l for l in labs))
        self.assertFalse(any("pseudo-cleft" in l for l in labs))

    def test_antithesis_severity_unchanged(self):
        # deliberately not escalated: "It's not just a funding problem — it's a
        # coordination problem" is clear, and the stock rewrite is worse
        _, findings = run("It's not just a funding problem, it's a coordination problem.")
        hit = [f for f in findings if "antithesis" in f.label]
        self.assertTrue(hit and hit[0].severity == "P1")
        self.assertFalse(any("co-occurring" in f.label for f in findings))


class TestSentenceClusters(unittest.TestCase):
    def test_two_families_in_one_sentence_p1(self):
        text = ("A label with no provision attached is the failure to avoid, and "
                "that is what the review found.")
        hit = [f for f in run(text)[1] if "co-occurring" in f.label]
        self.assertTrue(hit and hit[0].severity == "P1")
        self.assertIn("definition-last", hit[0].detail)
        self.assertIn("bare-pronoun-reference", hit[0].detail)

    def test_single_family_not_clustered(self):
        for text in ("A label with no provision attached is the failure to avoid.",
                     "The sector asks the child to find it.",
                     "Entries fell again, and that is the constraint."):
            self.assertFalse(has_label(text, "co-occurring"), text)

    def test_cluster_runs_in_quick_mode(self):
        text = ("A label with no provision attached is the failure to avoid, and "
                "that is what the review found.")
        self.assertTrue(has_label(text, "co-occurring", quick=True))


class TestRegisterAndRhythm(unittest.TestCase):
    """Signals from The Economist's July 2026 human/AI comparison (1.2m words).
    All advisory (P2), and all calibrated against ~1,100 words of that study's
    own human prose, which is asserted below to stay clean on every one."""

    # Uniform, unpunctuated, Latinate machine-cadence prose: every sentence the
    # same length, no short ones, few commas, no semicolons, parentheses or
    # quotations.
    MACHINE = " ".join(
        [f"The implementation of the transformation programme requires careful "
         f"consideration of the organisational capacity of each participating "
         f"institution in region {i}." for i in range(1, 19)]
        + [f"The evaluation of the intervention demonstrates the significance of "
           f"the coordination mechanism for the sustainability of provision {i}."
           for i in range(1, 19)])

    HUMAN = ("The build failed twice on Tuesday. Sam fixed it. "
             "He had been chasing a flaky test for a week, and it turned out to be "
             "a clock skew of eleven seconds between two boxes in the rack; nobody "
             "had noticed because the logs rounded to the minute. \"That was a "
             "waste of a week,\" he said. Now it passes. The fix was four lines "
             "(plus a comment explaining the eleven seconds). We shipped on "
             "Thursday, a day late, and nobody outside the team noticed the "
             "slip at all. Good. Next time we log milliseconds. "
             "The rest of the sprint went to the importer, which had been "
             "quietly dropping rows whenever a supplier sent us a file with a "
             "byte-order mark. That one took an afternoon. "
             "Two more bugs are open, both small, and neither blocks the release. "
             "I would rather fix them now than carry them into December, when half "
             "the team is away and the other half is on call.")

    def test_uniform_sentence_length_flags(self):
        hit = [f for f in run(self.MACHINE)[1] if f.label == "uniform sentence length"]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_no_short_sentences_flags(self):
        hit = [f for f in run(self.MACHINE)[1] if f.label == "no short sentences"]
        self.assertTrue(hit and hit[0].severity == "P2")

    def test_sparse_punctuation_flags(self):
        hit = [f for f in run(self.MACHINE)[1] if f.label == "sparse punctuation"]
        self.assertTrue(hit and hit[0].severity == "P2")
        self.assertIn("no semicolons", hit[0].detail)

    def test_latinate_and_long_word_density_flag(self):
        labs = [f.label for f in run(self.MACHINE)[1]]
        self.assertIn("Latinate/nominalisation density", labs)
        self.assertIn("long-word density", labs)

    def test_varied_human_prose_stays_clean(self):
        labs = [f.label for f in run(self.HUMAN)[1]]
        for lab in ("uniform sentence length", "no short sentences",
                    "sparse punctuation", "long-word density",
                    "Latinate/nominalisation density"):
            self.assertNotIn(lab, labs)

    def test_short_texts_are_not_measured(self):
        # every register check has a word/sentence floor; rates on 40 words are noise
        short = "The census ended in 2010. Nobody has counted entries since then."
        labs = [f.label for f in run(short)[1]]
        for lab in ("uniform sentence length", "sparse punctuation",
                    "long-word density", "Latinate/nominalisation density"):
            self.assertNotIn(lab, labs)

    def test_metrics_exposed_for_profile_calibration(self):
        m, _ = run(self.HUMAN)
        for key in ("sent_cv", "comma_per1k", "long_word_pct", "latinate_pct"):
            self.assertIn(key, m)

    def test_quote_signal_reads_raw_text(self):
        # strip_escaped removes long quoted spans, so the quote count must not
        # be taken from the scanned text or a quote-heavy piece looks unsourced
        quoted = self.MACHINE + ' "' + "This is a long verbatim quotation from a "\
                 'named expert who was actually interviewed for the piece." '
        hit = [f for f in run(quoted)[1] if f.label == "sparse punctuation"]
        self.assertTrue(hit)
        self.assertNotIn("nobody quoted", hit[0].detail)

    def test_tier3_vocabulary_refresh(self):
        # "increasingly"/"consequences" are density-gated, not flagged on sight
        self.assertFalse(has_label("Entries are increasingly rare, with real "
                                   "consequences for the pipeline.", "tier-3"))

    def test_tier3_density_still_fires_above_the_floor(self):
        dense = ("The increasingly significant consequences are remarkable. " * 8
                 + "We wrote the report on Tuesday and sent it to the school. " * 22)
        _, findings = run(dense)
        self.assertTrue(any(f.label == "tier-3 word density" for f in findings))

    def test_tier3_density_needs_a_denominator(self):
        # regression: a rate on 12 words is noise, whatever the numerator
        self.assertFalse(has_label("Increasingly significant consequences follow.",
                                   "tier-3 word density"))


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

    def test_wrapped_quote_is_masked(self):
        quoted = 'The report said "we leverage robust\nseamless synergy every day" verbatim.'
        self.assertFalse(has_label(quoted, "leverage"))

    def test_short_quote_pairing_does_not_mask_between_examples(self):
        text = 'The guide mentions "delve" and "robust". We leverage the result.'
        self.assertTrue(has_label(text, "leverage"))

    def test_tilde_fence_is_masked(self):
        text = "Before.\n~~~text\nWe leverage robust systems.\n~~~\nAfter."
        self.assertFalse(has_label(text, "leverage"))

    def test_inline_code_requires_matching_delimiter_width(self):
        text = "Before `inside `` leverage robust `` still inside` after."
        self.assertFalse(has_label(text, "leverage"))

    def test_escape_hatch_preserves_offsets_and_lines(self):
        text = 'Before "a sufficiently long quoted passage here" after.\n> source line\nEnd.'
        masked = strip_escaped(text)
        self.assertEqual(len(masked), len(text))
        self.assertEqual(masked.count("\n"), text.count("\n"))
        self.assertEqual(masked.index("after"), text.index("after"))

    def test_quick_mode_returns_no_advisories(self):
        _, findings = run("What this system lacks is clarity.", quick=True)
        self.assertTrue(all(f.severity in ("P0", "P1") for f in findings))
        self.assertFalse(any("pseudo-cleft" in f.label for f in findings))

    def test_empty_text_has_zero_metrics(self):
        metrics, findings = run("")
        self.assertEqual(metrics["words"], 0)
        self.assertEqual(metrics["sentences"], 0)
        self.assertEqual(metrics["paragraphs"], 0)
        self.assertEqual(findings, [])

    def test_clean_text_passes(self):
        _, findings = run("The build failed twice on Tuesday. Sam fixed the flaky "
                          "test and wrote up what broke.")
        self.assertEqual([f for f in findings if f.severity in ("P0", "P1")], [])



class TestClicheHighlighterCoverage(unittest.TestCase):
    """Positive/negative pairs for the rules added or widened on 2026-08-28
    after a coverage comparison against Simon Willison's LLM cliche
    highlighter (tools.simonwillison.net/llm-cliche-highlighter), whose second
    pattern group is itself adapted from Wikipedia's "Signs of AI writing".

    Every entry names a formulaic construction. None of them says anything
    about who or what wrote the sentence.
    """

    # --- widened existing rules: the rule_id must not move ------------------

    def test_widened_rules_keep_their_identifiers(self):
        cases = [
            ("Experts argue the trend will continue.",
             "credibility.vague-attribution-no-source-in-sentence"),
            ("It's worth noting that the sample was small.",
             "structural.it-s-important-to-note"),
            ("Not a rewrite. Not a patch. Not a workaround.",
             "structural.negative-listing-run-not-x-not-y"),
            ("No fluff. No filler. No jargon.",
             "structural.tailing-negation-run-no-x-no-y"),
            ("I'll be honest, the data was thin.",
             "structural.self-qualifying-honest-announced-candor"),
            ("That loss is real and it's worth naming.",
             "structural.meta-rhetorical-precision-naming-worth-being-precise"),
            ("The paper underscoring the point was never published.",
             "lexical.tier1.underscore"),
            ("turn0search1 was left in the paste.",
             "mechanical.chatbot-citation-markup-leak"),
        ]
        for text, rule_id in cases:
            with self.subTest(text=text):
                _, findings = run(text)
                self.assertIn(rule_id, [f.rule_id for f in findings])

    def test_vague_attribution_widened_subjects_and_verbs(self):
        for text in ("Experts argue the trend will continue.",
                     "Some critics have noted the gap in coverage.",
                     "Analysts suggest the market will cool.",
                     "Observers point out that turnout fell.",
                     "Industry reports indicate a slowdown."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "vague attribution"))

    def test_vague_attribution_still_suppressed_by_evidence(self):
        self.assertFalse(has_label(
            "Analysts at the IFS argue (Johnson 2025) that the effect is under 2%.",
            "vague attribution"))

    def test_didactic_hedge_variants(self):
        for text in ("It's worth noting that the sample was small.",
                     "It should be noted that the sample was small.",
                     "It is also important to remember the base rate."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "it's important to note"))

    def test_didactic_hedge_leaves_a_literal_worth_alone(self):
        self.assertFalse(has_label(
            "It is worth 40 pence to note the difference in the ledger.",
            "it's important to note"))

    def test_didactic_hedge_leaves_deliberation_alone(self):
        # "pause", "consider" and "ask" are outside the gate-failing arm.
        for text in ("It was worth asking whether the estimate included informal care.",
                     "It is worth considering the cost before committing."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "it's important to note"))

    def test_negation_comma_chains_need_three_items(self):
        for text in ("He did not argue, did not complain, did not stall.",
                     "No fluff, no filler, no jargon."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "negation comma chain"))
        # Two items is ordinary English, and "no pain, no gain" is an idiom.
        for text in ("He did not ask, did not care.", "No pain, no gain."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "negation comma chain"))

    def test_negation_comma_chain_is_advisory(self):
        # Ordinary legal parallelism must not fail the gate.
        _, findings = run("No claimant was excluded, no application was delayed, "
                          "and no payment was withheld.")
        hit = [f for f in findings if "negation comma chain" in f.label]
        self.assertTrue(hit)
        self.assertEqual(hit[0].severity, "P2")

    def test_fragment_negation_runs_keep_their_own_rules(self):
        self.assertTrue(has_label("Not a rewrite. Not a patch. Not a workaround.",
                                  "negative-listing run"))
        self.assertTrue(has_label("No fluff. No filler. No jargon.",
                                  "tailing-negation run"))

    def test_announced_candor_variants(self):
        for text in ("I'll be honest, the data was thin.",
                     "I won't pretend the rollout went well.",
                     "To be blunt, we missed the deadline.",
                     "Look, the numbers are bad."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "announced candor"))

    def test_to_be_clear_is_a_scope_clarification_not_a_candor_claim(self):
        self.assertFalse(has_label(
            "To be clear, section 4 applies only to claims filed after 1 April.",
            "announced candor"))

    def test_announced_candor_does_not_double_flag_lets_be_honest(self):
        # "Let's be honest" belongs to the "let's" transition-opener rule.
        self.assertFalse(has_label("Let's be honest, the data was thin.",
                                   "announced candor"))

    def test_worth_naming_copular_and_opener(self):
        for text in ("That loss is real and it's worth naming.",
                     "Worth naming: the review never had a control group."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "precision/naming"))

    def test_worth_naming_leaves_naming_names_alone(self):
        self.assertFalse(has_label("The report is worth naming names over.",
                                   "precision/naming"))

    def test_new_vocabulary_is_cluster_gated(self):
        # One use is ordinary English; the cluster is the tell.
        for text in ("By noon, the market square was bustling with shoppers.",
                     "The campaign failed to garner enough support.",
                     "The inspector found the response commendable.",
                     "Garner scored twice in the second half."):
            with self.subTest(text=text):
                _, findings = run(text)
                self.assertEqual([f for f in findings if f.severity in ("P0", "P1")],
                                 [])
        _, findings = run("The bustling ecosystem garnered commendable support.")
        cluster = [f for f in findings if f.rule_id == "lexical.tier2.cluster"]
        self.assertTrue(cluster)
        for word in ("bustling", "garner", "commendable"):
            self.assertIn(word, cluster[0].label)

    def test_didactic_hedge_keeps_the_missing_apostrophe(self):
        # The rule this widened already matched "its important to note".
        self.assertTrue(has_label("Its important to note that the sample was small.",
                                  "it's important to note"))

    # --- new P1 shapes ------------------------------------------------------

    def test_negative_parallelism(self):
        self.assertTrue(has_label("This is not just a refactor, but a rethink.",
                                  "negative parallelism"))

    def test_negative_parallelism_leaves_not_only_to_tier1(self):
        # "not only … but also" is a tier-1 entry; the structural rule must not
        # produce a second finding for the same words.
        self.assertFalse(has_label("It is not only faster but also cheaper.",
                                   "negative parallelism"))

    def test_challenges_and_outlook_boilerplate(self):
        for text in ("Despite these challenges, the project shipped.",
                     "The programme faces several challenges.",
                     "Challenges remain.",
                     "Whether it scales remains to be seen.",
                     "Only time will tell."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "challenges-and-outlook"))

    def test_challenges_and_outlook_leaves_a_named_challenge_alone(self):
        for text in ("The team faced the challenge of migrating 40TB in one weekend.",
                     "Challenges remain in estimating the prevalence of unreported "
                     "offences."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "challenges-and-outlook"))

    def test_promotional_boilerplate(self):
        for text in ("The cafe is a hidden gem.",
                     "It is a must-visit destination.",
                     "The views are breathtaking.",
                     "The hotel sits in the heart of Barcelona.",
                     "The inn is in the heart of the old town."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "promotional travel-brochure"))

    def test_promotional_boilerplate_leaves_metaphorical_heart_alone(self):
        for text in ("The cafe sits in the heart of the machine room.",
                     "That question is in the heart of the debate."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "promotional travel-brochure"))

    def test_evolving_landscape(self):
        self.assertTrue(has_label("In the evolving landscape of retail, margins fell.",
                                  "evolving landscape"))
        self.assertTrue(has_label("The ever-changing landscape of search is a myth.",
                                  "evolving landscape"))

    def test_evolving_landscape_leaves_ever_evolving_to_tier1(self):
        self.assertFalse(has_label("In the ever-evolving landscape of retail, margins fell.",
                                   "evolving landscape"))

    def test_sit_with_that(self):
        self.assertTrue(has_label("Sit with that for a moment.", "sit with that"))
        self.assertTrue(has_label("Try sitting with the discomfort.", "sit with that"))

    def test_sit_with_leaves_the_literal_sense_alone(self):
        for text in ("She sat with it for a while before answering.",
                     "The committee will sit with the trustees on Tuesday."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "sit with that"))

    def test_you_already_know(self):
        for text in ("You already know the answer.",
                     "You already know what to do.",
                     "The decision is simple. You already know."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "you already know"))

    def test_you_already_know_leaves_a_real_object_alone(self):
        self.assertFalse(has_label(
            "You already know how the parser handles trailing commas, so I will skip it.",
            "you already know"))

    def test_punchline_reveal(self):
        for text in ("The punchline is that nobody used it.",
                     "The punchline: nobody used it."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "punchline"))

    def test_punchline_leaves_the_ordinary_noun_alone(self):
        self.assertFalse(has_label("The punchline of the joke fell flat.", "punchline"))

    def test_not_nothing_understatement(self):
        self.assertTrue(has_label("It saved four hours a week. That's not nothing.",
                                  "not nothing"))
        self.assertFalse(has_label("Four hours a week is not enough.", "not nothing"))

    def test_take_my_word(self):
        self.assertTrue(has_label("You don't have to take my word for it.",
                                  "take my word"))
        self.assertFalse(has_label("Take my word on the timings.", "take my word"))

    def test_dont_verb_it_reframing(self):
        self.assertTrue(has_label("Don't call it a rewrite. Call it a migration.",
                                  "VERB it"))

    def test_dont_verb_it_needs_the_verb_to_return(self):
        self.assertFalse(has_label("Don't call it a rewrite. Ship it on Friday.",
                                   "VERB it"))

    # --- new P2 shapes ------------------------------------------------------

    def test_whole_entire_pointer(self):
        for text in ("That's the whole point of the exercise.",
                     "The subscription revenue is the entire business model.",
                     "The entire point of the pilot is to test onboarding.",
                     "Here's the whole trick."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "is the whole/entire X"))

    def test_whole_entire_pointer_leaves_concrete_nouns_alone(self):
        for text in ("The entire team is exhausted after the release.",
                     "The whole building is scheduled for demolition."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "is the whole/entire X"))

    def test_thats_the_part_pointer(self):
        for text in ("That's the part a counter can't reach.",
                     "It's the part that makes me trust the rest.",
                     "My favourite part of the release was the changelog."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "that's the part"))

    def test_thats_the_part_leaves_an_ordinary_part_alone(self):
        self.assertFalse(has_label("The part of the engine that failed was the seal.",
                                   "that's the part"))

    def test_only_x_i_trust(self):
        for text in ("Word of mouth is the only marketing I trust.",
                     "It is the only number that matters."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "the only X I trust"))

    def test_only_x_leaves_an_ordinary_only_alone(self):
        self.assertFalse(has_label("The only thing left was to wait.",
                                   "the only X I trust"))

    def test_turns_out_opener(self):
        self.assertTrue(has_label("Turns out the disk was the bottleneck.", "turns out"))
        self.assertTrue(has_label("It turns out that the disk was slow.", "turns out"))

    def test_turns_out_leaves_the_literal_verb_alone(self):
        self.assertFalse(has_label("The shaft turns out of true after ten degrees.",
                                   "turns out"))

    def test_dev_blog_simplicity_boilerplate(self):
        for text in ("It is small enough to hold in your head.",
                     "It just works.",
                     "Sane defaults, zero config."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "dev-blog simplicity"))

    def test_dev_blog_boilerplate_leaves_plain_description_alone(self):
        self.assertFalse(has_label("The default configuration is sensible.",
                                   "dev-blog simplicity"))

    def test_x_is_dead_headline(self):
        self.assertTrue(has_label("Peer code review is dead.", "X is dead"))
        self.assertTrue(has_label("Long live continuous review.", "X is dead"))

    def test_x_is_dead_leaves_a_mid_sentence_report_alone(self):
        self.assertFalse(has_label(
            "The patient is dead, the coroner confirmed, and the inquest opens Monday.",
            "X is dead"))

    def test_is_real_affirmation(self):
        self.assertTrue(has_label("The risk is real, and it will not go away.",
                                  "is real, and"))

    def test_is_real_leaves_fixed_compounds_alone(self):
        for text in ("Real estate is real property under the statute.",
                     "Response time is real-time in the streaming path."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "is real, and"))

    def test_thats_why_it_mattered(self):
        self.assertTrue(has_label(
            "That's why being able to open the environment mattered.",
            "that's why X mattered"))

    def test_thats_why_without_the_significance_claim(self):
        self.assertFalse(has_label("That is why we shipped early.",
                                   "that's why X mattered"))

    def test_stranded_auxiliary_contrast(self):
        self.assertTrue(has_label("The tool died; the data didn't.",
                                  "stranded auxiliary"))

    def test_stranded_auxiliary_needs_the_negation(self):
        self.assertFalse(has_label("The tool died; the data survived.",
                                   "stranded auxiliary"))

    def test_colon_into_a_triple(self):
        self.assertTrue(has_label(
            "It separates three things: the ports, the processes, and local state.",
            "colon into a triple"))

    def test_colon_into_a_pair_is_not_a_triple(self):
        self.assertFalse(has_label("It needs two things: a queue and a worker.",
                                   "colon into a triple"))

    # --- new run detectors --------------------------------------------------

    def test_echoing_sentence_run(self):
        text = ("A shopping cart is an object in the system. "
                "A chat room is an object in the system.")
        self.assertTrue(has_label(text, "echoing sentence run"))

    def test_echo_requires_content_words(self):
        # The only run these two share is "one of the most" — all function
        # words, so the sentences are not echoing each other's skeleton.
        text = ("Drainage is one of the most difficult problems on the site. "
                "Rain is one of the most reliable signals we have.")
        self.assertFalse(has_label(text, "echoing sentence run"))

    def test_echo_does_not_span_a_paragraph_break(self):
        text = ("A shopping cart is an object in the system.\n\n"
                "A chat room is an object in the system.")
        self.assertFalse(has_label(text, "echoing sentence run"))

    def test_echo_leaves_ordinary_prose_alone(self):
        self.assertFalse(has_label(
            "The build failed twice on Tuesday. Sam fixed the flaky test and "
            "wrote up what broke.", "echoing sentence run"))

    def test_stacked_rhetorical_questions(self):
        self.assertTrue(has_label(
            "Do I know how it works? Where it breaks? Which corners it cut?",
            "stacked rhetorical questions"))

    def test_two_questions_are_not_a_stack(self):
        self.assertFalse(has_label("What did it cost? Who paid for it?",
                                   "stacked rhetorical questions"))

    def test_question_run_does_not_span_a_paragraph_break(self):
        text = "Why now? Why here?\n\nWhy us?"
        self.assertFalse(has_label(text, "stacked rhetorical questions"))

    # --- severity contract --------------------------------------------------

    def test_new_advisories_are_absent_from_quick_mode(self):
        advisory = ("That's the whole point of the exercise. "
                    "Turns out the disk was the bottleneck. "
                    "It just works.")
        _, findings = run(advisory, quick=True)
        self.assertTrue(all(f.severity in ("P0", "P1") for f in findings))

    def test_third_person_sit_with_is_narration(self):
        self.assertFalse(has_label(
            "She sits with the discomfort for a moment before answering.",
            "sit with that"))

    def test_punchline_needs_the_complementiser(self):
        self.assertFalse(has_label(
            "In this version of the joke, the punchline is deliberately withheld.",
            "punchline"))

    def test_new_gate_rules_are_p1(self):
        for text, fragment in (
                ("Sit with that for a moment.", "sit with that"),
                ("The punchline is that nobody used it.", "punchline"),
                ("Despite these challenges, the project shipped.",
                 "challenges-and-outlook")):
            with self.subTest(text=text):
                _, findings = run(text)
                match = [f for f in findings if fragment in f.label]
                self.assertTrue(match)
                self.assertEqual(match[0].severity, "P1")


class TestReducedRelativeGuard(unittest.TestCase):
    """A verb-shaped word after an abstract noun is only a tell when it is the
    finite verb of the clause. Found 2026-08-28 when the physical-verb rule
    flagged "no harm from a version built to withhold answers" in a real
    briefing — ordinary academic English, and the participle heads a reduced
    relative clause rather than an abstraction doing any building.
    """

    def test_object_of_a_preposition_is_not_a_subject(self):
        for text in ("The trial found no harm from a version built to withhold answers.",
                     "Gains came from a programme built for schools.",
                     "We saw it in a system built last year."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "physical verb"))

    def test_purpose_infinitive_marks_a_reduced_relative(self):
        for text in ("A version built to withhold answers produced larger gains.",
                     "The funding handed to schools arrived late."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "physical verb"))

    def test_the_finite_verb_still_flags(self):
        for text in ("The strategy reaches 37% of branches.",
                     "The report walks the reader through the method.",
                     "The framework hands teachers a script.",
                     "The initiative pushes schools into early adoption."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "physical verb"))

    def test_transitive_past_forms_are_deliberately_silent(self):
        # Every -ed/-t form of a passive-capable verb is a homograph of the past
        # participle. The rule gives up the past-tense tell rather than flag
        # "a framework built around local accountability".
        for text in ("A framework built around local accountability improved delivery.",
                     "The initiative pushed schools into early adoption."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "physical verb"))

    def test_intransitive_past_forms_still_flag(self):
        # No passive, so no reduced-relative reading to confuse it with.
        for text in ("The initiative died with the programme.",
                     "The consultation waited three months for a reply."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "physical verb"))

    def test_volitional_rule_gets_the_same_guard(self):
        self.assertFalse(has_label(
            "The finding came from a report wanting nothing of the sort.",
            "volitional verb"))
        self.assertTrue(has_label("The report wants the reader to infer it.",
                                  "volitional verb"))


class TestWikipediaSignsBatch(unittest.TestCase):
    """Wikipedia "Signs of AI writing" catalogue, added 2026-08-28.

    Written against an adversarial corpus drafted BEFORE the rules, in the
    registers that broke the previous batch: British academic, legal, policy,
    technical documentation and ordinary journalism. One candidate rule
    (copulative avoidance — "functions as", "operates as") was dropped because
    every negative in that corpus was a legitimate sentence; see
    MAINTENANCE.md section 8.
    """

    # --- P0 vendor markup ---------------------------------------------------

    def test_gemini_and_deepseek_markup_leaks(self):
        for text in ("The population grew sharply[cite: 1] over the decade.",
                     "[cite_start]The figure comes from the 2021 census.",
                     "See the note [span_1](start_span) for detail.",
                     "The claim was repeated\u301685\u2020L261-269\u3017.",
                     ":::writing\nThe draft begins here."):
            with self.subTest(text=text):
                _, findings = run(text)
                self.assertTrue([f for f in findings if f.severity == "P0"])

    def test_writing_fence_is_found_anywhere_in_the_document(self):
        _, findings = run("Introduction.\n:::writing\nThe draft begins here.")
        self.assertTrue([f for f in findings if f.severity == "P0"])

    def test_markup_rules_leave_ordinary_text_alone(self):
        for text in ("Please cite: the census, the ONS bulletin and the return.",
                     "The span of the bridge is 41 metres.",
                     # Lenticular brackets are ordinary Japanese punctuation, and
                     # the first attempt at the DeepSeek arm flagged them.
                     "\u8a2d\u5b9a\u753b\u9762\u3067\u30101\u3011\u3092\u9078\u3076\u3068\u3001\u8a73\u7d30\u8a2d\u5b9a\u304c\u958b\u304d\u307e\u3059\u3002",
                     "The Japanese title \u3010\u6559\u80b2\u3011 appears on the cover.",
                     # A short quotation of the token is a sentence about it.
                     'The diagnostic message was "[cite_start]".',
                     "Use ::: for a fenced div in Pandoc."):
            with self.subTest(text=text):
                _, findings = run(text)
                self.assertEqual([f for f in findings if f.severity == "P0"], [])

    # --- credibility --------------------------------------------------------

    def test_several_sources_is_vague_attribution(self):
        for text in ("Several sources confirm the figure.",
                     "Several publications reported the change."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "vague attribution"))

    def test_several_sources_described_rather_than_hidden_behind(self):
        for text in ("The report draws on several sources of administrative data.",
                     "Several sources were consulted, listed in Annex B (ONS 2024).",
                     # Named in the sentence before, which is enough.
                     "The sources are identified in Schedule 2. Several sources "
                     "confirm the dates."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "vague attribution"))

    # --- significance inflation ---------------------------------------------

    def test_significance_inflation(self):
        for text in ("The reforms set the stage for a decade of change.",
                     "It was a key turning point for the sector.",
                     "She left an indelible mark on the profession.",
                     "The Act cemented its place in the constitutional settlement."):
            with self.subTest(text=text):
                self.assertTrue(has_label(text, "significance inflation"))

    def test_significance_inflation_leaves_the_ordinary_twin_alone(self):
        for text in ("The 1944 Act was a turning point for secondary education.",
                     "The stage for the inquiry was set by the earlier review.",
                     "The mark on the sample was indelible under UV light."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "significance inflation"))

    def test_pivotal_turning_point_is_not_double_flagged(self):
        # "pivotal" is a tier-1 word and owns that wording on its own.
        self.assertFalse(has_label("It was a pivotal turning point.",
                                   "significance inflation"))

    # --- promotional register -----------------------------------------------

    def test_promotional_phrases_are_cluster_gated(self):
        for text in ("A diverse array of schools took part in the pilot.",
                     "The interviews offered valuable insights into workload."):
            with self.subTest(text=text):
                _, findings = run(text)
                self.assertEqual([f for f in findings if f.severity in ("P0", "P1")],
                                 [])
        _, findings = run("The report offered valuable insights across a diverse "
                          "array of settings.")
        self.assertIn("lexical.tier2.cluster", [f.rule_id for f in findings])

    def test_renowned_and_groundbreaking_were_withdrawn(self):
        # Two tier-2 words in a paragraph is a P1, and this is good journalism.
        _, findings = run("The renowned architect's groundbreaking design "
                          "replaced a derelict bus depot with 48 council homes.")
        self.assertEqual([f for f in findings if f.severity in ("P0", "P1")], [])

    def test_natural_beauty_was_withdrawn(self):
        # The statutory purpose of a National Park, and a designation.
        for text in ("The statutory purpose is to conserve and enhance the "
                     "natural beauty of the area.",
                     "The Area of Outstanding Natural Beauty covers 38 square miles.",
                     "The region is celebrated for its natural beauty."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "promotional travel-brochure"))

    # --- discourse ----------------------------------------------------------

    def test_additionally_opener(self):
        self.assertTrue(has_label("Additionally, the sample was small.",
                                  "Additionally,"))

    def test_additionally_as_a_mid_sentence_adverb_is_not_the_opener(self):
        for text in ("The costs were additionally borne by the trust.",
                     "Funding was additionally constrained by the settlement."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "Additionally,"))

    def test_additionally_opener_is_advisory(self):
        _, findings = run("Additionally, the sample was small.")
        hit = [f for f in findings if "Additionally," in f.label]
        self.assertEqual(hit[0].severity, "P2")

    # --- formatting ---------------------------------------------------------

    def test_inline_boldface_overuse(self):
        text = (("The **review** looked at **forty** trials and found the "
                 "**effect** was **small** but **real**, which **matters**. ") * 6
                + "Filler sentence carrying word count without emphasis. " * 14)
        self.assertTrue(has_label(text, "inline boldface"))

    def test_bold_lead_ins_are_not_emphasis(self):
        # The labelled-block shape this ruleset endorses must never flag.
        text = "\n\n".join(
            f"**Label {i}** introduces a block of ordinary prose that runs on for "
            "a while so the document clears the word floor without using any "
            "emphasis inside the sentence itself at all." for i in range(12))
        self.assertFalse(has_label(text, "inline boldface"))

    def test_bold_rate_not_measured_on_short_passages(self):
        self.assertFalse(has_label("**All** of **this** is **bold**.",
                                   "inline boldface"))

    def test_skipped_heading_level(self):
        self.assertTrue(has_label("## Section\n\n#### Skipped a level\n\nText.",
                                  "skipped heading level"))

    def test_ordered_headings_are_fine(self):
        for text in ("## Section\n\n### Sub\n\n#### Sub-sub\n\nText.",
                     "# Title\n\n## One\n\n## Two\n\nText."):
            with self.subTest(text=text):
                self.assertFalse(has_label(text, "skipped heading level"))

    def test_multiple_level_one_headings(self):
        # Two is a compilation of two documents; three or more is overuse.
        self.assertFalse(has_label("# One\n\nText.\n\n# Two\n\nMore text.",
                                   "multiple level-1"))
        self.assertTrue(has_label(
            "# One\n\nText.\n\n# Two\n\nText.\n\n# Three\n\nText.",
            "multiple level-1"))

    def test_heading_rules_ignore_fenced_code(self):
        text = "## Section\n\n```bash\n#### not a heading\n# nor this\n```\n\nText."
        self.assertFalse(has_label(text, "skipped heading level"))
        self.assertFalse(has_label(text, "multiple level-1"))

    def test_mismatched_fence_markers_do_not_close_a_block(self):
        text = "## Section\n\n```text\n~~~\n# one\n# two\n# three\n~~~\n```\n\nText."
        self.assertFalse(has_label(text, "multiple level-1"))

    def test_setext_headings_are_read(self):
        # Without setext support "### Sampling" looks like a skipped level.
        self.assertFalse(has_label(
            "# Title\n\nMethods\n-------\n\n### Sampling\n\nText.",
            "skipped heading level"))

    def test_bold_in_tables_and_fenced_blocks_is_not_emphasis(self):
        prose = "Clear prose explains the result and states each limitation. " * 12
        table = ("\n\n| No. | Term | Value |\n|---|---|---|\n"
                 + "\n".join(f"| {i} | **term{i}** | **value{i}** |"
                             for i in range(1, 7)))
        self.assertFalse(has_label(prose + table, "inline boldface"))
        fenced = (prose + "\n\n```md\n"
                  + "Text **one** and **two** and **three**.\n" * 5 + "```\n")
        self.assertFalse(has_label(fenced, "inline boldface"))


class TestGraphiteBatch(unittest.TestCase):
    """Graphite "AI tells" study (September 2026), added 2026-09-17.

    The positives and negatives in tests/adversarial_corpus.py were written by a
    separate agent before the rules existed. Four of seven candidates were
    withdrawn against them; see MAINTENANCE.md section 10.
    """

    NEGATED = "uncontracted negated definition"
    FEELS = "feels less like X and more like Y"
    IMPORTANCE = "bare importance flag"

    # Positives that are deliberately silent, by index. Each is explained in
    # the corpus comment above its candidate.
    SILENT = {"negated.definition": {3}, "feels.less.like": {1, 3, 4},
              "importance.flag": {2}}

    def _corpus(self):
        from adversarial_corpus import GRAPHITE_CANDIDATES
        return GRAPHITE_CANDIDATES

    def _check(self, key, fragment):
        entry = self._corpus()[key]
        for i, text in enumerate(entry["pos"]):
            with self.subTest(pos=text):
                self.assertEqual(has_label(text, fragment),
                                 i not in self.SILENT[key])
        for text in entry["neg"]:
            with self.subTest(neg=text):
                self.assertFalse(has_label(text, fragment))

    def test_negated_definition_against_corpus(self):
        self._check("negated.definition", self.NEGATED)

    def test_feels_less_like_against_corpus(self):
        self._check("feels.less.like", self.FEELS)

    def test_importance_flag_against_corpus(self):
        self._check("importance.flag", self.IMPORTANCE)

    def test_withdrawn_candidates_have_no_rule(self):
        for key in ("rather.than.merely", "tradeoff.denial",
                    "stock.transitions", "absolutely.essential"):
            for text in self._corpus()[key]["neg"]:
                with self.subTest(neg=text):
                    self.assertEqual(
                        [f for f in run(text)[1] if f.severity == "P1"
                         and f.category == "structural"], [])

    def test_all_three_are_advisory(self):
        for text, fragment in (
                ("The app is not just a tool, it is a partner.", self.NEGATED),
                ("It feels less like a chore and more like a game.", self.FEELS),
                ("This matters because trust is everything.", self.IMPORTANCE)):
            _, findings = run(text)
            hits = [f for f in findings if fragment in f.label]
            self.assertTrue(hits, text)
            self.assertTrue(all(f.severity == "P2" for f in hits))

    def test_spaced_en_dash_and_curly_apostrophe(self):
        # British house style sets a spaced en rule; word processors set a
        # typographic apostrophe. Both were missed before review.
        self.assertTrue(has_label(
            "The app is not simply a tool \u2013 it is a partner.", self.NEGATED))
        self.assertTrue(has_label(
            "Here\u2019s why this matters: trust is everything.", self.IMPORTANCE))

    def test_matches_stop_at_headings_list_items_and_paragraphs(self):
        self.assertFalse(has_label(
            "## Reform is not just administrative\n\nGuidance explains "
            "eligibility. It is a straightforward process.", self.NEGATED))
        self.assertFalse(has_label(
            "The pilot:\n- feels less like a tweak\n- and more like a rewrite",
            self.FEELS))
        self.assertFalse(has_label(
            "The app is not just a tool.\n\nIt is a partner.", self.NEGATED))

    def test_a_word_wrap_still_matches(self):
        self.assertTrue(has_label(
            "The app is not just a tool,\nit is a partner.", self.NEGATED))

    def test_restatement_is_not_double_flagged(self):
        found = labels("This is not simply the correct test. It is the correct test.")
        self.assertIn("cross-sentence antithesis restatement", found)
        self.assertFalse(any(self.NEGATED in lab for lab in found))

    def test_importance_flag_yields_to_concrete_evidence(self):
        self.assertFalse(has_label(
            "This matters because the threshold rose to 25,000 in 2021.",
            self.IMPORTANCE))

    def test_quoted_importance_flag_is_escaped(self):
        self.assertFalse(has_label(
            "\"This matters because people died,\" the coroner said.",
            self.IMPORTANCE))

if __name__ == "__main__":
    unittest.main()
