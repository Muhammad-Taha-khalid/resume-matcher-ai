# Week 2 Task 2: Resume Parser & Skill Cleaner

## Files included

- `data/taxonomy.json`: canonical skills and aliases across Backend, Frontend, AI/ML, Data, Cloud, DevOps, Database, Systems and Mobile.
- `src/matcher/taxonomy/normalizer.py`: typed, JSON-backed `extract_skills(text: str) -> dict` function.
- `tests/test_normalizer.py`: unit tests for aliases, punctuation, duplicates, empty input and false-positive boundaries.

## Add to the existing project

Extract this ZIP into the root of your existing `resume-matcher-ai` project and merge folders. Do not delete or replace existing files.

## Run in VS Code

Use the existing project virtual environment if you have one. Install pytest if needed, then run:

```bash
python -m pytest tests/test_normalizer.py -v
```

The normalizer uses only the Python standard library. The taxonomy is loaded from `data/taxonomy.json`.

## Output contract

`extract_skills()` returns `canonical_skills` as a unique sorted list and `raw_matched_aliases` as a mapping from each canonical skill to the distinct exact text snippets found in the resume.

## Boundary behavior

Patterns use the requested lookarounds `(?<![A-Za-z0-9_+#.])` and `(?![A-Za-z0-9_+#.])`, not `\b`. This supports punctuation-bearing skills such as `C++`, `C#`, `.NET`, and `Node.js`, and prevents short aliases from matching inside words such as Google, React, or email.
