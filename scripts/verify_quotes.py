#!/usr/bin/env python3
"""Verify every verbatim quote in content.json against the parsed chat log.

Usage:
    python verify_quotes.py content.json msgs.json [--strict]

Rules:
  - Any JSON object containing both "ts" and "text" is treated as a quote.
  - " / " and newlines in a quote are treated as line breaks.
  - "……" splits a quote into segments; each segment must exist verbatim
    (whitespace-normalized) in a message sent within +/-1 day of "ts".
  - Exit code 1 on failure when --strict is given.
"""
import argparse
import datetime as dt
import difflib
import json
import re
import sys


def norm(s):
    s = s.replace('[分享]', ' ')
    s = s.replace(' / ', ' ').replace('\n', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def walk(node, out):
    if isinstance(node, dict):
        if 'ts' in node and 'text' in node and isinstance(node['text'], str):
            out.append(node)
        for v in node.values():
            walk(v, out)
    elif isinstance(node, list):
        for v in node:
            walk(v, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('content')
    ap.add_argument('msgs')
    ap.add_argument('--strict', action='store_true')
    args = ap.parse_args()

    content = json.load(open(args.content, encoding='utf-8'))
    data = json.load(open(args.msgs, encoding='utf-8'))
    msgs = data['messages'] if isinstance(data, dict) else data
    for m in msgs:
        m['ts'] = dt.datetime.fromisoformat(m['ts'])
        m['_n'] = norm(m['text'])

    quotes = []
    walk(content, quotes)
    if not quotes:
        print('no quotes found (need objects with ts + text)')
        return

    ok = warn = bad = 0
    for q in quotes:
        raw = q['text']
        segs = []
        for part in re.split(r'…+|\.{3,}|\s*/\s*', raw):
            np_ = norm(part)
            if len(np_) >= 2 and re.search(r'[0-9A-Za-z\u4e00-\u9fff]', np_):
                segs.append(part)
        if not segs:
            segs = [raw]
        ts_s = q.get('ts', '')
        day = None
        try:
            day = dt.datetime.strptime(ts_s[:10], '%Y-%m-%d').date()
        except Exception:
            pass
        pool = msgs
        if day:
            pool = [m for m in msgs if abs((m['ts'].date() - day).days) <= 1]
            if not pool:
                pool = msgs
        missing = []
        for seg in segs:
            ns = norm(seg)
            if not any(ns in m['_n'] for m in pool):
                missing.append(ns)
        if not missing:
            ok += 1
            # speaker consistency (soft check)
            who = str(q.get('who', '')).strip()
            expect = 'me' if who in ('你', '我', 'me') else ('other' if who in ('她', '他', '对方', 'other') else None)
            if expect:
                seg0 = norm(segs[0])
                cands = [m for m in pool if seg0 in m['_n']]
                if cands and all(c['who'] != expect for c in cands):
                    warn += 1
                    print(f"WARN speaker  {ts_s}  “{raw[:40]}”  found only in {cands[0]['who']} messages")
            continue
        bad += 1
        # fuzzy suggestion
        best, ratio = '', 0.0
        for m in pool:
            r = difflib.SequenceMatcher(None, norm(raw), m['_n']).ratio()
            if r > ratio:
                best, ratio = m['_n'], r
        print(f"MISSING  {ts_s}  “{raw[:60]}”")
        print(f"         best({ratio:.2f}): “{best[:90]}”")
    print(f"\nquotes: {len(quotes)}  ok: {ok}  warn: {warn}  missing: {bad}")
    if bad and args.strict:
        sys.exit(1)


if __name__ == '__main__':
    main()
