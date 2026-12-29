# AGENTS.md

This repository is an Agent Skill named `chat-emotion-timeline`.

## For harnesses that support Agent Skills

Load `SKILL.md` and follow it. The scripts under `scripts/` are the executable part of the skill.

## For harnesses that do not read SKILL.md

Treat `SKILL.md` as the operating manual:

1. Read `SKILL.md` in full, then the reference it points to when needed (`references/playbook.md`, `references/report-schema.md`, `references/export-formats.md`).
2. Run the scripts with Python 3 (standard library only, no network):
   `parse_chat.py` → `analyze.py` → `show.py` (close reading) → author `content.json` → `verify_quotes.py --strict` → `build_report.py`.
3. Every verbatim quote must be verified by `verify_quotes.py` before delivery.
4. Never commit chat logs, `msgs.json`, `stats*.json`, `content.json`, or generated reports.

## Rules for working in this repository

- Keep `SKILL.md` free of harness-specific tool names and paths.
- Scripts must stay dependency-free and cross-platform (Windows / macOS / Linux).
- Do not add real chat data, names, or generated reports to the repo.
