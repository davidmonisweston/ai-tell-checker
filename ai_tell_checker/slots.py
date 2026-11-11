"""Extract the places where staging shapes sit, for a separate reviewer.

Regular expressions miss most staged structure: the aphoristic closing
sentence, the heading that grades its section, the one-line paragraph used as a
drum roll. Those shapes sit in a few predictable places. This module lists
them so that a reviewer, a person or a model that did not write the draft, can
read them in one short packet. The idea comes from the declauding skill's
structural review (v0.13.0, MIT licence; MAINTENANCE.md section 14). The
reviewing instructions are in prompts/structural-review.md.

    python3 -m ai_tell_checker draft.md --slots          # readable list
    python3 -m ai_tell_checker draft.md --slots --json   # for automation

Slot kinds:
    heading                    every Markdown heading (ATX or setext)
    opening                    the first sentence of the document's body
    closer                     the last sentence of each paragraph of two or
                               more sentences
    single-sentence paragraph  a paragraph of exactly one sentence

Fenced code, blockquotes, tables and list items are skipped: they are not
running prose. Line numbers are 1-based and point at the start of the block.
"""
import re

_FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_ATX = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_SETEXT = re.compile(r"^\s{0,3}(=+|-{2,})\s*$")
_NOT_PROSE = re.compile(r"^\s*(?:[-*+]\s|\d+[.)]\s|>|\||<)")
# A sentence ends at . ! or ? (optionally followed by a closing quote or
# bracket) before whitespace and a capital, a digit or an opening quote.
_SENT_END = re.compile(r"(?<=[.!?])[\"'”’)\]]?\s+(?=[\"'“‘(\[]?[A-Z0-9])")


def split_sentences(paragraph: str) -> list:
    text = re.sub(r"\s+", " ", paragraph).strip()
    if not text:
        return []
    return [s.strip() for s in _SENT_END.split(text) if s.strip()]


def _blocks(text: str):
    """Yield (kind, line_no, text) for headings and prose paragraphs."""
    lines = text.splitlines()
    fence = None
    para, start = [], None

    def flush():
        nonlocal para, start
        if para:
            yield ("paragraph", start, " ".join(para))
        para, start = [], None

    i = 0
    while i < len(lines):
        line = lines[i]
        mo = _FENCE.match(line)
        if fence is not None:
            if mo and mo.group(1)[0] == fence[0] and len(mo.group(1)) >= len(fence):
                fence = None
            i += 1
            continue
        if mo:
            yield from flush()
            fence = mo.group(1)
            i += 1
            continue
        atx = _ATX.match(line)
        if atx:
            yield from flush()
            yield ("heading", i + 1, atx.group(2))
            i += 1
            continue
        if (line.strip() and i + 1 < len(lines) and _SETEXT.match(lines[i + 1])
                and not para and not _NOT_PROSE.match(line)):
            yield ("heading", i + 1, line.strip())
            i += 2
            continue
        if not line.strip() or _NOT_PROSE.match(line):
            yield from flush()
            i += 1
            continue
        if not para:
            start = i + 1
        para.append(line.strip())
        i += 1
    yield from flush()


def extract_slots(text: str) -> list:
    """Return a list of {"kind", "line", "text"} dicts in document order."""
    slots, opened = [], False
    for kind, line, body in _blocks(text):
        if kind == "heading":
            slots.append(dict(kind="heading", line=line, text=body))
            continue
        sentences = split_sentences(body)
        if not sentences:
            continue
        if not opened:
            slots.append(dict(kind="opening", line=line, text=sentences[0]))
            opened = True
        if len(sentences) == 1:
            slots.append(dict(kind="single-sentence paragraph", line=line, text=sentences[0]))
        else:
            slots.append(dict(kind="closer", line=line, text=sentences[-1]))
    return slots


def format_slots(slots: list) -> str:
    if not slots:
        return "No headings or prose paragraphs found."
    width = max(len(s["kind"]) for s in slots)
    return "\n".join(f"{s['line']:>5}  {s['kind']:<{width}}  {s['text']}" for s in slots)
