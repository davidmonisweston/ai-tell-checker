import json
import tempfile
import unittest
from pathlib import Path

from ai_tell_checker import run
from ai_tell_checker.evaluate import (CorpusError, evaluate, example_id,
                                      load_corpora, load_corpus)


def record(**overrides):
    value = {
        "schema_version": 1,
        "repository": "example",
        "source_path": "docs/example.md",
        "before_revision": "abc123",
        "after_revision": "def456",
        "before": "We leverage robust systems.",
        "after": "We use dependable systems.",
        "classification": "style_only",
        "authorship_confidence": "high",
        "human_edit_confirmed": True,
    }
    value.update(overrides)
    return value


class TestFindingIdentifiers(unittest.TestCase):
    def test_finding_has_stable_rule_id_and_dict(self):
        finding = next(f for f in run("We leverage the existing system.")[1]
                       if f.label == "leverage")
        self.assertEqual(finding.rule_id, "lexical.tier1.leverage")
        self.assertEqual(finding.as_dict()["rule_id"], finding.rule_id)

    def test_dynamic_hidden_unicode_uses_one_rule_id(self):
        ids = {run("text\u200b")[1][0].rule_id, run("text\u202e")[1][0].rule_id}
        self.assertEqual(ids, {"mechanical.hidden-unicode"})


class TestCorpusEvaluation(unittest.TestCase):
    def test_loads_jsonl_and_rejects_identical_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "corpus.jsonl"
            path.write_text(json.dumps(record()) + "\n", encoding="utf-8")
            self.assertEqual(len(load_corpus(path)), 1)

            path.write_text(json.dumps(record(before="same", after="same")) + "\n",
                            encoding="utf-8")
            with self.assertRaisesRegex(CorpusError, "identical"):
                load_corpus(path)

    def test_combines_multiple_corpora(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "one.jsonl"
            second = Path(directory) / "two.jsonl"
            first.write_text(json.dumps(record(repository="one")) + "\n",
                             encoding="utf-8")
            second.write_text(json.dumps(record(repository="two")) + "\n",
                              encoding="utf-8")
            self.assertEqual(len(load_corpora([first, second])), 2)

    def test_schema_v1_gets_deterministic_example_id(self):
        first = example_id(record())
        self.assertEqual(first, example_id(record()))
        self.assertTrue(first.startswith("example-"))
        self.assertEqual(example_id(record(example_id="manual-1")), "manual-1")

    def test_unconfirmed_excluded_by_default(self):
        records = [record(), record(human_edit_confirmed=False,
                                    before="We utilize it.", after="We use it.")]
        report = evaluate(records)
        self.assertEqual(report["examples_evaluated"], 1)
        self.assertEqual(report["records_excluded"], 1)

    def test_can_filter_unconfirmed_candidates_by_confidence(self):
        records = [record(human_edit_confirmed=False),
                   record(human_edit_confirmed=False, authorship_confidence="medium",
                          before="We utilize it.", after="We use it.")]
        report = evaluate(records, include_unconfirmed=True, minimum_confidence="high")
        self.assertEqual(report["examples_evaluated"], 1)
        self.assertEqual(report["records_excluded"], 1)

    def test_reports_rules_removed_and_false_positive_candidates(self):
        # Three stock words in one sentence, because a single tier-1 word is
        # advisory since 2026-11-04 and this test counts P0/P1 changes.
        stacked = "We leverage robust, seamless systems."
        records = [
            record(before=stacked),
            record(before="We use the system.", after=stacked,
                   classification="meaning_only"),
        ]
        report = evaluate(records)
        expected = {"lexical.tier1.leverage": 1, "lexical.tier1.robust": 1,
                    "lexical.tier1.seamless": 1, "lexical.tier1.stack": 1}
        self.assertEqual(report["rules_removed_by_human_edits"], expected)
        self.assertEqual(report["rules_added_by_human_edits"], expected)
        self.assertEqual(report["directional_summary"]["fewer_P0_P1_after_edit"], 1)
        self.assertEqual(report["directional_summary"]["more_P0_P1_after_edit"], 1)

    def test_style_edit_with_no_checker_change_is_a_miss_candidate(self):
        report = evaluate([record(before="This sentence is rather long.",
                                  after="This is a long sentence.",
                                  tendencies=["verbosity"])])
        self.assertEqual(
            report["directional_summary"]["style_examples_with_no_finding_change"], 1)
        self.assertEqual(report["tendencies"], {"verbosity": 1})
        self.assertEqual(report["tendency_coverage"]["verbosity"],
                         {"examples": 1, "no_finding_change": 1})

    def test_rejects_unknown_edit_origin(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "corpus.jsonl"
            path.write_text(json.dumps(record(edit_origin="assistant_guess")) + "\n",
                            encoding="utf-8")
            with self.assertRaisesRegex(CorpusError, "edit_origin"):
                load_corpus(path)

    def test_repeated_findings_are_counted(self):
        item = record(
            before="We harness tools and foster teams.\n\n"
                   "We harness tools and foster teams.",
            after="We harness tools and foster teams.\n\n"
                  "We use tools and support teams.")
        report = evaluate([item])
        example = report["examples"][0]
        self.assertEqual(example["before_rule_counts"]["lexical.tier2.cluster"], 2)
        self.assertEqual(example["removed_rule_counts"],
                         {"lexical.tier2.cluster": 1})


if __name__ == "__main__":
    unittest.main()
