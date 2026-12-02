"""IEL Enterprise AI Skills Library — public edition (specifications for manual use; nothing is executed).

Run: streamlit run streamlit_app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from library import readiness as R  # noqa: E402
from library.skills import SkillError, load_skills, search  # noqa: E402

CORPUS = "ccg-public-corpus/0.2"
KIND = "Specification (manual, advisory)"
KIND_NOTE = ("A reusable skill specification: instructions a person copies into an AI assistant of their choice. It is "
             "not executable here, not installed in any AI provider and never run automatically.")

st.set_page_config(page_title="IEL · Skills library (public)", page_icon="🧰", layout="wide")


@st.cache_resource
def data():
    return load_skills(), R.load_echo()


try:
    skills, cat = data()
except SkillError as exc:
    st.error(f"Skills library failed validation: {exc}")
    st.stop()


def public_ready(s) -> bool:
    return all(x["status"] == "verified" for x in R.check(s, {}, cat).sources) and bool(s.meta["sources"])


st.markdown("## 🧰 IEL · Enterprise AI skills library (public edition)")
st.info("Reusable, versioned business methods for **manual** use with an AI assistant of your choice. Every skill here "
        f"is a **specification**: nothing is executed, installed or sent. Exports keep **skill instructions** separate "
        f"from **reference data** (untrusted, cited from the public corpus {CORPUS}). People decide; Chord's rules stay "
        "authoritative.", icon="🧭")

with st.sidebar:
    q = st.text_input("Search", placeholder="e.g. margin, remediation, evidence")
    prod = st.multiselect("Product", sorted({s.meta["product"] for s in skills.values()}))
    own = st.multiselect("Owner", sorted({s.meta["owner"] for s in skills.values()}))
    st.caption(f"Echo public catalogue {CORPUS} · {sum(d.usable for d in cat.docs.values())}/{len(cat.docs)} "
               "documents verified")

found = search(skills, q, prod or None, own or None, None)
st.dataframe(pd.DataFrame([{"skill": s.meta["title"], "id": s.id, "type": KIND, "version": s.meta["version"],
                            "status": s.meta["status"], "owner": s.meta["owner"], "product": s.meta["product"],
                            "authority": s.meta["authority"], "public knowledge ready": public_ready(s)}
                           for s in found]), hide_index=True, use_container_width=True)
st.caption(KIND_NOTE + " Executable versions of some skills are not part of this edition.")
if not found:
    st.warning("No skills match.")
    st.stop()

sid = st.selectbox("Skill", [s.id for s in found], format_func=lambda i: f"{skills[i].meta['title']} ({i})")
s = skills[sid]
t_detail, t_ready, t_export, t_about = st.tabs(["Skill specification", "Readiness check", "Portable export", "About"])

with t_detail:
    st.markdown(f"### {s.meta['title']}  \n`{s.id}` · v{s.meta['version']} · **{s.meta['status']}** · owner "
                f"{s.meta['owner']} · product {s.meta['product']} · execution `{s.meta['execution']}` · authority "
                f"`{s.meta['authority']}`")
    st.caption(s.meta["description"])
    st.warning(f"**{KIND}.** {KIND_NOTE}")
    for name in ("Purpose", "Inputs", "Prerequisites", "Method", "Output contract", "Prohibited actions", "Authority"):
        with st.expander(name, expanded=name in ("Purpose", "Prohibited actions", "Authority")):
            st.markdown(s.sections[name])
    st.markdown(f"**Knowledge sources (public corpus {CORPUS}, hash-verified)**")
    st.dataframe(pd.DataFrame(R.check(s, {}, cat).sources), hide_index=True, use_container_width=True)
    st.markdown(f"**Echo context pack:** {s.meta['echo_pack']}")
    st.markdown("**Acceptance examples** (authored; not evaluated against model responses)")
    st.markdown(s.sections["Acceptance examples"])

with t_ready:
    blind = st.toggle("Blind evaluation context", key=f"blind-{sid}")
    provided = {}
    for k, d in s.required:
        provided[k] = st.text_input(f"{k} (required)", help=d, key=f"in-{sid}-{k}")
    for k, d in s.optional:
        provided[k] = st.text_input(f"{k} (optional)", help=d, key=f"in-{sid}-{k}")
    r = R.check(s, provided, cat, blind)
    (st.success if r.ready else st.error)("Ready for manual use" if r.ready else "Not ready")
    for m in r.missing_required:
        st.markdown(f"- ❌ Missing required input: `{m}`")
    for m in r.invalid:
        st.markdown(f"- ❌ {m}")
    for b in r.blocked:
        st.markdown(f"- ⛔ {b}")
    for m in r.missing_optional:
        st.markdown(f"- ◻️ Optional input not provided: `{m}` (output must list it as missing information)")
    st.dataframe(pd.DataFrame(r.sources), hide_index=True, use_container_width=True)
    st.session_state[f"provided-{sid}"], st.session_state[f"blindv-{sid}"] = provided, blind

with t_export:
    provided = st.session_state.get(f"provided-{sid}", {})
    blind = st.session_state.get(f"blindv-{sid}", False)
    try:
        x = R.build_export(s, provided, cat, blind)
        md, js = R.export_markdown(x), R.export_json(x)
        c1, c2 = st.columns(2)
        c1.download_button("Download prompt (Markdown)", md, file_name=f"skill_{sid}.md", mime="text/markdown")
        c2.download_button("Download prompt (JSON)", js, file_name=f"skill_{sid}.json", mime="application/json")
        st.caption(R.USAGE)
        st.code(md[:9000] + ("\n…" if len(md) > 9000 else ""), language="markdown", wrap_lines=True)
    except R.ExportBlocked as exc:
        st.error(f"Export blocked: {exc}")

with t_about:
    st.markdown(f"""
**What this edition contains**
- {len(skills)} skill **specifications** with `execution: manual_advisory` and `authority: human_review_required`. None is executable here.
- Readiness checks: required inputs, allowed roles, and every cited source present and hash-verified in the public corpus {CORPUS}.
- Portable exports: skill instructions first, then your inputs, then cited reference data marked as untrusted data.

**What it does not contain**
- The assurance-review skill: it is benchmark material whose sources are private evaluation reports. The public Soundcheck dashboard shows the structured results instead.
- Executable skills, private evidence, raw model responses or internal development references.
- Any approval, message, purchase or system change. People decide.
""")
