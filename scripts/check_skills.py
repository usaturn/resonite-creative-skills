#!/usr/bin/env python3
# /// script
# requires-python = ">=3.14"
# dependencies = ["markdown-it-py==4.3.0"]
# ///
"""Structural checks for the skills under .agents/skills.

Run with: uv run --no-project --python 3.14 scripts/check_skills.py
A broken layout does not fail any runtime loudly: a skill simply stops loading,
a reference stops resolving or provenance goes missing. These checks catch that.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".agents" / "skills"
CLAUDE_SKILLS = ROOT / ".claude" / "skills"
REFERENCES = "references"
SOURCES = SKILLS / REFERENCES / "blender-skills-sources.json"
LICENSE = SKILLS / REFERENCES / "blender-skills-LICENSE.txt"
# Skills that are not derived from arjun988/blender-skills and have no provenance entry.
NOT_DERIVED = frozenset({"meshy-resoloop"})
MARKDOWN = MarkdownIt("commonmark")
TABLE_NAME = re.compile(r"^\|\s*`([^`]+)`\s*\|")


def skill_dirs() -> set[str]:
    return {p.name for p in SKILLS.iterdir() if p.is_dir() and not p.is_symlink() and p.name != REFERENCES}


def readme_skills(errors: list[str]) -> set[str]:
    names: set[str] = set()
    in_section = found = False
    for line in (ROOT / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_section = line.strip() == "## 内容"
            found = found or in_section
            continue
        match = TABLE_NAME.match(line) if in_section else None
        if match:
            names.add(match.group(1))
    if not found:
        errors.append("README.md: no '## 内容' section")
    return names


def frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line == "---":
            return fields
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip().strip('"')
    return None


def check_readme(errors: list[str], skills: set[str]) -> None:
    listed = readme_skills(errors)
    for name in sorted(listed - skills):
        errors.append(f"README.md: listed skill has no directory: {name}")
    for name in sorted(skills - listed):
        errors.append(f"README.md: skill is not listed in '## 内容': {name}")


def check_skill_files(errors: list[str], skills: set[str]) -> None:
    for name in sorted(skills):
        path = SKILLS / name / "SKILL.md"
        if not path.is_file():
            errors.append(f"{name}: missing SKILL.md")
            continue
        fields = frontmatter(path.read_text(encoding="utf-8"))
        if fields is None:
            errors.append(f"{name}: SKILL.md has no frontmatter")
            continue
        if fields.get("name") != name:
            errors.append(f"{name}: frontmatter name is {fields.get('name')!r}")
        if not fields.get("description"):
            errors.append(f"{name}: frontmatter description is empty")


def check_links(errors: list[str], skills: set[str]) -> None:
    expected = skills | {REFERENCES}
    present = {p.name for p in CLAUDE_SKILLS.iterdir()} if CLAUDE_SKILLS.is_dir() else set()
    for name in sorted(expected - present):
        errors.append(f".claude/skills/{name}: missing")
    for name in sorted(present - expected):
        errors.append(f".claude/skills/{name}: no matching .agents/skills entry")
    for name in sorted(expected & present):
        link = CLAUDE_SKILLS / name
        target = f"../../.agents/skills/{name}"
        if not link.is_symlink() or os.readlink(link) != target:
            errors.append(f".claude/skills/{name}: must be a symlink to {target}")


def link_targets(text: str) -> list[str]:
    """Destinations of links, images and reference definitions, as CommonMark parses them."""
    env: dict = {}
    targets: list[str] = []

    def walk(tokens) -> None:
        for token in tokens:
            if token.type == "link_open":
                targets.append(str(token.attrGet("href")))
            elif token.type == "image":
                targets.append(str(token.attrGet("src")))
            if token.children:
                walk(token.children)

    walk(MARKDOWN.parse(text, env))
    targets += [str(reference["href"]) for reference in env.get("references", {}).values()]
    return [unquote(target) for target in targets]


def check_relative_links(errors: list[str]) -> None:
    for path in sorted(SKILLS.rglob("*.md")):
        for target in link_targets(path.read_text(encoding="utf-8")):
            if "://" in target or target.startswith(("#", "mailto:")):
                continue
            relative = target.split("#", 1)[0]
            if not (path.parent / relative).exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link {target}")


def check_provenance(errors: list[str], skills: set[str]) -> None:
    try:
        documents = json.loads(SOURCES.read_text(encoding="utf-8"))["documents"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(f"{SOURCES.relative_to(ROOT)}: unreadable: {error}")
        return
    covered: set[str] = set()
    for key, entry in documents.items():
        for field in ("source_paths", "modifications", "output_paths"):
            value = entry.get(field) if isinstance(entry, dict) else None
            if not value or (isinstance(value, str) and not value.strip()):
                errors.append(f"blender-skills-sources.json: {key}: {field} is empty")
        outputs = (entry.get("output_paths") or []) if isinstance(entry, dict) else []
        for output in outputs:
            covered.add(output)
            if not (ROOT / output).is_file():
                errors.append(f"blender-skills-sources.json: {key}: missing output {output}")
    if documents and not LICENSE.is_file():
        errors.append(f"{LICENSE.relative_to(ROOT)}: missing")
    required = {f".agents/skills/{name}/SKILL.md" for name in skills - NOT_DERIVED}
    required |= {f".agents/skills/{REFERENCES}/{p.name}" for p in (SKILLS / REFERENCES).glob("*.md")}
    for path in sorted(required - covered):
        errors.append(f"blender-skills-sources.json: no documents entry covers {path}")


def main() -> int:
    errors: list[str] = []
    skills = skill_dirs()
    check_readme(errors, skills)
    check_skill_files(errors, skills)
    check_links(errors, skills)
    check_relative_links(errors)
    check_provenance(errors, skills)
    for error in errors:
        print(f"check_skills: {error}", file=sys.stderr)
    if errors:
        return 1
    print(f"check_skills: ok ({len(skills)} skills)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
