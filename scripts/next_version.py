#!/usr/bin/env python3
"""Compute and write the next version of this repository from a PR title.

The version follows the PR title (Conventional Commits) against the latest
release tag vX.Y.Z:

- `<type>(<scope>)!: ...`, or a `BREAKING CHANGE:` footer line in the PR
  body: major;
- `feat`: minor;
- any other type: patch.

With --write it sets that version in package.json and package-lock.json and
names the top CHANGELOG section `## X.Y.Z (YYYY-MM-DD)` (Colombia date). That
section is `## Unreleased` while the PR is open, or the version a previous run
wrote. Without --write it only checks that the files already say so.

Usage:
  python3 scripts/next_version.py --title TITLE [--body BODY] [--write]

Prints the version. Exits 1 when a check fails. Standard library only.
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

TITLE = re.compile(r'^(?P<type>[a-z]+)(\([^)]*\))?(?P<bang>!)?: ')
# A Conventional Commits footer, at the start of a line; prose that only
# mentions the words does not count.
BREAKING = re.compile(r'^BREAKING[ -]CHANGE: ', re.M)
STABLE = re.compile(r'^v(\d+)\.(\d+)\.(\d+)$')
SECTION = re.compile(r'^## (Unreleased|\d+\.\d+\.\d+)( \(\d{4}-\d{2}-\d{2}\))?[ \t]*$', re.M)


def latest_tag():
    tags = subprocess.run(['git', 'tag', '-l', 'v*'], check=True, capture_output=True, text=True).stdout.split()
    versions = [tuple(int(part) for part in m.groups()) for m in map(STABLE.match, tags) if m]
    return max(versions, default=(0, 0, 0))


def next_version(title, body, current):
    match = TITLE.match(title)
    if not match:
        raise SystemExit(f'PR title is not a Conventional Commit: {title!r}')
    major, minor, patch = current
    if match.group('bang') or BREAKING.search(body):
        return (major + 1, 0, 0)
    if match.group('type') == 'feat':
        return (major, minor + 1, 0)
    return (major, minor, patch + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--title', required=True)
    parser.add_argument('--body', default='')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()

    current = latest_tag()
    version = '.'.join(map(str, next_version(args.title, args.body, current)))
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).date().isoformat()

    package = json.loads(Path('package.json').read_text())
    lock = json.loads(Path('package-lock.json').read_text())
    changelog = Path('CHANGELOG.md').read_text()
    top = SECTION.search(changelog)
    problems = []
    if not top:
        problems.append('CHANGELOG.md has no "## Unreleased" section on top')
    elif top.group(1) != 'Unreleased':
        written = tuple(int(part) for part in top.group(1).split('.'))
        if written <= current:
            problems.append(f'CHANGELOG.md has no section for this PR: add "## Unreleased" above "## {top.group(1)}"')

    if args.write and not problems:
        package['version'] = version
        lock['version'] = version
        if '' in lock.get('packages', {}):
            lock['packages']['']['version'] = version
        Path('package.json').write_text(json.dumps(package, indent=2, ensure_ascii=False) + '\n')
        Path('package-lock.json').write_text(json.dumps(lock, indent=2, ensure_ascii=False) + '\n')
        heading = top.group(0) if top.group(1) == version else f'## {version} ({today})'
        Path('CHANGELOG.md').write_text(changelog[:top.start()] + heading + changelog[top.end():])
    elif not problems:
        if package.get('version') != version or lock.get('version') != version:
            problems.append(f'package.json and package-lock.json must say {version}')
        if top.group(1) != version:
            problems.append(f'the top CHANGELOG.md section must be "## {version} (<date>)"')

    print(version)
    for problem in problems:
        print(f'::error::{problem}', file=sys.stderr)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
