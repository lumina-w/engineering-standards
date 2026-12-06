const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');

// Run from the repository root (npm test, CI): the path standard allows no
// relative require, and plain Node has no @/ alias.
const fromRoot = (path) => join(process.cwd(), path);
const config = require(fromRoot('commitlint/index.js'));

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
  const config = require(fromRoot('configs/eslint/base.cjs'));
  assert.ok(Array.isArray(config));
  assert.equal(config[0].linterOptions.reportUnusedDisableDirectives, 'error');
});

test('the shared ESLint configuration forbids relative imports', () => {
  const config = require(fromRoot('configs/eslint/base.cjs'));
  const [, options] = config[1].rules['no-restricted-imports'];
  const regex = new RegExp(options.patterns[0].regex);
  assert.ok(regex.test(`${'..'}/lib/cn`));
  assert.ok(regex.test('./button'));
  assert.ok(!regex.test('@/lib/cn'));
  assert.ok(!regex.test('react'));
});
