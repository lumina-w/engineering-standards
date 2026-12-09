# React Design System Standard

- Status: Approved by the owner on 2026-12-05 (shared workflows from this
  repository, Docker, Renovate auto-merge, major versions only in the matrix,
  `w-ui` and product libraries); amended on 2026-12-09 (libraries are
  main-only and published to the public npm registry with trusted
  publishing, no token).
- Scope: every UI library of the `lumina-w` organization, the role `ui` in
  [`rules/environments.json`](/rules/environments.json). The template is
  `templates/react-design-system/`.

## Contents

<!-- toc -->
- [1. Purpose and scope](#1-purpose-and-scope)
  - [Using the library in a product](#using-the-library-in-a-product)
- [2. Validated version matrix](#2-validated-version-matrix)
- [3. Architecture and boundaries](#3-architecture-and-boundaries)
- [4. Quality and accessibility gates](#4-quality-and-accessibility-gates)
- [5. Branch, release and registry model](#5-branch-release-and-registry-model)
- [6. Containers and local development](#6-containers-and-local-development)
- [7. Adoption](#7-adoption)
<!-- tocstop -->

## 1. Purpose and scope

Two kinds of library exist, and every Lúmina W interface is built from one of them:

- **`@lumina-w/w-ui`** (repository `lumina-w/w-ui`): the Lúmina W brand library, used by every Lúmina W-branded surface: `luminaw-page`, Blog W, Lúmina OS and wavival.dev.
- **`@lumina-w/<product>-ui`** (repository `lumina-w/<product>-ui`): the library of each commercial product with its own brand (Mi Kairo, TerraCore, OKroot), used by that product's application, page and documentation site.

The library is the source of truth. A consumer composes its screens from the library's tokens, icons and components and never builds a local look-alike of one; a missing component is added to the library first.

### Using the library in a product

These rules bind every person and every AI agent, in every repository that renders an interface: application (`*-front`), page (`*-page`, Blog W), docs site (`*-docs`) and backend templates and emails (`*-back`).

1. **Library only.** Every interface element comes from the product's library: its components, icons, tokens, base styles and layout primitives.
2. **No custom components in products.** A product repository never contains a local look-alike of a library component, a copied or forked library component, a new visual element with its own CSS, hard-coded colours, spacing, radii or fonts, or an override of the library's styles. Composing library components into screens, feature views and page layouts is the product's job and is allowed.
3. **Missing component: proposal, approval, library, then use.** When a needed component does not exist, an issue is opened in the library repository with the proposal (name, atomic level, props, variants, states, accessibility, where it will be used) and the owner approves or rejects it there. Once approved it is built in the library under section 3, released, and the product upgrades and uses it. It is never built in the product meanwhile, not even as a temporary copy.
4. **A product with no library yet** (today TerraCore and OKroot) keeps its existing components; a new reusable component there is proposed as the first piece of its `@lumina-w/<product>-ui`, under the same approval.

The package owns visual tokens, base styles, icons, layout primitives and reusable UI components following Atomic Design. Product business rules, API contracts, routing, state persistence and copy translations remain in the consuming repositories.

## 2. Validated version matrix

The matrix fixes major versions only. The exact versions live in the lockfile and the `packageManager` field, and Renovate moves them; a new major is a reviewed change to this table and to the template together.

| Capability | Major | Notes |
|---|---|---|
| Node.js runtime | `24` LTS | `.nvmrc` and `package.json#engines` (`>=24 <25`) |
| Package manager | `pnpm` 11 | Exact version in `packageManager`, enabled with Corepack; one `pnpm-lock.yaml`, `--frozen-lockfile` |
| React / React DOM | `19` | Peer `^19.0.0`, externalized in the library build |
| TypeScript | `6` | Strict mode plus declaration emit (`tsconfig.build.json`) |
| Tailwind CSS | `4` | CSS variable tokens in `./tokens.css`, `@theme` in `./theme.css` |
| Bundler | Vite `8` | Library mode (`es`), `preserveModules: true` |
| Component catalog | Storybook `10` | `@storybook/react-vite`, `addon-docs`, `addon-a11y`, `addon-themes` |
| Unit and SSR tests | Vitest `5` | `@vitest/coverage-v8`, Testing Library, `jsdom` |
| Browser and a11y tests | Playwright `1` | With `@axe-core/playwright` (WCAG 2.2 AA) |
| Linting and formatting | ESLint `10`, Prettier `3` | `typescript-eslint`, `eslint-plugin-jsx-a11y` strict |
| Release automation | semantic-release `26` | See section 5 |
| Dependency updates | Renovate | Extends `configs/renovate/default.json`: patch and minor merge themselves once CI passes, majors wait for review |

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
5. **Composition only:** a new component is built from the library's foundation tokens (colour, typography, spacing, radius, shadow, motion) and its existing atoms and, for an organism or template, its molecules. It never carries one-off styles: no hard-coded values, no CSS outside the tokens, no visual that does not come from a lower layer. A new atom uses foundation tokens only. When a component needs a value the foundations do not have, the token is proposed and added to the foundations first.

## 4. Quality and accessibility gates

Every pull request into `dev`, and every promotion into `stg` and `main`, must pass these blocking checks:

- **Formatting and linting:** `pnpm run format:check` and `pnpm run lint` (`--max-warnings=0`, including strict `jsx-a11y` rules).
- **Type and declaration check:** `pnpm run typecheck` and `pnpm run build` (verifying emitted `.d.ts` files).
- **Unit, interaction and SSR coverage:** `pnpm run test:coverage` with minimum thresholds of **80% lines, 80% functions, 80% statements and 75% branches**, including `renderToStaticMarkup` SSR assertions.
- **Storybook build and WCAG 2.2 AA audit:** `pnpm run build-storybook` followed by `pnpm run test:a11y` (Playwright + `axe-core` in light and dark themes).
- **Package tarball verification:** `pnpm pack --dry-run` confirming only compiled `dist/` artifacts and metadata ship.
- **Security gates:** Gitleaks secret scan and blocking `pnpm audit --audit-level=high`.

## 5. Branch, release and registry model

- **Branches:** every library is a main-only repository (`main_only_repos` in `.github/repo-sync.config.yml`, protected through `rules/main-only.json`). Work branches (`<type>/<description>`) start from `main` and merge into `main` through auto-merge once the required checks pass; there are no `dev` or `stg` branches.
- **Release:** semantic-release derives the version from the Conventional Commit titles, as the [release standard](/docs/release-standard.md) defines for libraries: every merge into `main` with a versionable change publishes `X.Y.Z` on `latest`. There are no pre-releases; a consumer tests a new version in its own `dev` and `stg` before promoting it. The semantic-release config is `"branches": ["main"]` with the plugins `@semantic-release/commit-analyzer`, `@semantic-release/release-notes-generator`, `@semantic-release/npm` and `@semantic-release/github`; nothing is pushed back to the branch.
- **Workflows:** the shared workflows of this repository, pinned to an exact release tag (`lumina-w/engineering-standards/.github/workflows/<file>@vX.Y.Z`): `shared-ci-design-system.yml` (with `test-image-target: dev`), `shared-docs-check.yml`, `shared-commitlint.yml`, `shared-pr-title.yml`, `shared-gitleaks.yml`, `shared-security-audit-node.yml` and `shared-release-design-system.yml`. The release builds the package in the `build` stage and runs semantic-release in the `dev` stage, so nothing is installed on the runner.
- **Registry:** the public npm registry (`https://registry.npmjs.org/`) under `@lumina-w`, `publishConfig.access = "public"`. Publication uses npm trusted publishing (OIDC from the repository's release workflow, with provenance): no npm token exists in the repository, its secrets or any workflow. Each package registers its repository and release workflow as its trusted publisher on npmjs.com.
- **Consumers:** install the packages from the public registry with no `.npmrc` entry, token or BuildKit secret for `@lumina-w`.

## 6. Containers and local development

A library follows the [Container Dependencies Standard](container-dependencies-standard.md) like every other repository:

- One Dockerfile with the `deps`, `dev`, `build` and `runtime` stages. Storybook and the tests run from `dev`; the package and its Storybook are built in `build` and published from that output, with semantic-release running in `dev` (which holds git); `runtime` serves the built Storybook as a static site.
- Locally, Storybook runs in Compose at `ui.<product>.localhost:<port>`, with the port of the library's `ui` entry in [`rules/environments.json`](/rules/environments.json) (`w-ui` is 6006).
- Each published version has its Storybook built from the same commit, attached to the release.

## 7. Adoption

A library adopts the 2026-12-09 amendment in one PR into `main`:

- `.releaserc.json` with `"branches": ["main"]` and `publishConfig` pointing at `https://registry.npmjs.org/` with `access: public`; no `.npmrc` entry for `@lumina-w`.
- `release.yml` calls `shared-release-design-system.yml` on `push` to `main`, granting `contents: write`, `issues: write`, `pull-requests: write` and `id-token: write` and passing `RELEASE_APP_PRIVATE_KEY` by name, instead of installing and publishing on the runner.
- The package registers the repository and `release.yml` as its trusted publisher on npmjs.com.

Known gap: the template has no Dockerfile yet, so a new library adds the four stages before its first release.
