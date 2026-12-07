#!/usr/bin/env python3
"""Check that a repository's Markdown matches its code and its product data.

Documentation standard (docs/engineering-standard/documentation-standard.md,
"Enforcement"). Checks every Markdown file tracked by git:

- links: every relative link points to a tracked file or folder, every
  `#anchor` to a heading of its target, and every external URL answers
  (404, 410, 401, connection and DNS errors fail; 403, 429 and 5xx warn,
  since many sites refuse automated clients);
- environment variables: every key of `.env.example` is documented in some
  Markdown file, and every variable listed in a Markdown table under an
  "Environment" or "Configuration" heading exists in `.env.example`;
- commands: every `npm run`, `pnpm`, `yarn` script and `make` target written
  in a Markdown file exists in a tracked `package.json` or `Makefile`;
- repository data (with --metadata and --repo): the files the repository's
  kind requires exist, and `README.md` opens with `# <Product> <Component>`
  and repeats the GitHub description;
- readability: a prose paragraph longer than 6 lines is reported as a warning
  (use a table or a list), never as an error.

Usage:
  python3 docs_check.py [--enforce] [--metadata FILE --repo NAME]
                        [--exclude REGEX] [--link-ignore REGEX] [--offline]

CHANGELOG.md is exempt: it records the past. Without --enforce every finding is a warning and the exit code is 0. With it,
errors exit 1. Findings are printed as GitHub Actions annotations. Standard
library only.
"""

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import PurePosixPath

EXEMPT = re.compile(r'(^|/)CHANGELOG\.md$')
FENCE = re.compile(r'^[ \t]{0,3}(`{3,}|~{3,})')
HEADING = re.compile(r'^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$')
INLINE_LINK = re.compile(r'!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)')
REFERENCE = re.compile(r'^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+"[^"]*")?\s*$')
HTML_LINK = re.compile(r'(?:href|src)="([^"]+)"')
BARE_URL = re.compile(r'(?<![(<"\w/])https?://[^\s<>()\[\]"\'`]+')
CODE_SPAN = re.compile(r'(`+)(.+?)\1')
ENV_KEY = re.compile(r'^\s*#?\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*=', re.M)
ENV_ROW = re.compile(r'^\|\s*`([A-Z][A-Z0-9_]*)`\s*\|')
SCRIPT_CALL = re.compile(r'\b(?:npm|pnpm|yarn)\s+run\s+([\w:.-]+)|\bpnpm\s+(?!run\b)([a-z][\w:.-]*)')
MAKE_CALL = re.compile(r'\bmake\s+([a-z][\w.-]*)')
MAKE_TARGET = re.compile(r'^([A-Za-z0-9][\w.-]*)\s*:(?!=)', re.M)
PNPM_BUILTINS = {
    'add', 'audit', 'bin', 'create', 'dedupe', 'deploy', 'dlx', 'env', 'exec', 'fetch', 'i', 'import',
    'init', 'install', 'licenses', 'link', 'list', 'ls', 'outdated', 'pack', 'patch', 'prune', 'publish',
    'rebuild', 'remove', 'rm', 'root', 'run', 'server', 'setup', 'store', 'test', 't', 'unlink', 'up',
    'update', 'why', 'version', 'config', 'cache', 'approve-builds', 'self-update',
}
MAKE_BUILTINS = {'install', 'all', 'clean', 'help'}
NOT_URLS = re.compile(r'^https?://(localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\]|[^/]*\.(example|test|local|internal)\b|example\.(com|org)\b)', re.I)
UNVERIFIABLE = re.compile(r'^https?://(github\.com|api\.github\.com|raw\.githubusercontent\.com)/lumina-w(/|$)', re.I)
REQUIRED = {
    'all': ['README.md', 'AGENTS.md', 'CLAUDE.md', 'SECURITY.md', 'LICENSE', 'CONTRIBUTING.md', 'CHANGELOG.md'],
    'backend': ['docs/architecture.md', 'docs/runbooks'],
    'frontend': ['docs/architecture.md'],
    'library': ['docs/architecture.md'],
}
PARAGRAPH_LINES = 6

findings = []


def report(level, path, line, message):
    findings.append((level, path, line, message))


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def tracked():
    out = run('git', '-c', 'core.quotepath=off', 'ls-files', '-s')
    return [line.split('\t', 1)[1] for line in out.splitlines() if not line.startswith('120000 ')]


def plain(text):
    """Heading text as GitHub renders it; code spans keep their `<...>` text."""
    parts = re.split(r'(`+[^`]*`+)', text)
    for i, part in enumerate(parts):
        if not part.startswith('`'):
            part = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', part)
            part = re.sub(r'<[^>]+>', '', part)
            parts[i] = part.replace('**', '').replace('__', '')
    return ''.join(parts)


def slug(text):
    text = plain(text).replace('`', '').strip().lower()
    text = re.sub(r'[^\w\- ]', '', text)
    return text.replace(' ', '-')


def split(lines):
    """(prose, code): lists of (line number, text), code fences separated out."""
    prose, code, fence = [], [], None
    for number, line in enumerate(lines, 1):
        match = FENCE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        (prose if fence is None else code).append((number, line))
    return prose, code


def anchors(lines):
    seen, result = {}, set()
    for _, line in split(lines)[0]:
        match = HEADING.match(line)
        if match:
            base = slug(match.group(2))
            count = seen.get(base, 0)
            seen[base] = count + 1
            result.add(base if count == 0 else f'{base}-{count}')
    result.update(re.findall(r'<a\s+(?:name|id)="([^"]+)"', '\n'.join(lines)))
    return result


def links(prose):
    for number, line in prose:
        stripped = CODE_SPAN.sub('', line)
        targets = INLINE_LINK.findall(stripped) + HTML_LINK.findall(stripped)
        match = REFERENCE.match(stripped)
        if match:
            targets.append(match.group(1))
        without_links = INLINE_LINK.sub('', stripped)
        targets += [url.rstrip('.,;:!?*_') for url in BARE_URL.findall(without_links)]
        for target in targets:
            yield number, target


def check_links(files, files_set, folders, texts, ignore, offline):
    external = {}
    anchor_cache = {}
    for path in files:
        base = PurePosixPath(path).parent
        for number, target in links(split(texts[path])[0]):
            if ignore and re.search(ignore, target):
                continue
            if re.match(r'^[a-z][a-z0-9+.-]*:', target, re.I):
                if target.lower().startswith(('http://', 'https://')) and not NOT_URLS.match(target):
                    external.setdefault(target, []).append((path, number))
                continue
            file_part, _, fragment = target.partition('#')
            file_part = urllib.request.url2pathname(file_part) if file_part else ''
            if file_part:
                resolved = os.path.normpath(file_part.lstrip('/') if file_part.startswith('/') else str(base / file_part))
                resolved = resolved.replace(os.sep, '/').rstrip('/')
                if resolved not in files_set and resolved not in folders:
                    report('error', path, number, f'broken link: {target} ({resolved} is not tracked)')
                    continue
            else:
                resolved = path
            if fragment and resolved.endswith('.md') and resolved in texts:
                if resolved not in anchor_cache:
                    anchor_cache[resolved] = anchors(texts[resolved])
                if fragment.lower() not in anchor_cache[resolved] and fragment not in anchor_cache[resolved]:
                    report('error', path, number, f'broken anchor: {target} (no heading #{fragment} in {resolved})')
    if offline:
        return
    checkable = {url: where for url, where in external.items() if not UNVERIFIABLE.match(url)}
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        for url, (level, reason) in zip(checkable, pool.map(probe, checkable)):
            if level:
                for path, number in checkable[url]:
                    report(level, path, number, f'{url}: {reason}')


def probe(url):
    """(level, reason) for a URL that does not answer properly, else (None, '')."""
    last = ''
    for method in ('HEAD', 'GET'):
        request = urllib.request.Request(url.split('#')[0], method=method,
                                         headers={'User-Agent': 'Mozilla/5.0 (docs-check)'})
        try:
            with urllib.request.urlopen(request, timeout=20):
                return None, ''
        except urllib.error.HTTPError as error:
            last = error.code
            if error.code in (405, 403, 400) and method == 'HEAD':
                continue
            if error.code in (404, 410):
                return 'error', f'HTTP {error.code}, the page does not exist'
            if error.code == 401:
                return 'error', 'HTTP 401, needs a sign-in: write staff-only URLs as code, not as a link'
            return 'warning', f'HTTP {error.code}'
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            reason = getattr(error, 'reason', error)
            return 'error', f'does not answer ({reason})'
    return 'warning', f'HTTP {last}'


def check_env(files_set, texts):
    if '.env.example' not in files_set:
        return
    with open('.env.example', encoding='utf-8') as handle:
        keys = set(ENV_KEY.findall(handle.read()))
    corpus = '\n'.join('\n'.join(lines) for lines in texts.values())
    for key in sorted(keys):
        if not re.search(rf'\b{re.escape(key)}\b', corpus):
            report('error', '.env.example', 1, f'{key} is not documented in any Markdown file')
    for path, lines in texts.items():
        section = ''
        for number, line in split(lines)[0]:
            match = HEADING.match(line)
            if match:
                section = match.group(2).lower()
                continue
            row = ENV_ROW.match(line)
            if row and ('environment' in section or 'configuration' in section) and row.group(1) not in keys:
                report('error', path, number, f'{row.group(1)} is documented but missing from .env.example')


def check_commands(files, texts):
    scripts, targets, has_package, has_make = set(), set(), False, False
    for path in files:
        name = PurePosixPath(path).name
        if name == 'package.json' and 'node_modules/' not in path:
            has_package = True
            try:
                with open(path, encoding='utf-8') as handle:
                    scripts.update((json.load(handle).get('scripts') or {}).keys())
            except (OSError, ValueError):
                pass
        elif name in ('Makefile', 'makefile') or name.endswith('.mk'):
            has_make = True
            with open(path, encoding='utf-8') as handle:
                targets.update(MAKE_TARGET.findall(handle.read()))
    for path, lines in texts.items():
        prose, code = split(lines)
        candidates = code + [(n, span[1]) for n, l in prose for span in CODE_SPAN.findall(l)]
        for number, line in candidates:
            if re.search(r'--filter|\s-C\s|--dir\b|--prefix\b|\bcd\s', line):
                continue
            if has_package:
                for run_name, pnpm_name in SCRIPT_CALL.findall(line):
                    name = run_name or pnpm_name
                    if pnpm_name and pnpm_name in PNPM_BUILTINS:
                        continue
                    if name not in scripts:
                        report('error', path, number, f'script "{name}" is not in any package.json')
            if has_make:
                for target in MAKE_CALL.findall(line):
                    if target not in targets and target not in MAKE_BUILTINS:
                        report('error', path, number, f'make target "{target}" does not exist')


def check_repository(files_set, folders, texts, metadata_path, repo):
    with open(metadata_path, encoding='utf-8') as handle:
        metadata = json.load(handle)
    meta = (metadata.get('repos') or {}).get(repo)
    if not meta:
        report('warning', 'README.md', 1, f'{repo} has no entry in rules/repo-metadata.json')
        return
    for required in REQUIRED['all'] + REQUIRED.get(meta['kind'], []):
        if required not in files_set and required not in folders:
            report('error', required, 1, f'required for a {meta["kind"]} repository and missing')
    readme = texts.get('README.md')
    if not readme:
        return
    product = metadata['products'][meta['product']]['name']
    title = f'# {product} {meta["component"]}'
    description = f'{product} {meta["component"]}: {meta["summary"]}'
    first = next((line for line in readme if line.strip()), '')
    if first.strip() != title:
        report('error', 'README.md', 1, f'README.md must open with "{title}"')
    if description not in ' '.join(readme):
        report('error', 'README.md', 1, f'README.md must repeat the GitHub description: "{description}"')


def check_readability(texts):
    for path, lines in texts.items():
        prose = split(lines)[0]
        block, start = 0, 0
        previous = None
        for number, line in prose + [(None, '')]:
            text = line.strip()
            is_prose = bool(text) and not re.match(r'^(#|[-*+]\s|\d+[.)]\s|\||>|<|!\[|\[[^\]]+\]:)', text)
            contiguous = previous is not None and number == previous + 1
            if is_prose and (block == 0 or contiguous):
                start = start if block else number
                block += 1
            else:
                if block > PARAGRAPH_LINES:
                    report('warning', path, start,
                           f'paragraph of {block} lines: split it into a list or a table')
                block = 1 if is_prose else 0
                start = number
            previous = number


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--enforce', action='store_true', help='errors fail the run')
    parser.add_argument('--metadata', default='', help='path of rules/repo-metadata.json')
    parser.add_argument('--repo', default='', help='repository name in the metadata')
    parser.add_argument('--exclude', default='', help='regular expression of Markdown paths to skip')
    parser.add_argument('--link-ignore', default='', help='regular expression of link targets to skip')
    parser.add_argument('--offline', action='store_true', help='skip the external URL check')
    args = parser.parse_args()

    files = tracked()
    files_set = set(files)
    folders = {str(parent) for path in files for parent in PurePosixPath(path).parents if str(parent) != '.'}
    markdown = [path for path in files if path.endswith('.md') and os.path.isfile(path)
                and not EXEMPT.search(path) and not (args.exclude and re.search(args.exclude, path))]
    texts = {}
    for path in markdown:
        with open(path, encoding='utf-8') as handle:
            texts[path] = handle.read().split('\n')

    check_links(markdown, files_set, folders, texts, args.link_ignore, args.offline)
    check_env(files_set, texts)
    check_commands(files, texts)
    if args.metadata and args.repo and os.path.isfile(args.metadata):
        check_repository(files_set, folders, texts, args.metadata, args.repo)
    check_readability(texts)

    errors = 0
    for level, path, line, message in sorted(findings, key=lambda f: (f[1], f[2])):
        if level == 'error' and args.enforce:
            errors += 1
            shown = 'error'
        else:
            shown = 'warning' if level == 'error' or level == 'warning' else level
        print(f'::{shown} file={path},line={line}::{message}')
    total = sum(1 for f in findings if f[0] == 'error')
    print(f'{len(markdown)} Markdown files checked: {total} errors, {len(findings) - total} warnings'
          + ('' if args.enforce else ' (not enforced: errors reported as warnings)'))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
