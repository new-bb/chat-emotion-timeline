#!/usr/bin/env python3
"""Print a time window (or keyword hits) from msgs.json for close reading.

Usage:
    python show.py msgs.json 2026-03-28 2026-03-29
    python show.py msgs.json 2026-03-28T00:00 2026-03-28T03:00 --limit 200
    python show.py msgs.json --grep 喜欢,表白 --from 2026-03 --to 2026-04
"""
import argparse
import datetime as dt
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('msgs')
    ap.add_argument('start', nargs='?')
    ap.add_argument('end', nargs='?')
    ap.add_argument('--from', dest='frm', default='')
    ap.add_argument('--to', dest='to', default='')
    ap.add_argument('--grep', default='')
    ap.add_argument('--limit', type=int, default=100000)
    args = ap.parse_args()

    data = json.load(open(args.msgs, encoding='utf-8'))
    msgs = data['messages'] if isinstance(data, dict) else data
    kws = [k.strip() for k in args.grep.split(',') if k.strip()]

    lo = hi = None
    if args.start:
        lo = dt.datetime.fromisoformat(args.start if len(args.start) > 10 else args.start + 'T00:00')
        hi = dt.datetime.fromisoformat(args.end if len(args.end) > 10 else args.end + 'T23:59:59')
    if args.frm:
        lo = dt.datetime.fromisoformat(args.frm if len(args.frm) > 7 else args.frm + '-01T00:00')
    if args.to:
        t = args.to
        if len(t) == 7:
            y, m = int(t[:4]), int(t[5:7])
            y2, m2 = (y + 1, 1) if m == 12 else (y, m + 1)
            hi = dt.datetime(y2, m2, 1)
        else:
            hi = dt.datetime.fromisoformat(t + 'T23:59:59')

    n = 0
    for m in msgs:
        ts = dt.datetime.fromisoformat(m['ts'])
        if lo and ts < lo:
            continue
        if hi and ts > hi:
            continue
        if kws and not any(k in m['text'] for k in kws):
            continue
        who = '我' if m['who'] == 'me' else m.get('name', '对方')
        print(f"{ts.strftime('%m-%d %H:%M')} {who}: {m['text'].replace(chr(10), ' / ')}")
        n += 1
        if n >= args.limit:
            print(f'... limit {args.limit} reached')
            break
    print(f'-- {n} messages')


if __name__ == '__main__':
    main()
