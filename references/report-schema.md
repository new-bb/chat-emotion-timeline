# content.json Schema

`build_report.py` reads `content.json` + `stats.json`. Top level:

```json
{
  "kicker": "Emotional Timeline Report",
  "title": "她把你放在什么位置",
  "subtitle": "小林 × 你 ｜ 2024-03-02 — 2025-11-30 ｜ 640 天 ｜ 5,432 条消息",
  "stats": [{"value": "5,432", "label": "消息总数<br>她 3,201 · 你 2,231"}],
  "blocks": []
}
```

- `title`, `subtitle`, `stats[].value` are rendered as HTML (keep tags simple).
- `stats` is a 6-card grid; 3 or 6 cards look best.
- `blocks` are rendered in order.

## Blocks

### `verdict`

```json
{"type": "verdict", "label": "结论先行", "headline": "这不是……的故事，是……的故事。",
 "points": ["要点一", "要点二", "要点三"], "footnote": "一句冷静的收尾。"}
```

### `h2`

```json
{"type": "h2", "num": "01", "title": "全景：三十一个月的呼吸", "lead": "引导段，可省略。"}
```

### Charts

```json
{"type": "chart_monthly"}
{"type": "chart_first", "title": "每日第一条消息由谁发出（按阶段）", "note": "数字为“你 : 对方”的天数"}
{"type": "chart_last", "title": "每日最后一条消息由谁发出（按阶段）", "note": "谁更常是那个“舍不得走”的人"}
```

Charts are generated from `stats.json`; `title`/`note` are optional overrides.

### `timeline`

```json
{"type": "timeline", "nodes": [{
  "code": "P4", "range": "2026.01 – 03.26",
  "title": "暧昧：你在跑，她在门口站着",
  "one": "一句判词。",
  "chips": ["57 天", "3,128 条", "每日首条 你 42 / 她 15"],
  "html": "<p>正文，可含 <b>加粗</b>、<mark>高亮</mark>、列表。</p>",
  "quotes": [
    {"ts": "2025-08-09 00:15", "who": "她", "text": "如果你想转变，那就要看你自己付出的程度"},
    {"ts": "2025-08-11 19:20", "who": "你", "text": "谢谢宝宝[亲亲]"}
  ]
}]}
```

- `who`: `她` / `他` / `对方` render in rose; `你` / `我` render in blue.
- `quotes` must have `ts` (`YYYY-MM-DD HH:MM`) and exact `text`.

### `cards`

```json
{"type": "cards", "cols": 2, "items": [
  {"big": "42 / 57", "bigClass": "blue", "title": "追人期，你先开口的天数", "html": "<p class=\"small\">说明。</p>"}
]}
```

`bigClass: "blue"` switches the number to the blue accent; omit for rose.

### `html`

```json
{"type": "html", "box": true, "html": "<h4>① 态度变化</h4><p>正文……</p><ul class=\"tight\"><li>……</li></ul>"}
```

`box: false` renders without the card wrapper. Never put verbatim quotes here — use `quotes`.

### `quotes`

```json
{"type": "quotes", "layout": "two", "items": [
  {"ts": "2025-10-02 01:23", "who": "她", "text": "当然啦 我的宝贝儿 / 晚安啦 宝贝"}
]}
```

`layout: "one"` (default) or `"two"` for a 2-column grid.

### `scoretable`

```json
{"type": "scoretable",
 "head": ["阶段", "每日首条<br>你 : 她", "更在乎的一方", "判词"],
 "rows": [["<b>P4</b><br><span class=\"small\">2026.01 – 03.26</span>", "42 : 15", "你（追）", "你更在乎；她要的是“不失去”"]],
 "note": "表格下方的补充说明，可省略。"}
```

Cells are raw HTML.

### `hyps`

```json
{"type": "hyps", "items": [
  {"title": "H1 她对你动过心吗？", "conf": "中", "html": "<p><b>结论：</b>……</p><p>支持：……</p><p>反对：……</p>"}
]}
```

### `quotetable`

```json
{"type": "quotetable", "rows": [
  {"ts": "2025-04-21 00:38", "who": "她", "text": "我觉得你对我也就是朋友那种喜欢"}
]}
```

`who: "你"` renders blue, anything else rose.

### `footer`

```json
{"type": "footer", "paras": ["<b>数据与口径</b>：……", "<b>化名说明</b>：……", "报告生成于 2026-12-28 ｜ 仅供本人参考，请勿外传。"]}
```

## Quote conventions

| 写法 | 含义 |
|---|---|
| `A / B` | 两条独立消息，按时间顺序拼接 |
| `A……B` | 同一条消息中间省略 |
| `[呲牙]` 等 | 必须保留，否则校验会失败；确需省略时用 `……` |
| `[分享]` | 可省略前缀，校验器会自动去掉 |

## Minimal working example

```json
{
  "kicker": "Emotional Timeline Report",
  "title": "示例",
  "subtitle": "2024-06-18 — 2026-12-27 ｜ 5,432 条",
  "stats": [{"value": "5,432", "label": "消息总数"}],
  "blocks": [
    {"type": "verdict", "headline": "一句话结论。", "points": ["要点"]},
    {"type": "h2", "num": "01", "title": "全景", "lead": "说明。"},
    {"type": "chart_monthly"},
    {"type": "timeline", "nodes": [{
      "code": "P0", "range": "2024.06.18 – 06.30", "title": "破冰", "one": "判词。",
      "chips": ["10 天"], "html": "<p>正文。</p>",
      "quotes": [{"ts": "2024-03-02 21:30:00", "who": "她", "text": "晚上打不"}]
    }]},
    {"type": "footer", "paras": ["数据与口径：……"]}
  ]
}
```
