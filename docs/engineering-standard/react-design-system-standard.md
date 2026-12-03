# React Design System Standard (Phase 4)

**Status:** Proposed Phase 4 specification, pending owner approval. It details the `React design system` profile defined in the [Phase 1 standard](engineering-standard-phase-1-draft.md) and [profile matrix](engineering-standard-phase-1-profile-matrix.md). The template in `templates/react-design-system/` passed lint, typecheck, coverage, build, Storybook build, tarball and axe checks locally on Node 24.18.0 with pnpm 11.10.0. Publication through GitHub Packages and the shared `agents` workflows has not run on GitHub yet.

## 1. Purpose and scope

Each Lúmina W product with multiple web surfaces (application, landing, documentation) may maintain a dedicated private design-system package named `@lumina-w/<product>-ui` in repository `lumina-w/<product>-ui`.

The package owns visual tokens, base styles, icons, layout primitives and reusable UI components following Atomic Design. Product business rules, API contracts, routing, state persistence and copy translations remain in the consuming repositories.

## 2. Validated version matrix

Every repository using the `React design system` profile pins its runtime and toolchain within this validated matrix:

| Capability | Target version | Peer / engine range | Notes |
|---|---|---|---|
| Node.js runtime | `24` LTS (`24.18.0+`) | `>=24 <25` | Declared in `.nvmrc` and `package.json#engines` |
| Package manager | `pnpm@11.10.0` | `pnpm 11.x` | Single `pnpm-lock.yaml`, `--frozen-lockfile` in CI |
| React / React DOM | `19.3.1` (dev) | `^19.0.0` (peer) | Externalized in the library build |
| TypeScript | `6.0.3` | `^6.0.0` | Strict mode plus declaration emit (`tsconfig.build.json`) |
| Tailwind CSS | `4.3.5` | `^4.0.0` | CSS variable tokens in `./tokens.css`, `@theme` in `./theme.css` |
| Bundler | `vite@8.3.7` | build-only | Library mode (`es`), `preserveModules: true` |
| Component catalog | `storybook@10.6.6` | build-only | `@storybook/react-vite`, `addon-docs`, `addon-a11y`, `addon-themes` |
| Unit and SSR tests | `vitest@5.1.0` | dev-only | `@vitest/coverage-v8`, `@testing-library/react@16.3.3`, `jsdom@31.0.0` |
| Browser and a11y tests | `@playwright/test@1.63.0` | dev-only | Paired with `@axe-core/playwright@4.14.0` (WCAG 2.2 AA) |
| Linting and formatting | `eslint@10.14.0`, `prettier@3.9.10` | dev-only | `typescript-eslint@8.72.2`, `eslint-plugin-jsx-a11y@6.10.2` strict |
| Release automation | `semantic-release@26.0.1` | CI-only | Publishes immutable tags, GitHub releases and GitHub Packages |
| Dependency updates | Renovate | repository preset | Extends `configs/renovate/default.json` (`automerge: false` initially) |

## 3. Architecture and boundaries

1. **Atomic Design hierarchy:** `src/atoms/`, `src/molecules/`, `src/organisms/`, `src/templates/`, `src/styles/` and `src/lib/`. A layer only imports from layers below it (`atoms` -> `molecules` -> `organisms` -> `templates`).
2. **Zero business coupling:** Never import product OpenAPI schemas, IndexedDB/outbox modules, application routers (`react-router`, `next/navigation`), global state stores, environment singletons or `react-i18next`. Pass labels, accessible names and polymorphic link renderers through explicit props.
3. **SSR and hydration safety:** Components must render cleanly via `renderToStaticMarkup` in Node without reading `window`, `document` or `localStorage` during render. Browser APIs belong inside `useEffect` or event handlers.
4. **Tree-shakeable package exports:**
   - `.`: ESM module graph (`preserveModules: true`) and `.d.ts` declarations.
   - `./tokens.css`: framework-neutral CSS custom properties (light, dark, system preference and reduced-motion rules) consumable by React, Next.js and Astro without JavaScript.
   - `./theme.css`: Tailwind v4 `@theme` mapping and base layers for Tailwind v4 consumers.
   - `./styles.css`: precompiled stylesheet fallback when a consumer does not run Tailwind v4 over library sources.
   - Declare `"sideEffects": ["**/*.css"]` so bundlers preserve consumer bundle budgets.

## 4. Quality and accessibility gates

Every pull request to `main` must pass these blocking checks before merge or release:

- **Formatting and linting:** `pnpm run format:check` and `pnpm run lint` (`--max-warnings=0`, including strict `jsx-a11y` rules).
- **Type and declaration check:** `pnpm run typecheck` and `pnpm run build` (verifying emitted `.d.ts` files).
- **Unit, interaction and SSR coverage:** `pnpm run test:coverage` with minimum thresholds of **80% lines, 80% functions, 80% statements and 75% branches**, including `renderToStaticMarkup` SSR assertions.
- **Storybook build and WCAG 2.2 AA audit:** `pnpm run build-storybook` followed by `pnpm run test:a11y` (Playwright + `axe-core` in light and dark themes).
- **Package tarball verification:** `pnpm pack --dry-run` confirming only compiled `dist/` artifacts and metadata ship.
- **Security gates:** Gitleaks secret scan and blocking `pnpm audit --audit-level=high`.

## 5. Branch, release and registry model

- **Branch model:** Scoped branches (`<type>/<description>`) integrate into `main` via pull requests protected by required checks (`shared-ci-design-system.yml@v4`, `shared-commitlint.yml@v4`, `shared-pr-title.yml@v4`, `shared-gitleaks.yml@v4`, `shared-security-audit-node.yml@v4`).
- **Registry:** GitHub Packages (`https://npm.pkg.github.com`) under `@lumina-w`, `publishConfig.access = "restricted"`.
- **Release workflow:** `shared-release-design-system.yml@v4` runs on `main` with `semantic-release`, deriving `MAJOR.MINOR.PATCH` from Conventional Commits without pushing back to `main` (`@semantic-release/commit-analyzer`, `@semantic-release/release-notes-generator`, `@semantic-release/npm`, `@semantic-release/github`).
- **Consumer authentication:** Consumers configure `@lumina-w:registry=https://npm.pkg.github.com` in `.npmrc` and read credentials from `NPM_PACKAGES_TOKEN` in CI (`lumina-w/agents` workflows), BuildKit Docker secrets (`npm_token`) and hosting providers (such as Vercel environment variables). Never hardcode tokens in `.npmrc`, `Dockerfile` layers or repository files.
