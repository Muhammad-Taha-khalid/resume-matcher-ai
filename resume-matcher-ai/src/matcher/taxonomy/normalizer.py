"""Safe resume skill extraction using a JSON-backed canonical taxonomy."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import TypedDict


class SkillExtraction(TypedDict):
    canonical_skills: list[str]
    raw_matched_aliases: dict[str, list[str]]


@dataclass(frozen=True)
class _AliasPattern:
    canonical_skill: str
    alias: str
    pattern: re.Pattern[str]


@dataclass(frozen=True)
class SkillExtractionResult:
    """Typed internal result, converted to the public dictionary contract."""

    canonical_skills: list[str]
    raw_matched_aliases: dict[str, list[str]]

    def to_dict(self) -> SkillExtraction:
        return {
            "canonical_skills": list(self.canonical_skills),
            "raw_matched_aliases": {
                skill: list(aliases)
                for skill, aliases in self.raw_matched_aliases.items()
            },
        }


# These lookarounds deliberately treat '+', '#', and '.' as token characters.
# This avoids Python's \b pitfalls for C++, C#, .NET and Node.js.
_LEFT_BOUNDARY = r"(?<![A-Za-z0-9_+#.])"
_RIGHT_BOUNDARY = r"(?![A-Za-z0-9_+#.])"


def _taxonomy_path() -> Path:
    """Locate data/taxonomy.json from this module's project layout."""
    return Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"


@lru_cache(maxsize=1)
def _load_patterns() -> tuple[_AliasPattern, ...]:
    """Load and compile aliases once; longer aliases are checked first."""
    path = _taxonomy_path()
    if not path.is_file():
        raise FileNotFoundError(f"Skill taxonomy file not found: {path}")

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid taxonomy JSON at {path}: {exc}") from exc

    skills = data.get("skills")
    if not isinstance(skills, dict) or not skills:
        raise ValueError("Taxonomy must contain a non-empty 'skills' object")

    compiled: list[_AliasPattern] = []
    seen_aliases: dict[str, str] = {}

    for canonical_skill, definition in skills.items():
        if not isinstance(canonical_skill, str) or not canonical_skill.strip():
            raise ValueError("Canonical skill names must be non-empty strings")
        if not isinstance(definition, dict):
            raise ValueError(f"Definition for {canonical_skill!r} must be an object")
        aliases = definition.get("aliases")
        if not isinstance(aliases, list) or not aliases:
            raise ValueError(f"Skill {canonical_skill!r} must have a non-empty aliases list")

        for alias in aliases:
            if not isinstance(alias, str) or not alias.strip():
                raise ValueError(f"Invalid alias in skill {canonical_skill!r}")
            alias_key = alias.casefold()
            previous = seen_aliases.get(alias_key)
            if previous is not None and previous != canonical_skill:
                raise ValueError(
                    f"Alias {alias!r} is assigned to both {previous!r} and {canonical_skill!r}"
                )
            seen_aliases[alias_key] = canonical_skill
            regex = re.compile(
                _LEFT_BOUNDARY + re.escape(alias) + _RIGHT_BOUNDARY,
                flags=re.IGNORECASE,
            )
            compiled.append(_AliasPattern(canonical_skill, alias, regex))

    # Prefer the most specific alias when aliases overlap in the same text.
    compiled.sort(key=lambda item: (-len(item.alias), item.canonical_skill, item.alias.casefold()))
    return tuple(compiled)


def extract_skills(text: str) -> SkillExtraction:
    """Extract unique, sorted canonical skills and their raw matched aliases.

    Matching is case-insensitive and uses safe lookarounds instead of ``\b``.
    The raw text found in the resume is preserved for explanation/audit.
    Repeated occurrences of the same raw alias are returned only once.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not text.strip():
        return SkillExtractionResult([], {}).to_dict()

    found: list[tuple[int, int, str, str]] = []
    for alias_pattern in _load_patterns():
        for match in alias_pattern.pattern.finditer(text):
            found.append((
                match.start(),
                match.end(),
                alias_pattern.canonical_skill,
                match.group(0),
            ))

    # A short alias such as "JS" or "C" can occur inside a longer alias such
    # as "Node JS" or "C sharp". Keep the longest full-token match so one
    # compound skill does not incorrectly create a second skill.
    filtered: list[tuple[int, int, str, str]] = []
    for candidate in found:
        start, end, canonical, raw_alias = candidate
        contained_by_longer_match = any(
            other_start <= start
            and end <= other_end
            and (other_end - other_start) > (end - start)
            and other_canonical != canonical
            for other_start, other_end, other_canonical, _ in found
        )
        if not contained_by_longer_match:
            filtered.append(candidate)

    matches: dict[str, set[str]] = {}
    for _, _, canonical, raw_alias in filtered:
        matches.setdefault(canonical, set()).add(raw_alias)

    canonical_skills = sorted(matches)
    raw_matched_aliases = {
        skill: sorted(matches[skill], key=lambda value: (value.casefold(), value))
        for skill in canonical_skills
    }
    return SkillExtractionResult(canonical_skills, raw_matched_aliases).to_dict()


def clear_taxonomy_cache() -> None:
    """Clear compiled aliases, useful after updating taxonomy during development."""
    _load_patterns.cache_clear()
