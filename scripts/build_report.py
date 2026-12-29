#!/usr/bin/env python3
"""Render a self-contained HTML report from content.json + stats.json.

Usage:
    python build_report.py content.json stats.json --out report.html

content.json is a small block DSL (see references/report-schema.md):
  verdict | h2 | chart_monthly | chart_first | chart_last | timeline |
  cards | html | quotes | scoretable | hyps | quotetable | footer
"""
import argparse
import html
import json

HIM, HER = '#2f6fa8', '#c2456a'
INK, MUTED, GRID = '#1f1c1a', '#7a7169', '#e6e0d8'

CSS = """
:root{--bg:#f6f3ee;--card:#fffdf9;--ink:#1e1b18;--muted:#7a7169;--line:#e6dfd5;--him:#2f6fa8;--her:#c2456a;--gold:#a9791f;--soft:#fbf7f0}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;line-height:1.85;font-size:15.5px;-webkit-font-smoothing:antialiased}
.wrap{max-width:1060px;margin:0 auto;padding:0 28px 80px}
header{padding:64px 0 28px;border-bottom:1px solid var(--line)}
.kicker{font-size:12px;letter-spacing:.22em;color:var(--her);font-weight:700;text-transform:uppercase}
h1{font-size:40px;line-height:1.25;margin:14px 0 10px;letter-spacing:-.5px}
.sub{color:var(--muted);font-size:14px}
.stats{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:30px 0 8px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 14px 12px}
.stat b{display:block;font-size:22px;letter-spacing:-.5px;line-height:1.2}
.stat span{display:block;font-size:11.5px;color:var(--muted);margin-top:4px;line-height:1.4}
h2{font-size:26px;margin:64px 0 6px;letter-spacing:-.3px;display:flex;align-items:baseline;gap:12px}
h2 em{font-style:normal;font-size:12px;color:var(--her);letter-spacing:.14em;font-weight:700}
.lead{color:var(--muted);margin:0 0 22px;font-size:14.5px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 24px;margin:16px 0}
.verdict{background:#1f1c1a;color:#f6f1e9;border-radius:16px;padding:28px 30px;margin:28px 0 8px}
.verdict h3{margin:0 0 6px;font-size:13px;letter-spacing:.18em;color:#d8a85a}
.verdict p{margin:12px 0 0;font-size:16px}
.verdict b{color:#fff}
.verdict .q{color:#d9d1c5;font-size:13.5px;margin-top:18px;border-top:1px solid #3a342d;padding-top:14px}
.verdict ol{padding-left:22px;margin:14px 0 0}
.verdict li{margin:10px 0}
.quote{border-left:3px solid var(--her);padding:2px 0 2px 14px;margin:12px 0;color:#3a332d}
.quote.him{border-color:var(--him)}
.quote .meta{display:block;font-size:11.5px;color:var(--muted);letter-spacing:.02em;margin-bottom:2px}
.quote .t{font-size:15px}
.tl{position:relative;margin-top:26px}
.tl:before{content:"";position:absolute;left:15px;top:6px;bottom:10px;width:2px;background:linear-gradient(180deg,var(--her),#d9b8c3 60%,var(--line))}
.node{position:relative;padding-left:46px;margin:0 0 22px}
.node:before{content:"";position:absolute;left:9px;top:24px;width:14px;height:14px;border-radius:50%;background:var(--card);border:3px solid var(--her)}
.node:first-child:before{background:var(--her)}
.node .box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 24px 16px}
.node .head{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px;margin-bottom:2px}
.node .code{font-size:12px;font-weight:800;color:var(--her);letter-spacing:.08em}
.node .rng{font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}
.node h3{font-size:19px;margin:2px 0 4px;letter-spacing:-.2px}
.node .one{font-size:14px;color:var(--gold);font-weight:600;margin:0 0 10px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 12px}
.chip{font-size:11.5px;background:var(--soft);border:1px solid var(--line);border-radius:999px;padding:2px 10px;color:#5d554e;font-variant-numeric:tabular-nums}
.node p{margin:8px 0;font-size:14.5px}
.dim{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.dim .card{margin:0}
.card h4{margin:0 0 6px;font-size:16px}
.big{font-size:30px;font-weight:800;letter-spacing:-1px;line-height:1.1;color:var(--her)}
.big.blue{color:var(--him)}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:10px 0}
th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{font-size:12px;color:var(--muted);font-weight:600;background:var(--soft)}
td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.tag{display:inline-block;font-size:11px;padding:1px 8px;border-radius:999px;background:#f3e7ea;color:var(--her);font-weight:600;white-space:nowrap}
.tag.b{background:#e8f0f7;color:var(--him)}
.hyp{border:1px solid var(--line);border-radius:14px;padding:20px 24px;margin:14px 0;background:var(--card)}
.hyp h4{margin:0 0 6px;font-size:16.5px}
.hyp .conf{float:right;font-size:11.5px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:1px 10px;margin-left:10px}
.hyp p{margin:8px 0;font-size:14.5px}
ul.tight{margin:8px 0;padding-left:20px}
ul.tight li{margin:6px 0;font-size:14.5px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:0 22px}
.footer{margin-top:60px;border-top:1px solid var(--line);padding-top:18px;color:var(--muted);font-size:12.5px}
.footer p{margin:6px 0}
mark{background:linear-gradient(180deg,transparent 58%,#f6dfe5 58%);padding:0 2px}
.small{font-size:12.5px;color:var(--muted)}
@media(max-width:820px){.stats{grid-template-columns:repeat(3,1fr)}.dim,.two{grid-template-columns:1fr}h1{font-size:30px}}
"""


def esc(s):
    return html.escape(str(s), quote=False)


def quote_html(q):
    who = q.get('who', '')
    side = q.get('side')
    if not side:
        side = 'me' if who in ('你', '我', 'me') else 'other'
    cls = 'quote him' if side == 'me' else 'quote'
    ts = q.get('ts', '')
    meta = f'{ts} · {who}' if ts else who
    return (f'<div class="{cls}"><span class="meta">{esc(meta)}</span>'
            f'<span class="t">“{esc(q.get("text", ""))}”</span></div>')


def chart_monthly(stats):
    monthly = stats['monthly']
    if not monthly:
        return ''
    W, H = 1000, 380
    L, R, T, B = 56, 26, 46, 62
    pw, ph = W - L - R, H - T - B
    mx = max([m['me'] + m['other'] for m in monthly] + [1])
    step = pw / len(monthly)
    bw = step * 0.6
    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,PingFang SC,Microsoft YaHei,sans-serif">']
    step_v = max(1, int(10 ** (len(str(int(mx))) - 1)) // 2) or 1
    v = 0
    while v <= mx:
        yy = T + ph - v / mx * ph
        out.append(f'<line x1="{L}" y1="{yy:.1f}" x2="{W-R}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{L-10}" y="{yy+4:.1f}" font-size="11" fill="{MUTED}" text-anchor="end">{v}</text>')
        v += step_v
    out.append(f'<text x="{L}" y="22" font-size="13" fill="{MUTED}">每月消息量（条）</text>')
    out.append(f'<rect x="{W-190}" y="12" width="10" height="10" rx="2" fill="{HIM}"/><text x="{W-174}" y="21" font-size="12" fill="{INK}">你</text>')
    out.append(f'<rect x="{W-130}" y="12" width="10" height="10" rx="2" fill="{HER}"/><text x="{W-114}" y="21" font-size="12" fill="{INK}">对方</text>')
    peak_i = max(range(len(monthly)), key=lambda i: monthly[i]['me'] + monthly[i]['other'])
    for i, m in enumerate(monthly):
        a, b = m['me'], m['other']
        tot = a + b
        x = L + i * step + (step - bw) / 2
        if tot == 0:
            out.append(f'<rect x="{x:.1f}" y="{T+ph-2}" width="{bw:.1f}" height="2" fill="#e9e3db"/>')
        else:
            h1 = a / mx * ph
            h2 = b / mx * ph
            out.append(f'<rect x="{x:.1f}" y="{T+ph-h1:.1f}" width="{bw:.1f}" height="{max(h1,0.5):.1f}" fill="{HIM}" rx="1.5"/>')
            out.append(f'<rect x="{x:.1f}" y="{T+ph-h1-h2:.1f}" width="{bw:.1f}" height="{max(h2,0.5):.1f}" fill="{HER}" rx="1.5"/>')
        lab = m['month'][2:] if len(monthly) > 6 else m['month'][5:]
        show_every = 1 if len(monthly) <= 8 else 3
        if i % show_every == 0:
            out.append(f'<text x="{x+bw/2:.1f}" y="{T+ph+18}" font-size="10.5" fill="{MUTED}" text-anchor="middle">{lab}</text>')
    pm = monthly[peak_i]
    px = L + peak_i * step + step / 2
    ptop = T + ph - (pm['me'] + pm['other']) / mx * ph
    label = pm['month'] + ' 峰值'
    out.append(f'<text x="{px-8:.0f}" y="{max(ptop-12, 40):.0f}" font-size="11" fill="{HER}" text-anchor="end">{label}</text>')
    out.append('</svg>')
    return ''.join(out)


def chart_share(stats, which, title, note):
    periods = stats['periods']
    if not periods:
        return ''
    W = 1000
    rowH, top = 40, 76
    H = top + rowH * len(periods) + 18
    BARX, BARW = 206, 540
    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,PingFang SC,Microsoft YaHei,sans-serif">']
    out.append(f'<text x="0" y="20" font-size="14" font-weight="600" fill="{INK}">{esc(title)}</text>')
    out.append(f'<text x="0" y="40" font-size="12" fill="{MUTED}">{esc(note)}</text>')
    out.append(f'<rect x="{BARX}" y="{top-22}" width="10" height="10" rx="2" fill="{HIM}"/><text x="{BARX+16}" y="{top-13}" font-size="11.5" fill="{INK}">你</text>')
    out.append(f'<rect x="{BARX+52}" y="{top-22}" width="10" height="10" rx="2" fill="{HER}"/><text x="{BARX+68}" y="{top-13}" font-size="11.5" fill="{INK}">对方</text>')
    for i, p in enumerate(periods):
        a, b = (p['first_me'], p['first_other']) if which == 'first' else (p['last_me'], p['last_other'])
        tot = a + b
        y = top + i * rowH
        out.append(f'<text x="0" y="{y+15}" font-size="12.5" fill="{INK}" font-weight="700">{esc(p["code"])}</text>')
        out.append(f'<text x="0" y="{y+31}" font-size="10.5" fill="{MUTED}">{esc(p["range"])}</text>')
        out.append(f'<rect x="{BARX}" y="{y+6}" width="{BARW}" height="22" rx="5" fill="#efe9e1"/>')
        if tot:
            wa = BARW * a / tot
            out.append(f'<rect x="{BARX}" y="{y+6}" width="{max(wa-1,2):.1f}" height="22" rx="4" fill="{HIM}"/>')
            out.append(f'<rect x="{BARX+wa+1:.1f}" y="{y+6}" width="{max(BARW-wa-2,2):.1f}" height="22" rx="4" fill="{HER}"/>')
            out.append(f'<text x="{BARX+BARW+14}" y="{y+22}" font-size="11.5" fill="{MUTED}">{a} : {b}</text>')
    out.append('</svg>')
    return ''.join(out)


def render_block(b, stats, content):
    t = b.get('type')
    if t == 'verdict':
        pts = ''.join(f'<li>{p}</li>' for p in b.get('points', []))
        ol = f'<ol>{pts}</ol>' if pts else ''
        foot = f'<p class="q">{b["footnote"]}</p>' if b.get('footnote') else ''
        return (f'<div class="verdict"><h3>{b.get("label", "结论先行")}</h3>'
                f'<p><b>{b.get("headline", "")}</b></p>{ol}{foot}</div>')
    if t == 'h2':
        lead = f'<p class="lead">{b["lead"]}</p>' if b.get('lead') else ''
        return f'<h2><em>{b.get("num", "")}</em> {b.get("title", "")}</h2>{lead}'
    if t == 'chart_monthly':
        return f'<div class="card">{chart_monthly(stats)}</div>'
    if t == 'chart_first':
        title = b.get('title', '每日第一条消息由谁发出（按阶段）')
        note = b.get('note', '数字为“你 : 对方”的天数；越靠右越说明对方在等你开口')
        return f'<div class="card" style="background:#fff;margin:6px 0 4px">{chart_share(stats, "first", title, note)}</div>'
    if t == 'chart_last':
        title = b.get('title', '每日最后一条消息由谁发出（按阶段）')
        note = b.get('note', '谁更常是那个“舍不得走”的人')
        return f'<div class="card" style="background:#fff;margin:6px 0 4px">{chart_share(stats, "last", title, note)}</div>'
    if t == 'timeline':
        nodes = []
        for n in b.get('nodes', []):
            chips = ''.join(f'<span class="chip">{esc(c)}</span>' for c in n.get('chips', []))
            qs = ''.join(quote_html(q) for q in n.get('quotes', []))
            nodes.append(
                f'<div class="node"><div class="box">'
                f'<div class="head"><span class="code">{esc(n.get("code", ""))}</span>'
                f'<span class="rng">{esc(n.get("range", ""))}</span></div>'
                f'<h3>{n.get("title", "")}</h3><p class="one">{n.get("one", "")}</p>'
                f'<div class="chips">{chips}</div>{n.get("html", "")}{qs}</div></div>')
        return f'<div class="tl">{"".join(nodes)}</div>'
    if t == 'cards':
        cols = b.get('cols', 2)
        items = []
        for it in b.get('items', []):
            big = ''
            if it.get('big'):
                big = f'<div class="big {it.get("bigClass", "")}">{it["big"]}</div>'
            items.append(f'<div class="card">{big}<h4>{it.get("title", "")}</h4>{it.get("html", "")}</div>')
        return f'<div class="dim" style="grid-template-columns:repeat({cols},1fr)">{"".join(items)}</div>'
    if t == 'html':
        if b.get('box', True):
            return f'<div class="card">{b.get("html", "")}</div>'
        return b.get('html', '')
    if t == 'quotes':
        qs = ''.join(quote_html(q) for q in b.get('items', []))
        cls = 'two' if b.get('layout') == 'two' else ''
        return f'<div class="{cls}">{qs}</div>'
    if t == 'scoretable':
        head = ''.join(f'<th>{h}</th>' for h in b.get('head', []))
        rows = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in b.get('rows', []))
        note = f'<p>{b["note"]}</p>' if b.get('note') else ''
        return (f'<div class="card" style="overflow-x:auto"><table><thead><tr>{head}</tr></thead>'
                f'<tbody>{rows}</tbody></table>{note}</div>')
    if t == 'hyps':
        out = []
        for it in b.get('items', []):
            conf = f'<span class="conf">置信度：{esc(it["conf"])}</span>' if it.get('conf') else ''
            out.append(f'<div class="hyp">{conf}<h4>{it.get("title", "")}</h4>{it.get("html", "")}</div>')
        return ''.join(out)
    if t == 'quotetable':
        rows = []
        for r in b.get('rows', []):
            tag = '<span class="tag b">你</span>' if r.get('who') in ('你', '我') else '<span class="tag">对方</span>'
            rows.append(f'<tr><td class="num small">{esc(r.get("ts", ""))}</td><td>{tag}</td>'
                        f'<td>“{esc(r.get("text", ""))}”</td></tr>')
        return ('<div class="card" style="overflow-x:auto"><table><thead><tr>'
                '<th style="width:150px">时间</th><th style="width:60px">说话人</th><th>原话</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table></div>')
    if t == 'footer':
        paras = ''.join(f'<p>{p}</p>' for p in b.get('paras', []))
        return f'<div class="footer">{paras}</div>'
    if t == 'spacer':
        return '<div style="height:14px"></div>'
    return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('content')
    ap.add_argument('stats')
    ap.add_argument('--out', default='report.html')
    args = ap.parse_args()
    content = json.load(open(args.content, encoding='utf-8'))
    stats = json.load(open(args.stats, encoding='utf-8'))

    stat_cards = ''.join(
        f'<div class="stat"><b>{s.get("value", "")}</b><span>{s.get("label", "")}</span></div>'
        for s in content.get('stats', []))
    body = ''.join(render_block(b, stats, content) for b in content.get('blocks', []))
    doc = (f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{esc(content.get("title", "Report"))}</title><style>{CSS}</style></head>'
           f'<body><div class="wrap"><header><div class="kicker">{esc(content.get("kicker", ""))}</div>'
           f'<h1>{content.get("title", "")}</h1><div class="sub">{content.get("subtitle", "")}</div>'
           f'<div class="stats">{stat_cards}</div></header>{body}</div></body></html>')
    open(args.out, 'w', encoding='utf-8').write(doc)
    print(f'written {args.out} ({len(doc)} chars)')


if __name__ == '__main__':
    main()
