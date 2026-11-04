"""Stable identifiers for machine-readable findings.

Human-readable labels can be clarified over time. Consumers should key on the
identifier returned here instead of parsing those labels.
"""
import re
import unicodedata


def _slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = value.lower().replace('"', "")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def rule_id_for(category: str, label: str) -> str:
    """Return the public identifier for a finding.

    The broad rule family is encoded independently from presentation text.
    When a label is renamed, retain its existing slug here with an explicit
    override rather than silently changing the public identifier.
    """
    if label.startswith("hidden unicode:"):
        return "mechanical.hidden-unicode"
    if category == "mechanical":
        return f"mechanical.{_slug(label)}"
    if category == "credibility":
        return f"credibility.{_slug(label)}"
    if category in ("tier1", "tier1-soft"):
        return f"lexical.tier1.{_slug(label)}"
    if category == "tier1-stack":
        return "lexical.tier1.stack"
    if category == "tier2-cluster":
        return "lexical.tier2.cluster"
    if category == "tier3-density":
        return "lexical.tier3.density"
    if category == "tier3-phrase":
        return f"lexical.tier3.phrase.{_slug(label)}"
    if category == "tier3-phrase-cluster":
        return "lexical.tier3.phrase-cluster"
    if category == "structural":
        renamed = {
            'abstractions "meet" ("ambition meets reality")':
                "structural.abstractions-meet-talents-meet-the-opportunity",
            'abstract subject, volitional verb ("the report wants")':
                "structural.abstract-subject-volitional-verb-the-sector-asks",
            'abstract subject, physical verb ("strategy reaches 37% of branches")':
                "structural.abstract-subject-physical-verb-maths-reaches-37-of-schools",
        }
        if label in renamed:
            return renamed[label]
        if label.startswith("em-dash frequency"):
            suffix = "closed" if "closed" in label else "total"
            return f"structural.em-dash-frequency.{suffix}"
        return f"structural.{_slug(label)}"
    if category == "stylometric":
        return f"stylometric.{_slug(label)}"
    if category == "spelling":
        return "spelling.possible-us-spelling"
    if category == "profile-hard-tell":
        return f"profile.hard-tell.{_slug(label)}"
    if category.startswith("profile"):
        return f"profile.{_slug(category)}.{_slug(label)}"
    return f"{_slug(category) or 'finding'}.{_slug(label) or 'unknown'}"
