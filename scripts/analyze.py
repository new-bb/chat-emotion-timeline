#!/usr/bin/env python3
"""Compute interaction metrics for a parsed chat log.

Usage:
    python analyze.py msgs.json --out stats.json
    python analyze.py msgs.json --out stats.json --periods periods.json
    python analyze.py msgs.json --out stats.json --gap-days 14 --keywords 喜欢,想你,晚安

Outputs stats.json consumed by build_report.py, and prints a compact summary.
All timestamps are naive local times taken from the export.
"""
import argparse
import collections
import datetime as dt
import json
import statistics

DEFAULT_KEYWORDS = [
    '喜欢', '想你', '想我', '爱', '宝', '男朋友', '女朋友', '在一起', '表白',
    '关系', '朋友', '网友', '见面', '视频', '语音', '晚安', '生气', '吃醋',
    '对不起', '在乎', '依赖', '拒绝', '兄弟', '妈妈', '火花', '扩列', '试探',
]


def load_msgs(path):
    data = json.load(open(path, encoding='utf-8'))
    msgs = data['messages'] if isinstance(data, dict) else data
    for m in msgs:
        m['ts'] = dt.datetime.fromisoformat(m['ts'])
    return msgs, (data.get('meta', {}) if isinstance(data, dict) else {})


def recall_kind(m):
    """Return 'me' / 'other' for a recall system line, else None.

    In WeChat exports the line is attributed to the *other* party's view:
    "你撤回了一条消息" means the export owner recalled, while
    '"nickname" 撤回了一条消息' means the other party recalled.
    """
    t = m['text']
    if '撤回了一条消息' not in t:
        return None
    return 'me' if '你撤回' in t else 'other'


def metrics(mm, start, end):
    me = [m for m in mm if m['who'] == 'me']
    ot = [m for m in mm if m['who'] == 'other']
    days = sorted({m['ts'].date() for m in mm})
    # sessions: gap > 2h
    sessions, cur = [], []
    for m in mm:
        if cur and (m['ts'] - cur[-1]['ts']).total_seconds() > 7200:
            sessions.append(cur)
            cur = []
        cur.append(m)
    if cur:
        sessions.append(cur)
    s_me = sum(1 for s in sessions if s[0]['who'] == 'me')
    # reply latency when speaker switches within 6h
    lm, lo = [], []
    for i in range(1, len(mm)):
        if mm[i]['who'] != mm[i - 1]['who']:
            d = (mm[i]['ts'] - mm[i - 1]['ts']).total_seconds()
            if d < 6 * 3600:
                (lm if mm[i]['who'] == 'me' else lo).append(d)
    # consecutive bursts
    bm = sum(1 for i in range(1, len(mm)) if mm[i]['who'] == 'me' and mm[i - 1]['who'] == 'me')
    bo = sum(1 for i in range(1, len(mm)) if mm[i]['who'] == 'other' and mm[i - 1]['who'] == 'other')
    # daily first / last
    byday = collections.OrderedDict()
    for m in mm:
        byday.setdefault(m['ts'].date(), []).append(m)
    first_me = sum(1 for l in byday.values() if l[0]['who'] == 'me')
    last_me = sum(1 for l in byday.values() if l[-1]['who'] == 'me')
    n_days = len(byday)
    med = lambda x: round(statistics.median(x) / 60, 2) if x else None
    cm = sum(len(m['text']) for m in me)
    co = sum(len(m['text']) for m in ot)
    night_m = sum(1 for m in me if 0 <= m['ts'].hour < 4) / max(1, len(me))
    night_o = sum(1 for m in ot if 0 <= m['ts'].hour < 4) / max(1, len(ot))
    q = lambda s: ('?' in s) or ('？' in s)
    return {
        'start': start, 'end': end,
        'total': len(mm), 'days': n_days,
        'me': len(me), 'other': len(ot),
        'sessions': len(sessions), 'sessions_me': s_me, 'sessions_other': len(sessions) - s_me,
        'first_me': first_me, 'first_other': n_days - first_me,
        'last_me': last_me, 'last_other': n_days - last_me,
        'lat_me': med(lm), 'lat_other': med(lo),
        'avg_me': round(cm / max(1, len(me)), 1), 'avg_other': round(co / max(1, len(ot)), 1),
        'burst_me': round(bm / max(1, len(me)), 2), 'burst_other': round(bo / max(1, len(ot)), 2),
        'voice_me': sum(1 for m in me if '[语音]' in m['text']),
        'voice_other': sum(1 for m in ot if '[语音]' in m['text']),
        'recall_me': sum(1 for m in mm if recall_kind(m) == 'me'),
        'recall_other': sum(1 for m in mm if recall_kind(m) == 'other'),
        'q_me': round(sum(1 for m in me if q(m['text'])) / max(1, len(me)), 2),
        'q_other': round(sum(1 for m in ot if q(m['text'])) / max(1, len(ot)), 2),
        'night_me': round(night_m, 2), 'night_other': round(night_o, 2),
        'ends_me': last_me, 'ends_other': n_days - last_me,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('msgs')
    ap.add_argument('--out', default='stats.json')
    ap.add_argument('--periods', default='')
    ap.add_argument('--gap-days', type=float, default=14.0,
                    help='auto-split periods at silences >= this many days')
    ap.add_argument('--keywords', default='')
    args = ap.parse_args()

    msgs, meta = load_msgs(args.msgs)
    if not msgs:
        raise SystemExit('empty chat')

    # ---- overall ----
    overall = metrics(msgs, msgs[0]['ts'].date().isoformat(), msgs[-1]['ts'].date().isoformat())
    overall['span_days'] = (msgs[-1]['ts'].date() - msgs[0]['ts'].date()).days + 1
    overall['active_day_ratio'] = round(overall['days'] / overall['span_days'], 2)

    # ---- monthly (fill zero months) ----
    monthly = []
    y, mo = msgs[0]['ts'].year, msgs[0]['ts'].month
    end_y, end_mo = msgs[-1]['ts'].year, msgs[-1]['ts'].month
    cnt = collections.defaultdict(collections.Counter)
    for m in msgs:
        cnt[m['ts'].strftime('%Y-%m')][m['who']] += 1
    while (y, mo) <= (end_y, end_mo):
        k = f'{y}-{mo:02d}'
        monthly.append({'month': k, 'me': cnt[k]['me'], 'other': cnt[k]['other']})
        mo += 1
        if mo == 13:
            y += 1
            mo = 1

    # ---- periods ----
    if args.periods:
        spec = json.load(open(args.periods, encoding='utf-8'))
    else:
        breaks = []
        for i in range(1, len(msgs)):
            gap = (msgs[i]['ts'] - msgs[i - 1]['ts']).total_seconds() / 86400
            if gap >= args.gap_days:
                breaks.append((msgs[i - 1]['ts'].date(), msgs[i]['ts'].date(), gap, msgs[i]['who']))
        edges = [msgs[0]['ts'].date()] + [b[1] for b in breaks] + [(msgs[-1]['ts'].date() + dt.timedelta(days=1))]
        spec = []
        for i in range(len(edges) - 1):
            s, e = edges[i], edges[i + 1] - dt.timedelta(days=1)
            spec.append({'code': f'P{i}', 'start': s.isoformat(), 'end': e.isoformat(),
                         'name': ''})
    periods = []
    for p in spec:
        s = dt.date.fromisoformat(p['start'])
        e = dt.date.fromisoformat(p['end'])
        lo, hi = dt.datetime.combine(s, dt.time.min), dt.datetime.combine(e + dt.timedelta(days=1), dt.time.min)
        mm = [m for m in msgs if lo <= m['ts'] < hi]
        if not mm:
            continue
        row = metrics(mm, p['start'], p['end'])
        row['code'] = p.get('code', '')
        row['name'] = p.get('name', '')
        row['range'] = f"{p['start'].replace('-', '.')} – {p['end'][5:].replace('-', '.')}" if p['start'][:4] == p['end'][:4] else f"{p['start'].replace('-', '.')} – {p['end'].replace('-', '.')}"
        periods.append(row)

    # ---- gaps >= 24h ----
    gaps = []
    for i in range(1, len(msgs)):
        d = (msgs[i]['ts'] - msgs[i - 1]['ts']).total_seconds() / 86400
        if d >= 1.0:
            gaps.append({'from': msgs[i - 1]['ts'].strftime('%Y-%m-%d %H:%M'),
                         'to': msgs[i]['ts'].strftime('%Y-%m-%d %H:%M'),
                         'days': round(d, 1), 'reinit': msgs[i]['who'],
                         'reinit_name': msgs[i].get('name', '')})

    # ---- top days ----
    dc = collections.Counter(m['ts'].date().isoformat() for m in msgs)
    top_days = [{'date': d, 'count': c} for d, c in dc.most_common(12)]

    # ---- keyword hits ----
    kws = [k.strip() for k in args.keywords.split(',') if k.strip()] or DEFAULT_KEYWORDS
    hits = {}
    for k in kws:
        hs = [{'ts': m['ts'].strftime('%Y-%m-%d %H:%M'), 'who': m['who'], 'text': m['text']}
              for m in msgs if k in m['text']]
        if hs:
            hits[k] = hs[:600]

    stats = {'meta': meta, 'overall': overall, 'monthly': monthly,
             'periods': periods, 'gaps': gaps, 'top_days': top_days,
             'keyword_hits': hits}
    json.dump(stats, open(args.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # ---- printed summary ----
    o = overall
    print(f"TOTAL {o['total']} | me {o['me']} / other {o['other']} | days {o['days']}/{o['span_days']} "
          f"| sessions {o['sessions']} | voice {o['voice_me']}:{o['voice_other']} | recall {o['recall_me']}:{o['recall_other']}")
    print(f"{'code':5}{'range':26}{'n':>6}{'days':>5}{'me:ot':>12}{'1st me:ot':>11}{'last me:ot':>12}"
          f"{'sess me:ot':>12}{'lat me:ot':>12}{'avg me:ot':>12}{'voice me:ot':>13}")
    for p in periods:
        print(f"{p['code']:5}{p['range']:26}{p['total']:>6}{p['days']:>5}{p['me']:>6}:{p['other']:<5}"
              f"{p['first_me']:>5}:{p['first_other']:<5}{p['last_me']:>6}:{p['last_other']:<5}"
              f"{p['sessions_me']:>5}:{p['sessions_other']:<5}{str(p['lat_me']):>5}:{str(p['lat_other']):<5}"
              f"{p['avg_me']:>5}:{p['avg_other']:<5}{p['voice_me']:>6}:{p['voice_other']:<6}")
    print('\nGAPS >= 24h (reinitiator):')
    for g in gaps:
        print(f"  {g['from']} -> {g['to']}  {g['days']:>5}d  {g['reinit']}")
    print('\nTOP DAYS:', ', '.join(f"{d['date']}:{d['count']}" for d in top_days[:8]))
    print('KEYWORD COUNTS:', ', '.join(f"{k}:{len(v)}" for k, v in hits.items()))
    print(f"\nwritten -> {args.out}")


if __name__ == '__main__':
    main()
