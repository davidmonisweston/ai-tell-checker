"""Built-in profiles.

`checker.run()` accepts any profile-compatible object. `Profile` is the
reference implementation of that interface with neutral defaults, and the
named profiles below adapt the default ruleset to a register without changing
it for anyone else.

A profile may supply:

- hedges, boosters: word lists for the hedge/booster metrics (None = defaults);
- tier1_allow / tier1_soft: tier-1 labels never flagged / flagged only above
  soft_rate_per1k_max uses per 1,000 words;
- emdash_per1k_max: an em-dash cap. None, the default, turns the advisory off;
- us_spellings: patterns for the spelling advisory (None = defaults);
- check_ranges(metrics): extra findings from the writer's own metric ranges;
- hard_tell_patterns(): (regex, label) pairs reported at P1;
- advisory_patterns(): (regex, label) pairs reported at P2;
- advisory_guards: {label: {"evidence": bool, "exclude": regex}}. With
  "evidence", a match is skipped when its sentence carries a number, a
  citation or a link; with "exclude", when its sentence matches the regex.
"""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Profile:
    name: str = "custom"
    hedges: Optional[list] = None
    boosters: Optional[list] = None
    tier1_allow: set = field(default_factory=set)
    tier1_soft: set = field(default_factory=set)
    soft_rate_per1k_max: float = 0.6
    emdash_per1k_max: Optional[float] = None
    us_spellings: Optional[list] = None
    hard_tells: list = field(default_factory=list)
    advisories: list = field(default_factory=list)
    advisory_guards: dict = field(default_factory=dict)

    def check_ranges(self, metrics: dict) -> list:
        return []

    def hard_tell_patterns(self) -> list:
        return list(self.hard_tells)

    def advisory_patterns(self) -> list:
        return list(self.advisories)


# Technical and agent writing: commit messages, pull-request descriptions,
# code-review replies, and the reports coding agents write at the end of a
# session. Added 2026-10-23. Clark, Martin & Mahowald (arXiv:2610.29162) find
# the processing-cost constructions strongest in agentic coding sessions, and
# "Claudish" (Waterloo News, 8 September 2026) names the jargon that comes with
# them. The default ruleset was written for policy and academic prose, so:
#
# - US spellings are the norm in code-adjacent English ("color", "behavior",
#   "program" are often identifiers), so the spelling advisory is off.
# - "robust" is a term of art (robust estimator, robust to retries), so it is
#   allowed. Rate-gating it was tried first and did nothing useful: the soft
#   gate is 0.6 uses per 1,000 words, so one "robust" in a 40-word commit
#   message is 25 per 1,000 and still a P1.
# - "gated on" is reported at P2. The negatives in tests/adversarial_corpus.py
#   (OCTOBER_2026_CANDIDATES["gated.on"]) keep "voltage-gated", "gated
#   community" and "gated behind SSO" silent. "load-bearing" is already a
#   tier-1 entry. "byte-identical" was withdrawn: it is the precise term.
#
# Not included, and why (MAINTENANCE.md section 12): a code noun with a mental
# verb ("the parser wants a list") is how human developers write too ("the
# compiler knows the type"), so it stays a metric rather than a rule.
GATED_ON = (
    # Not after a hyphen ("ligand-gated on binding") and not on a clock
    # edge ("gated on the rising edge"), which is electronics.
    r"(?<![\w-])gated[^\S\n]+on\b(?![^\S\n]+(?:and|off)\b)"
    r"(?![^\S\n]+(?:the[^\S\n]+)?(?:rising|falling|leading|trailing|"
    r"positive|negative)?[^\S\n]*(?:clock|edge)\b)"
    r"(?![^\S\n]+the[^\S\n]+(?:rising|falling|leading|trailing)\b)",
    "agent jargon: \"gated on\" (say \"waits for\" or \"needs\")")

# Agent-report register, added 2026-11-11 from the declauding skill's entries
# 43-46 (v0.13.0, MIT licence) and the pull-request corpus it cites, in which
# one cluster of descriptions grew from 0.70% to 39.5% of the sample in
# 18 months (one study, one model fit; MAINTENANCE.md section 14). Profile-only
# and advisory, because every word here is ordinary in policy, legal or
# journalistic prose ("the policy was quietly dropped", "the court's ruling").
FLAT_CERTAINTY = (
    r"\b(?:plainly|quietly|provably)\b",
    "flat-certainty adverb (\"provably\", \"quietly\")")
JURIDICAL = (
    # "refuses" is absent: "connection refused" is the protocol's own word.
    r"\b(?:carve-?outs?|verdicts?|rulings?(?![^\S\n]+out\b))\b"
    r"|\b(?:has|have|had|lacks?|without|no)[^\S\n]+standing\b"
    r"(?![^\S\n]+(?:water|orders?|room|ovation|committee|desk|start|army|"
    r"wave|instructions?|meeting|item|invitation|charge|data)\b)",
    "juridical register (\"verdict\", \"carve-out\")")
VERIFICATION = (
    # "byte-identical" and "cross-checked" are absent: the first is the
    # precise term (section 12), the second ordinary English.
    r"\b(?:mutation-(?:checked|verified|tested)"
    r"|(?:live|hand|independently|adversarially)-(?:verified|checked|tested|confirmed|audited)"
    r"|re-(?:derived|derive|verified|verify|measured|checked|confirmed)"
    r"|root-caused)\b",
    "verification compound without its result (\"re-derived\")")
PRIVATIVE = (
    r"\b(?:is|are|was|were|remains?|stays?|left|leaves?)[^\S\n]+"
    r"(?:ungated|unguarded|unwired)\b"
    r"|\b(?:an?|the|two|three|four|several|all|\d+)[^\S\n]+"
    r"(?:ungated|unguarded|unwired)[^\S\n]+\w",
    "privative coinage (\"unguarded\", \"unwired\")")
AGENT_GUARDS = {
    FLAT_CERTAINTY[1]: {
        "evidence": True,
        # An instruction to write plainly is not a certainty claim.
        "exclude": r"\b(?:write|written|state|stated|say|said|speak|put|explain|"
                   r"phrase|worded)[^\S\n]+(?:\w+[^\S\n]+){0,4}?plainly\b"},
    VERIFICATION[1]: {"evidence": True},
}

TECHNICAL_AGENT = Profile(
    name="technical-agent",
    tier1_allow={"robust"},
    us_spellings=[r"(?!)"],
    advisories=[GATED_ON, FLAT_CERTAINTY, JURIDICAL, VERIFICATION, PRIVATIVE],
    advisory_guards=AGENT_GUARDS,
)

# Reference documentation: READMEs, guides and docstrings. The technical-agent
# rules, plus documentation that describes the change rather than the thing
# (declauding entry 34). Not in technical-agent, because a commit message or
# pull-request description should describe the change.
DIFF_ANCHORED = (
    r"\bwe[^\S\n]+now[^\S\n]+(?:use|do|call|store|write|run|send|return|support)\b"
    r"|\bthe[^\S\n]+(?:previous|old|former)[^\S\n]+(?:approach|implementation|"
    r"version|behaviou?r|method|code[^\S\n]?path|design)\b"
    r"|\bhas[^\S\n]+(?:since[^\S\n]+)?been[^\S\n]+(?:updated|changed|replaced|"
    r"refactored|rewritten|reworked)[^\S\n]+to\b"
    r"|\b(?:was|were)[^\S\n]+added[^\S\n]+to[^\S\n]+(?:replace|fix|handle|support|"
    r"address|work[^\S\n]+around)\b",
    "documents the change, not the thing (\"we now use\")")

TECHNICAL_DOCS = Profile(
    name="technical-docs",
    tier1_allow={"robust"},
    us_spellings=[r"(?!)"],
    advisories=[GATED_ON, FLAT_CERTAINTY, JURIDICAL, VERIFICATION, PRIVATIVE,
                DIFF_ANCHORED],
    advisory_guards=AGENT_GUARDS,
)

PROFILES = {"technical-agent": TECHNICAL_AGENT, "technical-docs": TECHNICAL_DOCS}
