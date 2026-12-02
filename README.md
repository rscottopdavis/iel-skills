# IEL Enterprise AI Skills Library — public edition

This library holds six reusable business methods, written as **skill specifications** for manual use with an AI assistant of your choice. Skills are **not executable here**: nothing is installed in an AI provider, run automatically or sent anywhere.

- Every skill keeps `execution: manual_advisory` and `authority: human_review_required`. People decide, and Chord's rules stay authoritative.
- **Readiness check:** required inputs, allowed roles, and every cited source present and hash-verified in the public corpus `ccg-public-corpus/0.2`. The corpus is read through Echo's public catalogue (`echo_public/`).
- **Portable export (Markdown or JSON):** skill instructions first, then your inputs, then cited reference data marked as untrusted data.
- The assurance-review skill is not included. It is benchmark material, and its sources are private evaluation reports.

Run: `streamlit run streamlit_app.py` (Python 3.13). Tests: `python -m pytest tests -q`.
