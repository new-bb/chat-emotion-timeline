#!/usr/bin/env python3
"""Install this skill into one or more agent harnesses.

Usage:
    python install.py                     # auto-detect harnesses, user scope
    python install.py --list              # show known harness locations
    python install.py --harness claude-code,codex
    python install.py --all               # every known harness, user scope
    python install.py --scope project --harness claude-code
    python install.py --target D:/skills  # custom skills root directory
    python install.py --dry-run           # show what would happen
    python install.py --uninstall --harness cursor

The skill folder is copied as <skills_root>/chat-emotion-timeline.
Only harnesses whose config directory already exists are auto-detected;
explicit --harness / --all / --target bypass detection.
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

SKILL_NAME = 'chat-emotion-timeline'
HOME = Path.home()

# skills root per harness; project scope uses the same relative path under cwd
USER_ROOTS = {
    'workbuddy': [HOME / '.workbuddy-ai' / 'skills', HOME / '.workbuddy' / 'skills'],
    'claude-code': [HOME / '.claude' / 'skills'],
    'codex': [HOME / '.codex' / 'skills'],
    'cursor': [HOME / '.cursor' / 'skills'],
    'gemini-cli': [HOME / '.gemini' / 'skills'],
    'opencode': [HOME / '.config' / 'opencode' / 'skills'],
    'windsurf': [HOME / '.windsurf' / 'skills'],
}
PROJECT_ROOTS = {
    'workbuddy': ['.workbuddy-ai/skills', '.workbuddy/skills'],
    'claude-code': ['.claude/skills'],
    'codex': ['.codex/skills'],
    'cursor': ['.cursor/skills'],
    'gemini-cli': ['.gemini/skills'],
    'opencode': ['.opencode/skills'],
    'windsurf': ['.windsurf/skills'],
}
CONFIG_DIRS = {
    'workbuddy': ['.workbuddy-ai', '.workbuddy'],
    'claude-code': ['.claude'],
    'codex': ['.codex'],
    'cursor': ['.cursor'],
    'gemini-cli': ['.gemini'],
    'opencode': ['.config/opencode'],
    'windsurf': ['.windsurf'],
}


def skill_src():
    # install.py lives in <skill>/scripts/, so the skill root is two levels up
    return Path(__file__).resolve().parent.parent


def ignore_junk(dirpath, names):
    return {n for n in names if n in ('__pycache__', '.git', '.DS_Store') or n.endswith('.pyc')}


def copy_skill(src, dest, dry):
    if dest.resolve() == src.resolve():
        print(f'  skip {dest} (already the source directory)')
        return False
    if dry:
        print(f'  would install -> {dest}')
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest, ignore=ignore_junk)
    print(f'  installed -> {dest}')
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--harness', default='', help='comma separated: ' + ', '.join(USER_ROOTS))
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--scope', choices=['user', 'project'], default='user')
    ap.add_argument('--target', default='', help='explicit skills root directory')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--uninstall', action='store_true')
    ap.add_argument('--list', action='store_true')
    args = ap.parse_args()

    src = skill_src()

    if args.list:
        print(f'{"harness":12} {"user skills root":44} detected')
        for h, roots in USER_ROOTS.items():
            detected = any((HOME / d).exists() for d in CONFIG_DIRS[h])
            print(f'{h:12} {str(roots[0]):44} {"yes" if detected else "no"}')
        print('\nproject scope roots:')
        for h, roots in PROJECT_ROOTS.items():
            print(f'  {h:12} {roots[0]}')
        return

    targets = []  # (label, skills_root)
    if args.target:
        targets.append(('custom', Path(args.target).expanduser()))
    elif args.harness:
        for h in [x.strip() for x in args.harness.split(',') if x.strip()]:
            if h not in USER_ROOTS:
                sys.exit(f'unknown harness: {h} (see --list)')
            roots = USER_ROOTS[h] if args.scope == 'user' else [Path.cwd() / r for r in PROJECT_ROOTS[h]]
            targets.append((h, roots[0]))
    elif args.all:
        for h in USER_ROOTS:
            roots = USER_ROOTS[h] if args.scope == 'user' else [Path.cwd() / r for r in PROJECT_ROOTS[h]]
            targets.append((h, roots[0]))
    else:
        for h, dirs in CONFIG_DIRS.items():
            if any((HOME / d).exists() for d in dirs):
                roots = USER_ROOTS[h] if args.scope == 'user' else [Path.cwd() / r for r in PROJECT_ROOTS[h]]
                targets.append((h, roots[0]))
        if not targets:
            print('No harness detected. Use --harness, --all, or --target <skills-root>.')
            print('Run with --list to see known locations.')
            return

    print(f'source: {src}')
    for label, root in targets:
        dest = root / SKILL_NAME
        print(f'[{label}] {dest}')
        if args.uninstall:
            if args.dry_run:
                print('  would remove')
            elif dest.exists():
                shutil.rmtree(dest)
                print('  removed')
            else:
                print('  not installed')
        else:
            copy_skill(src, dest, args.dry_run)
    print('done. Restart or reload the harness if the skill is not picked up immediately.')


if __name__ == '__main__':
    main()
