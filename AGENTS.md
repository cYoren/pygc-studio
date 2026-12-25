# AGENTS.md

Docs index and write rules for this repo. The README is the public entry
point; this file is the owner index agents check before editing docs.
This repo had no Markdown at all before 2026-12-25, so code is the only
source of truth and the docs below are pointers into it, not copies of it.

## Docs index

| Doc | Status | Owns |
|---|---|---|
| `README.md` | current | Public entry point: what the app is and where each fact lives. It points at code owners and copies no routes, ports or parameters. |
| `AGENTS.md` | current | This index and the write rules below. |
| `app.py` | code | Dash UI, callbacks, and the combined server entry point (UI mounted at the root, API under its prefix). Behaviour, host and port live here only. |
| `api.py` | code | FastAPI routes. The route list lives here only; docs never restate it. |
| `analysis/` | code | Granger causality computation and model order selection. Method and parameter facts live here and in `tests/`. |
| `loaders/` | code | Spike train readers (`.dat`, SONATA `.h5`, dict) and validators. Accepted input formats live here only. |
| `layout/` | code | Upload, controls, heatmap and spectrogram panels. |
| `tests/` | code | Expected behaviour evidence. A doc claim that contradicts a test is unverified until checked. |
| `fixtures/generate_fixtures.py` | generator | Generates the sample fixtures beside it. Fix the generator and regenerate; never hand-edit generated fixture data. |
| `fixtures/sample_*` | generated, exempt | Generated sample data, not docs. No status headers. |
| `__pycache__/` (all levels) | generated, exempt | Committed bytecode caches, not docs and not source. Never edit, cite or header them. Removing them from git is a code change, split out of docs cleanup. |

Known gap, stated so no doc invents around it: there is no dependency
manifest in this repo (no `pyproject.toml` or `requirements.txt` at
2026-12-25). Imports in the code are the only dependency evidence until a
manifest is added as a code change; docs must not list pinned versions
that no manifest owns.

## Docs write rules

- Precedence: code and live systems first, then the current runbook or
  specification, then decisions, then plans, audits, handoffs and status
  reports. A doc with no status header, date or index entry is unverified:
  check it against code or the live system before citing it.
- One canonical owner per fact. Other copies are pointers, never restated
  values. Never copy a count, version, route, command, port or date into a
  second doc; link to its owner instead.
- A new doc needs, in the same PR: an index entry above, a status header
  (current, superseded, archived or historical, plus last verified, owner,
  and a supersedes or expiry line), and a named canonical owner.
- Snapshot types (audit, plan, handoff, status report) are born historical:
  date them, and archive them under `docs/archive/` with a banner and a
  pointer stub at the old path when they stop being current. Never delete
  the only copy of anything.
- Entry points (README, AGENTS.md, indexes) point at the index and the
  current-state doc, never at a dated snapshot or month plan.
- Generated files are stamped with their generator and never hand-edited;
  fix the generator and regenerate. Runtime and agent-loaded prompts are
  not docs and get no status headers.
- Fix or flag a wrong doc in the PR that found it. No new top-level doc
  when an existing canonical doc owns the topic. No secrets or credential
  values in docs, only credential names.
