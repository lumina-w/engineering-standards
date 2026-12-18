import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

const STORIES = [
  'atoms-button--playground',
  'atoms-button--primary',
  'atoms-button--secondary',
  'atoms-button--disabled',
];

for (const theme of ['light', 'dark'] as const) {
  test.describe(`WCAG 2.2 AA (${theme})`, () => {
    for (const storyId of STORIES) {
      test(`${storyId} has no accessibility violations`, async ({ page }) => {
        await page.goto(`/iframe.html?id=${storyId}&viewMode=story`);
        await page.locator('#storybook-root').waitFor({ state: 'visible' });
        // The catalog renders light; each story is still checked in both modes.
        await page.evaluate(
          (mode) => document.documentElement.setAttribute('data-theme', mode),
          theme,
        );
        const results = await new AxeBuilder({ page })
          .include('#storybook-root')
          .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
          .analyze();
        expect(results.violations).toEqual([]);
      });
    }
  });
}
