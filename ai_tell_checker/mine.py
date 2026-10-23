"""Find words and phrases a target corpus overuses relative to a reference.

The review procedure in MAINTENANCE.md section 2 used to start from published
tell lists. Lists go stale fast: consecutive model versions share only 19-46%
of their tells (Graphite, "AI Tells: Opus 5.5 Update", October 2026). This
tool runs the comparison directly, in the spirit of excess-vocabulary studies
(Juzek, Ming & Hernandez, LREC 2026; Thelwall & Kousha, arXiv:2604.07565):
count n-grams in both corpora, smooth, and rank by the ratio of rates.

Typical use: target = a few thousand words of new model output on the
author's tasks; reference = the author's own published prose.

    python3 -m ai_tell_checker.mine --target out/*.md --reference mine/*.md

The output is a list of CANDIDATES. A ratio says a phrase is commoner in one
corpus; it does not say the phrase is bad writing. Every candidate still needs
negatives written in the target register before it becomes a rule.
"""
import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from . import rules

_TOKEN = re.compile(r"[a-z][a-z'’-]*")
_PATTERNS = ([p for p, _ in rules.TIER1] + [p for p, _ in rules.TIER2]
             + list(rules.TIER3_WORDS) + [p for p, _ in rules.TIER3_PHRASES]
             + [p for p, _ in rules.STRUCTURAL])


def _expand(paths) -> list:
    files = []
    for path in map(Path, paths):
        if path.is_dir():
            files.extend(sorted(p for p in path.rglob("*")
                                if p.suffix in (".md", ".txt") and p.is_file()))
        else:
            files.append(path)
    return files


def _ngrams(tokens: list, n: int):
    return (" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1))


def count(texts, sizes=(1, 2, 3)):
    """Return (n-gram counts, document frequencies, total tokens)."""
    counts, docs, total = Counter(), Counter(), 0
    for text in texts:
        tokens = _TOKEN.findall(text.lower())
        total += len(tokens)
        seen = set()
        for n in sizes:
            grams = [g for g in _ngrams(tokens, n)
                     if any(w not in rules.FUNCTION_WORDS for w in g.split())]
            counts.update(grams)
            seen.update(grams)
        docs.update(seen)
    return counts, docs, total


def compare(target_texts, reference_texts, sizes=(1, 2, 3), min_count=5,
            min_docs=3, min_ratio=2.0, top=50, smoothing=0.5) -> list:
    """Rank target n-grams by smoothed rate ratio against the reference."""
    t_counts, t_docs, t_total = count(target_texts, sizes)
    r_counts, _, r_total = count(reference_texts, sizes)
    out = []
    for gram, c in t_counts.items():
        if c < min_count or t_docs[gram] < min_docs:
            continue
        t_rate = (c + smoothing) / max(1, t_total)
        r_rate = (r_counts[gram] + smoothing) / max(1, r_total)
        ratio = t_rate / r_rate
        if ratio < min_ratio:
            continue
        out.append(dict(
            ngram=gram, target_count=c, target_docs=t_docs[gram],
            reference_count=r_counts[gram],
            target_per1k=round(1000 * c / max(1, t_total), 3),
            reference_per1k=round(1000 * r_counts[gram] / max(1, r_total), 3),
            ratio=round(ratio, 2), log2_ratio=round(math.log2(ratio), 2),
            already_covered=any(re.search(p, gram, re.I) for p in _PATTERNS),
        ))
    out.sort(key=lambda row: (-row["ratio"], -row["target_count"], row["ngram"]))
    return out[:top]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--target", nargs="+", required=True,
                    help="files or directories of the corpus to profile (.md/.txt)")
    ap.add_argument("--reference", nargs="+", required=True,
                    help="files or directories of the comparison corpus")
    ap.add_argument("--ngram", default="1,2,3", help="n-gram sizes, comma-separated")
    ap.add_argument("--min-count", type=int, default=5)
    ap.add_argument("--min-docs", type=int, default=3,
                    help="minimum target documents containing the n-gram, so one "
                         "document's topic words do not dominate")
    ap.add_argument("--min-ratio", type=float, default=2.0)
    ap.add_argument("--top", type=int, default=50)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    read = lambda files: [f.read_text(encoding="utf-8", errors="ignore") for f in files]
    target, reference = _expand(args.target), _expand(args.reference)
    if not target or not reference:
        ap.error("both --target and --reference need at least one .md or .txt file")
    try:
        sizes = tuple(int(n) for n in args.ngram.split(","))
    except ValueError:
        ap.error(f"--ngram must be comma-separated integers, got {args.ngram!r}")
    try:
        target_texts, reference_texts = read(target), read(reference)
    except OSError as exc:
        ap.error(str(exc))
    rows = compare(target_texts, reference_texts, sizes=sizes,
                   min_count=args.min_count, min_docs=args.min_docs,
                   min_ratio=args.min_ratio, top=args.top)
    if args.json:
        print(json.dumps(dict(target_files=len(target), reference_files=len(reference),
                              candidates=rows), indent=2))
    else:
        print(f"{len(rows)} candidate(s); {len(target)} target and "
              f"{len(reference)} reference file(s)\n")
        for row in rows:
            mark = "  (covered)" if row["already_covered"] else ""
            print(f"  {row['ratio']:>8.1f}x  {row['target_count']:>5}  "
                  f"{row['ngram']}{mark}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
