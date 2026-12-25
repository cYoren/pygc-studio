<!-- Status: current. Last verified: 2026-12-25 against main.
Owner: README.md (entry point only). Source of truth: the code files
named below. Supersedes: none, first README. -->

# pyGC Studio

A Dash and FastAPI app for Granger causality analysis of spike trains:
upload spike data, validate it, run the analysis, and view the resulting
heatmap and spectrogram, with an `.npy` export of the GC matrix.

This README is a pointer, not a copy. Facts live with their owners:

- UI, callbacks and how the combined server is mounted: `app.py`
- API routes: `api.py`
- Granger causality and order selection: `analysis/`
- Accepted input formats and validation: `loaders/`
- Panels: `layout/`
- Expected behaviour: `tests/`
- Sample data and its generator: `fixtures/`
- Docs index and write rules: `AGENTS.md`

There is no dependency manifest in this repo yet, so there is no
documented install or run command to copy here. When a manifest lands,
this section should point at it instead of restating versions or commands
that would drift.
