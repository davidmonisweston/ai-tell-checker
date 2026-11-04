"""Tests for the October 2026 research update (MAINTENANCE.md sections 11-12):
the Graphite Opus 5.5 candidates, the "moreover" demotion, the profile-only
em-dash advisory, the processing-cost metrics, the technical-agent profile,
the provenance table, the candidate miner, and evaluator origins and drift.

The positive and negative fixtures live in tests/adversarial_corpus.py
(OCTOBER_2026_CANDIDATES) and were written before the rules.
"""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from ai_tell_checker import cli, mine, provenance
from ai_tell_checker.checker import EMDASH_PER1K_DEFAULT_MAX, metrics, run
from ai_tell_checker.evaluate import CorpusError, _validate, evaluate
from ai_tell_checker.profiles import TECHNICAL_AGENT, Profile

sys.path.insert(0, os.path.dirname(__file__))
from adversarial_corpus import OCTOBER_2026_CANDIDATES as CANDIDATES  # noqa: E402
from adversarial_corpus import ECHO_PROPER_NAMES, TIER3_REINSTATED  # noqa: E402


def findings(text, profile=None):
    return run(text, profile=profile)[1]


def fires(text, label_fragment, profile=None):
    return [f for f in findings(text, profile) if label_fragment in f.label]


SHIPPED = {
    "more.than.a": "is more than a X",
    "why.x.matters": "bare importance flag",
    "another.layer": "adds another layer of",
}


class TestShippedCandidates(unittest.TestCase):
    def test_positives_fire_at_p2(self):
        for key, label in SHIPPED.items():
            for text in CANDIDATES[key]["pos"]:
                hit = fires(text, label)
                self.assertTrue(hit, (key, text))
                self.assertTrue(all(f.severity == "P2" for f in hit), (key, text))

    def test_negatives_are_silent(self):
        for key, label in SHIPPED.items():
            for text in CANDIDATES[key]["neg"]:
                self.assertFalse(fires(text, label), (key, text))

    def test_more_than_a_does_not_double_flag_negated_definition(self):
        text = "Mentoring is more than a perk, it is a retention strategy."
        self.assertFalse(fires(text, "uncontracted negated definition"))

    def test_withdrawn_candidates_stay_unflagged(self):
        # Recorded so the next survey does not reintroduce them by accident.
        for key in ("helpfulness", "evaluative.adjectives", "superlatives",
                    "animate.verb.physical", "byte.identical"):
            for text in CANDIDATES[key]["neg"]:
                gate = [f for f in findings(text) if f.severity in ("P0", "P1")]
                self.assertFalse(gate, (key, text, [f.label for f in gate]))


class TestMoreoverDemotion(unittest.TestCase):
    def test_moreover_is_advisory_with_unchanged_rule_id(self):
        hit = fires("Moreover, the sample was small.", "moreover")
        self.assertEqual([(f.severity, f.rule_id) for f in hit],
                         [("P2", "lexical.tier1.moreover")])

    def test_furthermore_alone_is_advisory(self):
        # Since 2026-11-04 every single tier-1 word is advisory; stacking is
        # the gate (MAINTENANCE.md section 13). The rule_id is unchanged.
        hit = fires("Furthermore, the sample was small.", "furthermore")
        self.assertEqual([(f.severity, f.rule_id) for f in hit],
                         [("P2", "lexical.tier1.furthermore")])

    def test_moreover_alone_passes_the_gate(self):
        self.assertFalse([f for f in findings("Moreover, the sample was small.")
                          if f.severity in ("P0", "P1")])


class TestCorpusDemotions(unittest.TestCase):
    """P1 rules that fired more often on clean human articles than on any
    current model in the Graphite corpus. Severity moves; rule_id does not."""

    def test_in_order_to_is_advisory(self):
        hit = fires("The council cut fees in order to attract shoppers.", "in order to")
        self.assertEqual([(f.severity, f.rule_id) for f in hit],
                         [("P2", "lexical.tier1.in-order-to")])

    def test_when_it_comes_to_is_advisory(self):
        hit = fires("When it comes to funding, the council has few options.",
                    "when it comes to")
        self.assertEqual([(f.severity, f.rule_id) for f in hit],
                         [("P2", "structural.when-it-comes-to")])


class TestTier3Reinstated(unittest.TestCase):
    def test_repeat_or_cluster_fires(self):
        for text in TIER3_REINSTATED["pos"]:
            labs = [f.category for f in findings(text)]
            self.assertTrue({"tier3-phrase", "tier3-phrase-cluster"} & set(labs), text)

    def test_single_use_is_silent(self):
        for text in TIER3_REINSTATED["neg"]:
            self.assertFalse([f for f in findings(text) if f.category.startswith("tier3")], text)

    def test_evaluative_adjectives_are_density_only(self):
        self.assertFalse([f for f in findings("The Commons was promised a meaningful vote.")
                          if f.category.startswith("tier")])


class TestEchoNameGuard(unittest.TestCase):
    def test_frame_echo_still_fires(self):
        for text in ECHO_PROPER_NAMES["pos"]:
            self.assertTrue(fires(text, "echoing sentence run"), text)

    def test_repeated_name_is_not_a_frame(self):
        for text in ECHO_PROPER_NAMES["neg"]:
            self.assertFalse(fires(text, "echoing sentence run"), text)


class TestRecalibratedRegister(unittest.TestCase):
    def test_punctuation_scarcity_waits_for_600_words(self):
        text = ("The plan was approved and the work began in spring "
                "and the team finished it before the summer break. ") * 25
        self.assertLess(metrics(text)["words"], 600)
        self.assertFalse(fires(text, "sparse punctuation"))
        self.assertTrue(fires(text * 3, "sparse punctuation"))

    def test_comma_scarcity_is_no_longer_a_signal(self):
        text = ("The plan was approved and the work began in spring "
                "and the team finished it (eventually) before the summer break; "
                "nobody complained. ") * 40
        self.assertFalse(fires(text, "sparse punctuation"))

    def test_economist_style_passage_is_not_flagged_for_register(self):
        human = ("Ministers say the scheme will pay for itself. It will not. "
                 "The Treasury's own figures, published in March, put the cost at "
                 "£2.4bn over five years; the savings, at best, are half that. "
                 "Officials privately concede the point. ") * 15
        labels = [f.label for f in findings(human)]
        for lab in ("long-word density", "Latinate/nominalisation density",
                    "uniform sentence length", "no short sentences"):
            self.assertNotIn(lab, labels)


class TestEmDashProfileOnly(unittest.TestCase):
    TEXT = ("Here are some ordinary filler words to pad the draft out. " * 20
            + "It works—mostly—and the team—wisely—shipped it.")

    def test_default_ruleset_does_not_rate_dashes(self):
        self.assertFalse(fires(self.TEXT, "em-dash"))

    def test_profile_cap_restores_the_advisory(self):
        profile = Profile(emdash_per1k_max=EMDASH_PER1K_DEFAULT_MAX)
        hit = fires(self.TEXT, "em-dash", profile)
        self.assertEqual([(f.severity, f.rule_id) for f in hit],
                         [("P2", "structural.em-dash-frequency.closed")])

    def test_profile_without_the_attribute_is_accepted(self):
        class Legacy:
            hedges = boosters = us_spellings = None
            tier1_allow = tier1_soft = set()
            soft_rate_per1k_max = 0.6

            def check_ranges(self, m):
                return []
        self.assertFalse(fires(self.TEXT, "em-dash", Legacy()))


class TestProcessingCostMetrics(unittest.TestCase):
    def test_reduced_relative_share(self):
        bare = metrics("It is the book she wrote. It is the song they love.")
        full = metrics("It is the book that she wrote. It is the song that they love.")
        self.assertEqual((bare["relative_bare"], bare["relative_that"]), (2, 0))
        self.assertEqual((full["relative_bare"], full["relative_that"]), (0, 2))
        self.assertEqual(bare["reduced_relative_share"], 1.0)
        self.assertEqual(full["reduced_relative_share"], 0.0)

    def test_hyphen_stack(self):
        self.assertGreater(metrics("The class-time shutdown requirement applies.")
                           ["hyphen_stack_per1k"], 0)
        self.assertEqual(metrics("The long-term plan is ready.")["hyphen_stack_per1k"], 0)

    def test_animate_verb_with_inanimate_subject(self):
        self.assertGreater(metrics("The docstring promises they are skipped.")
                           ["animate_verb_per1k"], 0)
        self.assertEqual(metrics("The docstring describes the flag.")["animate_verb_per1k"], 0)

    def test_lexical_density(self):
        m = metrics("The cat sat on the mat.")
        self.assertAlmostEqual(m["lexical_density"], 3 / 6)

    def test_metrics_do_not_create_findings(self):
        text = "It is the book she wrote. The docstring promises it."
        labels = [f.label for f in findings(text)]
        self.assertFalse([lab for lab in labels if "relative" in lab or "animate" in lab])


class TestTechnicalAgentProfile(unittest.TestCase):
    def test_gated_on_is_a_profile_advisory(self):
        for text in CANDIDATES["gated.on"]["pos"]:
            hit = fires(text, "gated on", TECHNICAL_AGENT)
            self.assertTrue(hit, text)
            self.assertEqual(hit[0].severity, "P2")
            self.assertTrue(hit[0].rule_id.startswith("profile.profile-advisory."))

    def test_gated_negatives_are_silent(self):
        for text in CANDIDATES["gated.on"]["neg"]:
            self.assertFalse(fires(text, "gated", TECHNICAL_AGENT), text)

    def test_default_ruleset_does_not_flag_gated_on(self):
        self.assertFalse(fires("Deployment is gated on CI.", "gated"))

    def test_us_spelling_advisory_is_off(self):
        text = "The color of the behavior panel is set in the program config."
        self.assertTrue(fires(text, "US spelling"))
        self.assertFalse(fires(text, "US spelling", TECHNICAL_AGENT))

    def test_robust_is_allowed_even_in_a_short_commit_message(self):
        text = ("Retry 503s with backoff so the client is robust to transient "
                "upstream failures during deploys.")
        self.assertTrue(fires(text, "robust"))
        self.assertFalse(fires(text, "robust", TECHNICAL_AGENT))

    def test_cli_profile_flag(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as fh:
            fh.write("Deployment is gated on CI.\n")
        try:
            out = io.StringIO()
            with redirect_stdout(out), self.assertRaises(SystemExit) as exit_:
                cli.main([fh.name, "--json", "--profile", "technical-agent"])
            report = json.loads(out.getvalue())
            self.assertEqual(exit_.exception.code, 0)
            self.assertEqual(report["profile"], "technical-agent")
            self.assertTrue(any(f["rule_id"].startswith("profile.profile-advisory.")
                                for f in report["findings"]))
        finally:
            os.unlink(fh.name)


class TestAdversarialReview(unittest.TestCase):
    """Defects reproduced by the second-model review of this batch."""

    def test_importance_flag_refuses_subject_clauses_and_the_noun(self):
        for text in ("Why consent matters to the analysis is disputed by the parties.",
                     "The panel considered why. Why none of it matters to the "
                     "claimant is set out below.",
                     "Why procedural matters now dominate the docket remains unexplained.",
                     "Why procedural matters in the county court take longer is unclear."):
            self.assertFalse(fires(text, "bare importance flag"), text)

    def test_importance_flag_reaches_list_items_and_trailing_phrases(self):
        # "1. Why timing matters" stays silent: the list number counts as
        # concrete evidence for the suppressible rules (MAINTENANCE.md 12).
        for text in ("- Why consent matters\n- Why timing matters",
                     "* Why timing matters",
                     "Here's why the vote matters to us all."):
            self.assertTrue(fires(text, "bare importance flag"), text)

    def test_more_than_a_takes_the_past_tense(self):
        for text in ("The bridge was more than a crossing; it was a lifeline for the valley.",
                     "The process was more than a formality — it was the trial itself."):
            self.assertTrue(fires(text, "is more than a X"), text)

    def test_more_than_a_quantities_and_new_subjects(self):
        for text in ("The charge is more than a pound a day; it is a significant cost.",
                     "The voyage is more than a fortnight at sea; it is a long passage.",
                     "The vote was more than a gesture. They are a majority now."):
            self.assertFalse(fires(text, "is more than a X"), text)

    def test_more_than_a_does_not_double_flag_trailing_demonstrative(self):
        self.assertFalse(fires("The plan is more than a list; it is the strategy.",
                               "is more than a X"))

    def test_layer_of_interest_is_finance(self):
        for text in ("The new regime adds an extra layer of interest on late payments.",
                     "Compounding adds a further layer of interest to the debt each month.",
                     "It adds another layer of complexity to the tax system, as the "
                     "OBR noted in 2024."):
            self.assertFalse(fires(text, "adds another layer of"), text)

    def test_gated_on_hyphen_and_clock_edge(self):
        for text in ("The channel is ligand-gated on binding of acetylcholine.",
                     "The signal is gated on the rising edge of the clock."):
            self.assertFalse(fires(text, "gated", TECHNICAL_AGENT), text)

    def test_hyphen_chain_is_linear(self):
        import time
        text = "The " + "-".join(["ab"] * 5000) + " end."
        start = time.perf_counter()
        metrics(text)
        self.assertLess(time.perf_counter() - start, 0.5)

    def test_scarcity_counts_raw_marks(self):
        text = ("The plan was approved and the work began in spring "
                "and the team finished it before the summer break. ") * 1300
        text += "One semicolon; one (bracket)."
        self.assertFalse(fires(text, "sparse punctuation"))

    def test_lexical_density_ignores_apostrophe_style(self):
        a = metrics("We don’t think it’s what they’re after.")["lexical_density"]
        b = metrics("We don't think it's what they're after.")["lexical_density"]
        self.assertAlmostEqual(a, b)

    def test_miner_reports_bad_arguments_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.md").write_text("text", encoding="utf-8")
            for argv in (["--target", str(Path(tmp, "a.md")), "--reference",
                          str(Path(tmp, "missing.md"))],
                         ["--target", str(Path(tmp, "a.md")), "--reference",
                          str(Path(tmp, "a.md")), "--ngram", "1,,2"]):
                with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), \
                        open(os.devnull, "w") as devnull:
                    import contextlib
                    with contextlib.redirect_stderr(devnull):
                        mine.main(argv)


class TestProvenance(unittest.TestCase):
    def test_every_entry_names_a_real_rule(self):
        self.assertEqual(sorted(set(provenance.PROVENANCE) - provenance.known_rule_ids()), [])

    def test_entries_are_well_formed(self):
        for rid, entry in provenance.PROVENANCE.items():
            self.assertEqual(set(entry), {"source", "models", "observed", "review_by"}, rid)
            self.assertTrue(entry["source"], rid)
            if entry["review_by"]:
                self.assertGreater(entry["review_by"], entry["observed"], rid)

    def test_scanner_ids_are_emitted_somewhere(self):
        # Guards the hand-written list against typos: every id must follow the
        # identifier scheme the checker uses.
        for rid in provenance.SCANNER_RULE_IDS:
            self.assertRegex(rid, r"^[a-z0-9]+(?:\.[a-z0-9-]+)+$")

    def test_report_lists_due_rules(self):
        rep = provenance.report("2027-02-01")
        self.assertIn("lexical.tier1.delve", rep["due_for_review"])
        self.assertNotIn("mechanical.chatbot-artifact", rep["due_for_review"])
        self.assertEqual(provenance.report("2026-10-23")["due_for_review"], {})


class TestMiner(unittest.TestCase):
    def test_finds_an_overused_phrase(self):
        target = ["This matters because the plan works. The team ships." for _ in range(6)]
        reference = ["The plan works and the team ships on time." for _ in range(6)]
        rows = mine.compare(target, reference, min_count=3, min_docs=3)
        grams = [row["ngram"] for row in rows]
        self.assertIn("matters because", grams)
        self.assertNotIn("plan works", grams)

    def test_marks_phrases_the_ruleset_already_covers(self):
        target = ["We delve into the data." for _ in range(6)]
        rows = mine.compare(target, ["We read the data."] * 6, min_count=3, min_docs=3)
        self.assertTrue(next(r for r in rows if r["ngram"] == "delve")["already_covered"])

    def test_cli_reads_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in (("t", "This matters because it works. "), ("r", "It works. ")):
                folder = Path(tmp, name)
                folder.mkdir()
                for i in range(4):
                    Path(folder, f"{i}.md").write_text(text * 3, encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                mine.main(["--target", str(Path(tmp, "t")), "--reference",
                           str(Path(tmp, "r")), "--json", "--min-count", "3"])
            self.assertIn("matters because",
                          [row["ngram"] for row in json.loads(out.getvalue())["candidates"]])


class TestEvaluatorOrigins(unittest.TestCase):
    BASE = dict(schema_version=1, repository="example", source_path="a.md",
                before_revision="a", after_revision="b",
                before="The report wants the reader to infer it. Moreover, it delves deep.",
                after="Readers must infer it.", classification="style_only",
                authorship_confidence="high", human_edit_confirmed=True)

    def test_draft_origin_is_validated(self):
        with self.assertRaises(CorpusError):
            _validate(dict(self.BASE, draft_origin="robot"), 1)
        with self.assertRaises(CorpusError):
            _validate(dict(self.BASE, meaning_preserved="yes"), 1)
        _validate(dict(self.BASE, draft_origin="model_edited_human"), 1)

    def test_report_breaks_down_by_origin_with_drift(self):
        records = [dict(self.BASE),
                   dict(self.BASE, draft_origin="model_edited_human",
                        edit_origin="human_directed", meaning_preserved=False)]
        report = evaluate(records)
        self.assertEqual(sorted(report["by_origin"]),
                         ["model_edited_human/human_directed", "model_generated/unknown"])
        edited = report["by_origin"]["model_edited_human/human_directed"]
        self.assertEqual(edited["meaning_not_preserved"], 1)
        self.assertIn("lexical_density", edited["mean_metric_drift"])
        self.assertIn("metric_drift", report["examples"][0])


if __name__ == "__main__":
    unittest.main()
