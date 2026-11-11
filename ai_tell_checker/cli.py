#!/usr/bin/env python3
"""CLI for the generic checker.

Use the library interface when supplying an author-specific profile.

Usage:
    python3 -m ai_tell_checker <draft.txt> [--quick] [--json] [--profile NAME]
    python3 -m ai_tell_checker <draft.txt> --slots [--json]

Exit code 0 if no P0/P1 findings, 1 otherwise (P2-only findings do not fail the gate).
--slots lists headings, openings, closers and one-sentence paragraphs for a
structural review (prompts/structural-review.md) and always exits 0.
"""
import argparse
import json
import sys

from . import __version__
from .checker import run
from .profiles import PROFILES
from .slots import extract_slots, format_slots


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint a draft for formulaic prose and production residue.")
    ap.add_argument("file")
    ap.add_argument("--quick", action="store_true", help="return P0+P1 findings only")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--profile", choices=sorted(PROFILES),
                    help="built-in register profile, e.g. technical-agent for "
                         "commit messages, PR descriptions and agent reports, "
                         "or technical-docs for READMEs and guides")
    ap.add_argument("--slots", action="store_true",
                    help="list headings, openings, closers and one-sentence "
                         "paragraphs for a structural review, instead of linting")
    args = ap.parse_args(argv)

    with open(args.file, encoding="utf-8", errors="ignore") as fh:
        text = fh.read()

    if args.slots:
        slots = extract_slots(text)
        if args.json:
            print(json.dumps(dict(schema_version=1, checker_version=__version__,
                                  slots=slots), indent=2))
        else:
            print(format_slots(slots))
        sys.exit(0)
    profile = PROFILES[args.profile] if args.profile else None
    m, findings = run(text, profile=profile, quick=args.quick)
    p0 = [f for f in findings if f.severity == "P0"]
    p1 = [f for f in findings if f.severity == "P1"]
    p2 = [f for f in findings if f.severity == "P2"]

    if args.json:
        print(json.dumps(dict(
            schema_version=1,
            checker_version=__version__,
            profile=args.profile,
            metrics=m,
            summary=dict(P0=len(p0), P1=len(p1), P2=len(p2),
                         gate_passed=not bool(p0 or p1)),
            findings=[f.as_dict() for f in findings],
        ), indent=2, default=str))
    else:
        print(f"Prose lint — {m['words']} words, {m['sentences']} sentences, TTR {m['ttr']:.2f}\n")
        for tier, items in (("P0 (production residue)", p0),
                            ("P1 (substantive/high-signal issues)", p1),
                            ("P2 (advisory polish)", p2)):
            if not items:
                continue
            print(f"  {tier}:")
            for f in items:
                print(f"    [{f.category}] {f.label} — {f.detail}")
            print()
        if not findings:
            print("  No tells found.\n")
        verdict = "PASS" if not (p0 or p1) else f"FAIL — {len(p0)} P0, {len(p1)} P1 finding(s)"
        print(f"  VERDICT: {verdict}")

    sys.exit(0 if not (p0 or p1) else 1)


if __name__ == "__main__":
    main()
