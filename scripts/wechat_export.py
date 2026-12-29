#!/usr/bin/env python3
"""Export WeChat (Windows, 4.x) chats and convert them into this skill's format.

The heavy lifting is delegated to the MIT-licensed third-party project
`zmairc/wechat-chat-export`, cloned on demand into a local vendor directory
(it is NOT redistributed with this skill). This wrapper only:

  1. installs / locates that backend,
  2. runs it for one contact,
  3. converts its chat.csv into the canonical txt + msgs.json used by
     parse_chat.py / analyze.py.

Usage:
    python wechat_export.py --setup
    python wechat_export.py --list
    python wechat_export.py --friend "张三" --out D:/chat_export/zhangsan
    python wechat_export.py --friend "张三" --out D:/chat_export/zhangsan --no-media
    python wechat_export.py --convert D:/somewhere/chat.csv --friend "张三" --out D:/chat_export/zhangsan
    python wechat_export.py --selftest

Requirements (Windows only):
    - WeChat 4.x installed, running and logged in (keys live in process memory)
    - Python 3.10+, git (for --setup)
"""
import argparse
import csv
import io
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO_URL = 'https://github.com/zmairc/wechat-chat-export.git'
DEFAULT_VENDOR = Path.home() / '.chat-emotion-timeline' / 'vendor' / 'wechat-chat-export'
HEADER = '微信聊天记录导出'


def die(msg):
    print(f'error: {msg}', file=sys.stderr)
    sys.exit(1)


def vendor_dir(args):
    return Path(args.vendor_dir).expanduser().resolve() if args.vendor_dir else DEFAULT_VENDOR


def backend_main(args):
    return vendor_dir(args) / 'main.py'


def ensure_backend(args):
    main_py = backend_main(args)
    if main_py.exists():
        return main_py
    if args.setup:
        setup_backend(args)
        return main_py
    die(f'backend not installed at {vendor_dir(args)}. Run with --setup first.')


def setup_backend(args):
    dest = vendor_dir(args)
    if dest.exists() and not args.force:
        print(f'backend already present: {dest}')
        return
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f'cloning {REPO_URL} -> {dest}')
    r = subprocess.run(['git', 'clone', '--depth', '1', '-q', REPO_URL, str(dest)])
    if r.returncode != 0:
        die('git clone failed (is git installed and is the network reachable?)')
    print('done. backend is MIT-licensed; it stays outside this repo.')
    print('note: the backend reads WeChat local databases and process memory (read-only).')
    print('      use it only for your own account on your own machine.')


def run_backend(args, extra):
    main_py = ensure_backend(args)
    cmd = [sys.executable, str(main_py)] + extra
    print('> ' + ' '.join(cmd))
    r = subprocess.run(cmd, cwd=str(vendor_dir(args)))
    return r.returncode


def norm_text(s):
    return s.replace('\r\n', '\n').replace('\r', '\n').strip()


def convert_csv(csv_path, friend, out_dir):
    """Convert backend chat.csv -> canonical txt + msgs.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = open(csv_path, 'rb').read()
    text = raw.decode('utf-8-sig', errors='replace')
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        die(f'empty csv: {csv_path}')
    header = rows[0]
    # locate columns by header name, fall back to fixed positions
    def col(names, default):
        for n in names:
            if n in header:
                return header.index(n)
        return default
    i_ts = col(['时间', 'time', 'timestamp'], 0)
    i_name = col(['发送人', 'sender', 'name'], 1)
    i_self = col(['是否本人', 'is_self', 'self'], 2)
    i_type = col(['类型', 'type'], 3)
    i_text = col(['内容', 'content', 'text'], 4)
    i_quote = col(['引用', 'quote'], 5)
    i_attach = col(['附件', 'attachment'], 6)

    msgs = []
    for r in rows[1:]:
        if len(r) <= i_text or not r[i_ts].strip():
            continue
        ts_raw = r[i_ts].strip().replace('/', '-')
        try:
            ts = datetime.strptime(ts_raw[:19], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            try:
                ts = datetime.strptime(ts_raw[:16], '%Y-%m-%d %H:%M')
            except ValueError:
                continue
        name = r[i_name].strip() or ('我' if r[i_self].strip() == '是' else friend)
        self_flag = r[i_self].strip().lower() in ('是', 'true', '1', 'yes', 'y')
        content = norm_text(r[i_text]) if len(r) > i_text else ''
        typ = r[i_type].strip() if len(r) > i_type else ''
        quote = norm_text(r[i_quote]) if len(r) > i_quote else ''
        attach = norm_text(r[i_attach]) if len(r) > i_attach else ''
        if not content:
            content = f'[{typ or "消息"}]'
        if quote:
            content += f'\n[引用] {quote}'
        if attach:
            content += f'\n[附件] {attach}'
        msgs.append({'ts': ts.isoformat(), 'who': 'me' if self_flag else 'other',
                     'name': '我' if self_flag else name, 'text': content})

    if not msgs:
        die('no messages converted from csv')

    first, last = msgs[0]['ts'], msgs[-1]['ts']
    # canonical txt (same layout parse_chat.py understands)
    lines = [HEADER, f'联系人：{friend}', f'消息总数：{len(msgs)}',
             f'时间范围：{first.replace("T", " ")} ~ {last.replace("T", " ")}',
             '=' * 60, '']
    for m in msgs:
        ts = m['ts'].replace('T', ' ')
        lines.append(f'[{ts}] {m["name"]}: {m["text"]}')
        lines.append('')
    txt_path = out_dir / 'chat_canonical.txt'
    txt_path.write_text('\n'.join(lines), encoding='utf-8')

    meta = {'source': str(csv_path), 'total': len(msgs), 'first': first, 'last': last,
            'me_names': ['我'], 'other_names': sorted({m['name'] for m in msgs if m['who'] == 'other'})}
    msgs_path = out_dir / 'msgs.json'
    json.dump({'meta': meta, 'messages': msgs}, open(msgs_path, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(f'converted {len(msgs)} messages -> {msgs_path}')
    print(f'canonical txt -> {txt_path}')
    print(f'next: python analyze.py "{msgs_path}" --out stats.json')
    return msgs_path


def main():
    ap = argparse.ArgumentParser(description='Export WeChat 4.x chats via a local MIT backend and convert them.')
    ap.add_argument('--setup', action='store_true', help='clone the MIT backend into the vendor dir')
    ap.add_argument('--force', action='store_true', help='re-clone even if present')
    ap.add_argument('--vendor-dir', default='', help='override vendor directory')
    ap.add_argument('--list', action='store_true', help='list chats (requires WeChat running)')
    ap.add_argument('--selftest', action='store_true', help='run the backend offline selftest')
    ap.add_argument('--friend', default='', help='contact remark / nickname / wxid (fuzzy match)')
    ap.add_argument('--out', default='', help='output directory (also receives msgs.json)')
    ap.add_argument('--format', default='txt,csv', help='backend formats (default: txt,csv)')
    ap.add_argument('--no-media', action='store_true', help='skip images/video/files (faster, smaller)')
    ap.add_argument('--convert', default='', help='convert an existing chat.csv instead of exporting')
    args = ap.parse_args()

    if os.name != 'nt' and not args.convert:
        die('WeChat export only works on Windows; --convert works anywhere.')

    if args.setup:
        setup_backend(args)
        if not (args.list or args.friend or args.selftest):
            return

    if args.selftest:
        sys.exit(run_backend(args, ['--selftest']))

    if args.list:
        sys.exit(run_backend(args, ['--list']))

    if args.convert:
        if not args.friend or not args.out:
            die('--convert requires --friend and --out')
        convert_csv(args.convert, args.friend, args.out)
        return

    if args.friend:
        if not args.out:
            die('--friend requires --out')
        out_dir = Path(args.out).expanduser().resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        extra = ['--friend', args.friend, '--format', args.format, '--out', str(out_dir), '--yes']
        if args.no_media:
            extra.append('--no-media')
        code = run_backend(args, extra)
        if code != 0:
            die(f'backend exited with code {code}')
        csv_path = out_dir / 'chat.csv'
        if not csv_path.exists():
            candidates = list(out_dir.rglob('chat.csv'))
            if not candidates:
                die(f'export finished but no chat.csv under {out_dir}')
            csv_path = candidates[0]
        convert_csv(csv_path, args.friend, csv_path.parent)
        return

    ap.print_help()


if __name__ == '__main__':
    main()
