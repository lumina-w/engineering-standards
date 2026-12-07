#!/usr/bin/env python3
"""Generate or check the table of contents of Markdown files.

Documentation standard (docs/engineering-standard/documentation-standard.md):
every tracked Markdown file with two or more `##` sections carries a
`## Contents` section before its first `##` heading, holding a generated list
of its `##` and `###` headings between `<!-- toc -->` and `<!-- tocstop -->`.
CHANGELOG.md is exempt.

Usage:
  python3 docs_toc.py [--fix] [--exclude REGEX] [FILE ...]

Without FILE it reads every Markdown file tracked by git in the current
directory. Without --fix it only checks and exits 1 when a table is missing or
out of date; with --fix it writes them. Standard library only.
"""

import argparse
import os
import re
import subprocess
import sys

START = '<!-- toc -->'
END = '<!-- tocstop -->'
TITLE = 'Contents'
EXEMPT = re.compile(r'(^|/)CHANGELOG\.md$')
HEADING = re.compile(r'^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$')
FENCE = re.compile(r'^[ \t]{0,3}(`{3,}|~{3,})')


def headings(lines):
    """Yield (index, level, text) for every ATX heading outside code fences."""
    fence = None
    for i, line in enumerate(lines):
        match = FENCE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is None:
            match = HEADING.match(line)
            if match:
                yield i, len(match.group(1)), match.group(2)


def plain(text):
    """Heading text as GitHub renders it: no links, images or emphasis marks."""
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'<[^>]+>', '', text)
    return text.replace('**', '').replace('__', '')


def slug(text):
    """The anchor GitHub generates for a heading (before deduplication)."""
    text = plain(text).replace('`', '').strip().lower()
    text = re.sub(r'[^\w\- ]', '', text)
    return text.replace(' ', '-')


def expected(lines):
    """The table for these lines, or None when the file needs none."""
    seen = {}
    entries = []
    for _, level, text in headings(lines):
        base = slug(text)
        count = seen.get(base, 0)
        seen[base] = count + 1
        anchor = base if count == 0 else f'{base}-{count}'
        if level in (2, 3) and not (level == 2 and plain(text).strip() == TITLE):
            entries.append((level, plain(text).strip(), anchor))
    if sum(1 for level, _, _ in entries if level == 2) < 2:
        return None
    return [f'{"  " * (level - 2)}- [{text}](#{anchor})' for level, text, anchor in entries]


def render(lines, table):
    """Lines with the table in place.

    Refreshes the list between the markers when both are there. Otherwise it
    replaces a broken `## Contents` section (up to the next `##`) or, when
    there is none, inserts the section before the first `##` heading.
    """
    if START in lines and END in lines and lines.index(START) < lines.index(END):
        start, end = lines.index(START), lines.index(END)
        # Prettier pads the list with a blank line on each side; keep that
        # padding when the file has it, so both tools agree on the file.
        padded = lines[start + 1:start + 2] == [''] and lines[end - 1:end] == ['']
        pad = [''] if padded and table else []
        return lines[:start + 1] + pad + table + pad + lines[end:]
    level2 = [(i, plain(text).strip()) for i, level, text in headings(lines) if level == 2]
    block = [f'## {TITLE}', '', START, *table, END, '']
    for n, (i, text) in enumerate(level2):
        if text == TITLE:
            following = level2[n + 1][0] if n + 1 < len(level2) else len(lines)
            return lines[:i] + block + lines[following:]
    first = level2[0][0]
    return lines[:first] + block + lines[first:]


def tracked():
    out = subprocess.run(['git', '-c', 'core.quotepath=off', 'ls-files', '-s', '--', '*.md'],
                         check=True, capture_output=True, text=True).stdout
    return [line.split('\t', 1)[1] for line in out.splitlines() if not line.startswith('120000 ')]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--fix', action='store_true', help='write the tables instead of checking them')
    parser.add_argument('--exclude', default='', help='regular expression of extra paths to skip')
    parser.add_argument('files', nargs='*')
    args = parser.parse_args()

    exclude = re.compile(args.exclude) if args.exclude else None
    files = [f for f in (args.files or tracked())
             if not EXEMPT.search(f) and not (exclude and exclude.search(f))]
    annotate = os.environ.get('GITHUB_ACTIONS') == 'true'
    problems = 0
    for path in files:
        with open(path, encoding='utf-8') as handle:
            original = handle.read()
        lines = original.split('\n')
        table = expected(lines)
        if table is None:
            continue
        updated = '\n'.join(render(lines, table))
        if updated == original:
            continue
        if args.fix:
            with open(path, 'w', encoding='utf-8') as handle:
                handle.write(updated)
            print(f'updated {path}')
            continue
        problems += 1
        state = 'out of date' if START in lines else 'missing'
        message = f'Table of contents {state}: run docs_toc.py --fix'
        print(f'::error file={path}::{message}' if annotate else f'{path}: {message}')
    if problems:
        print(f'{problems} file(s) without an up-to-date table of contents '
              '(docs/engineering-standard/documentation-standard.md)')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
