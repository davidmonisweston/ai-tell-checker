"""Evaluate before/after human edits stored as versioned JSONL."""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from . import __version__
from .checker import run


SCHEMA_VERSION = 1
CLASSIFICATIONS = {
    "style_only", "meaning_only", "mixed", "correction", "structure",
    "deletion", "uncertain",
}
CONFIDENCE = {"high", "medium", "low"}
CONFIDENCE_RANK = {"low": 0, "medium": 1, "high": 2}
EDIT_ORIGINS = {"human_typed", "human_directed", "mixed_human_model", "unknown"}
# Where the "before" text came from. Model-generated and model-edited text
# leave different traces (Shan, Lee & Hao, arXiv:2608.27855, EMNLP 2026: a
# model editing human prose mainly lowers lexical density, while generation
# raises entropy and lexical diversity), so results are reported per origin
# rather than pooled. Optional; defaults to "model_generated", which is what
# this corpus has always recorded.
DRAFT_ORIGINS = {"model_generated", "model_edited_human", "unknown"}
# Metrics whose before/after change is reported as stylistic drift. A model
# revision can shift register and stance while fixing findings (Abdulhai et
# al., arXiv:2603.18161; Sourati et al., Nature Human Behaviour, 2026), so the
# evaluator shows how far each kind of edit moved them.
DRIFT_METRICS = ("sent_cv", "lexical_density", "latinate_pct", "long_word_pct",
                 "comma_per1k", "ttr")
STYLE_CLASSES = {"style_only", "mixed", "structure", "deletion"}
REQUIRED = {
    "schema_version", "repository", "source_path", "before_revision",
    "after_revision", "before", "after", "classification",
    "authorship_confidence", "human_edit_confirmed",
}


class CorpusError(ValueError):
    pass


def _validate(record: dict, line_number: int) -> None:
    prefix = f"line {line_number}"
    missing = sorted(REQUIRED - record.keys())
    if missing:
        raise CorpusError(f"{prefix}: missing required fields: {', '.join(missing)}")
    if record["schema_version"] != SCHEMA_VERSION:
        raise CorpusError(
            f"{prefix}: schema_version must be {SCHEMA_VERSION}, got "
            f"{record['schema_version']!r}")
    if record["classification"] not in CLASSIFICATIONS:
        raise CorpusError(f"{prefix}: unknown classification {record['classification']!r}")
    if record["authorship_confidence"] not in CONFIDENCE:
        raise CorpusError(
            f"{prefix}: authorship_confidence must be high, medium, or low")
    if not isinstance(record["human_edit_confirmed"], bool):
        raise CorpusError(f"{prefix}: human_edit_confirmed must be a boolean")
    for name in ("repository", "source_path", "before_revision", "after_revision",
                 "before", "after"):
        if not isinstance(record[name], str):
            raise CorpusError(f"{prefix}: {name} must be a string")
    tendencies = record.get("tendencies", [])
    if (not isinstance(tendencies, list)
            or not all(isinstance(value, str) for value in tendencies)):
        raise CorpusError(f"{prefix}: tendencies must be a list of strings")
    edit_origin = record.get("edit_origin", "unknown")
    if edit_origin not in EDIT_ORIGINS:
        raise CorpusError(
            f"{prefix}: edit_origin must be one of {', '.join(sorted(EDIT_ORIGINS))}")
    draft_origin = record.get("draft_origin", "model_generated")
    if draft_origin not in DRAFT_ORIGINS:
        raise CorpusError(
            f"{prefix}: draft_origin must be one of {', '.join(sorted(DRAFT_ORIGINS))}")
    if "meaning_preserved" in record and not isinstance(record["meaning_preserved"], bool):
        raise CorpusError(f"{prefix}: meaning_preserved must be a boolean")
    if record["before"] == record["after"]:
        raise CorpusError(f"{prefix}: before and after text are identical")


def load_corpus(path: Path) -> list:
    records = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise CorpusError(f"line {line_number}: invalid JSON: {exc.msg}") from exc
            if not isinstance(record, dict):
                raise CorpusError(f"line {line_number}: each line must contain a JSON object")
            _validate(record, line_number)
            records.append(record)
    return records


def load_corpora(paths: list) -> list:
    records = []
    for path in paths:
        try:
            records.extend(load_corpus(path))
        except CorpusError as exc:
            raise CorpusError(f"{path}: {exc}") from exc
    ids = [example_id(record) for record in records]
    duplicates = sorted(value for value, count in Counter(ids).items() if count > 1)
    if duplicates:
        raise CorpusError(f"duplicate example_id values: {', '.join(duplicates)}")
    return records


def example_id(record: dict) -> str:
    """Return an explicit ID or a deterministic one for schema-v1 records."""
    if record.get("example_id"):
        return record["example_id"]
    material = "\0".join(str(record.get(name, "")) for name in (
        "repository", "source_path", "before_revision", "after_revision",
        "before", "after"))
    digest = hashlib.sha256(material.encode("utf-8")).hexdigest()[:12]
    repository = re.sub(r"[^a-z0-9]+", "-", record["repository"].lower()).strip("-")
    return f"{repository or 'example'}-{digest}"


def _finding_counts(text: str):
    m, findings = run(text)
    return (Counter(finding.rule_id for finding in findings),
            {finding.rule_id: finding.severity for finding in findings},
            m)


def _origin_key(record: dict) -> str:
    return (f"{record.get('draft_origin', 'model_generated')}/"
            f"{record.get('edit_origin', 'unknown')}")


def evaluate(records: list, include_unconfirmed: bool = False,
             minimum_confidence: str = None) -> dict:
    selected = [r for r in records
                if (r["human_edit_confirmed"] or include_unconfirmed)
                and (minimum_confidence is None
                     or CONFIDENCE_RANK[r["authorship_confidence"]]
                     >= CONFIDENCE_RANK[minimum_confidence])]
    removed_counts = Counter()
    added_counts = Counter()
    classifications = Counter()
    tendencies = Counter()
    confidences = Counter()
    repositories = Counter()
    edit_origins = Counter()
    tendency_coverage = defaultdict(Counter)
    by_origin = defaultdict(lambda: {"examples": 0, "fewer_P0_P1": 0, "same_P0_P1": 0,
                                     "more_P0_P1": 0, "meaning_not_preserved": 0,
                                     "drift": defaultdict(list)})
    results = []
    gate_better = gate_same = gate_worse = style_misses = 0

    for record in selected:
        before, before_severity, before_m = _finding_counts(record["before"])
        after, after_severity, after_m = _finding_counts(record["after"])
        drift = {name: round(after_m[name] - before_m[name], 4) for name in DRIFT_METRICS}
        removed = before - after
        added = after - before
        unchanged = before & after
        removed_counts.update(removed)
        added_counts.update(added)
        classifications[record["classification"]] += 1
        tendencies.update(record.get("tendencies", []))
        confidences[record["authorship_confidence"]] += 1
        repositories[record["repository"]] += 1
        edit_origins[record.get("edit_origin", "unknown")] += 1
        for tendency in record.get("tendencies", []):
            tendency_coverage[tendency]["examples"] += 1
            if removed:
                tendency_coverage[tendency]["with_removed_findings"] += 1
            if added:
                tendency_coverage[tendency]["with_added_findings"] += 1
            if not removed and not added:
                tendency_coverage[tendency]["no_finding_change"] += 1

        before_gate = sum(count for rule_id, count in before.items()
                          if before_severity[rule_id] in ("P0", "P1"))
        after_gate = sum(count for rule_id, count in after.items()
                         if after_severity[rule_id] in ("P0", "P1"))
        delta = after_gate - before_gate
        if delta < 0:
            gate_better += 1
        elif delta > 0:
            gate_worse += 1
        else:
            gate_same += 1
        if record["classification"] in STYLE_CLASSES and not removed and not added:
            style_misses += 1
        group = by_origin[_origin_key(record)]
        group["examples"] += 1
        group["fewer_P0_P1" if delta < 0 else "more_P0_P1" if delta > 0 else "same_P0_P1"] += 1
        if record.get("meaning_preserved") is False:
            group["meaning_not_preserved"] += 1
        for name, value in drift.items():
            group["drift"][name].append(value)

        results.append({
            "example_id": example_id(record),
            "repository": record["repository"],
            "source_path": record["source_path"],
            "before_revision": record["before_revision"],
            "after_revision": record["after_revision"],
            "classification": record["classification"],
            "authorship_confidence": record["authorship_confidence"],
            "human_edit_confirmed": record["human_edit_confirmed"],
            "edit_origin": record.get("edit_origin", "unknown"),
            "draft_origin": record.get("draft_origin", "model_generated"),
            "tendencies": record.get("tendencies", []),
            "before_rule_counts": dict(sorted(before.items())),
            "after_rule_counts": dict(sorted(after.items())),
            "removed_rule_counts": dict(sorted(removed.items())),
            "added_rule_counts": dict(sorted(added.items())),
            "unchanged_rule_counts": dict(sorted(unchanged.items())),
            "gate_finding_delta": delta,
            "metric_drift": drift,
        })

    return {
        "schema_version": 1,
        "checker_version": __version__,
        "corpus_records": len(records),
        "examples_evaluated": len(selected),
        "records_excluded": len(records) - len(selected),
        "selection": {
            "include_unconfirmed": include_unconfirmed,
            "minimum_confidence": minimum_confidence,
        },
        "classifications": dict(sorted(classifications.items())),
        "tendencies": dict(tendencies.most_common()),
        "authorship_confidence": dict(sorted(confidences.items())),
        "repositories": dict(repositories.most_common()),
        "edit_origins": dict(sorted(edit_origins.items())),
        "tendency_coverage": {
            tendency: dict(counts)
            for tendency, counts in sorted(tendency_coverage.items())
        },
        "directional_summary": {
            "fewer_P0_P1_after_edit": gate_better,
            "same_P0_P1_after_edit": gate_same,
            "more_P0_P1_after_edit": gate_worse,
            "style_examples_with_no_finding_change": style_misses,
        },
        "by_origin": {
            key: {
                **{k: v for k, v in group.items() if k != "drift"},
                "mean_metric_drift": {
                    name: round(sum(values) / len(values), 4)
                    for name, values in sorted(group["drift"].items())
                },
            }
            for key, group in sorted(by_origin.items())
        },
        "rules_removed_by_human_edits": dict(removed_counts.most_common()),
        "rules_added_by_human_edits": dict(added_counts.most_common()),
        "examples": results,
    }


def _print_text(report: dict) -> None:
    summary = report["directional_summary"]
    print(f"Human-edit evaluation — {report['examples_evaluated']} of "
          f"{report['corpus_records']} records evaluated")
    if report["records_excluded"]:
        print(f"  {report['records_excluded']} record(s) excluded by selection")
    print(f"  fewer P0/P1 after edit: {summary['fewer_P0_P1_after_edit']}")
    print(f"  same P0/P1 after edit:  {summary['same_P0_P1_after_edit']}")
    print(f"  more P0/P1 after edit:  {summary['more_P0_P1_after_edit']}")
    print("  style examples with no finding change: "
          f"{summary['style_examples_with_no_finding_change']}")
    if len(report["by_origin"]) > 1 or any(
            group["meaning_not_preserved"] for group in report["by_origin"].values()):
        print("\nBy draft/edit origin:")
        for key, group in report["by_origin"].items():
            print(f"  {key}: {group['examples']} example(s), fewer/same/more P0-P1 "
                  f"{group['fewer_P0_P1']}/{group['same_P0_P1']}/{group['more_P0_P1']}, "
                  f"meaning not preserved {group['meaning_not_preserved']}")
            drift = ", ".join(f"{name} {value:+.3f}"
                              for name, value in group["mean_metric_drift"].items())
            print(f"    mean drift: {drift}")
    if report["rules_removed_by_human_edits"]:
        print("\nRules most often removed by human edits:")
        for rule_id, count in report["rules_removed_by_human_edits"].items():
            print(f"  {count:>3}  {rule_id}")
    if report["rules_added_by_human_edits"]:
        print("\nRules introduced by human edits (false-positive candidates):")
        for rule_id, count in report["rules_added_by_human_edits"].items():
            print(f"  {count:>3}  {rule_id}")
    if report["tendency_coverage"]:
        print("\nChecker coverage by editorial tendency:")
        for tendency, counts in report["tendency_coverage"].items():
            print(f"  {tendency}: {counts.get('no_finding_change', 0)}/"
                  f"{counts['examples']} with no finding change")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Evaluate confirmed LLM-draft to human-edit JSONL pairs")
    parser.add_argument("corpus", type=Path, nargs="+",
                        help="one or more JSONL corpus files")
    parser.add_argument("--include-unconfirmed", action="store_true",
                        help="include candidates not yet confirmed by the human editor")
    parser.add_argument("--minimum-confidence", choices=("low", "medium", "high"),
                        help="exclude records below this authorship-confidence level")
    parser.add_argument("--json", action="store_true", help="machine-readable report")
    args = parser.parse_args(argv)
    try:
        records = load_corpora(args.corpus)
        report = evaluate(records, include_unconfirmed=args.include_unconfirmed,
                          minimum_confidence=args.minimum_confidence)
    except (OSError, CorpusError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_text(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
