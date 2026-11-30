#!/usr/bin/env python3
"""Check that every repo path (and path:line) cited in the LEAN skill notes still exists.

Run from the LEAN repo root:  python3 .claude/skills/lean-architecture/scripts/verify_references.py
"""
import glob
import os
import re
import sys

PATTERN = re.compile(
    r'(?<![\w/.])((?:[A-Z][\w.]*|Data|Tests)/[\w./-]+\.(?:cs|py|json|csproj|sln|md|yml|sh|txt|csv|ipynb))\b'
    r'(?::(\d+)(?:-(\d+))?)?(?![\w])'
)
PLACEHOLDERS = {"Common/Interfaces/IXxx.cs"}

problems = 0
total = 0
for note in sorted(glob.glob('.claude/skills/*/references/*.md') + glob.glob('.claude/skills/*/SKILL.md')):
    for path, start, end in sorted(set(PATTERN.findall(open(note, encoding='utf-8').read()))):
        if path in PLACEHOLDERS:
            continue
        total += 1
        if not os.path.exists(path):
            problems += 1
            print(f'MISSING  {path}  (cited in {note})')
            continue
        if start:
            length = sum(1 for _ in open(path, errors='ignore'))
            for line in (start, end):
                if line and int(line) > length:
                    problems += 1
                    print(f'LINE>EOF {path}:{line} (file has {length} lines; cited in {note})')

print(f'{total} references checked, {problems} problem(s)')
sys.exit(1 if problems else 0)
