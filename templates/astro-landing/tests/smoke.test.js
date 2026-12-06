import { expect, test } from 'vitest';
import { readFileSync } from 'node:fs';

test('the homepage contains a main landmark', () => {
  const page = readFileSync('src/pages/index.astro', 'utf8');
  expect(page).toContain('<main>');
});
