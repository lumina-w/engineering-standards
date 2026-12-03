const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { test } = require('node:test');
const config = require('../commitlint/index.js');

test('commitlint uses the published commit policy', () => {
  const policy = Object.fromEntries(
    readFileSync('rules/commit-format.env', 'utf8')
      .split('\n')
      .filter((line) => /^[A-Z_]+=/.test(line))
      .map((line) => line.split('=')),
  );
  assert.deepEqual(config.rules['type-enum'][2], policy.TYPES.split(','));
  assert.deepEqual(config.rules['scope-enum'][2], policy.SCOPES.split(','));
});

test('the shared ESLint configuration is loadable', () => {
  const config = require('../configs/eslint/base.cjs');
  assert.ok(Array.isArray(config));
  assert.equal(config[0].linterOptions.reportUnusedDisableDirectives, 'error');
});
