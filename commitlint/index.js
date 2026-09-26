// A squash merge appends " (#<number>)" to the PR title, and a squash of a
// squash appends it once more. The suffix is not counted toward the header
// length, so a PR title that fits in the limit still fits once merged.
// hooks/guard_commit_format.sh strips the same suffix before counting.
const fs = require('fs');
const path = require('path');

const PR_SUFFIX = /(?: \(#\d+\))+$/;

// Types, scopes and the header length come from rules/commit-format.env, the
// single source hooks/guard_commit_format.sh also reads. Parsed by hand
// instead of a dependency: it is only KEY=value lines, and layer 1 (the bash
// hook) must stay dependency-free, so the format is the plainest one that
// works unparsed in both places.
const RULES_FILE = path.join(__dirname, '..', 'rules', 'commit-format.env');
const rules = Object.fromEntries(
  fs
    .readFileSync(RULES_FILE, 'utf8')
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => line && !line.startsWith('#'))
    .map((line) => {
      const eq = line.indexOf('=');
      return [line.slice(0, eq), line.slice(eq + 1)];
    }),
);

const TYPES = rules.TYPES.split(',');
const SCOPES = rules.SCOPES.split(',');
const MAX_HEADER = Number(rules.MAX_HEADER);

module.exports = {
  extends: ['@commitlint/config-conventional'],
  plugins: [
    {
      rules: {
        'header-max-length-no-pr-suffix': (parsed, _when, value = MAX_HEADER) => {
          if (!parsed.header) {
            return [true];
          }
          const length = parsed.header.replace(PR_SUFFIX, '').length;
          return [
            length <= value,
            `header must not be longer than ${value} characters, not counting a trailing " (#<number>)", current length is ${length}`,
          ];
        },
      },
    },
  ],
  rules: {
    'type-enum': [2, 'always', TYPES],
    'scope-empty': [2, 'never'],
    'scope-enum': [2, 'always', SCOPES],
    // Replaced by header-max-length-no-pr-suffix, which counts the same
    // header without the squash suffix.
    'header-max-length': [0],
    'header-max-length-no-pr-suffix': [2, 'always', MAX_HEADER],
    'body-max-line-length': [0],
  },
};
