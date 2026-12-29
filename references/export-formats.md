# Export Formats and Troubleshooting

## Supported layouts

`parse_chat.py` tries these per line, in order:

| Layout | Example | Typical source |
|---|---|---|
| A | `[2024-03-02 21:14:08] 小林: 晚上打不` | WeChat txt exports, this project's export |
| B | `2024-03-02 21:14:08 小林: 晚上打不` | common third-party exporters |
| C | `小林 2024-03-02 21:14:08: 晚上打不` | some QQ/WeChat tools |
| D | header line `2024-03-02 21:14:08 小林` followed by body lines | WeChat "合并转发" style |

Anything before the first message is skipped as file header. Non-matching lines after a message are appended to that message with `\n` (multi-line messages are preserved). Layout D keeps consuming lines until the next header.

## Speaker mapping

- `--me` (default `我`) marks the export owner.
- Every other speaker maps to `other`. In a 1-on-1 export this is safe; if the parser reports extra speakers, the file is a group chat or includes system accounts. Do not force it — the skill is designed for 1-on-1.

## Placeholders

WeChat txt exports replace non-text messages with tags. They are counted as messages:

- `[语音]` voice message — content unavailable, only count and timing
- `[图片]` `[视频]` — content unavailable
- `[表情]` sticker — counted; cannot be interpreted
- `[分享]` shared link / mini-program / transfer / red packet
- `[系统] ... 撤回了一条消息` recall notice
- `[通话] 已拒绝` / `[通话] 已取消` call attempts
- `[分享/链接]` quoted reply target

Reports must state these limits. Never infer voice tone from a `[语音]` tag.

## Common parse problems

**0 messages parsed.** The timestamp format differs. Print the first 30 lines, write a regex for the actual layout, and patch `RE_A`–`RE_D` or pre-process the file.

**Garbled Chinese.** The reader tries `utf-8-sig`, `utf-8`, `gb18030`. If still garbled, convert the file first: `iconv -f GBK -t UTF-8 in.txt > out.txt`.

**Every line merged into one message.** The speaker name may contain a colon or the timestamp may be malformed. Check `msgs.json` first 3 items.

**Dates in a different format** (`2024/6/18 0:16`). `parse_ts` accepts `/` and missing seconds; single-digit hour is not accepted by `%H` on all platforms — normalize with a zero-pad pre-step if needed.

## Data pitfalls to state in the report

1. Deleted messages never appear in the export; absence of evidence is not evidence of absence.
2. Recalls show only the notice, not the content.
3. Timestamps are device-local; cross-timezone chats may shift.
4. Message counts include stickers, system notices, and link shares — say so.
5. Voice/image/video content is unavailable, so “what she actually said in voice” cannot be analyzed, only “when and how often she chose voice”.
6. Export boundaries truncate ongoing conversations (the last message is not necessarily an ending).
