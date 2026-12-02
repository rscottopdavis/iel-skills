"""Public Skills Library acceptance tests: validation, authority boundaries, public knowledge readiness, exports, privacy.

Run from the package root: python -m pytest tests -q
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from library import readiness as R
from library.skills import load_skills

PKG = Path(__file__).resolve().parents[1]
CORPUS_VERSION = "ccg-public-corpus/0.2"
PUBLIC_SKILLS = {"commercial-assessment", "context-pack", "decision-rights", "executive-brief", "market-entry-review",
                 "workflow-handoff"}
SAMPLE = {"chord_decision_record": "{\"schema_version\": \"chord.decision_record/0.2\"}", "chord_context": "as-of 2026-11-24",
          "echo_snapshot": CORPUS_VERSION, "role": "Operations", "decision_context": "Austria Finance review",
          "operating_model_source": "Harmony v0.1", "verified_outputs": "Chord records SE/AT/FI",
          "decision_question": "Pilot the governed quote workflow?", "market_dataset": "Overture 4c87f012",
          "criteria_weights": "Balanced"}


@pytest.fixture(scope="module")
def lib():
    return load_skills(), R.load_echo()


def test_library_validates_and_excludes_benchmark_skill(lib):
    skills, cat = lib
    assert set(skills) == PUBLIC_SKILLS
    assert not (PKG / "skills" / "assurance-review").exists()
    assert all(not s.benchmark for s in skills.values())
    assert cat.snapshot_date.startswith(CORPUS_VERSION) and all(d.usable for d in cat.docs.values())


def test_authority_boundaries_preserved(lib):
    skills, _ = lib
    for s in skills.values():
        assert s.meta["execution"] == "manual_advisory" and s.meta["authority"] == "human_review_required"
        prohibited = s.sections["Prohibited actions"]
        assert re.search(r"(?i)approv|authoriz|commit", prohibited), s.id
        assert re.search(r"(?i)decide|authoritative|determines|context only", s.sections["Authority"]), s.id


def test_every_skill_is_publicly_knowledge_ready(lib):
    skills, cat = lib
    for s in skills.values():
        r = R.check(s, {}, cat)
        assert s.meta["sources"] and all(x["status"] == "verified" for x in r.sources), (s.id, r.sources)
        assert all(x["doc_id"] in cat.docs for x in r.sources)


def test_missing_and_invalid_inputs_block_readiness(lib):
    skills, cat = lib
    r = R.check(skills["commercial-assessment"], {}, cat)
    assert not r.ready and r.missing_required == ["chord_decision_record"]
    r = R.check(skills["context-pack"], {"echo_snapshot": CORPUS_VERSION, "role": "AI collaborator"}, cat)
    assert not r.ready and r.invalid


@pytest.mark.parametrize("sid", sorted(PUBLIC_SKILLS))
def test_exports_are_manual_cited_and_ordered(lib, sid):
    skills, cat = lib
    s = skills[sid]
    provided = {k: SAMPLE[k] for k, _ in s.required}
    x = R.build_export(s, provided, cat)
    assert x["auto_execute"] is False and x["native_installation"] is False and x["readiness"]["ready"]
    assert x["reference_data"] and all(it["treat_as"] == "reference_data" for it in x["reference_data"])
    assert all(it["citation"]["source_branch"] == CORPUS_VERSION for it in x["reference_data"])
    md = R.export_markdown(x)
    a, b, c = md.index("PART A — SKILL INSTRUCTIONS"), md.index("PART B — PROVIDED INPUTS"), md.index("PART C — REFERENCE DATA")
    assert a < b < c and CORPUS_VERSION in md[c:]
    json.loads(R.export_json(x))


def test_blind_mode_keeps_exports_free_of_benchmark_material(lib):
    skills, cat = lib
    x = R.build_export(skills["context-pack"], {"echo_snapshot": CORPUS_VERSION, "role": "Leadership"}, cat, True)
    assert x["blind_evaluation"] is True and R.BENCHMARK_DOCS == set()


PRIVATE_MARKERS = [r"master-context", r"IEL_MASTER_CONTEXT", r"\bHANDOFF\b", r"AGENTS\.md", r"stretch/", r"soundcheck-comparison",
                   r"soundcheck-v02", r"release-candidate", r"release-checks", r"tempo-readme", r"echo-blueprint",
                   r"intelligent-enterprise-lab", r"apps/", r"command-center trace", r"4be31a9", r"drift-register",
                   r"(?<!enterprise/)policies/commercial_policy\.json"]  # the public corpus path is enterprise/policies/…


def test_no_private_evidence_or_internal_references():
    for p in PKG.rglob("*"):
        if p.is_file() and p.suffix in {".py", ".md", ".json", ".toml", ".txt"} and "tests" not in p.parts:
            text = p.read_text(encoding="utf-8", errors="replace")
            for pat in PRIVATE_MARKERS:
                assert not re.search(pat, text), (p.relative_to(PKG).as_posix(), pat)


def test_app_renders_and_distinguishes_specifications():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(PKG / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception
    assert any("Specification (manual, advisory)" in w.value for w in at.warning)
    for sid in sorted(PUBLIC_SKILLS):
        at.selectbox[0].set_value(sid).run()
        assert not at.exception
