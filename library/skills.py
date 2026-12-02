"""Load and validate the skills library: skills/<id>/SKILL.md (frontmatter + fixed sections) and skills/registry.json.

The frontmatter parser supports only the subset the library uses (scalars and block lists of scalars), so no YAML
dependency is needed. Skills are instructions for manual use; nothing here executes them.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO / "skills"
SECTIONS = ["Purpose", "Inputs", "Prerequisites", "Method", "Output contract", "Prohibited actions", "Authority",
            "Sources", "Acceptance examples"]
REQUIRED_META = ["name", "description", "id", "title", "version", "status", "owner", "product", "execution",
                 "authority", "echo_pack", "benchmark_material", "sources", "required_inputs"]
ALLOWED = {"execution": {"manual_advisory"}, "authority": {"human_review_required"},
           "status": {"draft", "reviewed", "retired"}}


class SkillError(Exception):
    pass


@dataclass
class Skill:
    meta: dict
    body: str
    sections: dict[str, str]
    path: Path
    required: list[tuple[str, str]] = field(default_factory=list)
    optional: list[tuple[str, str]] = field(default_factory=list)

    @property
    def id(self) -> str:
        return self.meta["id"]

    @property
    def benchmark(self) -> bool:
        return self.meta["benchmark_material"] is True


def parse_frontmatter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, re.S)
    if not m:
        raise SkillError("missing YAML frontmatter")
    meta: dict = {}
    key = None
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        lm = re.match(r"^\s+-\s+(.*)$", line)
        if lm:
            if key is None or not isinstance(meta.get(key), list):
                raise SkillError(f"list item without list key: {line!r}")
            meta[key].append(lm.group(1).strip())
            continue
        km = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if not km:
            raise SkillError(f"unsupported frontmatter line: {line!r}")
        key, val = km.group(1), km.group(2).strip()
        meta[key] = [] if val == "" else {"true": True, "false": False}.get(val, val)
    return meta, m.group(2)


def _inputs(items: list[str]) -> list[tuple[str, str]]:
    out = []
    for it in items:
        k, _, d = it.partition("|")
        if not re.fullmatch(r"[a-z_]+", k.strip()):
            raise SkillError(f"bad input key {k!r}")
        out.append((k.strip(), d.strip()))
    return out


def parse_skill(path: Path) -> Skill:
    meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED_META if k not in meta]
    if missing:
        raise SkillError(f"{path.parent.name}: missing metadata {missing}")
    for k, allowed in ALLOWED.items():
        if meta[k] not in allowed:
            raise SkillError(f"{meta['id']}: {k}={meta[k]!r} not allowed")
    if meta["name"] != meta["id"] or path.parent.name != meta["id"]:
        raise SkillError(f"{meta['id']}: name, id and folder must match")
    if not isinstance(meta["benchmark_material"], bool):
        raise SkillError(f"{meta['id']}: benchmark_material must be true/false")
    sections = {}
    for sm in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", body, re.S | re.M):
        sections[sm.group(1).strip()] = sm.group(2).strip()
    absent = [s for s in SECTIONS if s not in sections]
    if absent:
        raise SkillError(f"{meta['id']}: missing sections {absent}")
    acc = sections["Acceptance examples"]
    if "### Success" not in acc or "### Insufficient information" not in acc:
        raise SkillError(f"{meta['id']}: needs a success and an insufficient-information example")
    return Skill(meta, body, sections, path, _inputs(meta["required_inputs"]), _inputs(meta.get("optional_inputs", [])))


def load_registry(skills_dir: Path = SKILLS_DIR) -> dict:
    return json.loads((skills_dir / "registry.json").read_text(encoding="utf-8"))


def load_skills(skills_dir: Path = SKILLS_DIR) -> dict[str, Skill]:
    """Load every registered skill and check it against the registry. Raises SkillError on any inconsistency."""
    reg = load_registry(skills_dir)
    skills = {}
    for entry in reg["skills"]:
        path = skills_dir / entry["id"] / "SKILL.md"
        if not path.exists():
            raise SkillError(f"{entry['id']}: SKILL.md missing")
        s = parse_skill(path)
        for k in ("owner", "product", "execution", "authority"):
            if s.meta[k] != entry[k]:
                raise SkillError(f"{s.id}: {k} differs from registry ({s.meta[k]!r} vs {entry[k]!r})")
        if s.meta["title"] != entry["name"] or not s.meta["version"].startswith(entry["version"]):
            raise SkillError(f"{s.id}: title/version differs from registry")
        skills[s.id] = s
    extra = {p.parent.name for p in skills_dir.glob("*/SKILL.md")} - set(skills)
    if extra:
        raise SkillError(f"unregistered skill files: {sorted(extra)}")
    return skills


def search(skills: dict[str, Skill], text: str = "", product=None, owner=None, status=None) -> list[Skill]:
    terms = [t for t in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(t) > 1]
    out = []
    for s in skills.values():
        if (product and s.meta["product"] not in product) or (owner and s.meta["owner"] not in owner) or \
                (status and s.meta["status"] not in status):
            continue
        hay = (s.meta["title"] + " " + s.meta["description"] + " " + s.body).lower()
        if all(t in hay for t in terms):
            out.append(s)
    return out
