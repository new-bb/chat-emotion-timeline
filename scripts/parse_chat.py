#!/usr/bin/env python3
"""Parse an exported 1-on-1 chat log (txt) into normalized JSON.

Usage:
    python parse_chat.py <chat.txt> --out msgs.json [--me 我] [--other 小林]

Supported layouts (auto-detected per line):
    A. [2024-03-02 21:14:08] 小林: text
    B. 2024-03-02 21:14:08 小林: text
    C. 小林 2024-03-02 21:14:08: text
    D. header line "2024-03-02 21:14:08 小林" followed by text lines

Lines that match none of the above are treated as continuation of the
previous message. Everything before the first message is treated as file
header and skipped. Any speaker that is not `--me` is mapped to `other`
(the log is assumed to be 1-on-1; unexpected extra speakers are reported).
"""
import argparse
import json
import re
import sys
from datetime import datetime

TS = r'\d{4}[-/]\d{1,2}[-/]\d{1,2}[ T]\d{1,2}:\d{2}(?::\d{2})?'
RE_A = re.compile(rf'^\[({TS})\]\s*([^:：]{{1,24}}?)\s*[:：]\s?(.*)$')
RE_B = re.compile(rf'^({TS})\s+([^:：\s]{{1,24}}?)\s*[:：]\s?(.*)$')
RE_C = re.compile(rf'^([^:：\s]{{1,24}}?)\s+({TS})\s*[:：]\s?(.*)$')
RE_D = re.compile(rf'^({TS})\s+([^:：\s]{{1,24}}?)\s*$')


def parse_ts(s):
    s = s.replace('/', '-').replace('T', ' ')
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('--out', default='msgs.json')
    ap.add_argument('--me', default='我')
    ap.add_argument('--other', default='')
    args = ap.parse_args()

    raw = None
    for enc in ('utf-8-sig', 'utf-8', 'gb18030'):
        try:
            raw = open(args.input, encoding=enc).read()
            break
        except UnicodeDecodeError:
            continue
    if raw is None:
        sys.exit('Cannot decode input file with utf-8/gb18030')

    msgs = []
    pending_header = None  # for layout D
    skipped = []
    extra_speakers = set()
    for lineno, line in enumerate(raw.splitlines(), 1):
        line = line.rstrip()
        if not line.strip():
            continue
        m = RE_A.match(line)
        name = None
        if m:
            ts, name, text = parse_ts(m.group(1)), m.group(2), m.group(3)
        else:
            m = RE_B.match(line)
            if m:
                ts, name, text = parse_ts(m.group(1)), m.group(2), m.group(3)
            else:
                m = RE_C.match(line)
                if m:
                    ts, name, text = parse_ts(m.group(2)), m.group(1), m.group(3)
                else:
                    m = RE_D.match(line)
                    if m:
                        pending_header = (parse_ts(m.group(1)), m.group(2))
                        continue
                    if pending_header is not None:
                        ts, name = pending_header
                        pending_header = None
                        text = line
                    else:
                        if msgs:
                            msgs[-1]['text'] += '\n' + line
                        else:
                            skipped.append((lineno, line[:60]))
                        continue
        if ts is None:
            if msgs:
                msgs[-1]['text'] += '\n' + line
            continue
        who = 'me' if name == args.me else 'other'
        if who == 'other' and args.other and name != args.other:
            extra_speakers.add(name)
        msgs.append({'ts': ts.isoformat(), 'who': who, 'name': name, 'text': text})

    if not msgs:
        sys.exit('No messages parsed. Inspect the first 30 lines and adapt the regexes.')

    me_names = sorted({m['name'] for m in msgs if m['who'] == 'me'})
    other_names = sorted({m['name'] for m in msgs if m['who'] == 'other'})
    meta = {
        'source': args.input,
        'total': len(msgs),
        'first': msgs[0]['ts'],
        'last': msgs[-1]['ts'],
        'me_names': me_names,
        'other_names': other_names,
    }
    json.dump({'meta': meta, 'messages': msgs}, open(args.out, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    print(f"parsed {len(msgs)} messages -> {args.out}")
    print(f"range: {meta['first']} ~ {meta['last']}")
    print(f"me: {me_names}  other: {other_names}")
    if extra_speakers:
        print(f"WARNING: extra speakers mapped to 'other': {sorted(extra_speakers)}")
    if skipped:
        print(f"skipped {len(skipped)} pre-message lines, e.g. {skipped[:3]}")


if __name__ == '__main__':
    main()
