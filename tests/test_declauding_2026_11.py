# -*- coding: utf-8 -*-
"""Rules and tools from the declauding comparison (MAINTENANCE.md section 14).

The fixtures live in tests/adversarial_corpus.py (DECLAUDING_2026_11) and were
written before the rules. Every positive must fire its rule and every negative
must stay silent for that rule.
"""
import os
import subprocess
import sys
import tempfile
import unittest

from ai_tell_checker.checker import run
from ai_tell_checker.diff import compare
from ai_tell_checker.profiles import PROFILES
from ai_tell_checker.provenance import PROVENANCE, known_rule_ids
from ai_tell_checker.slots import extract_slots

sys.path.insert(0, os.path.dirname(__file__))
from adversarial_corpus import DECLAUDING_2026_11 as CORPUS  # noqa: E402

AGENT = PROFILES["technical-agent"]
DOCS = PROFILES["technical-docs"]

# key -> (rule_id, profile)
RULES = {
    "chatbot.exclaim": ("mechanical.chatbot-artifact", None),
    "chatbot.offer": ("structural.chatbot-follow-up-offer-would-you-like-me-to-expand", None),
    "agent.flat_certainty": (
        "profile.profile-advisory.flat-certainty-adverb-provably-quietly", AGENT),
    "agent.juridical": (
        "profile.profile-advisory.juridical-register-verdict-carve-out", AGENT),
    "agent.verification": (
        "profile.profile-advisory.verification-compound-without-its-result-re-derived", AGENT),
    "agent.privative": (
        "profile.profile-advisory.privative-coinage-unguarded-unwired", AGENT),
    "docs.diff_anchored": (
        "profile.profile-advisory.documents-the-change-not-the-thing-we-now-use", DOCS),
    "heading.coy": ("structural.coy-heading-what-x-is-actually-for", None),
    "list.label_restates": ("structural.list-label-restated-by-its-item", None),
    "list.label_restates.reruled": ("structural.list-label-restated-by-its-item", None),
    "reuse": ("structural.construction-used-twice", None),
}


def rule_ids(text, profile=None):
    return {f.rule_id for f in run(text, profile=profile)[1]}


class TestCorpus(unittest.TestCase):
    def test_positives_fire(self):
        for key, (rid, profile) in RULES.items():
            for text in CORPUS[key]["pos"]:
                with self.subTest(rule=key, text=text):
                    self.assertIn(rid, rule_ids(text, profile))

    def test_negatives_stay_silent(self):
        for key, (rid, profile) in RULES.items():
            for text in CORPUS[key]["neg"]:
                with self.subTest(rule=key, text=text):
                    self.assertNotIn(rid, rule_ids(text, profile))

    def test_withdrawn_overview_candidate_does_not_fail_the_gate(self):
        for text in CORPUS["chatbot.overview"]["neg"]:
            gate = [f for f in run(text)[1] if f.severity in ("P0", "P1")]
            self.assertEqual(gate, [])


class TestPlacement(unittest.TestCase):
    def test_new_default_shapes_are_advisory_except_the_offer(self):
        for key in ("heading.coy", "list.label_restates", "reuse"):
            rid = RULES[key][0]
            for text in CORPUS[key]["pos"]:
                sev = {f.severity for f in run(text)[1] if f.rule_id == rid}
                with self.subTest(text=text):
                    self.assertEqual(sev, {"P2"})
        for text in CORPUS["chatbot.offer"]["pos"]:
            sev = {f.severity for f in run(text)[1] if f.rule_id == RULES["chatbot.offer"][0]}
            with self.subTest(text=text):
                self.assertEqual(sev, {"P1"})

    def test_profile_rules_do_not_run_by_default(self):
        for key in ("agent.flat_certainty", "agent.juridical", "agent.verification",
                    "agent.privative", "docs.diff_anchored"):
            rid = RULES[key][0]
            for text in CORPUS[key]["pos"]:
                with self.subTest(text=text):
                    self.assertNotIn(rid, rule_ids(text))

    def test_pull_requests_may_describe_the_change(self):
        rid = RULES["docs.diff_anchored"][0]
        for text in CORPUS["docs.diff_anchored"]["pos"]:
            with self.subTest(text=text):
                self.assertNotIn(rid, rule_ids(text, AGENT))

    def test_docs_profile_carries_the_agent_rules(self):
        rid = RULES["agent.verification"][0]
        self.assertIn(rid, rule_ids("I re-derived the threshold.", DOCS))

    def test_profile_advisories_are_p2(self):
        for key in ("agent.flat_certainty", "docs.diff_anchored"):
            rid, profile = RULES[key]
            for text in CORPUS[key]["pos"]:
                sev = {f.severity for f in run(text, profile=profile)[1] if f.rule_id == rid}
                self.assertEqual(sev, {"P2"})

    def test_repeated_profile_advisory_is_counted(self):
        rid, profile = RULES["agent.privative"]
        text = "The hook is unwired. The second hook is unwired too."
        hits = [f for f in run(text, profile=profile)[1] if f.rule_id == rid]
        self.assertEqual(len(hits), 1)
        self.assertTrue(hits[0].detail.startswith("×2"))

    def test_reuse_names_the_construction(self):
        text = CORPUS["reuse"]["pos"][0]
        hits = [f for f in run(text)[1] if f.rule_id == RULES["reuse"][0]]
        self.assertIn("turns out", hits[0].detail)

    def test_every_new_rule_is_known_and_documented(self):
        known = known_rule_ids()
        for rid, _ in RULES.values():
            with self.subTest(rule=rid):
                self.assertIn(rid, known)
                self.assertIn(rid, PROVENANCE)


class TestDiff(unittest.TestCase):
    SOURCE = ("The drop is largest where chains are longest. In 2025 the trust "
              "may have served 1,240 families across Leeds, according to Smith "
              "(2024). It did not reach every school.")

    def test_faithful_rewrite_reports_nothing(self):
        rewrite = ("The drop is largest where chains are longest. According to "
                   "Smith (2024), the trust may have served 1,240 families across "
                   "Leeds in 2025. It did not reach every school.")
        self.assertEqual(compare(self.SOURCE, rewrite)["problems"], [])

    def test_lost_number_and_invented_name(self):
        rewrite = ("The drop is largest where chains are longest. In 2025 the trust "
                   "may have served families across Leeds and Bradford, according "
                   "to Smith (2024). It did not reach every school.")
        res = compare(self.SOURCE, rewrite)
        self.assertIn("1,240", res["lost"]["numbers"])
        self.assertIn("Bradford", res["invented"]["names"])

    def test_dropped_superlative_hedge_and_negation(self):
        rewrite = ("Long chains cause the drop. In 2025 the trust served 1,240 "
                   "families across Leeds, according to Smith (2024). It reached "
                   "every school.")
        res = compare(self.SOURCE, rewrite)
        cats = {p["category"] for p in res["problems"]}
        self.assertTrue({"superlative", "hedge", "negation", "causal"} <= cats)

    def test_waive(self):
        rewrite = self.SOURCE.replace("1,240", "about 1,200")
        res = compare(self.SOURCE, rewrite, waive=["numbers", "hedge"])
        self.assertEqual(res["problems"], [])

    def test_quotations_and_code_must_survive(self):
        src = 'The guide says "write for the reader first" and sets `max_retries`.'
        res = compare(src, "The guide says to write for the reader and sets the retry limit.")
        self.assertIn("quotations", res["lost"])
        self.assertIn("code", res["lost"])

    def test_cli_exit_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = os.path.join(tmp, "a.md"), os.path.join(tmp, "b.md")
            with open(a, "w", encoding="utf-8") as fh:
                fh.write(self.SOURCE)
            with open(b, "w", encoding="utf-8") as fh:
                fh.write(self.SOURCE.replace("1,240", "1,420"))
            proc = subprocess.run([sys.executable, "-m", "ai_tell_checker.diff", a, b],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("1,240", proc.stdout)
            same = subprocess.run([sys.executable, "-m", "ai_tell_checker.diff", a, a],
                                  capture_output=True, text=True)
            self.assertEqual(same.returncode, 0)


class TestSlots(unittest.TestCase):
    TEXT = ("# Retry policy\n\nThe scheduler retries three times. It waits two "
            "seconds between tries. That is the whole point.\n\n"
            "## What the cache is actually for\n\nAnd then everything broke.\n\n"
            "```\n# not a heading\n```\n\n"
            "Sessions live in Redis. They expire after a day.\n")

    def test_kinds(self):
        slots = extract_slots(self.TEXT)
        by_kind = {}
        for s in slots:
            by_kind.setdefault(s["kind"], []).append(s["text"])
        self.assertEqual(by_kind["heading"], ["Retry policy", "What the cache is actually for"])
        self.assertEqual(by_kind["opening"], ["The scheduler retries three times."])
        self.assertIn("That is the whole point.", by_kind["closer"])
        self.assertIn("They expire after a day.", by_kind["closer"])
        self.assertEqual(by_kind["single-sentence paragraph"], ["And then everything broke."])

    def test_cli_slots_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "d.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(self.TEXT)
            proc = subprocess.run([sys.executable, "-m", "ai_tell_checker", path,
                                   "--slots", "--json"], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0)
            self.assertIn('"kind": "heading"', proc.stdout)


if __name__ == "__main__":
    unittest.main()
