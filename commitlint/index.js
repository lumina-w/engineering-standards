// A squash merge appends " (#<number>)" to the PR title, and a squash of a
// squash appends it once more. The suffix is not counted toward the header
// length, so a PR title that fits in the limit still fits once merged.
// hooks/guard_commit_format.sh strips the same suffix before counting.
const PR_SUFFIX = /(?: \(#\d+\))+$/;
const MAX_HEADER = 72;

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
    'type-enum': [
      2,
      'always',
      ['feat', 'fix', 'docs', 'style', 'refactor', 'perf', 'test', 'build', 'ci', 'chore', 'revert'],
    ],
    'scope-empty': [2, 'never'],
    'scope-enum': [
      2,
      'always',
      [
        'api',
        'ui',
        'db',
        'auth',
        'ci',
        'deploy',
        'docs',
        'config',
        'tests',
        'security',
        'deps',
        'core',
        'seo',
        'a11y',
        'billing',
      ],
    ],
    // Replaced by header-max-length-no-pr-suffix, which counts the same
    // header without the squash suffix.
    'header-max-length': [0],
    'header-max-length-no-pr-suffix': [2, 'always', MAX_HEADER],
    'body-max-line-length': [0],
  },
};
