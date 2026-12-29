---
name: chat-emotion-timeline
description: Turn an exported one-on-one chat log (WeChat/QQ-style txt) into an evidence-based emotional timeline report. Use when the user asks to analyze chat history for attitude shifts, initiative, reply rhythm, emotional investment, or who cares more; or requests a relationship retrospective / 情感时间线 / 聊天记录分析 / 态度变化分析 with verbatim quotes. Produces a self-contained HTML report with inline SVG charts.
agent_created: true
---

# Chat Emotion Timeline

## Purpose

Convert a raw chat export into a defensible emotional timeline report: parse → segment → quantify → close-read → verify quotes → render HTML. The report must rest on exact quotes and reproducible metrics, not on vibes.

## Workflow

### 0. Get an export (only if the user has none)

If the user only has WeChat on Windows (4.x) and no txt yet, run the optional exporter wrapper. It clones a MIT-licensed backend into the user's home directory (outside this repo), exports one contact, and converts the result into `msgs.json` + canonical txt:

```bash
python scripts/wechat_export.py --setup
python scripts/wechat_export.py --list
python scripts/wechat_export.py --friend "<remark or nickname>" --out <dir> --no-media
python scripts/analyze.py <dir>/msgs.json --out stats.json
```

WeChat must be running and logged in (the DB key lives in process memory). Only export the account owner's own data, on their own machine; never upload the export directory. See `references/wechat-export.md` for limits, alternatives, and privacy notes. Skip this step if the user already provides a txt/csv/json export.

### 1. Inspect and parse

Read the first 30 lines of the export to confirm layout, then run:

```bash
python scripts/parse_chat.py "<chat.txt>" --out msgs.json --me "我" --other "对方昵称"
```

The parser auto-detects four common layouts (`[ts] name: text`, `ts name: text`, `name ts: text`, and header-line-then-body). If it reports zero messages, read `references/export-formats.md` and adapt.

### 2. Quantify

Run once with auto period detection to see the natural breaks, then define periods manually from real events and silences:

```bash
python scripts/analyze.py msgs.json --out stats_auto.json --gap-days 14
# write periods.json (inclusive dates), then:
python scripts/analyze.py msgs.json --out stats.json --periods periods.json
```

`periods.json` example:

```json
[
  {"code": "P0", "name": "破冰", "start": "2024-06-18", "end": "2024-06-30"},
  {"code": "P1", "name": "升温", "start": "2025-10-01", "end": "2025-12-31"}
]
```

Aim for 6–10 periods. Split at long silences, confessions, rejections, fights, and clear tone changes. Read the printed summary table; it already contains daily-first/last counts, session starts, median reply latency, message length, voice and recall counts.

### 3. Close-read the scenes

Do not read a 900 KB log end to end. Use `stats.json` → `keyword_hits`, `gaps`, `top_days`, then read only the windows around those timestamps:

```bash
python scripts/show.py msgs.json 2026-03-28 2026-03-29
python scripts/show.py msgs.json --grep 喜欢,表白,在一起 --from 2026-03 --to 2026-03
```

For every candidate quote, read the next 5–15 messages too. A line that looks like a confession is often a copied meme, a joke, or a role-play bit; the following messages usually say so.

### 4. Author `content.json`

Build the report as a block list. The full schema is in `references/report-schema.md`; the analytical framework and writing rules are in `references/playbook.md`.

Non-negotiable rules:

- Put every verbatim quote in a structured quote object (`quotes`, `timeline[].quotes`, `quotetable.rows`) with `ts` and `who`. Do not hand-write quote markup inside `html` blocks.
- Use ` / ` to join separate messages, `……` to elide inside one message, and keep the speaker label honest.
- Write numbers from `stats.json`, not from memory. If you compute a derived number by hand, recompute it with a script.
- Mark uncertain interpretations as inference and give a confidence label.

### 5. Verify quotes (mandatory)

```bash
python scripts/verify_quotes.py content.json msgs.json --strict
```

Fix every `MISSING` line until the count is zero. The checker catches stitched lines, dropped emoji tags, and misattributed speakers. Do not weaken the checker to make a quote pass; fix the quote.

### 6. Render and deliver

```bash
python scripts/build_report.py content.json stats.json --out "<报告名>.html"
```

Open or attach the HTML for the user in whatever way the current environment supports (preview panel, browser, or a plain file path). The output is self-contained: inline CSS and inline SVG, no network requests.

## Quality Bar

- **Numbers**: every percentage, count, and median in prose must match `stats.json`.
- **Quotes**: exact substring after whitespace normalization; ellipses and line breaks marked.
- **Causality**: say "after X, she did Y", not "because of X"; the log shows sequence, not motives.
- **Both yardsticks**: "who cares more" must be answered per period and per definition (wants to be together vs. wants to keep the person).
- **Limits**: state up front that voice, image, video, and shared-link content is unavailable, and that recall content is invisible.

## Tone and Safety

- Roast decisions and situations, never the person. When the user is clearly hurting, drop the sarcasm and be direct and warm.
- Never diagnose. If the log shows self-harm, abuse, or coercion, prioritize safety and point to local professional support; do not turn it into a scorecard.
- Keep analysis local. Do not upload the chat log anywhere. Anonymize third parties (initials or role labels) in the report.
- Do not fabricate a "she loves you" or "she never cared" verdict to please the user. Report what the record supports, including ambiguity.
- The optional WeChat exporter delegates to a third-party MIT backend cloned outside this repo. Use it only on the account owner's own machine and data; warn the user that the export directory and the backend's `work/` folder contain plaintext messages and cached keys.

## Scripts

| Script | Role |
|---|---|
| `scripts/parse_chat.py` | txt → `msgs.json` (`ts`, `who`, `name`, `text`) |
| `scripts/analyze.py` | metrics, monthly series, periods, gaps, keyword hits → `stats.json` |
| `scripts/show.py` | print a date window or keyword hits for close reading |
| `scripts/verify_quotes.py` | verify every quote against the log |
| `scripts/build_report.py` | `content.json` + `stats.json` → self-contained HTML |
| `scripts/wechat_export.py` | optional: export a WeChat 4.x chat (Windows) via a local MIT backend and convert it to `msgs.json` |
| `scripts/install.py` | copy the skill into one or more harness skill directories |

All scripts use only the Python 3 standard library and make no network requests. Run them with `python3` (or `python` on Windows) from the skill directory, or with absolute paths.

## References

- `references/playbook.md` — period design, five dimensions, hypothesis discipline, common misreads, report narrative structure.
- `references/report-schema.md` — `content.json` block reference and worked example.
- `references/export-formats.md` — supported layouts, placeholders, troubleshooting.
- `references/wechat-export.md` — optional Windows WeChat 4.x export: setup, usage, conversion rules, legal/privacy caveats.
