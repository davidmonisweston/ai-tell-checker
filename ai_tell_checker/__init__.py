"""ai_tell_checker — deterministic, stdlib-only prose-pattern linter.

Author-agnostic by design: ships a generic default ruleset (production
residue, tiered vocabulary, structural regexes, stylometric metrics) and
accepts an optional profile-compatible object to adapt register ranges and
reclassify individual tells as allowed or soft for a specific writer's verified
usage.

It surfaces revision candidates and production residue; it does not determine
authorship. No third-party dependencies, no LLM in the loop — every number is
computed by Python so results are reproducible and auditable.
"""
__version__ = "1.3.0"

from .checker import Finding, metrics, run, strip_escaped

__all__ = ["Finding", "metrics", "run", "strip_escaped"]
