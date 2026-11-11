"""Core prose-linting engine. Stdlib only — no LLM in the loop.

`run(text, profile=None, quick=False)` is the main entry point: it masks
code/quoted spans (escape hatch), computes stylometric metrics, scans the
default ruleset (or a Profile-adjusted version of it), and returns
(metrics_dict, [Finding, ...]) with each finding tagged P0/P1/P2.
"""
import re
import statistics
from dataclasses import dataclass
from typing import Optional

from . import rules
from .identifiers import rule_id_for

# Generic default hedge/booster words, used only when no Profile supplies its own.
DEFAULT_HEDGES = ["may ", "might ", "could ", "would ", "often", "typically",
                   "broadly", "relatively", "perhaps", "tend", "appears",
                   "seems", "suggests", "likely", "fairly", "potential"]
DEFAULT_BOOSTERS = ["significant", "crucial", " key ", "vital", "clearly",
                     "essential", "transform", "hugely", "truly", "powerful",
                     "critical", "remarkable"]

TIER3_DENSITY_MIN = 0.03          # tier-3 words as a fraction of total words
TIER3_MIN_WORDS = 200             # …measured only once there are enough words to mean it
TIER3_PHRASE_REPEAT_MIN = 2       # same tier-3 phrase repeated this many times
TIER3_PHRASE_CLUSTER_MIN = 3      # distinct tier-3 phrases anywhere in the piece
TIER2_CLUSTER_MIN = 2             # distinct tier-2 words in one paragraph
TIER1_STACK_MIN = 3              # distinct tier-1 stock words in one sentence before P1
                                  # (two was ruled fine: "boasts a thriving arts scene")
RULE_OF_THREE_PER1K_MAX = 1.0     # triads are fine occasionally; flag only if they recur
# A repetition check, not an AI tell: model text is MORE lexically diverse than
# human text in every 2026 comparison (Shan et al., arXiv:2608.27855; Graphite
# parallel corpus, MAINTENANCE.md section 12). 0.33 is the 5th percentile of
# clean pre-2022 human web articles; 0.40 flagged 18% of them.
TTR_MIN = 0.33                    # below this on 200+ words is worth a second look
TTR_MIN_WORDS = 200

# --- Register/rhythm floors -------------------------------------------------
# First set from ~1,100 words of The Economist's human prose (July 2026). Re-
# calibrated 2026-10-23 on 2,203 clean pre-2022 human web articles from
# Graphite's parallel corpus, the subset whose lines end in sentence
# punctuation and do not repeat (MAINTENANCE.md section 12). Each cap or floor
# is now about the 5th or 95th human percentile, so it flags roughly one human
# article in twenty. Medians there match the Economist sample (16.6% long
# words, 2.5% Latinate, 49 commas/1k). Web articles are not policy prose,
# which is Latinate for honest reasons, so all of these stay advisory (P2) and
# a profile should override them with the writer's own corpus values.
SENT_CV_MIN = 0.33                # sd/mean of sentence length (human p5 0.333, p50 0.53)
SENT_VARIATION_MIN_SENTS = 10     # floor before rhythm checks mean anything
SHORT_SENT_FRAC_MIN = 0.05        # share of sentences under 12 words (human p5 0.053)
REGISTER_MIN_WORDS = 250          # floor for all density-based register checks
# Punctuation scarcity. The comma signal was dropped on 2026-10-23: current
# models use more commas than humans, not fewer (median per 1k: Opus 5.5 63,
# GPT-5.6 Sol 63, human 49), so The Economist's "fewer commas" finding no
# longer holds. Semicolons and brackets are still scarcer in model text, but
# many human articles have neither, so the check waits for a longer text.
PUNCT_SCARCITY_MIN_WORDS = 600    # fires on 13% of clean human articles, 35-55% of current models
PUNCT_SCARCITY_SIGNAL_MIN = 2     # distinct scarcity signals before flagging
QUOTE_MIN_WORDS = 400             # "they do not quote experts" — long pieces only
LONG_WORD_PCT_MAX = 0.27          # words of 8+ letters (human p95 0.273, p50 0.166)
LATINATE_PCT_MAX = 0.065          # Latinate/nominalised endings (human p95 0.065, p50 0.025)
EMDASH_PER1K_DEFAULT_MAX = 1.0    # suggested profile cap on CLOSED em-dashes; total gets 2×
EMDASH_MIN_WORDS = 200            # punctuation rates are noise on short passages
ANAPHORA_RUN_MIN = 3              # consecutive sentences opening on the same word
# 6 since 2026-10-23: a 4-word run fired on 28% of clean human web articles,
# mostly topical repetition ("downstream from the spill"), and on 1-5% of
# current model articles. A sentence frame shares a longer run.
SENTENCE_ECHO_NGRAM = 6           # shared word-run that makes two sentences an echo
SENTENCE_ECHO_RUN_MIN = 2         # consecutive sentences sharing it
SENTENCE_ECHO_MIN_WORDS = 4       # sentences shorter than this are not skeletons
QUESTION_CHAIN_RUN_MIN = 3        # consecutive question sentences before advisory
INLINE_BOLD_PER100_MAX = 3.0      # mid-sentence bold runs per 100 words
INLINE_BOLD_MIN_WORDS = 150       # …measured only once there is enough text
H1_MAX = 2                        # more than this is overuse, not a compilation
ABSTRACTION_PROXY_MIN = 2        # distinct abstraction-stacking proxies in one sentence
# The next three checks were added from a user-adjudicated LLM draft on
# 2026-08-13; public regression tests use synthetic prose rather than source text.
CLAUSE_CHAIN_MIN_WORDS = 35      # short sentences can carry several links without overload
CLAUSE_CHAIN_MIN_LINKS = 3       # temporal/causal/coordinating links in one long sentence
MIXED_METAPHOR_PROXY_MIN = 3     # distinct physical metaphor families in one sentence

# Surface proxies for abstraction-stacking (the "What remains after the
# concession is structural rather than capability-dependent" smell). Each is
# individually far too common in ordinary prose to flag on sight — established
# terms like "context-dependent", "data-driven", and "What matters is" all trip
# a single proxy. So a sentence is flagged only when DISTINCT proxies co-occur;
# the balanced-abstraction cluster is the tell, not any one scaffold. P2.
_ABSTRACTION_PROXIES = [
    (re.compile(r"\bwhat\s+\w+(?:\s+\w+){0,6}\s+(?:is|was|does)\b", re.I),
     "wh-cleft (\"What … is\")"),
    (re.compile(r"\b[a-z]{3,}-(?:dependent|agnostic|centric|driven|oriented|"
                r"aware|specific|native|bound|heavy)\b", re.I),
     "coined hyphenate (\"capability-dependent\")"),
    (re.compile(r"\b\w+ rather than \w+", re.I),
     "\"X rather than Y\" contrast"),
]

# Individually conventional metaphors that become hard to follow when several
# incompatible physical models are applied to thought or capability in one
# sentence. The cluster is advisory; no proxy is criticised on its own.
_METAPHOR_PROXIES = [
    (re.compile(r"\b(?:tools?|systems?|models?|software)\s+(?:\w+\s+){0,2}"
                r"(?:takes?|took|taken)\s+over\b[^.!?]{0,50}\b"
                r"(?:thinking|reasoning|judg(?:e)?ment|attention|work|task)\b", re.I),
     "takeover"),
    (re.compile(r"\b(?:piece|slice|layer|fragment)\s+of\s+"
                r"(?:thinking|reasoning|judg(?:e)?ment|attention|understanding)\b", re.I),
     "fragment"),
    (re.compile(r"\b(?:build|builds|building|built|construct(?:s|ed|ing)?)\s+"
                r"(?:the |a |an |their |his |her )?"
                r"(?:capability|skill|understanding|knowledge)\b|"
                r"\b(?:capability|skill|understanding|knowledge)\s+"
                r"(?:under|underneath|beneath)\b", re.I),
     "construction/spatial"),
    (re.compile(r"\boffload(?:s|ed|ing)?\s+(?:the |a |an |some )?"
                r"(?:work|effort|thinking|reasoning|judg(?:e)?ment|task)\b|"
                r"\b(?:work|effort|thinking|reasoning|capability|skill)\s+"
                r"(?:is|was|be|been)\s+(?:not\s+)?offloaded\b", re.I),
     "load"),
    (re.compile(r"\b(?:feel|feels|felt|sense|senses|sensed|see|sees|saw)\s+"
                r"the\s+(?:difference|distinction)\b", re.I),
     "sensory"),
]

_CLAUSE_LINK = re.compile(
    r"\b(?:although|because|before|after|when|whenever|while|whereas|if|unless|"
    r"until|once|since|therefore|thereby|thus|hence)\b|"
    r"[,;]\s+(?:and|but|so|yet)\b|[—–]\s*(?:and|but|so|yet)\b",
    re.I,
)

_UNANCHORED_DIFFERENCE = re.compile(
    r"\b(?:cannot|can['’]t|could not|couldn['’]t|(?:is|are|was|were) unable to)\s+"
    r"(?:feel|see|sense|recognize|recognise|tell|detect|understand)\s+"
    r"the difference\b(?!\s+(?:between|in|from)\b)",
    re.I,
)

# Zero-width / bidi codepoints can be obfuscation or copy-paste residue in the
# English prose this linter targets. A leading BOM is exempted (editor artifact),
# as is ZWJ inside an emoji sequence.
HIDDEN_UNICODE = {
    "\u200b": "zero-width space",
    "\u200c": "zero-width non-joiner",
    "\u200d": "zero-width joiner",
    "\u2060": "word joiner",
    "\ufeff": "zero-width no-break space (BOM)",
    "\u00ad": "soft hyphen",
    "\u202a": "bidi control (LRE)",
    "\u202b": "bidi control (RLE)",
    "\u202c": "bidi control (PDF)",
    "\u202d": "bidi control (LRO)",
    "\u202e": "bidi control (RLO)",
    "\u2066": "bidi isolate (LRI)",
    "\u2067": "bidi isolate (RLI)",
    "\u2068": "bidi isolate (FSI)",
    "\u2069": "bidi isolate (PDI)",
}

# A shared word-run built only from these carries no content: "of the number
# of" recurs in ordinary prose without the sentences echoing each other. The
# echo detector requires at least one word outside this set, which is the
# same cluster-not-instance discipline the anaphora rule uses below.
ECHO_FUNCTION_WORDS = {
    "a", "an", "the", "and", "or", "but", "so", "if", "of", "to", "in", "on",
    "at", "by", "for", "from", "with", "as", "that", "this", "these", "those",
    "it", "its", "is", "are", "was", "were", "be", "been", "being", "has",
    "have", "had", "do", "does", "did", "not", "no", "than", "then", "there",
    "here", "we", "you", "they", "he", "she", "i", "his", "her", "their",
    "our", "your", "my", "can", "could", "would", "will", "may", "might",
    "one", "two", "up", "out", "over", "into", "about", "more", "most",
}

# Common sentence openers whose repetition is ordinary structure, not anaphora
# (slopless gates its triple-repeat rule the same way, after a human-corpus audit).
ANAPHORA_STOPWORDS = {
    "the", "a", "an", "it", "its", "this", "that", "these", "those", "there",
    "i", "we", "you", "he", "she", "they", "and", "but", "or", "so", "if",
    "in", "on", "at", "for", "to", "as", "when", "while", "after", "before",
    "one", "two", "three", "first", "second", "third", "next", "then",
    "chapter", "step", "note", "example", "figure", "table",
}


# Structural labels that are advisory (P2) rather than gate-failing (P1): softer
# or higher-false-positive shapes where a single occurrence is often legitimate.
STRUCTURAL_P2 = {
    "over-used verb \"dissolve\"",
    "\"is the point\" pointer",
    "abstract \"travels with it\"",
    "imputed-intent overclaim",
    "\"rests on\" (LLM-ism for \"is based on\")",
    "\"meets\" (for \"encounters/tries\")",
    "abstractions \"meet\" (\"ambition meets reality\")",
    "\"carries\" (for \"shows/reveals\")",
    "meta-navigation pointer",
    "forward-announcing the argument (\"Three claims here\")",
    "\"the X that matters\" pointer",
    "\"where the X sits/lies\" pointer",
    "\"worth naming as\" endorsement",
    "unanchored abstract-value subject (\"the lasting value comes …\")",
    "vague-metaphor \"the shape of\"",
    "vague-metaphor \"the answer has a shape\"",
    "concession framing",
    "abstract infinitive triad (\"the ability to A, to B, to C\")",
    "abstract subject, physical verb (\"strategy reaches 37% of branches\")",
    "clausal \", which\" reference",
    "pseudo-cleft (\"What X needs is Y\")",
    "cross-sentence antithesis restatement",
    "draft-process self-reference",
    "vague internal cross-reference (\"as this section describes\")",
    "reader-directed evidence interpretation (\"Read it for …\")",
    "repetitive vague attribution (\"authors say so, and say\")",
    "unclear evidence comparison (\"same count of the evidence\")",
    "vague internal evidence reference (\"evidence we have been describing\")",
    # Advisory arms of the 2026-08-28 survey (see rules.STRUCTURAL).
    "\"is the whole/entire X\" pointer",
    "\"that's the part\" pointer",
    "\"the only X I trust\" superlative",
    "\"turns out\" revelation opener",
    "dev-blog simplicity boilerplate",
    "\"X is dead\" obituary headline",
    "\"is real, and …\" affirmation",
    "\"that's why X mattered\" coda",
    "stranded auxiliary contrast",
    "colon into a triple",
    "participle sentence tail (\"…, highlighting the …\")",
    # Demoted 2026-08-28 after adversarial review. Each has a plain,
    # well-written use that a gate-failing rule would wrongly reject:
    # "The duty applies not merely to ministers but also to civil servants"
    # extends a scope precisely; "The changing landscape of local government
    # finance requires a revised funding formula" is a dead metaphor, not an
    # evidence failure; "No claimant was excluded, no application was delayed,
    # and no payment was withheld" is ordinary legal parallelism.
    "negative parallelism (\"not just X, but Y\")",
    "\"evolving landscape\" scene-setter",
    "negation comma chain (\"no X, no Y, no Z\")",
    # Wikipedia "Signs of AI writing" batch, 2026-08-28.
    "significance inflation",
    "\"Additionally,\" opener",
    # Graphite "AI tells" batch, 2026-09-17.
    "uncontracted negated definition (\"is not simply X; it is a Y\")",
    "\"feels less like X and more like Y\" reframing",
    "bare importance flag (\"This matters because\")",
    # Graphite "AI Tells: Opus 5.5 Update" batch, 2026-10-23.
    "\"is more than a X; it is a Y\" reframing",
    "\"adds another layer of\" abstraction",
    # Demoted 2026-10-23: commoner in human articles than in any current
    # model's in the Graphite corpus. See rules.py.
    "\"when it comes to\"",
    # Ruling set v1, 2026-11-04 (MAINTENANCE.md section 13).
    "object that speaks (\"the soil remembers\")",
    "\", and it\" repeated subject",
    "ideas that compete (\"two theories compete\")",
    "split reversal (\"It is not. It is Y.\")",
    # Declauding comparison, 2026-11-11 (MAINTENANCE.md section 14).
    "coy heading (\"What X is actually for\")",
    "list label restated by its item",
}

# A construction used twice in one document is a habit rather than a choice
# (declauding v0.13.0, "reuse"; MAINTENANCE.md section 14). These labels are
# left out of that count because a second use is common in good prose, or
# because the rule already reports a rate or a count of its own.
REUSE_MIN = 2
REUSE_EXCLUDED = {
    "rule-of-three triad",
    "clausal \", which\" reference",
    "participle sentence tail (\"…, highlighting the …\")",
    "\", and it\" repeated subject",
    "\"when it comes to\"",
    "concession framing",
    "abstract subject, physical verb (\"strategy reaches 37% of branches\")",
    "list label restated by its item",
    "list-label period (use a colon)",
}

# Structural labels where the repetition is the tell, not the single instance:
# one signpost is ordinary writing, one per paragraph is the LLM cadence. The
# occurrence count travels in the finding's detail so the writer sees the
# pattern rather than a single snippet. Severity is unchanged.
STRUCTURAL_COUNTED = {
    "forward-announcing the argument (\"Three claims here\")",
}

BARE_DEMONSTRATIVE_MIN = 3        # sentence-initial "This is/That means" openers before advisory
COMPETING_NP_MIN = 2              # candidate antecedents in front of a bare pronoun
CLUSTER_FAMILY_MIN = 2            # distinct tell-families in one sentence

COMMA_AND_MIN = 4                 # floor before comma-"and" overuse can flag
COMMA_AND_PER_SENT_MAX = 0.5      # …and only if it exceeds half the sentences
SOFT_VERB_MIN = 3                 # combined "point to"/"touches" uses before advisory

# Metaphorical "indicate / address" verbs — fine once, a crutch in bulk. Gated by
# repetition (not per-instance) because each has heavy literal use: "the arrow
# points to the door", "she touches the screen". Advisory only.
SOFT_VERBS = [
    (r"\bpoints?\s+(?:to|toward|towards)\b", "point(s) to"),
    (r"\bpoint(?:s|ed|ing)?\s+(?:the same way|in (?:the same|a similar) direction)\b",
     "point the same way"),
    (r"\btouch(?:es|ed|ing)?\s+(?:on|upon)\b", "touch(es) on"),
    (r"\btouch(?:es|ed|ing)?\s+the\b", "touch(es) the"),
]

MEET_MIN = 3                      # figurative "meet" uses before the overuse gate fires

# "meet" is the same kind of habit as the soft verbs above — one use is
# ordinary, a piece that reaches for it three times is leaning on it — but the
# per-instance rules in rules.STRUCTURAL only catch two of its shapes (an
# activity as the object, two abstractions meeting). This gate counts the rest:
# every "meet/meets/met" that isn't one of the plainly literal senses below.
_MEET_VERB = re.compile(r"\b(?:meets?|met)\b", re.I)
# Passive and modal satisfy-sense ("the criteria were met", "targets get met"),
# read from the words immediately before the verb.
_MEET_LITERAL_BEFORE = re.compile(
    r"\b(?:is|are|was|were|be|been|being|get|gets|got)\s+(?:\w+ly\s+)?$", re.I)
# The literal senses, read from the words immediately after the verb: a person
# or an appointment ("meets her supervisor", "met with the head"), a scheduled
# body or a place ("the committee meets on Tuesdays", "meet at the bridge"), a
# named person or club ("meets Reading at home" — (?-i: …) survives the re.I),
# and the satisfy sense ("meets the criteria", "met every requirement",
# "supply meets rising demand").
_MEET_LITERAL_AFTER = re.compile(
    r"\s+(?:with|him|her|them|us|me|you|again|here|there|face|"
    r"at|in|on|near|outside|over|during|before|after|throughout|"
    r"weekly|monthly|daily|termly|annually|regularly|twice|once|"
    r"today|tomorrow|tonight|next|last)\b"
    r"|\s+(?:a|an|the|its|their|his|her|our|your|my|every|each|all|any|no|"
    r"this|that|rising|growing|new|strict|minimum|basic|current)\s+"
    r"(?:\w+\s+){0,2}?"
    r"(?:criteri\w+|standards?|requirements?|conditions?|thresholds?|targets?|"
    r"deadlines?|demands?|needs?|obligations?|expectations?|specifications?|"
    r"bar|brief|quotas?|benchmarks?|commitments?|costs?|bills?|payments?|"
    r"definitions?|tests?|rules?|regulations?|laws?|dut(?:y|ies)|"
    r"supervisors?|teachers?|colleagues?|friends?|ministers?|clients?|"
    r"parents?|students?|pupils?|staff|team|doctor|nurse|head)\b"
    r"|\s+(?-i:[A-Z][a-z]+)\b", re.I)
# Quoted spans of any length, dropped from the count before it is taken. The
# general escape hatch only masks quotations of 20 characters or more, which
# is right for the per-instance rules but wrong for a gate that counts one verb:
# a piece discussing the tell quotes it in fragments too short to strip ("meets
# its match"), and those are not the writer's own habit. Errs towards silence,
# which is the correct direction for an advisory count.
_QUOTED_ANY = re.compile(r'"[^"]*?"|“[^”]*?”|‘[^’]*?’')


@dataclass
class Finding:
    severity: str    # "P0" | "P1" | "P2"
    category: str
    label: str
    detail: str       # snippet or occurrence count, human-readable

    @property
    def rule_id(self) -> str:
        """Stable machine identifier; use this instead of parsing `label`."""
        return rule_id_for(self.category, self.label)

    def as_dict(self) -> dict:
        return dict(rule_id=self.rule_id, severity=self.severity,
                    category=self.category, label=self.label, detail=self.detail)


def _mask(chars: list, start: int, end: int) -> None:
    """Blank a half-open span while preserving offsets and line boundaries."""
    for i in range(start, end):
        if chars[i] not in "\r\n":
            chars[i] = " "


def strip_escaped(text: str) -> str:
    """Mask quoted/source spans before linting, preserving length and newlines.

    Markdown is handled as paired spans rather than by deleting regex matches.
    This prevents text on either side of a quote or code block being glued into
    a sentence that the author never wrote. Straight quotes are paired first
    and only then length-gated, so several short inline examples cannot cause a
    closing quote to be mistaken for the next example's opening quote.

    Handled spans: backtick/tilde fenced code, inline backtick code, blockquote
    lines, and balanced straight or typographic double quotations containing at
    least 20 characters. Unclosed constructs are left visible except for an
    unclosed fenced code block, which Markdown itself treats as running to EOF.
    """
    chars = list(text)
    n = len(text)

    # Blockquote lines are source material, including nested blockquotes with
    # up to three leading spaces. Mask the whole line but retain its newline.
    offset = 0
    for line in text.splitlines(keepends=True):
        if re.match(r" {0,3}>", line):
            _mask(chars, offset, offset + len(line))
        offset += len(line)

    # Fenced blocks. A closing fence uses the same marker and at least as many
    # characters as its opener, with only whitespace following it.
    lines = list(re.finditer(r".*?(?:\r\n|\n|\r|$)", text))
    i = 0
    while i < len(lines):
        line_m = lines[i]
        line = line_m.group(0)
        opener = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if not opener or all(c == " " for c in chars[line_m.start():line_m.end()] if c not in "\r\n"):
            i += 1
            continue
        marker = opener.group(1)[0]
        width = len(opener.group(1))
        end = n
        j = i + 1
        close_re = re.compile(rf" {{0,3}}{re.escape(marker)}{{{width},}}[ \t]*(?:\r\n|\n|\r|$)")
        while j < len(lines):
            if close_re.fullmatch(lines[j].group(0)):
                end = lines[j].end()
                j += 1
                break
            j += 1
        _mask(chars, line_m.start(), end)
        i = j

    # Inline code spans. Delimiter runs must match exactly; fenced and quoted
    # source already masked above is ignored.
    i = 0
    while i < n:
        if chars[i] != "`":
            i += 1
            continue
        width = 1
        while i + width < n and chars[i + width] == "`":
            width += 1
        j = i + width
        closing = None
        while j < n:
            if chars[j] != "`":
                j += 1
                continue
            run_width = 1
            while j + run_width < n and chars[j + run_width] == "`":
                run_width += 1
            if run_width == width:
                closing = j
                break
            j += run_width
        if closing is None:
            i += width
            continue
        _mask(chars, i, closing + width)
        i = closing + width

    def pair_and_mask(open_char: str, close_char: str) -> None:
        positions = []
        for pos, ch in enumerate(text):
            if ch not in (open_char, close_char) or chars[pos] == " ":
                continue
            if pos and text[pos - 1] == "\\":
                continue
            positions.append(pos)

        if open_char == close_char:
            pairs = zip(positions[0::2], positions[1::2])
        else:
            pairs_list = []
            opened = None
            for pos in positions:
                if text[pos] == open_char and opened is None:
                    opened = pos
                elif text[pos] == close_char and opened is not None:
                    pairs_list.append((opened, pos))
                    opened = None
            pairs = pairs_list

        for start, end in pairs:
            if end - start - 1 >= 20:
                _mask(chars, start, end + 1)

    pair_and_mask('"', '"')
    pair_and_mask("“", "”")
    return "".join(chars)


def clean(text: str) -> str:
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"[*_`#>]", "", t)
    return t


def _syllables(w: str) -> int:
    w = w.lower()
    vowels = "aeiouy"
    n = 0
    prev = False
    for c in w:
        if c in vowels and not prev:
            n += 1
        prev = c in vowels
    if w.endswith("e"):
        n = max(1, n - 1)
    return max(1, n)


def metrics(text: str, hedges=None, boosters=None) -> dict:
    hedges = hedges or DEFAULT_HEDGES
    boosters = boosters or DEFAULT_BOOSTERS
    t = clean(text)
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*", t)
    sents = [s for s in _SENTENCE_SPLIT.split(t.replace("\n", " "))
             if len(s.split()) > 1]
    sl = [len(s.split()) for s in sents]
    nw = len(words)
    ns = len(sents)
    per1k = lambda c: round(1000 * c / max(1, nw), 1)
    tl = t.lower()
    cnt = lambda ws: sum(tl.count(w) for w in ws)
    syll = sum(_syllables(w) for w in words)
    flesch = (206.835 - 1.015 * (nw / ns) - 84.6 * (syll / nw)
              if nw and ns else 0.0)
    hed, boo = cnt(hedges), cnt(boosters)
    ttr = round(len(set(w.lower() for w in words)) / nw, 3) if nw else 0.0
    sent_mean = statistics.mean(sl) if sl else 0.0
    sent_sd = statistics.pstdev(sl) if len(sl) > 1 else 0.0
    long_words = sum(len(w) >= 8 for w in words)
    latinate = sum(bool(rules.LATINATE_SUFFIX.match(w)) for w in words)
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    para_lens = [len(re.findall(r"[A-Za-z']+", p)) for p in paragraphs] or [0]
    # Curly apostrophes would split "don’t" into two words; normalise them for
    # the density count so a quote-style edit does not move it.
    density_words = re.findall(r"[A-Za-z][A-Za-z'\-]*", t.replace("\u2019", "'"))
    content = sum(w.lower() not in rules.FUNCTION_WORDS for w in density_words)
    flat = re.sub(r"\s+", " ", t)
    rel_that = len(rules.RELATIVE_THAT.findall(flat))
    rel_bare = len(rules.RELATIVE_BARE.findall(flat))
    return dict(
        words=nw, sentences=ns, paragraphs=len(paragraphs),
        sent_mean=sent_mean,
        sent_sd=sent_sd,
        # Coefficient of variation: sentence-length variation independent of
        # mean length, so a long-sentence writer isn't penalised for being one.
        sent_cv=(sent_sd / sent_mean if sent_mean else 0.0),
        sent_max=max(sl, default=0),
        pct_short=sum(x < 12 for x in sl) / ns if ns else 0.0,
        pct_long=sum(x > 30 for x in sl) / ns if ns else 0.0,
        emdash_per1k=per1k(t.count("—")), endash_per1k=per1k(t.count("–")),
        emdash_closed_per1k=per1k(len(re.findall(r"\w—\w", t))),
        comma_and=t.count(", and "), comma_per1k=per1k(t.count(",")),
        long_word_pct=long_words / nw if nw else 0.0,
        latinate_pct=latinate / nw if nw else 0.0,
        semicolon_per1k=per1k(t.count(";")), paren_per1k=per1k(t.count("(")),
        flesch=flesch, hedge_booster=(hed / boo if boo else (float("inf") if hed else 0.0)),
        hedges=hed, boosters=boo, ttr=ttr,
        para_len_mean=statistics.mean(para_lens) if para_lens else 0.0,
        para_len_sd=statistics.pstdev(para_lens) if len(para_lens) > 1 else 0.0,
        # Calibration-only measures, added 2026-10-23 (rules.py, "Processing-
        # cost measures"). No finding reads them; see MAINTENANCE.md section 11.
        lexical_density=content / len(density_words) if density_words else 0.0,
        semicolons=t.count(";"), parens=t.count("("),
        relative_that=rel_that, relative_bare=rel_bare,
        reduced_relative_share=(rel_bare / (rel_bare + rel_that)
                                if rel_bare + rel_that else 0.0),
        hyphen_stack_per1k=per1k(len(rules.HYPHEN_STACK.findall(flat))),
        animate_verb_per1k=per1k(len(rules.ANIMATE_VERB_INANIMATE_SUBJECT.findall(t))),
    )


# Sentence boundary. A sentence can end inside a closing quote or bracket and
# the next one can open with markdown emphasis, a blockquote marker or an
# opening quote, so the lookahead steps over those before it looks for the
# capital. Without this, "…applied in context.\n\n**Dispositions** govern how
# …" is one sentence, which inflated the clause-chain word and link counts and
# hid a run of questions written in quotation marks. (Found 2026-08-28.)
_SENTENCE_SPLIT = re.compile(r'(?<=[.!?])["”’\')\]]*\s+(?=[*_`>\["“‘(]*[A-Z0-9])')


def _flatten(text: str) -> str:
    """Collapse whitespace runs (incl. line wraps) to a single space, so a phrase
    that happens to word-wrap across a line break still matches. Line-anchored
    checks (headings, list labels) must use the unflattened text instead."""
    return re.sub(r"\s+", " ", text)


# A line that starts a block: a heading, list item, blockquote or table row.
_BLOCK_START = re.compile(r"\n(?=[ \t]*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\|))")


def _flatten_blocks(text: str) -> str:
    """Like _flatten, but a paragraph break, heading, list item, blockquote or
    table row survives as a single newline, so a rule can refuse to match
    across it. A plain word-wrap still collapses to a space."""
    text = re.sub(r"[ \t]*\n(?:[ \t]*\n)+", "\x00", text)
    text = _BLOCK_START.sub("\x00", text)
    return re.sub(r"\s+", " ", text).replace("\x00", "\n")


def _snippet(text, mo, pad=25):
    s = max(0, mo.start() - pad)
    return "…" + text[s:mo.end() + pad].replace("\n", " ").strip() + "…"


def _in_emoji_sequence(text: str, i: int) -> bool:
    """True when the char at i sits next to an emoji codepoint — a ZWJ inside
    a legitimate emoji sequence (👨‍👩‍👧) is not a hidden-unicode tell."""
    def is_emoji(c):
        cp = ord(c)
        return 0x1F000 <= cp <= 0x1FAFF or 0x2600 <= cp <= 0x27BF or cp == 0xFE0F
    before = text[i - 1] if i > 0 else ""
    after = text[i + 1] if i + 1 < len(text) else ""
    return (before and is_emoji(before)) or (after and is_emoji(after))


def scan_hidden_unicode(text: str) -> list:
    """P0 scan for zero-width/bidi codepoints. Runs on the RAW input, before
    strip_escaped — these chars hide anywhere, including inside code spans."""
    if text.startswith("\ufeff"):          # leading BOM is an editor artifact
        text = text[1:]
    counts = {}
    for i, ch in enumerate(text):
        if ch in HIDDEN_UNICODE:
            if ch == "\u200d" and _in_emoji_sequence(text, i):
                continue
            counts[ch] = counts.get(ch, 0) + 1
    return [Finding("P0", "mechanical", f"hidden unicode: {HIDDEN_UNICODE[ch]}",
                    f"U+{ord(ch):04X} ×{n}")
            for ch, n in sorted(counts.items())]


# Signals that a shape-matched claim is anchored to something concrete: a digit,
# URL, "et al", a parenthetical citation, or inline code. Any of these in the
# same sentence suppresses the vague-attribution / gap-filler / evidence-strength
# flag (slopless's concrete-evidence suppression, its single best FP guard).
_CONCRETE_EVIDENCE = re.compile(r"\d|https?://|\bet al\b|\([A-Z][^)]{1,60}\)|`")

# STRUCTURAL labels scanned on _flatten_blocks text instead of _flatten text.
# Added with the Graphite batch (2026-09-17), after review found the negated-
# definition rule joining a heading to an unrelated sentence below it.
_BLOCK_BOUNDED = {
    "uncontracted negated definition (\"is not simply X; it is a Y\")",
    "\"feels less like X and more like Y\" reframing",
    "bare importance flag (\"This matters because\")",
    "\"is more than a X; it is a Y\" reframing",
}

# STRUCTURAL labels whose match is suppressed when concrete evidence shares the
# sentence. Credibility rules apply the same guard in scan_credibility.
_SUPPRESSIBLE = {
    "evidence-strength claim (show, don't tell)",
    "imputed-intent overclaim",
    "bare importance flag (\"This matters because\")",
    "\"is more than a X; it is a Y\" reframing",
    "\"adds another layer of\" abstraction",
}


def has_concrete_evidence(span: str) -> bool:
    return bool(_CONCRETE_EVIDENCE.search(span))


def _preceding_sentence(text: str, start: int) -> str:
    """The sentence before the one containing `start` (empty at the top)."""
    head = text[:start]
    bounds = [m.end() for m in re.finditer(r"[.!?]\s+", head)]
    if len(bounds) < 2:
        return head[:bounds[0]] if bounds else ""
    return head[bounds[-2]:bounds[-1]]


def _sentence_around(text: str, start: int, end: int) -> str:
    """The sentence containing [start:end) of flattened text."""
    s = max(text.rfind(". ", 0, start), text.rfind("! ", 0, start),
            text.rfind("? ", 0, start)) + 1
    e_candidates = [text.find(p, end) for p in (". ", "! ", "? ")]
    e_candidates = [x for x in e_candidates if x != -1]
    e = min(e_candidates) + 1 if e_candidates else len(text)
    return text[s:e]


def scan_mechanical(text: str) -> list:
    """P0 residue. Two escape-hatch details this scan needs and the general
    hatch does not give it:

    Quoted spans of ANY length are dropped first. The general hatch only
    masks quotations of 20 characters or more, which is right for prose but
    wrong for a token: 'The diagnostic message was "[cite_start]".' is a
    sentence about the residue, and a P0 fails a draft.

    Line-anchored arms are searched against the unflattened text, because
    flattening removes the newline they anchor to.
    """
    out = []
    unquoted = _QUOTED_ANY.sub(" ", text)
    flat = _flatten(unquoted)
    for pat, label in rules.MECHANICAL:
        # Both haystacks, because a line-anchored arm can sit inside a larger
        # alternation: the pattern as a whole does not start with "^", so
        # dispatching on that would never reach the unflattened text.
        haystack = flat
        mo = re.search(pat, flat, re.I | re.S)
        if not mo:
            haystack = unquoted
            mo = re.search(pat, unquoted, re.I | re.M | re.S)
        if mo:
            out.append(Finding("P0", "mechanical", label, _snippet(haystack, mo)))
    return out


def scan_credibility(text: str) -> list:
    """Find unsupported claims without mislabelling them as machine residue."""
    out = []
    flat = _flatten(text)
    # The window is the matched sentence plus the one before it: "The sources
    # are identified in Schedule 2. Several sources confirm the dates." names
    # its sources, and reading only the second sentence calls that unsourced.
    # Widening the window can only ever remove findings.
    for pat, label in rules.CREDIBILITY:
        mo = next((m for m in re.finditer(pat, flat, re.I | re.S)
                   if not has_concrete_evidence(
                       _sentence_around(flat, m.start(), m.end()))
                   and not has_concrete_evidence(
                       _preceding_sentence(flat, m.start()))), None)
        if mo:
            out.append(Finding("P1", "credibility", label, _snippet(flat, mo)))
    return out


# Paragraph-level contradictions between a review's stated methods and the
# conclusion drawn from it. These are co-occurrence rules rather than isolated
# phrase bans: each limitation is ordinary and useful prose on its own.
_NO_QUALITY_APPRAISAL = re.compile(
    r"\b(?:(?:did|does)\s+not\s+(?:assess|appraise|evaluate|rate)\s+"
    r"(?:the\s+)?(?:included\s+)?stud(?:y|ies)(?:['’]s)?\s+quality|"
    r"(?:assesses?|appraises?|evaluates?|rates?)\s+no\s+"
    r"stud(?:y|ies)(?:['’]s)?\s+quality)\b",
    re.I,
)
_QUALITY_CONCLUSION = re.compile(
    r"\b(?:therefore|thus|hence|overall|this\s+(?:shows|demonstrates|means|"
    r"indicates|proves))\b[^.!?]{0,180}?\b(?:little\s+(?:good\s+)?|limited\s+|"
    r"weak\s+|poor\s+|thin\s+|strong\s+|good\s+|high[- ]quality\s+|"
    r"low[- ]quality\s+)evidence\b",
    re.I,
)
_SELECTIVE_REVIEW = re.compile(
    r"\b(?:exclud(?:e|es|ed|ing)\s+(?:studies\s+)?(?:that\s+)?"
    r"(?:report(?:ed|ing)?\s+)?only\s+benefits|"
    r"inclusion\s+criteria[^.!?]{0,100}?requir(?:e|es|ed|ing)[^.!?]{0,60}?"
    r"negative\s+(?:effects?|outcomes?|results?))\b",
    re.I,
)
_REPRESENTATIVE_CONCLUSION = re.compile(
    r"\b(?:(?:provides?|gives?|offers?|produces?|is|constitutes?)\s+"
    r"(?:an?\s+)?(?:balanced|representative)\s+(?:estimate|account|picture|map|sample)|"
    r"(?:estimates?|shows?|demonstrates?|establishes?)\s+[^.!?]{0,60}?"
    r"(?:the\s+)?prevalence\b|"
    r"(?:negative\s+effects?|harms?)\s+(?:are|were)\s+"
    r"(?:common|prevalent|rare|uncommon))\b",
    re.I,
)
_INFERENCE_NEGATION = re.compile(
    r"\b(?:cannot|can't|could not|couldn't|does not|doesn't|did not|didn't|"
    r"should not|shouldn't|must not|is not|isn't|are not|aren't|unable to|"
    r"not able to|not intended to)\b",
    re.I,
)


def _inference_is_negated(paragraph: str, match: re.Match) -> bool:
    """Whether the apparent conclusion is actually a warning not to draw it."""
    sentence_start = max(
        paragraph.rfind(".", 0, match.start()),
        paragraph.rfind("!", 0, match.start()),
        paragraph.rfind("?", 0, match.start()),
    ) + 1
    return bool(_INFERENCE_NEGATION.search(paragraph[sentence_start:match.end()]))


def scan_review_limit_contradictions(text: str) -> list:
    """Find conclusions that exceed limitations stated in the same paragraph."""
    out = []
    for paragraph in re.split(r"\n\s*\n", text):
        flat = _flatten(paragraph)
        quality_limit = _NO_QUALITY_APPRAISAL.search(flat)
        if quality_limit:
            conclusion = _QUALITY_CONCLUSION.search(flat, quality_limit.end())
            if conclusion and not _inference_is_negated(flat, conclusion):
                out.append(Finding(
                    "P1", "credibility",
                    "quality conclusion despite no quality appraisal",
                    _snippet(flat, conclusion),
                ))

        selection_limit = _SELECTIVE_REVIEW.search(flat)
        if selection_limit:
            conclusion = _REPRESENTATIVE_CONCLUSION.search(flat, selection_limit.end())
            if conclusion and not _inference_is_negated(flat, conclusion):
                out.append(Finding(
                    "P1", "credibility",
                    "representative conclusion from selectively included studies",
                    _snippet(flat, conclusion),
                ))
    return out


def scan_tier1(text: str, nwords: int, allow=None, soft=None, soft_rate_max=0.6) -> list:
    allow = allow or set()
    soft = soft or set()
    out = []
    flat = _flatten(text)
    for pat, label in rules.TIER1:
        if label in allow:
            continue
        matches = list(re.finditer(pat, flat, re.I))
        if not matches:
            continue
        if label in soft:
            sev = "P2" if label in rules.TIER1_ADVISORY else "P1"
            rate = 1000 * len(matches) / max(1, nwords)
            if rate > soft_rate_max:
                out.append(Finding(sev, "tier1-soft", label, f"×{len(matches)} (rate {rate:.2f}/1k)"))
        else:
            # A single stock word is advisory since 2026-11-04: in a blind
            # ruling exercise one in a sentence read as fine in 43 of 50
            # cases (MAINTENANCE.md section 13). Stacking is the gate below.
            out.append(Finding("P2", "tier1", label, _snippet(flat, matches[0])))
    stackable = [(pat, label) for pat, label in rules.TIER1
                 if label not in allow and label not in soft
                 and label not in rules.TIER1_ADVISORY]
    for sent in _SENTENCE_SPLIT.split(flat):
        hits = sorted({label for pat, label in stackable if re.search(pat, sent, re.I)})
        if len(hits) >= TIER1_STACK_MIN:
            out.append(Finding("P1", "tier1-stack", "+".join(hits),
                               sent[:80].strip() + ("…" if len(sent) > 80 else "")))
    return out


def scan_tier2_clusters(text: str) -> list:
    out = []
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    for para in paragraphs:
        flat_para = _flatten(para)
        hits = set()
        for pat, label in rules.TIER2:
            if re.search(pat, flat_para, re.I):
                hits.add(label)
        if len(hits) >= TIER2_CLUSTER_MIN:
            out.append(Finding("P1", "tier2-cluster", "+".join(sorted(hits)),
                                flat_para[:80].strip() + "…"))
    return out


def scan_tier3(text: str, nwords: int) -> list:
    out = []
    tl = _flatten(text).lower()
    total_hits = sum(len(re.findall(pat, tl)) for pat in rules.TIER3_WORDS)
    density = total_hits / max(1, nwords)
    # A rate needs a denominator: one "significant" in a 12-word sentence is 8%
    # and means nothing. Same floor as the TTR and register checks.
    if nwords >= TIER3_MIN_WORDS and density >= TIER3_DENSITY_MIN:
        out.append(Finding("P2", "tier3-density", "tier-3 word density",
                            f"{density:.1%} of words (threshold {TIER3_DENSITY_MIN:.0%})"))
    distinct_phrases = set()
    for pat, label in rules.TIER3_PHRASES:
        n = len(re.findall(pat, tl))
        if n >= TIER3_PHRASE_REPEAT_MIN:
            out.append(Finding("P2", "tier3-phrase", label, f"×{n}"))
        if n:
            distinct_phrases.add(label)
    if len(distinct_phrases) >= TIER3_PHRASE_CLUSTER_MIN:
        out.append(Finding("P2", "tier3-phrase-cluster", "boilerplate phrase cluster",
                            f"{len(distinct_phrases)} distinct phrases: {', '.join(sorted(distinct_phrases))}"))
    return out


_NEGATED_DEFINITION = "uncontracted negated definition (\"is not simply X; it is a Y\")"
_RESTATEMENT = next(p for p, lab in rules.STRUCTURAL
                    if lab == "cross-sentence antithesis restatement")
_MORE_THAN = "\"is more than a X; it is a Y\" reframing"
_AND_IT = "\", and it\" repeated subject"
_TRAILING_DEMONSTRATIVE = next(p for p, lab in rules.STRUCTURAL
                               if lab.startswith("trailing demonstrative summary"))


def scan_structural(text: str, nwords: int) -> list:
    """Line-anchored patterns (heading/list-label shape) scan the original text
    with re.M; everything else scans flattened text so a phrase that word-wraps
    across a line break still matches."""
    out = []
    reused = []
    flat = _flatten(text)
    blocks = _flatten_blocks(text)
    for pat, label in rules.STRUCTURAL:
        line_anchored = pat.startswith("^")
        haystack = text if line_anchored else blocks if label in _BLOCK_BOUNDED else flat
        matches = list(re.finditer(pat, haystack, re.I | re.M | re.S))
        if label == _NEGATED_DEFINITION:
            # The restated-noun-phrase shape has its own rule; flag it once.
            matches = [m for m in matches
                       if not re.search(_RESTATEMENT, _sentence_around(haystack, m.start(), m.end())
                                        + haystack[m.end():m.end() + 120], re.I)]
        if label == _MORE_THAN:
            # "The plan is more than a list; it is the strategy." is already the
            # P1 trailing-demonstrative shape; report the sentence once.
            matches = [m for m in matches
                       if not re.search(_TRAILING_DEMONSTRATIVE,
                                        _sentence_around(haystack, m.start(), m.end()), re.I)]
        if label == _AND_IT:
            # "We wrote to the council, and it replied": a personal subject in
            # the first clause means "it" is a different referent.
            # Where two noun phrases precede "it", the competing-antecedent
            # rule already reports the sentence; flag it once.
            kept = []
            for m in matches:
                sent = _sentence_around(haystack, m.start(), m.end())
                if re.match(r"\s*(?:I|We|You|He|She|They)\b", sent):
                    continue
                cut = sent.find(m.group(0).strip())
                if (re.search(rules.COMPETING_ANTECEDENT, sent[max(cut, 0):], re.I)
                        and len(re.findall(rules.ANTECEDENT_NP, sent[:max(cut, 0)], re.I))
                        >= COMPETING_NP_MIN):
                    continue
                kept.append(m)
            matches = kept
        if label in _SUPPRESSIBLE:
            matches = [m for m in matches
                       if not has_concrete_evidence(_sentence_around(haystack, m.start(), m.end()))]
        if not matches:
            continue
        if (len(matches) >= REUSE_MIN and label not in REUSE_EXCLUDED
                and label not in STRUCTURAL_COUNTED):
            reused.append(f"{label} ×{len(matches)}")
        if label == "rule-of-three triad":
            rate = 1000 * len(matches) / max(1, nwords)
            if rate > RULE_OF_THREE_PER1K_MAX:
                out.append(Finding("P2", "structural", label, f"×{len(matches)} (rate {rate:.2f}/1k)"))
        else:
            sev = "P2" if label in STRUCTURAL_P2 else "P1"
            detail = _snippet(haystack, matches[0])
            if label in STRUCTURAL_COUNTED and len(matches) > 1:
                detail = f"×{len(matches)} — first: {detail}"
            out.append(Finding(sev, "structural", label, detail))
    if reused:
        out.append(Finding("P2", "structural", "construction used twice", "; ".join(reused)))
    return out


def scan_anaphora(text: str) -> list:
    """3+ consecutive sentences opening on the same word (triple-repeat
    anaphora). Gated against ANAPHORA_STOPWORDS and digit openers, because
    repeated function-word or enumerator openers are ordinary structure. P2 —
    anaphora is also a deliberate human rhetorical device."""
    flat = _flatten(clean(text))
    sents = [s for s in _SENTENCE_SPLIT.split(flat) if len(s.split()) > 1]
    out = []
    run_word, run_len = None, 0
    for s in sents + [""]:            # sentinel flushes the final run
        mo = re.match(r"[A-Za-z']+", s)
        w = mo.group(0).lower() if mo else None
        if w is not None and w == run_word:
            run_len += 1
        else:
            if (run_word and run_len >= ANAPHORA_RUN_MIN
                    and run_word not in ANAPHORA_STOPWORDS and not run_word.isdigit()):
                out.append(Finding("P2", "structural", "repeated sentence openers (anaphora)",
                                   f"\"{run_word.capitalize()} …\" ×{run_len} consecutive"))
            run_word, run_len = w, 1
    return out


def _paragraph_sentences(text: str):
    """Sentences of each paragraph, as one list per paragraph.

    Both run detectors below are about *consecutive* sentences, and a paragraph
    break ends a run: the last sentence of one paragraph and the first of the
    next are neither an echo nor a stacked interrogation, however alike they
    read. Sentence splitting follows the convention the other sentence-level
    scanners use — terminal punctuation, then a capital or a digit.
    """
    out = []
    for para in re.split(r"\n\s*\n", text):
        flat = _flatten(clean(para))
        # The lookbehind allows a closing quote or bracket between the
        # terminal punctuation and the space, so a quoted run of questions
        # ("Why now?" "Why here?" "Why us?") splits into three sentences.
        sents = [pt.strip() for pt in
                 _SENTENCE_SPLIT.split(flat)
                 if pt.strip()]
        if sents:
            out.append(sents)
    return out


def _content_grams(sentence: str, n: int) -> set:
    """Word n-grams of a sentence, dropping those made only of function words
    and those whose content words are all part of a capitalised name.

    The name guard was added 2026-10-23 after the Graphite corpus audit
    (MAINTENANCE.md section 12): "The Addiction Medicine Dual Diagnosis Clinic
    opened in 2019. Patients at the Addiction Medicine Dual Diagnosis Clinic
    wait two weeks" repeats a name, not a sentence frame. A capitalised word
    counts as part of a name unless it opens the sentence on its own."""
    tokens = re.findall(r"[A-Za-z0-9'’-]+", sentence)
    words = [t.lower() for t in tokens]
    named = [t[:1].isupper() and (i > 0 or (len(tokens) > 1 and tokens[1][:1].isupper()))
             for i, t in enumerate(tokens)]
    out = set()
    for i in range(len(words) - n + 1):
        gram = words[i:i + n]
        content = [k for k in range(i, i + n) if words[k] not in ECHO_FUNCTION_WORDS]
        if content and not all(named[k] for k in content):
            out.add(" ".join(gram))
    return out


def scan_sentence_echo(text: str) -> list:
    """Flag runs of consecutive sentences built on the same skeleton.

    "A shopping cart is an object in the system. A chat room is an object in
    the system." Each sentence is fine; the run is the tell, because the
    second sentence restates the first's frame instead of advancing it.
    Adjacent sentences must share a content-bearing word run of
    SENTENCE_ECHO_NGRAM words. P2: deliberate parallelism is a real
    rhetorical device, and a definition list legitimately repeats its frame.

    Adapted 2026-08-28 from tools.simonwillison.net/llm-cliche-highlighter,
    with the function-word guard added here.
    """
    out = []
    for paragraph in _paragraph_sentences(text):
        # Short sentences are kept in the sequence and given an empty gram
        # set, so one of them ENDS a run rather than closing the gap across
        # it. Filtering them out first made "A shopping cart is an object in
        # the system. Fine. A chat room is an object in the system." read as
        # two consecutive echoing sentences, which it is not.
        sents = paragraph
        grams = [_content_grams(st, SENTENCE_ECHO_NGRAM)
                 if len(st.split()) >= SENTENCE_ECHO_MIN_WORDS else set()
                 for st in sents]
        i = 0
        while i < len(sents):
            j, shared = i, None
            while j + 1 < len(sents):
                common = grams[j] & grams[j + 1]
                if not common:
                    break
                shared = max(common, key=len)
                j += 1
            run = j - i + 1
            if run >= SENTENCE_ECHO_RUN_MIN and shared:
                out.append(Finding("P2", "structural", "echoing sentence run",
                                   f"{run} consecutive sentences echoing "
                                   f"\"{shared}\" — {sents[i][:60].strip()}…"))
                i = j + 1
            else:
                i += 1
    return out


_TRAILING_CLOSERS = "\"”’')]}"


def _ends_in_question(sentence: str) -> bool:
    """True when a sentence ends in "?", ignoring any closing quotes or
    brackets after it — a quoted question is still a question."""
    return sentence.rstrip(_TRAILING_CLOSERS).endswith("?")


def scan_question_chain(text: str) -> list:
    """Flag runs of consecutive question sentences.

    "Do I know how it works? Where it breaks? Which corners it cut?" — the
    stacked interrogation performs enquiry rather than answering anything.
    P2, and gated at three rather than the two the source tool uses: a pair
    of consecutive questions is ordinary in an interview write-up, an FAQ,
    or a Socratic paragraph, so two would cost more than it caught.

    Adapted 2026-08-28 from tools.simonwillison.net/llm-cliche-highlighter.
    """
    out = []
    for sents in _paragraph_sentences(text):
        i = 0
        while i < len(sents):
            j = i
            while j < len(sents) and _ends_in_question(sents[j]):
                j += 1
            run = j - i
            if run >= QUESTION_CHAIN_RUN_MIN:
                out.append(Finding(
                    "P2", "structural", "stacked rhetorical questions",
                    f"{run} questions in a row — {sents[i][:60].strip()}…"))
                i = j
            else:
                i += 1
    return out


def scan_abstraction_stacking(text: str) -> list:
    """Flag a sentence that stacks 2+ distinct abstraction-scaffolding proxies
    (wh-cleft, coined hyphenate, "X rather than Y"). Each proxy alone is
    ordinary; the co-occurrence is the LLM cadence — a balanced contrast of
    abstractions with nothing concrete to picture. P2, since dense technical
    prose can legitimately trip it."""
    flat = _flatten(text)
    sents = [s for s in _SENTENCE_SPLIT.split(flat) if len(s.split()) > 3]
    out = []
    for s in sents:
        hits = [label for pat, label in _ABSTRACTION_PROXIES if pat.search(s)]
        if len(hits) >= ABSTRACTION_PROXY_MIN:
            out.append(Finding("P2", "structural", "abstraction-stacking",
                               f"{len(hits)} proxies: {', '.join(hits)} — {s[:60].strip()}…"))
    return out


def scan_clause_chain(text: str) -> list:
    """Flag long sentences that make the reader retain too many logical links.

    Length alone is not the problem. This advisory requires both 35+ words and
    at least three temporal, causal, concessive, or coordinating links.
    """
    flat = _flatten(text)
    out = []
    for sentence in _SENTENCE_SPLIT.split(flat):
        nwords = len(re.findall(r"[A-Za-z][A-Za-z'\-]*", sentence))
        links = _CLAUSE_LINK.findall(sentence)
        if nwords >= CLAUSE_CHAIN_MIN_WORDS and len(links) >= CLAUSE_CHAIN_MIN_LINKS:
            out.append(Finding(
                "P2", "structural", "clause-chain overload",
                f"{nwords} words, {len(links)} logical links — {sentence[:60].strip()}…",
            ))
    return out


def scan_mixed_metaphor_cluster(text: str) -> list:
    """Surface incompatible physical metaphors stacked over abstractions.

    Each proxy is ordinary English by itself. Three distinct families in one
    sentence are enough to ask whether the writer has made the mechanism harder
    to picture rather than easier.
    """
    flat = _flatten(text)
    out = []
    for sentence in _SENTENCE_SPLIT.split(flat):
        hits = [label for pattern, label in _METAPHOR_PROXIES if pattern.search(sentence)]
        if len(hits) >= MIXED_METAPHOR_PROXY_MIN:
            out.append(Finding(
                "P2", "structural", "mixed-metaphor cluster",
                f"{len(hits)} families: {', '.join(hits)} — {sentence[:60].strip()}…",
            ))
    return out


def scan_unanchored_comparison(text: str) -> list:
    """Find inability to perceive "the difference" when neither side is named."""
    flat = _flatten(text)
    out = []
    for sentence in _SENTENCE_SPLIT.split(flat):
        match = _UNANCHORED_DIFFERENCE.search(sentence)
        if not match:
            continue
        # "Both" and an explicit comparison verb usually supply recoverable
        # alternatives earlier in the sentence even without "between X and Y".
        before = sentence[:match.start()]
        if re.search(r"\bboth\b|\bcompar(?:e|ed|ing)\b", before, re.I):
            continue
        out.append(Finding(
            "P2", "structural", "unanchored comparison (\"the difference\")",
            _snippet(sentence, match),
        ))
    return out


def scan_pronoun_reference(text: str) -> list:
    """Advisory (P2) scans for a clause picked up by a bare pronoun.

    Two shapes, both gated so ordinary English survives:

    - Sentence-initial "This is / That means / It is the …" continuing from the
      previous sentence. One is normal writing, so this is count-gated at
      BARE_DEMONSTRATIVE_MIN and reported as a total, like the soft verbs.
    - Clause-medial "…, and that is / it does …" where two or more noun phrases
      precede the pronoun in the same sentence, so the reader has to
      reverse-parse to find the referent. One finding per sentence.
    """
    flat = _flatten(text)
    out = []
    # Case-sensitive by design: the opener has to be sentence-initial capitals.
    opener = re.compile(rules.BARE_DEMONSTRATIVE_OPENER)
    n = len(opener.findall(flat))
    if n >= BARE_DEMONSTRATIVE_MIN:
        out.append(Finding("P2", "structural", "bare demonstrative openers (\"This means …\")",
                           f"×{n} (threshold {BARE_DEMONSTRATIVE_MIN})"))
    competing = re.compile(rules.COMPETING_ANTECEDENT, re.I)
    np_re = re.compile(rules.ANTECEDENT_NP, re.I)
    for s in _SENTENCE_SPLIT.split(flat):
        for mo in competing.finditer(s):
            if len(np_re.findall(s[:mo.start()])) >= COMPETING_NP_MIN:
                out.append(Finding("P2", "structural",
                                   "bare pronoun, competing antecedents", _snippet(s, mo)))
                break
    return out


def scan_sentence_clusters(text: str) -> list:
    """Per-sentence scoring across the three clustering constructions
    (abstract-noun-as-actor, bare-pronoun reference, definition-last inversion).

    They travel together — inversion followed immediately by a bare-pronoun
    clause is a common cluster — and a sentence carrying two distinct
    families is a stronger signal than either alone, so it is raised to P1 even
    where the individual rules are advisory."""
    fam_pats = [(re.compile(pat, re.I | re.S), rules.SENTENCE_CLUSTER_FAMILIES[label])
                for pat, label in rules.STRUCTURAL
                if label in rules.SENTENCE_CLUSTER_FAMILIES]
    fam_pats.append((re.compile(rules.COMPETING_ANTECEDENT, re.I), "bare-pronoun-reference"))
    flat = _flatten(text)
    out = []
    for s in _SENTENCE_SPLIT.split(flat):
        if len(s.split()) <= 3:
            continue
        fams = {fam for pat, fam in fam_pats if pat.search(s)}
        if len(fams) >= CLUSTER_FAMILY_MIN:
            out.append(Finding("P1", "structural", "co-occurring constructions in one sentence",
                               f"{len(fams)}: {', '.join(sorted(fams))} — {s[:60].strip()}…"))
    return out


def scan_soft_verbs(text: str) -> list:
    """Advisory (P2) flag when the metaphorical "indicate/address" verbs
    (point to / touches on / …) are leaned on across a piece. Repetition-gated,
    since a single use is fine — the reported breakdown lets the writer decide
    which to vary."""
    flat = _flatten(text)
    counts = {}
    for pat, label in SOFT_VERBS:
        n = len(re.findall(pat, flat, re.I))
        if n:
            counts[label] = n
    total = sum(counts.values())
    if total >= SOFT_VERB_MIN:
        detail = ", ".join(f"{k} ×{v}" for k, v in sorted(counts.items()))
        return [Finding("P2", "structural", "indicate/address metaphor overuse",
                        f"{total} total: {detail}")]
    return []


def scan_meet_overuse(text: str) -> list:
    """Advisory (P2) flag when a piece leans on figurative "meet" — "meets the
    opportunity", "where ambition meets delivery", "meets a wall of process".
    Repetition-gated at MEET_MIN, since any one of them is defensible; the
    literal senses (a person, a place, a schedule, the satisfy sense) are
    subtracted first, so a text about actual meetings doesn't trip it, and so
    are quotations of any length, so a piece about the tell doesn't trip it
    either."""
    flat = _QUOTED_ANY.sub(" ", _flatten(text))
    hits = [m for m in _MEET_VERB.finditer(flat)
            if not _MEET_LITERAL_BEFORE.search(flat[:m.start()])
            and not _MEET_LITERAL_AFTER.match(flat[m.end():])]
    if len(hits) < MEET_MIN:
        return []
    return [Finding("P2", "structural", "figurative \"meet\" overuse",
                    f"×{len(hits)} (threshold {MEET_MIN}) — first: {_snippet(flat, hits[0])}")]


# Sweeping-absolute universals asserted as load-bearing claims. Advisory only
# (P2) — a prompt to the writer to check, never a hard fail. Discharged when the
# sentence actually backs the universal: an author-year citation, an explicit
# evidence marker (●), or an enumerated list. "always/never" is far too common
# to flag freely, so it fires only in a declarative (period-terminated) clause.
_ABSOLUTE_PATTERNS = [
    (re.compile(r"\bevery way\b", re.I), "every way"),
    (re.compile(r"\bnothing about\b", re.I), "nothing about"),
    (re.compile(r"\bevery one of\b", re.I), "every one of"),
    (re.compile(r"\bnot one of\b", re.I), "not one of"),
    (re.compile(r"\bin every case\b", re.I), "in every case"),
    (re.compile(r"\b(?:always|never)\b", re.I), "always/never"),
]
_ABSOLUTE_DISCHARGE = re.compile(
    r"[A-Z][a-z]+ \d{4}"                 # author-year citation ("Smith 2020")
    r"|●"                                 # explicit evidence/confidence marker
    r"|\b\w+,\s+\w+,\s+(?:and|or)\b"      # enumerated list discharging the claim
)

_STACKED_ABSOLUTE = re.compile(
    r"\b(?:always|never|cannot|can['’]t|could not|couldn['’]t|inevitably|"
    r"necessarily|impossible)\b",
    re.I,
)
_CAUSAL_LINK = re.compile(
    r"\b(?:because|therefore|thus|hence|so that|when|if|then|means? that|"
    r"leads? to|results? in)\b",
    re.I,
)
_HUMAN_COGNITIVE_CONTEXT = re.compile(
    r"\b(?:child|children|student|students|pupil|pupils|person|people|reader|"
    r"readers|learner|learners|worker|workers|patient|patients|they|he|she|"
    r"learn|learns|learned|learnt|learning|think|thinking|reasoning|understand|"
    r"understanding|recognize|recognise|feel|skill|skills|capability|capabilities|"
    r"develop|develops|developed|forming|formed)\b",
    re.I,
)


def _is_stacked_causal_absolute(sentence: str) -> bool:
    """Whether a sentence makes multiple absolute human/cognitive causal claims."""
    return (
        len(_STACKED_ABSOLUTE.findall(sentence)) >= 2
        and bool(_CAUSAL_LINK.search(sentence))
        and bool(_HUMAN_COGNITIVE_CONTEXT.search(sentence))
        and not bool(_ABSOLUTE_DISCHARGE.search(sentence))
    )


def scan_stacked_causal_absolutes(text: str) -> list:
    """Raise stacked, unsupported human/cognitive causal absolutes to P1."""
    flat = _flatten(text)
    out = []
    for sentence in _SENTENCE_SPLIT.split(flat):
        if _is_stacked_causal_absolute(sentence):
            terms = _STACKED_ABSOLUTE.findall(sentence)
            out.append(Finding(
                "P1", "credibility", "stacked causal absolutes",
                f"{len(terms)} absolutes ({', '.join(terms)}) — "
                f"{sentence[:60].strip()}…",
            ))
    return out


def scan_absolutes(text: str) -> list:
    """Surface sweeping-absolute hyperbole for review (P2). One finding per
    distinct universal across the piece, so it prompts rather than floods."""
    flat = _flatten(text)
    sents = _SENTENCE_SPLIT.split(flat)
    out, seen = [], set()
    for s in sents:
        if _is_stacked_causal_absolute(s):
            continue  # the stronger P1 rule owns this sentence
        if _ABSOLUTE_DISCHARGE.search(s):
            continue
        for pat, label in _ABSOLUTE_PATTERNS:
            if label == "always/never" and not s.rstrip().endswith("."):
                continue
            if label in seen:
                continue
            if pat.search(s):
                seen.add(label)
                out.append(Finding("P2", "structural", "sweeping-absolute hyperbole",
                                   f"\"{label}\" — {s.strip()[:60].rstrip()}…"))
    return out


def scan_sentence_rhythm(m: dict) -> list:
    """Sentence-length variation (P2). The Economist's July 2026 human/AI
    comparison makes this one of its two headline axes: "Bots' sentences tend to
    be long; paragraphs are rarely interrupted with short, punchy statements."

    Two independent signals, both scale-free so a naturally long-sentence writer
    is not penalised for being one: the coefficient of variation (sd/mean), and
    the share of sentences under 12 words. A human sample of the study's own
    prose scores 0.61 and 0.20; the floors, recalibrated on 2026-10-23 to the
    5th percentile of clean human web articles, are SENT_CV_MIN and
    SHORT_SENT_FRAC_MIN."""
    out = []
    if m["sentences"] < SENT_VARIATION_MIN_SENTS:
        return out
    if m["sent_cv"] < SENT_CV_MIN:
        out.append(Finding("P2", "stylometric", "uniform sentence length",
                           f"variation {m['sent_cv']:.2f} (floor {SENT_CV_MIN}; "
                           f"mean {m['sent_mean']:.0f} words, sd {m['sent_sd']:.0f})"))
    if m["pct_short"] < SHORT_SENT_FRAC_MIN:
        out.append(Finding("P2", "stylometric", "no short sentences",
                           f"{m['pct_short']:.0%} under 12 words "
                           f"(floor {SHORT_SENT_FRAC_MIN:.0%})"))
    return out


def scan_punctuation_scarcity(m: dict, raw_text: str) -> list:
    """Punctuation *scarcity* (P2) — the one signal that runs opposite to every
    other rule here, which all flag excess. The Economist (July 2026): LLMs
    "are very Joycean about it: they use fewer commas and semicolons than
    humans (and hardly any parentheses)… in part because they do not quote
    experts." The comma half no longer holds for current models (see the
    constants above), so the signals are no semicolons, no brackets, and
    nobody quoted.

    Cluster-gated at PUNCT_SCARCITY_SIGNAL_MIN, because any one of these is a
    legitimate style — plenty of good writers never reach for a semicolon. The
    quote count runs on the RAW text, since strip_escaped masks long quoted
    spans before anything else sees them."""
    if m["words"] < PUNCT_SCARCITY_MIN_WORDS:
        return []
    signals = []
    # Raw counts, not the rounded per-1k rates: one semicolon in 24,000 words
    # rounds to 0.0/1k but is not "no semicolons".
    if m["semicolons"] == 0:
        signals.append("no semicolons")
    if m["parens"] == 0:
        signals.append("no parentheses")
    if m["words"] >= QUOTE_MIN_WORDS and not re.search(r"[\"“”]", raw_text):
        signals.append("nobody quoted")
    if len(signals) >= PUNCT_SCARCITY_SIGNAL_MIN:
        return [Finding("P2", "stylometric", "sparse punctuation",
                        f"{len(signals)} signals: {'; '.join(signals)}")]
    return []


def scan_lexical_register(m: dict) -> list:
    """Long-word and Latinate-suffix density (P2) — Orwell's "pretentious
    diction", and what the study found replaced "delve" and "tapestry": "a
    significant number of polysyllables", "more rare words and scientific
    lingo", "fond of nominalisations".

    Measured as a rate rather than a word list, so it keeps working as the
    fashionable vocabulary moves on. Register varies enormously by genre, so the
    caps are deliberately generous (see the calibration note above) — treat a
    hit as a prompt to reread, and set a Profile if you write technical prose."""
    out = []
    if m["words"] < REGISTER_MIN_WORDS:
        return out
    if m["long_word_pct"] > LONG_WORD_PCT_MAX:
        out.append(Finding("P2", "stylometric", "long-word density",
                           f"{m['long_word_pct']:.1%} of words are 8+ letters "
                           f"(cap {LONG_WORD_PCT_MAX:.0%})"))
    if m["latinate_pct"] > LATINATE_PCT_MAX:
        out.append(Finding("P2", "stylometric", "Latinate/nominalisation density",
                           f"{m['latinate_pct']:.1%} of words end -tion/-ment/-ity/… "
                           f"(cap {LATINATE_PCT_MAX:.1%})"))
    return out


def scan_inline_bold(text: str, nwords: int) -> list:
    """Flag boldface used for emphasis inside running prose.

    Wikipedia's guide lists overuse of boldface among its formatting signs.
    Three things are deliberately not counted, because each is a structure this
    ruleset endorses rather than a tic:

    - a bold run opening a paragraph or list item ("**Domain knowledge** is the
      foundation…", "**2027** — translation begins"), which labels a block;
    - table cells, where bold marks a header or a key column;
    - anything the escape hatch masked (fenced code, blockquotes, quotations),
      so a document quoting heavily-emphasised source material is not charged
      for someone else's formatting.

    A rate, not a count, and advisory: house styles differ.
    """
    if nwords < INLINE_BOLD_MIN_WORDS:
        return []
    inline = 0
    for block in re.split(r"\n\s*\n", text):
        for i, line in enumerate(block.split("\n")):
            if re.match(r"^\s*\|", line):          # table row
                continue
            body = re.sub(r"^\s*(?:[-*+]|\d+[.)]|>)\s*", "", line)
            for mo in re.finditer(r"\*\*[^*\n]+\*\*", body):
                # Only a run opening the *block* is a label. A run opening a
                # hard-wrapped continuation line is mid-sentence emphasis.
                opens_block = i == 0 and not body[:mo.start()].strip()
                if not opens_block:
                    inline += 1
    rate = 100.0 * inline / max(1, nwords)
    if rate > INLINE_BOLD_PER100_MAX:
        return [Finding("P2", "structural", "inline boldface overuse",
                        f"{inline} mid-sentence bold runs, {rate:.1f}/100 words "
                        f"(cap {INLINE_BOLD_PER100_MAX}/100)")]
    return []


_SETEXT_H1 = re.compile(r"^=+\s*$")
_SETEXT_H2 = re.compile(r"^-{2,}\s*$")


def _heading_levels(text: str):
    """Heading levels in document order, ATX and setext, skipping fenced code.

    The fence tracker matches the opening marker and width, so a ~~~ line inside
    a ``` block does not close it and a #-comment in a shell sample is not a
    heading. Setext underlines are read too: without them a `Methods\n-------`
    section leaves an apparent hole in the outline.
    """
    lines = text.split("\n")
    out, fence = [], None
    for i, line in enumerate(lines):
        mo = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mo:
            marker = mo.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        atx = re.match(r"^(#{1,6})\s+\S", line)
        if atx:
            out.append((len(atx.group(1)), line.strip()))
            continue
        if line.strip() and i + 1 < len(lines):
            nxt = lines[i + 1]
            if _SETEXT_H1.match(nxt):
                out.append((1, line.strip()))
            elif _SETEXT_H2.match(nxt) and not re.match(r"^\s*[-*+]\s", line):
                out.append((2, line.strip()))
    return out


def scan_heading_structure(text: str) -> list:
    """Flag a skipped heading level, and more level-1 headings than a document
    can have titles. Both are on Wikipedia's list. Two level-1 headings is a
    compilation of two documents, which is ordinary; three or more is overuse.
    """
    out, prev = [], None
    levels = _heading_levels(text)
    for level, line in levels:
        if prev is not None and level > prev + 1:
            out.append(Finding("P2", "structural", "skipped heading level",
                               f"h{prev} to h{level} — {line[:60]}"))
        prev = level
    h1 = sum(1 for level, _ in levels if level == 1)
    if h1 > H1_MAX:
        out.append(Finding("P2", "structural", "multiple level-1 headings",
                           f"{h1} level-1 headings (more than {H1_MAX})"))
    return out


def scan_stylometrics(m: dict) -> list:
    out = []
    if m["words"] >= TTR_MIN_WORDS and m["ttr"] < TTR_MIN:
        out.append(Finding("P2", "stylometric", "low vocabulary diversity (TTR)",
                            f"{m['ttr']:.2f} (warn below {TTR_MIN})"))
    return out


def scan_spelling(text: str, patterns=None) -> list:
    patterns = patterns or rules.US_SPELLINGS
    hits = sorted({mo.group(0) for pat in patterns for mo in re.finditer(pat, text, re.I)})
    return [Finding("P2", "spelling", "possible US spelling", w) for w in hits]


def run(text: str, profile=None, quick: bool = False):
    """Returns (metrics: dict, findings: list[Finding]).

    profile: optional profile-compatible object — supplies register ranges,
    hedge/booster words, em-dash cap, and tier1 allow/soft overrides. Without
    one, only the generic mechanical/structural/tier checks run (no register
    range checks, since those are author-specific by construction).
    """
    scan_text = strip_escaped(text)
    hedges = profile.hedges if profile else None
    boosters = profile.boosters if profile else None
    m = metrics(scan_text, hedges=hedges, boosters=boosters)

    findings = scan_hidden_unicode(text)   # raw text: these chars hide anywhere
    findings += scan_mechanical(scan_text)
    findings += scan_credibility(scan_text)
    allow = profile.tier1_allow if profile else None
    soft = profile.tier1_soft if profile else None
    soft_rate = profile.soft_rate_per1k_max if profile else 0.6
    findings += scan_tier1(scan_text, m["words"], allow=allow, soft=soft, soft_rate_max=soft_rate)
    findings += scan_structural(scan_text, m["words"])
    findings += scan_stacked_causal_absolutes(scan_text)  # P1: credibility gate
    findings += scan_review_limit_contradictions(scan_text)  # P1: paragraph-level evidence gate
    findings += scan_sentence_clusters(scan_text)   # P1: runs in quick mode too

    # Em-dash frequency runs only when a profile supplies a cap. It was removed
    # from the default ruleset on 2026-10-23: the last model family it
    # described, Claude, stopped overusing the mark (Opus 5.5 writes 0.02 per
    # 1,000 words in Graphite's parallel corpus, against 1.31 for the pre-2022
    # human articles on the same topics), so a default cap now mostly flags
    # human writers: 12.6% of clean human articles against 0.0% of Opus 5.5's. An author or
    # house-style cap remains useful, and short passages are never rated, since
    # one mark in a short paragraph creates an absurd per-1k figure. See
    # MAINTENANCE.md sections 1 and 12.
    emdash_max = getattr(profile, "emdash_per1k_max", None) if profile else None
    if emdash_max is None:
        pass
    elif m["words"] >= EMDASH_MIN_WORDS and m["emdash_closed_per1k"] > emdash_max:
        findings.append(Finding("P2", "structural", "em-dash frequency (closed, word—word)",
                                 f"{m['emdash_closed_per1k']}/1k (cap {emdash_max}/1k)"))
    elif m["words"] >= EMDASH_MIN_WORDS and m["emdash_per1k"] > 2 * emdash_max:
        findings.append(Finding("P2", "structural", "em-dash frequency (total)",
                                 f"{m['emdash_per1k']}/1k (cap {2 * emdash_max}/1k)"))

    if not quick:
        findings += scan_tier2_clusters(scan_text)
        findings += scan_tier3(scan_text, m["words"])
        findings += scan_anaphora(scan_text)
        findings += scan_sentence_echo(scan_text)
        findings += scan_question_chain(scan_text)
        findings += scan_inline_bold(scan_text, m["words"])
        findings += scan_heading_structure(scan_text)
        findings += scan_abstraction_stacking(scan_text)
        findings += scan_clause_chain(scan_text)
        findings += scan_mixed_metaphor_cluster(scan_text)
        findings += scan_unanchored_comparison(scan_text)
        findings += scan_soft_verbs(scan_text)
        findings += scan_meet_overuse(scan_text)
        findings += scan_pronoun_reference(scan_text)
        findings += scan_absolutes(scan_text)
        findings += scan_stylometrics(m)
        findings += scan_sentence_rhythm(m)
        findings += scan_punctuation_scarcity(m, text)   # raw text: quotes are masked in scan_text
        findings += scan_lexical_register(m)
        # LLM habit: appending a second independent clause with ", and …" so
        # relentlessly that most sentences carry one. Not wrong, just a cadence;
        # advisory. Many can split into two sentences or fold into one clause.
        if (m["comma_and"] >= COMMA_AND_MIN
                and m["comma_and"] > COMMA_AND_PER_SENT_MAX * m["sentences"]):
            findings.append(Finding("P2", "structural", "comma-\"and\" overuse",
                                     f"{m['comma_and']} in {m['sentences']} sentences "
                                     f"({m['comma_and'] / max(1, m['sentences']):.0%})"))
        if m["paragraphs"] >= 4 and m["para_len_sd"] < m["para_len_mean"] * 0.15:
            findings.append(Finding("P2", "stylometric", "uniform paragraph length",
                                     f"sd {m['para_len_sd']:.1f} vs mean {m['para_len_mean']:.1f}"))
        us_patterns = profile.us_spellings if profile else None
        findings += scan_spelling(scan_text, patterns=us_patterns)

    if profile:
        findings += profile.check_ranges(m)
        flat_scan_text = _flatten(scan_text)
        for pat, label in getattr(profile, "hard_tell_patterns", lambda: [])():
            mo = re.search(pat, flat_scan_text, re.I | re.S)
            if mo:
                findings.append(Finding("P1", "profile-hard-tell", label, _snippet(flat_scan_text, mo)))
        # Register-specific advisories (P2), such as the agent-jargon patterns
        # of the technical-agent profile. Never gate-failing.
        # A profile may guard an advisory: skip a match whose sentence carries
        # concrete evidence (a number, a citation, a link), or whose sentence
        # matches an exclusion pattern. Repeats are counted in the detail.
        guards = getattr(profile, "advisory_guards", None) or {}
        for pat, label in getattr(profile, "advisory_patterns", lambda: [])():
            guard = guards.get(label, {})
            kept = []
            for mo in re.finditer(pat, flat_scan_text, re.I | re.S):
                sent = _sentence_around(flat_scan_text, mo.start(), mo.end())
                if guard.get("evidence") and has_concrete_evidence(sent):
                    continue
                if guard.get("exclude") and re.search(guard["exclude"], sent, re.I):
                    continue
                kept.append(mo)
            if kept:
                detail = _snippet(flat_scan_text, kept[0])
                if len(kept) > 1:
                    detail = f"×{len(kept)} — first: {detail}"
                findings.append(Finding("P2", "profile-advisory", label, detail))

    # Public contract: quick mode returns gate-level findings only. Some shared
    # scanners calculate mixed severities, so enforce the contract once at the
    # boundary rather than allowing implementation order to leak into the API.
    if quick:
        findings = [f for f in findings if f.severity in ("P0", "P1")]

    return m, findings
