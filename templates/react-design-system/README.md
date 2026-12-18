# React design system template

Validated React, TypeScript, Tailwind v4, Vite library mode, Storybook, Vitest, Playwright + axe and Semantic Release template for `@lumina-w/<product>-ui` packages. Requires Node 24 LTS and `pnpm@11.10.0`.

```sh
pnpm install --frozen-lockfile
pnpm run format:check
pnpm run lint
pnpm run typecheck
pnpm run test:coverage
pnpm run build
pnpm run build-storybook
pnpm run test:a11y
```

The library emits tree-shakeable ESM modules, TypeScript declarations, framework-neutral CSS tokens (`./tokens.css`), Tailwind v4 theme variables (`./theme.css`), base page styles (`./base.css`) and precompiled styles (`./styles.css`, which includes the base styles) while keeping React external. Rename the package to `@lumina-w/<product>-ui`, set `"private": false`, add the `repository` field pointing at `lumina-w/<product>-ui` (npm trusted publishing and provenance check the package against it), register the repository and `release.yml` as a trusted publisher of the package on npmjs.com and replace the starter tokens with the product design tokens before publication.
