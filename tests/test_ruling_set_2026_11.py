# -*- coding: utf-8 -*-
"""Rules from the November 2026 blind ruling exercise (MAINTENANCE.md section 13).

The fixtures live in tests/adversarial_corpus.py (RULING_SET_2026_11) and were
written before the rules. Every positive must fire its rule and every negative
must stay silent for that rule.
"""
import os
import sys
import unittest

from ai_tell_checker.checker import run
from ai_tell_checker.provenance import PROVENANCE, known_rule_ids

sys.path.insert(0, os.path.dirname(__file__))
from adversarial_corpus import RULING_SET_2026_11 as CORPUS  # noqa: E402

RULE_IDS = {
    "object.speaks": "structural.object-that-speaks-the-soil-remembers",
    "and.it": "structural.and-it-repeated-subject",
    "ideas.compete": "structural.ideas-that-compete-two-theories-compete",
    "split.reversal": "structural.split-reversal-it-is-not-it-is-y",
    "tier1.stack": "lexical.tier1.stack",
}


def rule_ids(text):
    return {f.rule_id for f in run(text)[1]}


class TestRulingSetCorpus(unittest.TestCase):
    def test_positives_fire(self):
        for key, rid in RULE_IDS.items():
            for text in CORPUS[key]["pos"]:
                with self.subTest(rule=key, text=text):
                    self.assertIn(rid, rule_ids(text))

    def test_negatives_stay_silent(self):
        for key, rid in RULE_IDS.items():
            for text in CORPUS[key]["neg"]:
                with self.subTest(rule=key, text=text):
                    self.assertNotIn(rid, rule_ids(text))


class TestSeverity(unittest.TestCase):
    def test_new_shapes_are_advisory(self):
        for key in ("object.speaks", "and.it", "ideas.compete", "split.reversal"):
            for text in CORPUS[key]["pos"]:
                hits = [f for f in run(text)[1] if f.rule_id == RULE_IDS[key]]
                with self.subTest(text=text):
                    self.assertEqual({f.severity for f in hits}, {"P2"})

    def test_single_tier1_word_is_advisory(self):
        hits = [f for f in run("The village lay nestled below the ridge.")[1]
                if f.rule_id == "lexical.tier1.nestled"]
        self.assertEqual([f.severity for f in hits], ["P2"])

    def test_single_tier1_word_passes_the_gate(self):
        gate = [f for f in run("The results were robust to changes in the sample.")[1]
                if f.severity in ("P0", "P1")]
        self.assertEqual(gate, [])

    def test_three_stock_words_in_one_sentence_fail_the_gate(self):
        hits = [f for f in run("Nestled among rolling hills, the retreat boasts "
                               "a vibrant range of experiences.")[1]
                if f.rule_id == "lexical.tier1.stack"]
        self.assertEqual([f.severity for f in hits], ["P1"])
        self.assertEqual(hits[0].label, "boasts+nestled+vibrant")

    def test_stock_words_in_separate_sentences_do_not_stack(self):
        text = "The review was comprehensive. The design was robust. The hall was vibrant."
        self.assertNotIn("lexical.tier1.stack", rule_ids(text))

    def test_profile_allowed_word_does_not_count_towards_a_stack(self):
        from ai_tell_checker.profiles import PROFILES
        text = "A robust, comprehensive and seamless rollout."
        self.assertIn("lexical.tier1.stack", rule_ids(text))
        _, findings = run(text, profile=PROFILES["technical-agent"])
        self.assertNotIn("lexical.tier1.stack", {f.rule_id for f in findings})


class TestOverlap(unittest.TestCase):
    def test_and_it_defers_to_competing_antecedent_rule(self):
        # Two noun phrases before "it": the older rule reports it, once.
        ids = rule_ids("It is one of the most influential explanations, and it has critics.")
        self.assertIn("structural.bare-pronoun-competing-antecedents", ids)
        self.assertNotIn("structural.and-it-repeated-subject", ids)


class TestProvenance(unittest.TestCase):
    def test_new_rules_are_known_and_documented(self):
        known = known_rule_ids()
        for rid in RULE_IDS.values():
            with self.subTest(rule_id=rid):
                self.assertIn(rid, known)
                self.assertIn(rid, PROVENANCE)


if __name__ == "__main__":
    unittest.main()
