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
st.markdown('<style>[data-testid="stCaptionContainer"]{color:#5C6A6A;opacity:1}</style>'  # captions at 5:1 contrast (WCAG AA)
            '<a href="https://scottdavis.de/iel-portfolio/" target="_top" style="display:inline-block;padding:.55rem '
            '.85rem;margin:.5rem 0;border:1px solid #78938b;border-radius:6px;background:#fff;color:#173e3c;'
            'text-decoration:none;font-weight:600">← Back to Lab portfolio</a>', unsafe_allow_html=True)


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

# UX-048-050 (Sprint 4 section G): visible usage guide. Presentation only; readiness and export logic are unchanged.
with st.container(border=True):
    st.markdown("**What this helps you do:** pick a reusable business method (a *skill*) for an AI assistant of your "
                "choice, check you have the right inputs and verified sources, and copy it out with its sources "
                "clearly marked.\n\n"
                "**How to use it**\n"
                "1. Choose a **Business task** below; sidebar filters are optional.\n"
                "2. Read **Skill specification**: purpose, method and what the skill must never do.\n"
                "3. In **Readiness check**, fill in the required inputs. The status changes at once to *Ready for manual "
                "use* or *Not ready*; read *What your results mean* under it.\n"
                "4. In **Portable export**, download the prompt as Markdown or JSON and paste it into your own AI assistant.")
    with st.expander("Try this example · what the skills library cannot tell you"):
        st.markdown("**Try this example (tested):** in **Business task**, choose **Prepare trusted context for Finance or another team** and open **Readiness check**. Expected: *Not ready*, with `echo_snapshot` and `role` "
                    "missing. Type `Janitor` as role: still *Not ready*, because only Sales, Finance, Operations or "
                    "Leadership have a context pack. Type `ccg-public-corpus/0.2` as echo_snapshot and `Finance` as role: "
                    "*Ready for manual use*, with the optional `purpose` listed as not provided. To start again, clear the "
                    "boxes or reload the page.\n\n"
                    "**What the skills library cannot tell you:** whether an AI assistant will follow the skill or give a "
                    "correct answer. Nothing is run here; *Ready* only means the inputs and cited sources are in place. A "
                    "person checks every output, and Chord's rules stay authoritative.")

with st.sidebar:
    q = st.text_input("Search", placeholder="e.g. margin, remediation, evidence")
    prod = st.multiselect("Product", sorted({s.meta["product"] for s in skills.values()}))
    own = st.multiselect("Owner", sorted({s.meta["owner"] for s in skills.values()}))
    st.caption(f"Echo public catalogue {CORPUS} · {sum(d.usable for d in cat.docs.values())}/{len(cat.docs)} "
               "documents verified")

found = search(skills, q, prod or None, own or None, None)
st.subheader("1. Choose a business task")
st.caption("Choose a method by the work you need to do. Sidebar filters are optional.")
TASKS = {
    "commercial-assessment": "Assess a customer opportunity",
    "market-entry-review": "Evaluate a new market",
    "workflow-handoff": "Coordinate the next steps after a quote",
    "decision-rights": "Clarify who owns a decision",
    "context-pack": "Prepare trusted context for Finance or another team",
    "executive-brief": "Prepare a leadership briefing",
}
if found:
    options = [item.id for item in found]
    default = options.index("context-pack") if "context-pack" in options else 0
    sid = st.selectbox("Business task", options, index=default,
                       format_func=lambda i: TASKS.get(i, skills[i].meta["title"]))
    st.caption(skills[sid].meta["description"])
with st.expander("Full skills catalogue and technical metadata"):
    st.dataframe(pd.DataFrame([{"skill": s.meta["title"], "id": s.id, "type": KIND, "version": s.meta["version"],
                            "status": s.meta["status"], "owner": s.meta["owner"], "product": s.meta["product"],
                            "authority": s.meta["authority"], "public knowledge ready": public_ready(s)}
                           for s in found]), hide_index=True, use_container_width=True)
st.caption(KIND_NOTE + " Executable versions of some skills are not part of this edition.")
if not found:
    st.warning("No skills match.")
    st.stop()

s = skills[sid]
st.subheader("2. Understand the method, prepare inputs and export")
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
    if sid == "context-pack":
        st.write("Try a fictional Finance request: prepare verified company context for a colleague reviewing a quote.")
        def load_finance_example():
            st.session_state["in-context-pack-echo_snapshot"] = CORPUS
            st.session_state["in-context-pack-role"] = "Finance"
        st.button("Load Finance example", on_click=load_finance_example, key="load-finance-example")
        st.caption("This fills two required fields only. The existing readiness check still validates them.")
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
    # UX-048-050: plain-language reading of the readiness result (values from the existing check only).
    with st.container(border=True):
        st.markdown("**What your results mean**")
        if r.ready:
            st.markdown("**Ready for manual use** means every required input is filled in and every cited source exists, "
                        "unchanged, in the public corpus. "
                        + (f"{len(r.missing_optional)} optional input(s) are empty; the AI's output must list them as "
                           "missing information. " if r.missing_optional else "")
                        + "It does **not** mean an AI will answer correctly. **Next:** open **Portable export**, paste the "
                        "prompt into your assistant, and have a person check the result.")
        else:
            st.markdown(f"**Not ready:** {len(r.missing_required)} required input(s) missing, {len(r.invalid)} "
                        f"invalid, {len(r.blocked)} blocking problem(s), as listed above. An unready skill should not be "
                        "used, because the AI would have to guess. **Next:** fix the items marked ❌ or ⛔.")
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
