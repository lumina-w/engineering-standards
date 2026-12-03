# React design system template

Validated Phase 4 React, TypeScript, Tailwind v4, Vite library mode, Storybook, Vitest, Playwright + axe and Semantic Release template for `@lumina-w/<product>-ui` packages. Requires Node 24 LTS and `pnpm@11.10.0`.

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

The library emits tree-shakeable ESM modules, TypeScript declarations, framework-neutral CSS tokens (`./tokens.css`), Tailwind v4 theme variables (`./theme.css`) and precompiled styles (`./styles.css`) while keeping React external. Rename the package to `@lumina-w/<product>-ui`, set `"private": false`, add the `repository` field pointing at `lumina-w/<product>-ui` (GitHub Packages links the package through it) and replace the starter tokens with the product design tokens before publication.
