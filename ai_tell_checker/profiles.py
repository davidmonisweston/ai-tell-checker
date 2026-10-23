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
- advisory_patterns(): (regex, label) pairs reported at P2.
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
TECHNICAL_AGENT = Profile(
    name="technical-agent",
    tier1_allow={"robust"},
    us_spellings=[r"(?!)"],
    advisories=[
        # Not after a hyphen ("ligand-gated on binding") and not on a clock
        # edge ("gated on the rising edge"), which is electronics.
        (r"(?<![\w-])gated[^\S\n]+on\b(?![^\S\n]+(?:and|off)\b)"
         r"(?![^\S\n]+(?:the[^\S\n]+)?(?:rising|falling|leading|trailing|"
         r"positive|negative)?[^\S\n]*(?:clock|edge)\b)"
         r"(?![^\S\n]+the[^\S\n]+(?:rising|falling|leading|trailing)\b)",
         "agent jargon: \"gated on\" (say \"waits for\" or \"needs\")"),
    ],
)

PROFILES = {"technical-agent": TECHNICAL_AGENT}
