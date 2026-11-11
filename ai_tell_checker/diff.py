"""Check that a revision kept the source's claims.

A rewrite that clears findings can still change what a passage says: it drops
a number, turns "the drop is largest where chains are longest" into "long
chains cause the drop", or loses the "may" that carried the uncertainty. A
read-through misses these because the result reads fluently. This module
compares a source with its revision and reports what the edit lost and what
it invented. It is the mechanical half of step 6 of the review workflow in
docs/agent-workflow.md; it does not replace reading the two versions.

The idea follows the declauding skill's `declaude_diff.py` (v0.13.0, MIT
licence; MAINTENANCE.md section 14). This implementation is independent and
standard-library only.

Two kinds of check:

- Presence. Numbers (including dates and amounts), capitalised names,
  quotations, inline and fenced code, and link targets. An item in one version
  and not the other is reported as lost or invented.
- Count. Superlatives, scope words, negations, hedges and causal connectives.
  A change in the count is reported, because rewriting "the most common case"
  as "a common case" keeps every noun and drops the ranking.

A finding is a question, not a verdict: a rephrasing the counts cannot see
through ("did not" to "failed to") is waived with --waive.

    python3 -m ai_tell_checker.diff SOURCE.md REVISION.md
    python3 -m ai_tell_checker.diff SOURCE.md REVISION.md --json
    python3 -m ai_tell_checker.diff --git draft.md --ref HEAD     # HEAD vs working copy
    python3 -m ai_tell_checker.diff A.md B.md --waive negation --waive 1,240

Exit status 1 when anything unwaived is lost, invented or shifted; 0 otherwise.
"""
import argparse
import json
import re
import subprocess
import sys

from .slots import split_sentences

_FENCED = re.compile(r"^\s{0,3}(`{3,}|~{3,})[^\n]*\n.*?^\s{0,3}\1[ \t]*$", re.M | re.S)
_INLINE_CODE = re.compile(r"(`+)(.+?)\1", re.S)
_QUOTE = re.compile(r'"([^"\n]{3,}?)"|“([^”]{3,}?)”')
_LINK_TARGET = re.compile(r"\]\(\s*([^)\s]+)")
_URL = re.compile(r"https?://[^\s)>\]]+")
_NUMBER = re.compile(r"[£$€]?\w*\d[\w.,%/:-]*")
_NAME = re.compile(r"\b[A-Z][\w'’-]*")

_COUNTED = {
    "superlative": (r"\b(?:most|least|best|worst|only|largest|smallest|biggest|"
                    r"highest|lowest|longest|shortest|greatest|fastest|slowest|"
                    r"strongest|weakest|earliest|latest|newest|oldest|cheapest|"
                    r"dearest|commonest|rarest)\b"),
    "scope": (r"\b(?:all|every|each|any|always|some|many|few|several|entire|whole|"
              r"majority|minority|both|either|usually|often|sometimes|rarely)\b"),
    "negation": (r"\b(?:not|no|never|none|nor|cannot|without|nobody|nothing|"
                 r"nowhere|neither)\b|n['’]t\b"),
    "hedge": (r"\b(?:may|might|could|perhaps|possibly|probably|likely|unlikely|"
              r"appears?|appeared|seems?|seemed|suggests?|suggested|approximately|"
              r"roughly|estimated|broadly|largely|partly|tends?\s+to)\b"
              r"|\b(?:about|around|nearly|almost|up\s+to)\s+[£$€]?\d"),
    "causal": (r"\b(?:because|causes?|caused|causing|due\s+to|therefore|thus|hence|"
               r"so\s+that|results?\s+in|resulted\s+in|leads?\s+to|led\s+to|"
               r"drives?|drove|driven\s+by)\b"),
}
PRESENCE = ("numbers", "names", "quotations", "code", "links")
COUNTED = tuple(_COUNTED)
CATEGORIES = PRESENCE + COUNTED


def _strip_markup(text: str) -> str:
    text = _FENCED.sub(" ", text)
    text = _INLINE_CODE.sub(" ", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = _URL.sub(" ", text)
    return text


def _names(prose: str) -> set:
    """Capitalised words that are not merely sentence-initial, plus acronyms.
    A sentence-initial word counts when it is capitalised elsewhere too."""
    initial, inner = set(), set()
    # Headings and list items become sentences of their own.
    prose = re.sub(r"^\s{0,3}#{1,6}\s+(.*)$", r"\n\1.\n", prose, flags=re.M)
    prose = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$", r"\n\1\n", prose, flags=re.M)
    for para in re.split(r"\n\s*\n", prose):
        for sent in split_sentences(para):
            sent = re.sub(r"^[\"'“‘(\[*_#>\s]+", "", sent)
            words = list(_NAME.finditer(sent))
            for mo in words:
                word = mo.group(0).strip("'’-")
                if word == "I" or not word:
                    continue
                if mo.start() == 0 and not word.isupper():
                    initial.add(word)
                else:
                    inner.add(word)
    return inner | {w for w in initial if w in inner}


def features(text: str) -> dict:
    """Presence sets and construction counts for one version of a text."""
    quotes = {a or b for a, b in _QUOTE.findall(text)}
    code = {m.group(2).strip() for m in _INLINE_CODE.finditer(_FENCED.sub(" ", text))}
    code |= {m.group(0).strip() for m in _FENCED.finditer(text)}
    links = set(_LINK_TARGET.findall(text)) | set(_URL.findall(text))
    prose = _strip_markup(text)
    unquoted = _QUOTE.sub(" ", prose)
    numbers = {n.rstrip(".,;:-/") for n in _NUMBER.findall(unquoted)}
    numbers = {n for n in numbers if any(c.isdigit() for c in n)}
    counts = {cat: len(re.findall(pat, unquoted, re.I)) for cat, pat in _COUNTED.items()}
    return dict(numbers=numbers, names=_names(unquoted), quotations=quotes,
                code=code, links=links, counts=counts)


def compare(source: str, revision: str, waive=()) -> dict:
    """Return {"lost", "invented", "counts", "problems"} for a revision."""
    waive = set(waive or ())
    a, b = features(source), features(revision)
    lost, invented, problems = {}, {}, []
    for cat in PRESENCE:
        if cat in waive:
            continue
        gone = sorted(x for x in a[cat] - b[cat] if x not in waive)
        new = sorted(x for x in b[cat] - a[cat] if x not in waive)
        if gone:
            lost[cat] = gone
            problems.append(dict(category=cat, kind="lost", items=gone))
        if new:
            invented[cat] = new
            problems.append(dict(category=cat, kind="invented", items=new))
    counts = {cat: [a["counts"][cat], b["counts"][cat]] for cat in COUNTED}
    for cat, (before, after) in counts.items():
        if cat in waive or before == after:
            continue
        problems.append(dict(category=cat, kind="fewer" if after < before else "more",
                             before=before, after=after))
    return dict(lost=lost, invented=invented, counts=counts, problems=problems)


_EXPLAIN = {
    "superlative": "a ranking or extreme may have been dropped or added",
    "scope": "the claim may now cover more or fewer cases",
    "negation": "a negative may have been dropped, added or reversed",
    "hedge": "the degree of certainty may have changed",
    "causal": "a causal claim may have been invented or lost",
}


def format_report(res: dict) -> str:
    if not res["problems"]:
        return "No claims lost or invented."
    lines = []
    for p in res["problems"]:
        if p["kind"] in ("lost", "invented"):
            lines.append(f"{p['kind'].upper():<9}{p['category']}: " + "; ".join(p["items"]))
        else:
            lines.append(f"{'SHIFTED':<9}{p['category']}: {p['before']} -> {p['after']} "
                         f"({_EXPLAIN[p['category']]})")
    lines.append("\nCheck each item against both versions; waive a deliberate change "
                 "with --waive CATEGORY or --waive ITEM.")
    return "\n".join(lines)


def _git_show(path: str, ref: str) -> str:
    rel = subprocess.run(["git", "ls-files", "--full-name", "--", path],
                         capture_output=True, text=True, check=True).stdout.strip() or path
    return subprocess.run(["git", "show", f"{ref}:{rel}"], capture_output=True,
                          text=True, check=True).stdout


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Report what a revision lost or invented relative to its source.")
    ap.add_argument("files", nargs="*", help="SOURCE REVISION")
    ap.add_argument("--git", metavar="PATH",
                    help="compare PATH at --ref (the source) with the working copy")
    ap.add_argument("--ref", default="HEAD", help="git revision for --git (default HEAD)")
    ap.add_argument("--waive", action="append", default=[],
                    help=f"ignore a category ({', '.join(CATEGORIES)}) or one item; repeatable")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if args.git:
        source = _git_show(args.git, args.ref)
        with open(args.git, encoding="utf-8", errors="ignore") as fh:
            revision = fh.read()
    elif len(args.files) == 2:
        with open(args.files[0], encoding="utf-8", errors="ignore") as fh:
            source = fh.read()
        with open(args.files[1], encoding="utf-8", errors="ignore") as fh:
            revision = fh.read()
    else:
        ap.error("give SOURCE and REVISION, or --git PATH")

    res = compare(source, revision, waive=args.waive)
    if args.json:
        print(json.dumps(dict(schema_version=1, **res), indent=2))
    else:
        print(format_report(res))
    return 1 if res["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
