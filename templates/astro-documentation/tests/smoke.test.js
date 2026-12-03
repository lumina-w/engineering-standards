import { expect, test } from 'vitest';
import { readFileSync } from 'node:fs';

test('the homepage contains a main landmark', () => {
  const page = readFileSync(new URL('../src/pages/index.astro', import.meta.url), 'utf8');
  expect(page).toContain('<main>');
});
