"""Where each rule's evidence came from, and when it should be looked at again.

Model habits turn over quickly: consecutive model versions share only 19-46%
of their tells (Graphite, "AI Tells: Opus 5.5 Update", October 2026), and the
em-dash habit that one rule was built on vanished in a single release. The
source and date of each rule used to live only in code comments. This table
keeps them in a form a script can check, keyed on the public `rule_id`.

    python3 -m ai_tell_checker.provenance            # what is due, what is undocumented
    python3 -m ai_tell_checker.provenance --json

Fields:
    source     the study, survey or audit the rule rests on
    models     the models the evidence describes ("" when not model-specific)
    observed   when the evidence was gathered or the rule last re-examined
    review_by  when to re-check it against current models and human prose;
               None for production residue, which does not decay

A rule missing from the table is not wrong; it has no recorded evidence date.
Add an entry when you touch a rule. MAINTENANCE.md section 2 has the review
procedure; `python3 -m ai_tell_checker.mine` produces candidates for it.
"""
import argparse
import datetime
import json
import sys

from . import profiles as _profiles
from . import rules
from .identifiers import rule_id_for
from .profiles import PROFILES

ECONOMIST = "The Economist, 'How to spot AI writing' (July 2026)"
SURVEY_2026_07 = ("July 2026 survey of open-source tell lists (slopless, stop-slop, "
                  "no-ai-slop, humanizer, avoid-ai-writing, vale-ai-tells)")
CLICHE = ("Simon Willison's LLM cliche highlighter, incl. Wikipedia "
          "'Signs of AI writing' (surveyed 2026-08-28)")
WIKIPEDIA = "Wikipedia 'Signs of AI writing' catalogue (worked 2026-08-28)"
GRAPHITE_09 = "Graphite, 'AI tells' (September 2026)"
GRAPHITE_10 = ("Graphite, 'AI Tells: Opus 5.5 Update' (1 October 2026); parallel "
               "corpus re-measured here, MAINTENANCE.md section 12")
PRIVATE_AUDIT = "Private human-edit audit (2026-08-13)"
CLAUDISH = "Waterloo News, 'What is Claudish?' (8 September 2026)"
THELWALL = "Thelwall & Kousha, arXiv:2604.07565 (April 2026)"
DECLAUDING = ("declauding skill v0.13.0 register, MIT licence (9 November 2026; "
              "compared 2026-11-11, MAINTENANCE.md section 14)")
LOAD_BEARING = ("load-bearing GitHub pull-request corpus as reported by declauding, "
                "461,121 descriptions, January 2025 to August 2026")
RULING_SET = ("Blind ruling exercise: one editor, 82 sentences, Tell/Fine/Unsure "
              "without sight of the checker (4 November 2026; MAINTENANCE.md section 13)")

GRAPHITE_09_MODELS = ("GPT-4.1, GPT-5, GPT-5.6 Sol, GPT-6 Astra, Claude Opus 4, "
                      "4.6 and 5, Gemini 2.5 Pro and 3.1 Pro")
GRAPHITE_10_MODELS = GRAPHITE_09_MODELS + ", Claude Opus 5.5"
ECONOMIST_MODELS = "ChatGPT-5.6, Claude Sonnet 5, Gemini 3.5 Flash, Grok 4.5"


def _entry(source, models, observed, review_by):
    return dict(source=source, models=models, observed=observed, review_by=review_by)


def _structural(*labels):
    return [rule_id_for("structural", label) for label in labels]


# Fixed identifiers emitted by scanners rather than by a rules.py list.
SCANNER_RULE_IDS = {
    "mechanical.hidden-unicode",
    "credibility.quality-conclusion-despite-no-quality-appraisal",
    "credibility.representative-conclusion-from-selectively-included-studies",
    "credibility.stacked-causal-absolutes",
    "lexical.tier1.stack", "lexical.tier2.cluster", "lexical.tier3.density", "lexical.tier3.phrase-cluster",
    "spelling.possible-us-spelling",
    "structural.em-dash-frequency.closed", "structural.em-dash-frequency.total",
    "structural.co-occurring-constructions-in-one-sentence",
    "structural.abstraction-stacking", "structural.clause-chain-overload",
    "structural.mixed-metaphor-cluster", "structural.unanchored-comparison-the-difference",
    "structural.echoing-sentence-run", "structural.stacked-rhetorical-questions",
    "structural.repeated-sentence-openers-anaphora", "structural.inline-boldface-overuse",
    "structural.skipped-heading-level", "structural.multiple-level-1-headings",
    "structural.sweeping-absolute-hyperbole", "structural.indicate-address-metaphor-overuse",
    "structural.comma-and-overuse", "structural.figurative-meet-overuse",
    "structural.bare-demonstrative-openers-this-means",
    "structural.bare-pronoun-competing-antecedents",
    "structural.construction-used-twice",
    "stylometric.uniform-sentence-length", "stylometric.no-short-sentences",
    "stylometric.sparse-punctuation", "stylometric.long-word-density",
    "stylometric.latinate-nominalisation-density",
    "stylometric.low-vocabulary-diversity-ttr", "stylometric.uniform-paragraph-length",
}


def known_rule_ids() -> set:
    """Every rule_id the default ruleset and the built-in profiles can emit,
    except per-label families whose ids are generated at run time."""
    ids = set(SCANNER_RULE_IDS)
    for category, table in (("mechanical", rules.MECHANICAL),
                            ("credibility", rules.CREDIBILITY),
                            ("tier1", rules.TIER1),
                            ("tier3-phrase", rules.TIER3_PHRASES),
                            ("structural", rules.STRUCTURAL)):
        ids.update(rule_id_for(category, label) for _, label in table)
    for profile in PROFILES.values():
        ids.update(rule_id_for("profile-advisory", label)
                   for _, label in profile.advisory_patterns())
        ids.update(rule_id_for("profile-hard-tell", label)
                   for _, label in profile.hard_tell_patterns())
    return ids


PROVENANCE = {}

# Production residue: true whenever it appears, so it has no review date.
for _, _label in rules.MECHANICAL:
    PROVENANCE[rule_id_for("mechanical", _label)] = _entry(
        SURVEY_2026_07, "", "2026-07", None)
PROVENANCE[rule_id_for("mechanical", "chatbot citation-markup leak")] = _entry(
    CLICHE + "; " + WIKIPEDIA, "ChatGPT, Gemini, DeepSeek exports", "2026-08-28", None)
PROVENANCE["mechanical.hidden-unicode"] = _entry(SURVEY_2026_07, "", "2026-07", None)

# Tier-1 vocabulary. Word lists decay fastest of anything here, so six months.
for _, _label in rules.TIER1:
    PROVENANCE[rule_id_for("tier1", _label)] = _entry(
        SURVEY_2026_07, "2023-2025 ChatGPT and Claude output", "2026-07", "2027-01")
PROVENANCE["lexical.tier1.moreover"] = _entry(
    THELWALL + "; " + GRAPHITE_10 + " (demoted to P2)", GRAPHITE_10_MODELS,
    "2026-10-23", "2027-04")
PROVENANCE["lexical.tier1.load-bearing-claude-metaphor"] = _entry(
    SURVEY_2026_07 + "; " + CLAUDISH, "Claude Code (2026)", "2026-10-23", "2027-04")
PROVENANCE["lexical.tier1.underscore"] = _entry(
    SURVEY_2026_07 + "; " + THELWALL, "", "2026-10-23", "2027-04")
PROVENANCE["lexical.tier1.genuinely-genuine-intensifier"] = _entry(
    SURVEY_2026_07 + "; " + GRAPHITE_10 + " (declining in Opus 5.5)",
    GRAPHITE_10_MODELS, "2026-10-23", "2027-04")

# Register and rhythm measures calibrated on The Economist's human prose.
for _rid in ("stylometric.uniform-sentence-length", "stylometric.no-short-sentences",
             "stylometric.sparse-punctuation", "stylometric.long-word-density",
             "stylometric.latinate-nominalisation-density", "lexical.tier3.density"):
    PROVENANCE[_rid] = _entry(ECONOMIST, ECONOMIST_MODELS, "2026-07", "2027-07")

# The em-dash advisory is profile-only since 2026-10-23.
for _rid in ("structural.em-dash-frequency.closed", "structural.em-dash-frequency.total"):
    PROVENANCE[_rid] = _entry(ECONOMIST + "; " + GRAPHITE_10, GRAPHITE_10_MODELS,
                              "2026-10-23", "2027-04")

# The cliche-highlighter and Wikipedia batches.
for _rid in _structural(
        "negative parallelism (\"not just X, but Y\")",
        "challenges-and-outlook boilerplate",
        "promotional travel-brochure boilerplate",
        "\"evolving landscape\" scene-setter",
        "\"sit with that\" reflective imperative",
        "\"you already know\" reader appeal",
        "\"the punchline is\" reveal",
        "\"that's not nothing\" understatement",
        "\"don't take my word for it\"",
        "\"don't VERB it — VERB it\" reframing",
        "\"is the whole/entire X\" pointer",
        "\"that's the part\" pointer",
        "\"the only X I trust\" superlative",
        "\"turns out\" revelation opener",
        "dev-blog simplicity boilerplate",
        "\"X is dead\" obituary headline",
        "\"is real, and …\" affirmation",
        "\"that's why X mattered\" coda",
        "stranded auxiliary contrast",
        "participle sentence tail (\"…, highlighting the …\")"):
    PROVENANCE[_rid] = _entry(CLICHE, "", "2026-08-28", "2027-08")
for _rid in _structural("significance inflation", "\"Additionally,\" opener") + [
        "structural.inline-boldface-overuse", "structural.skipped-heading-level",
        "structural.multiple-level-1-headings", "structural.echoing-sentence-run",
        "structural.stacked-rhetorical-questions"]:
    PROVENANCE[_rid] = _entry(WIKIPEDIA, "", "2026-08-28", "2027-08")

# The private human-edit audit.
for _rid in ["structural.clause-chain-overload", "structural.mixed-metaphor-cluster",
             "structural.unanchored-comparison-the-difference"] + _structural(
        "cross-sentence antithesis restatement", "draft-process self-reference",
        "qualification-as-point coda (\"the hedge is the point\")"):
    PROVENANCE[_rid] = _entry(PRIVATE_AUDIT, "", "2026-08-13", "2027-08")

# Graphite batches.
for _rid in _structural(
        "uncontracted negated definition (\"is not simply X; it is a Y\")",
        "\"feels less like X and more like Y\" reframing"):
    PROVENANCE[_rid] = _entry(GRAPHITE_09, GRAPHITE_09_MODELS, "2026-09-17", "2027-03")
for _rid in _structural(
        "bare importance flag (\"This matters because\")",
        "\"is more than a X; it is a Y\" reframing",
        "\"adds another layer of\" abstraction"):
    PROVENANCE[_rid] = _entry(GRAPHITE_10, GRAPHITE_10_MODELS, "2026-10-23", "2027-04")

# Rules re-measured on the Graphite corpus on 2026-10-23 (MAINTENANCE.md
# section 12): demoted, recalibrated, or added.
for _rid in (["lexical.tier1.in-order-to", "structural.when-it-comes-to",
              "structural.echoing-sentence-run",
              "stylometric.low-vocabulary-diversity-ttr"]
             + [rule_id_for("tier3-phrase", label)
                for label in ("looking ahead", "rather than simply/merely",
                              "what comes next")]):
    PROVENANCE[_rid] = _entry(GRAPHITE_10, GRAPHITE_10_MODELS, "2026-10-23", "2027-04")
for _rid in ("stylometric.uniform-sentence-length", "stylometric.no-short-sentences",
             "stylometric.sparse-punctuation", "stylometric.long-word-density",
             "stylometric.latinate-nominalisation-density", "lexical.tier3.density"):
    PROVENANCE[_rid] = _entry(ECONOMIST + "; recalibrated on " + GRAPHITE_10,
                              ECONOMIST_MODELS + "; " + GRAPHITE_10_MODELS,
                              "2026-10-23", "2027-04")

# The November 2026 ruling set. One reader's rulings, so a year at most before
# a second reader or a corpus measurement confirms or withdraws them.
for _rid in _structural(
        "object that speaks (\"the soil remembers\")",
        "\", and it\" repeated subject",
        "ideas that compete (\"two theories compete\")",
        "split reversal (\"It is not. It is Y.\")") + ["lexical.tier1.stack"]:
    PROVENANCE[_rid] = _entry(RULING_SET, "", "2026-11-04", "2027-05")

# The technical-agent profile.
for _profile in PROFILES.values():
    for _, _label in _profile.advisory_patterns():
        PROVENANCE[rule_id_for("profile-advisory", _label)] = _entry(
            CLAUDISH, "Claude Code (2026)", "2026-10-23", "2027-04")

# The declauding comparison, 2026-11-11 (MAINTENANCE.md section 14). The
# agent-register rules rest on a pull-request corpus the skill cites; the
# rest on the skill's register, checked here against negatives written first.
for _label in (_profiles.FLAT_CERTAINTY[1], _profiles.JURIDICAL[1],
               _profiles.VERIFICATION[1], _profiles.PRIVATIVE[1]):
    PROVENANCE[rule_id_for("profile-advisory", _label)] = _entry(
        DECLAUDING + "; " + LOAD_BEARING + "; " + CLAUDISH,
        "coding agents writing pull-request descriptions (2025-2026)",
        "2026-11-11", "2027-05")
PROVENANCE[rule_id_for("profile-advisory", _profiles.DIFF_ANCHORED[1])] = _entry(
    DECLAUDING, "", "2026-11-11", "2027-05")
for _rid in _structural(
        "chatbot follow-up offer (\"Would you like me to expand…\")",
        "coy heading (\"What X is actually for\")",
        "list label restated by its item") + ["structural.construction-used-twice"]:
    PROVENANCE[_rid] = _entry(DECLAUDING, "", "2026-11-11", "2027-05")


def report(as_of: str) -> dict:
    known = known_rule_ids()
    due = {rid: entry for rid, entry in sorted(PROVENANCE.items())
           if entry["review_by"] and entry["review_by"] <= as_of}
    return dict(
        as_of=as_of, rules=len(known), documented=len(set(PROVENANCE) & known),
        due_for_review=due,
        undocumented=sorted(known - set(PROVENANCE)),
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description="List rules due for evidence review.")
    ap.add_argument("--as-of", default=datetime.date.today().isoformat(),
                    help="date to compare review_by against (YYYY-MM-DD)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    rep = report(args.as_of)
    if args.json:
        print(json.dumps(rep, indent=2))
        return 0
    print(f"{rep['documented']} of {rep['rules']} rules have recorded provenance "
          f"(as of {rep['as_of']}).\n")
    print(f"Due for review: {len(rep['due_for_review'])}")
    for rid, entry in rep["due_for_review"].items():
        print(f"  {rid}  (review by {entry['review_by']}; {entry['source']})")
    print(f"\nNo provenance recorded: {len(rep['undocumented'])}")
    for rid in rep["undocumented"]:
        print(f"  {rid}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
