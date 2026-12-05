# Repository and dependency inventory

Historical record of the phase 0 diagnostic (cut 2026-12-02). It describes the state at that date; it does not certify current compatibility or compliance.

Cut: 2026-12-01, Bogotá time. Source: available `origin` references and versioned files; check the remote SHA before implementing. Declared versions are included, not necessarily the ones installed in production. The absence of a file does not demonstrate the absence of an external service or control. Secret values are not read.

## dev-standards

- Responsibility: Standards, hooks and commitlint.
- Revision: `main` `2d5d848961dbb9136283874a4364a178a7bb2190` (queried on 2026-12-02).
- Root lockfiles: `package-lock.json`
- CI/CD: no `.github/workflows/` found in this revision.
- Test or E2E files identified by path/name: 0; the count does not demonstrate execution or coverage.
- Declared Node: `not declared`; package manager: `not declared`.
- Direct dependencies: `@commitlint/config-conventional ^21.2.3`.

## agents

- Responsibility: Agents and reusable automation.
- Revision: `origin/main` `d9313e7b9a1ceb1d4f14c0378374b9a1adeae681`.
- Root lockfiles: none of the types searched for.
- CI/CD: `automerge-dev.yml`, `delete-merged-branches.yml`, `dev-agent.yml`, `docs-sync.yml`, `repo-sync.yml`, `shared-cd-docker-publish.yml`, `shared-ci-astro.yml`, `shared-ci-django.yml`, `shared-ci-vite-react.yml`, `shared-claude-code-review.yml`, `shared-codeql.yml`, `shared-commitlint.yml`, `shared-gitleaks.yml`, `shared-lighthouse.yml`, `shared-pr-title.yml`, `shared-promote-dev-to-stg.yml`, `shared-release.yml`, `shared-security-audit-node.yml`, `shared-security-audit-python.yml`, `shared-validate-pr-base.yml`
- Test or E2E files identified by path/name: 0; the count does not demonstrate execution or coverage.

## wavival-coding-config

- Responsibility: Personal tooling configuration.
- Revision: `origin/main` `a2c51416cfcccee30d3127792d8c306f2f7d9462`.
- Root lockfiles: none of the types searched for.
- CI/CD: no `.github/workflows/` found in this revision.
- Test or E2E files identified by path/name: 0; the count does not demonstrate execution or coverage.

## terracore-back

- Responsibility: API, data and deployment.
- Revision: `origin/dev` `470c9490f1bfad547e0849e1dd937139691cedbe`.
- Root lockfiles: `package-lock.json`
- CI/CD: `automerge-dev.yml`, `cd-production.yml`, `cd-staging.yml`, `ci.yml`, `claude.yml`, `codeql.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `deploy-on-dispatch.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `security.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `backend/Dockerfile`, `backend/Dockerfile.nginx`, `backend/Dockerfile.prod`, `backend/docker-compose.ci.yml`, `backend/docker-compose.prod.yml`, `backend/docker-compose.stg.yml`, `backend/docker-compose.yml`.
- Test or E2E files identified by path/name: 149; the count does not demonstrate execution or coverage.
- Declared Node: `not declared`; package manager: `not declared`.
- Development dependencies: `@lumina-w/dev-standards github:lumina-w/dev-standards#v0.6.0`.
- `backend/requirements/base.txt`: `Django==6.0.8`, `djangorestframework==3.18.2`, `psycopg2-binary==2.9.13`, `python-decouple==3.8`, `djangorestframework-simplejwt==5.5.1`, `PyJWT==2.15.1`, `django-cors-headers==4.9.0`, `drf-spectacular==0.30.0`, `pytest==9.1.1`, `pytest-django==4.14.0`, `model-bakery==1.24.1`, `gunicorn==26.2.0`, `whitenoise==6.12.0`, `google-auth==2.59.1`, `google-auth-httplib2==0.4.4`, `google-auth-oauthlib==1.5.0`, `cryptography==50.0.2`, `Pillow==13.0.0`, `django-apscheduler==0.7.0`, `requests==2.34.2`, `celery==5.6.3`, `kombu==5.7.0`, `redis==8.1.0`, `django-celery-beat==2.9.0`, `django-celery-results==2.6.0`, `openpyxl==3.1.5`.

## terracore-front

- Responsibility: Frontend application.
- Revision: `origin/dev` `1013805f768b07d06ffcb194b83d632e9691ff6d`.
- Root lockfiles: `package-lock.json`, `pnpm-lock.yaml`
- CI/CD: `automerge-dev.yml`, `cd-production.yml`, `cd-staging.yml`, `ci.yml`, `claude.yml`, `codeql.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `security.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.nvmrc`, `Dockerfile`.
- Test or E2E files identified by path/name: 327; the count does not demonstrate execution or coverage.
- `.nvmrc`: `20`.
- Declared Node: `not declared`; package manager: `not declared`.
- Direct dependencies: `@react-oauth/google ^0.13.5`, `class-variance-authority ^0.7.1`, `clsx ^2.1.1`, `dexie ^4.4.6`, `dexie-react-hooks ^4.4.0`, `intro.js ^8.6.0`, `lucide-react ^1.50.0`, `react ^19.3.0`, `react-dom ^19.3.0`, `react-is ^19.3.0`, `react-router-dom ^7.18.4`, `read-excel-file ^9.3.10`, `recharts ^3.10.1`, `tailwind-merge ^3.7.0`.
- Development dependencies: `@eslint/js ^10.0.1`, `@tailwindcss/vite ^4.3.3`, `@testing-library/jest-dom ^7.0.1`, `@testing-library/react ^16.3.3`, `@testing-library/user-event ^14.6.7`, `@types/node ^26.6.4`, `@types/react ^19.3.0`, `@types/react-dom ^19.3.0`, `@vitejs/plugin-react ^6.1.1`, `@vitest/coverage-v8 ^5.0.3`, `eslint ^10.11.0`, `eslint-plugin-react-hooks ^7.1.1`, `eslint-plugin-react-refresh ^0.5.7`, `fflate ^0.8.3`, `globals ^17.13.0`, `jsdom ^29.1.1`, `prettier ^3.9.9`, `sharp ^0.35.5`, `tailwindcss ^4.2.4`, `tailwindcss-animate ^1.0.7`, `typescript ~6.0.2`, `typescript-eslint ^8.71.0`, `vite ^8.3.2`, `vite-plugin-pwa ^1.3.0`, `vitest ^5.0.1`.
- Declared scripts: `dev`, `build`, `lint`, `preview`, `test`, `test:watch`, `test:coverage`, `type-check`, `format`, `format:check`.

## terracore-page

- Responsibility: Landing.
- Revision: `origin/dev` `3091ba00f3567514afd1753dfd09b9be1733dfb5`.
- Root lockfiles: `pnpm-lock.yaml`
- CI/CD: `automerge-dev.yml`, `ci.yml`, `claude.yml`, `codeql.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `lighthouse.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.nvmrc`, `vercel.json`.
- Test or E2E files identified by path/name: 33; the count does not demonstrate execution or coverage.
- `.nvmrc`: `22`.
- Declared Node: `>=22 <23`; package manager: `pnpm@11.10.0`.
- Direct dependencies: `@astrojs/sitemap ^3.7.4`, `@iconify-json/lucide ^1.2.152`, `@iconify-json/simple-icons ^1.2.101`, `@vercel/analytics ^2.0.1`, `@vercel/speed-insights ^2.1.0`, `astro ^7.4.7`, `astro-icon ^1.2.0`, `sharp ^0.35.5`, `tailwindcss ^3.4.19`.
- Development dependencies: `@astrojs/check ^0.9.12`, `@playwright/test ^1.65.0`, `@types/node ^26.6.6`, `@typescript-eslint/eslint-plugin ^8.72.1`, `@typescript-eslint/parser ^8.72.1`, `@vitest/coverage-v8 ^5.1.0`, `autoprefixer ^10.6.2`, `eslint ^10.14.0`, `eslint-plugin-astro ^3.2.1`, `jsdom ^30.1.3`, `prettier ^3.9.10`, `prettier-plugin-astro ^0.14.1`, `prettier-plugin-tailwindcss ^0.8.1`, `serve ^14.2.7`, `typescript ^6.0.3`, `vitest ^5.1.0`.
- Declared scripts: `dev`, `build`, `preview`, `preview:e2e`, `astro`, `typecheck`, `format`, `format:check`, `lint`, `lint:fix`, `test`, `test:watch`, `test:coverage`, `test:e2e`, `test:e2e:ui`.

## terracore-docs

- Responsibility: Documentation.
- Revision: `origin/dev` `f81a13281d1d25f2936dd6b6954bb918f142d9cc`.
- Root lockfiles: `pnpm-lock.yaml`
- CI/CD: `automerge-dev.yml`, `ci.yml`, `codeql.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `docs-daily-sync.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.nvmrc`, `vercel.json`.
- Test or E2E files identified by path/name: 4; the count does not demonstrate execution or coverage.
- `.nvmrc`: `22`.
- Declared Node: `>=22 <23`; package manager: `pnpm@11.10.0`.
- Direct dependencies: `@astrojs/mdx ^8.0.2`, `@astrojs/sitemap ^3.7.4`, `@iconify-json/lucide ^1.2.132`, `@vercel/analytics ^2.0.1`, `@vercel/speed-insights ^2.0.0`, `astro ^7.1.6`, `astro-icon ^1.1.5`, `intro.js ^8.6.0`, `sharp ^0.35.3`.
- Development dependencies: `@astrojs/check ^0.9.10`, `@playwright/test ^1.63.0`, `@types/node ^26.6.1`, `@typescript-eslint/eslint-plugin ^8.70.0`, `@typescript-eslint/parser ^8.70.0`, `@vitest/coverage-v8 ^5.0.0`, `eslint ^10.10.0`, `eslint-plugin-astro ^3.2.1`, `prettier ^3.9.8`, `prettier-plugin-astro ^0.14.1`, `serve ^14.2.6`, `typescript ^6.0.3`, `vitest ^5.0.0`.
- Declared scripts: `dev`, `build`, `preview`, `preview:e2e`, `astro`, `typecheck`, `format`, `format:check`, `lint`, `lint:fix`, `test`, `test:e2e`, `test:coverage`.

## okroot-back

- Responsibility: API, data and deployment.
- Revision: `origin/dev` `3429fbd4eebdd56f01f8bebe192635b95d486d6e`.
- Root lockfiles: none of the types searched for.
- CI/CD: `automerge-dev.yml`, `cd-production.yml`, `ci.yml`, `claude-code-review.yml`, `claude.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `deploy-on-dispatch.yml`, `pr-title.yml`, `product-ci.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `Dockerfile.nginx`, `Dockerfile.prod`, `docker-compose.local.yml`, `docker-compose.prod.yml`, `railway.json`.
- Test or E2E files identified by path/name: 44; the count does not demonstrate execution or coverage.
- `requirements.txt`: include file or no direct packages.
- `requirements/base.txt`: `Django==5.1.*`, `djangorestframework==3.15.*`, `djangorestframework-simplejwt==5.3.*`, `google-auth==2.*`, `PyJWT[crypto]==2.*`, `drf-spectacular==0.29.*`, `drf-spectacular-sidecar==2026.4.*`, `django-cors-headers==4.4.*`, `django-environ==0.11.*`, `psycopg2-binary==2.9.*`, `Pillow==13.*`, `cloudinary==1.40.*`, `django-cloudinary-storage==0.3.*`, `anthropic==0.30.*`, `httpx<0.28`, `django-axes==7.*`, `stripe==15.*`, `requests==2.*`.

## okroot-front

- Responsibility: Web and mobile application.
- Revision: `origin/dev` `59823323f3cb6f051f4d011bda6112cb582ae375`.
- Root lockfiles: `pnpm-lock.yaml`
- CI/CD: `automerge-dev.yml`, `cd-production.yml`, `ci.yml`, `claude-code-review.yml`, `claude.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `pr-title.yml`, `product-ci.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `Dockerfile`.
- Test or E2E files identified by path/name: 68; the count does not demonstrate execution or coverage.
- Declared Node: `not declared`; package manager: `pnpm@9.12.0`.
- Direct dependencies: `@capacitor/android ^8.6.0`, `@capacitor/app ^8.1.2`, `@capacitor/core ^8.6.0`, `@capacitor/ios ^8.6.0`, `@capgo/capacitor-social-login ^8.7.11`, `@gsap/react ^2.1.2`, `@hookform/resolvers ^3.9.1`, `@radix-ui/react-dialog ^1.1.2`, `@radix-ui/react-dropdown-menu ^2.1.2`, `@radix-ui/react-label ^2.1.0`, `@radix-ui/react-slot ^1.1.0`, `@radix-ui/react-toast ^1.2.2`, `@tanstack/react-query ^5.59.0`, `capacitor-secure-storage-plugin ^0.14.2`, `class-variance-authority ^0.7.0`, `clsx ^2.1.1`, `dexie ^4.0.8`, `dexie-react-hooks ^1.1.7`, `gsap ^3.15.0`, `lucide-react ^0.453.0`, `react ^18.3.1`, `react-dom ^18.3.1`, `react-hook-form ^7.53.1`, `react-router-dom ^7.0.0`, `tailwind-merge ^2.5.4`, `tailwindcss-animate ^1.0.7`, `zod ^3.23.8`, `zustand ^5.0.0`.
- Development dependencies: `@capacitor/cli ^8.6.0`, `@tailwindcss/postcss ^4.0.0`, `@testing-library/jest-dom ^6.9.1`, `@testing-library/react ^16.3.2`, `@testing-library/user-event ^14.6.1`, `@types/node ^22.7.5`, `@types/react ^18.3.11`, `@types/react-dom ^18.3.0`, `@typescript-eslint/eslint-plugin ^8.8.1`, `@typescript-eslint/parser ^8.8.1`, `@vitejs/plugin-react ^4.3.2`, `@vitest/coverage-v8 ^2.1.9`, `autoprefixer ^10.4.20`, `eslint ^9.12.0`, `eslint-plugin-react-hooks ^5.0.0`, `eslint-plugin-react-refresh ^0.4.12`, `happy-dom ^20.9.0`, `msw ^2.14.6`, `postcss ^8.4.47`, `prettier ^3.3.3`, `tailwindcss ^4.0.0`, `typescript ^5.6.3`, `vite ^5.4.9`, `vite-plugin-pwa ^1.3.0`, `vitest ^2.1.9`.
- Declared scripts: `dev`, `build`, `preview`, `build:native`, `cap:sync`, `typecheck`, `lint`, `format`, `prerelease`, `test`, `test:watch`, `test:cov`.

## okroot-page

- Responsibility: Landing.
- Revision: `origin/dev` `3241486106f6893be25c38b833d67d85f6852db7`.
- Root lockfiles: `package-lock.json`
- CI/CD: `automerge-dev.yml`, `ci.yml`, `claude-code-review.yml`, `claude.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `pr-title.yml`, `product-ci.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `vercel.json`.
- Test or E2E files identified by path/name: 0; the count does not demonstrate execution or coverage.
- Declared Node: `>=22`; package manager: `not declared`.
- Direct dependencies: `@astrojs/sitemap ^3.7.4`, `@iconify-json/lucide ^1.2.135`, `astro-icon ^1.2.0`.
- Development dependencies: `@astrojs/check ^0.9.2`, `@tailwindcss/vite ^4.0.0`, `@types/node ^22.19.19`, `astro ^5.17.2`, `tailwindcss ^4.0.0`, `typescript ~5.6.3`.
- Declared scripts: `dev`, `build`, `preview`, `lint`.

## okroot-docs

- Responsibility: Documentation.
- Revision: `origin/dev` `78857599880c6a4847aab6f75f91ed5389722d55`.
- Root lockfiles: none of the types searched for.
- CI/CD: `automerge-dev.yml`, `ci.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `docs-daily-sync.yml`, `pr-title.yml`, `product-ci.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Test or E2E files identified by path/name: 0; the count does not demonstrate execution or coverage.

## mikairo-back

- Responsibility: API, data and deployment.
- Revision: `dev` `7d10704bef99843e9e71df727f6269c367d8871c` (queried on 2026-12-02).
- Root lockfiles: none of the types searched for.
- CI/CD: `automerge-dev.yml`, `cd-production.yml`, `cd-staging.yml`, `ci.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `deploy-front-vps.yml`, `deploy-on-dispatch.yml`, `deploy-vps.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.python-version`, `backend/Dockerfile`, `deploy/compose.yml`, `docker-compose.yml`.
- Test or E2E files identified by path/name: 39 in the previous commit `3c3f75ee`; the current commit added commercial tests and that count was not updated.
- `.python-version`: `3.12`.
- `backend/requirements/base.txt`: `Django==5.2.19`, `djangorestframework==3.18.3`, `django-allauth[socialaccount]==65.21.1`, `drf-spectacular==0.30.0`, `django-environ==0.14.0`, `django-anymail[brevo]==15.2`, `argon2-cffi==25.1.0`, `django-cors-headers==4.9.0`, `django-filter==26.2`, `cryptography==50.0.2`, `PyJWT==2.15.1`, `celery[redis]==5.7.0`, `django-celery-beat==2.9.0`, `psycopg[binary]==3.3.8`, `gunicorn==26.2.0`, `whitenoise==6.12.0`.

## mikairo-front

- Responsibility: Frontend application.
- Revision: `origin/dev` `da56be9db40f2995e112a4627a494f66fee3cb12`.
- Root lockfiles: `pnpm-lock.yaml`
- CI/CD: `automerge-dev.yml`, `cd-production.yml`, `cd-staging.yml`, `ci.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `kairo-frontend-ci.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.nvmrc`, `Dockerfile`.
- Test or E2E files identified by path/name: 45; the count does not demonstrate execution or coverage.
- `.nvmrc`: `22.23.4`.
- Declared Node: `>=22.12.0`; package manager: `pnpm@10.28.0`.
- Direct dependencies: `@fontsource/inter 5.3.0`, `@fontsource/jetbrains-mono 5.3.0`, `@fontsource/plus-jakarta-sans 5.3.0`, `@hookform/resolvers 7.0.5`, `@tanstack/query-async-storage-persister 5.107.1`, `@tanstack/react-query 5.107.1`, `@tanstack/react-query-persist-client 5.107.1`, `date-fns 4.4.0`, `date-fns-tz 3.2.0`, `dexie 4.4.7`, `dexie-react-hooks 4.4.0`, `i18next 27.0.1`, `i18next-resources-to-backend 1.2.4`, `lucide-react 1.70.0`, `openapi-fetch 0.17.0`, `react 19.3.1`, `react-dom 19.3.1`, `react-hook-form 7.91.0`, `react-i18next 18.0.1`, `react-router 7.18.5`, `recharts 3.10.1`, `workbox-window 7.4.1`, `zod 4.6.7`, `zustand 5.1.0`.
- Development dependencies: `@axe-core/playwright 4.14.0`, `@eslint/js 10.0.1`, `@playwright/test 1.63.0`, `@storybook/addon-a11y 10.6.6`, `@storybook/addon-docs 10.6.6`, `@storybook/addon-themes 10.6.6`, `@storybook/react-vite 10.6.6`, `@tailwindcss/vite 4.3.5`, `@testing-library/dom 10.4.2`, `@testing-library/jest-dom 7.0.1`, `@testing-library/react 16.3.3`, `@testing-library/user-event 14.6.8`, `@types/node 22.20.5`, `@types/react 19.3.0`, `@types/react-dom 19.3.0`, `@vitejs/plugin-react 6.3.0`, `@vitest/coverage-v8 5.1.0`, `axe-core 4.14.0`, `eslint 10.14.0`, `eslint-config-prettier 10.1.8`, `eslint-plugin-jsx-a11y 6.10.2`, `eslint-plugin-react-hooks 7.1.1`, `eslint-plugin-react-refresh 0.5.7`, `eslint-plugin-storybook 10.6.6`, `fake-indexeddb 6.2.8`, `globals 17.14.0`, `jsdom 31.0.0`, `msw 3.0.4`, `openapi-msw 2.1.1`, `openapi-typescript 7.13.0`, `prettier 3.9.10`, `prettier-plugin-tailwindcss 0.8.1`, `storybook 10.6.6`, `svgo 4.1.0`, `tailwindcss 4.3.5`, `typescript 5.9.3`, `typescript-eslint 8.72.2`, `vite 8.3.7`, `vite-plugin-pwa 2.0.0`, `vitest 5.1.0`, `workbox-build 7.4.1`, `yaml 2.9.1`.
- Declared scripts: `dev`, `build`, `preview`, `typecheck`, `lint`, `format`, `format:check`, `test`, `test:watch`, `test:coverage`, `test:e2e`, `api:sync`, `api:types`, `api:check`, `i18n:sync`, `size`, `storybook`, `build-storybook`, `audit`, `svg:components`.

## mikairo-page

- Responsibility: Landing.
- Revision: `origin/dev` `59f7ac07be7266e05686a9a148444421f125352e`.
- Root lockfiles: `pnpm-lock.yaml`
- CI/CD: `automerge-dev.yml`, `ci.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.nvmrc`, `vercel.json`.
- Test or E2E files identified by path/name: 11; the count does not demonstrate execution or coverage.
- `.nvmrc`: `22`.
- Declared Node: `>=22`; package manager: `pnpm@11.10.0`.
- Direct dependencies: `@astrojs/sitemap ^3.7.4`, `astro ^7.1.6`.
- Development dependencies: `@astrojs/check ^0.9.10`, `@playwright/test ^1.63.0`, `@types/node ^26.6.1`, `@typescript-eslint/eslint-plugin ^8.70.0`, `@typescript-eslint/parser ^8.70.0`, `@vitest/coverage-v8 ^5.1.0`, `eslint ^10.10.0`, `eslint-plugin-astro ^3.2.1`, `prettier ^3.9.8`, `prettier-plugin-astro ^0.14.1`, `serve ^14.2.6`, `typescript ^6.0.3`, `vitest ^5.0.0`.
- Declared scripts: `dev`, `build`, `preview`, `preview:e2e`, `astro`, `typecheck`, `format`, `format:check`, `lint`, `test`, `test:coverage`, `test:e2e`.

## mikairo-docs

- Responsibility: Documentation.
- Revision: `dev` `a6718e2d68ff8de2943c07394ab036da7a395dd2` (queried on 2026-12-02). Manifest and lockfile unchanged relative to `02e183073f68`.
- Root lockfiles: `pnpm-lock.yaml`
- CI/CD: `automerge-dev.yml`, `ci.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.nvmrc`, `vercel.json`.
- Test or E2E files identified by path/name: 6; the count does not demonstrate execution or coverage.
- `.nvmrc`: `22`.
- Declared Node: `>=22 <23`; package manager: `pnpm@11.10.0`.
- Direct dependencies: `@astrojs/mdx ^8.0.2`, `@astrojs/sitemap ^3.7.4`, `@fontsource/inter ^5.3.0`, `@fontsource/jetbrains-mono ^5.3.0`, `@fontsource/plus-jakarta-sans ^5.3.0`, `@iconify-json/lucide ^1.2.132`, `astro ^7.1.6`, `astro-icon ^1.1.5`, `sharp ^0.35.3`.
- Development dependencies: `@astrojs/check ^0.9.10`, `@axe-core/playwright 4.14.0`, `@playwright/test 1.63.0`, `@types/node ^26.6.1`, `@typescript-eslint/eslint-plugin ^8.70.0`, `@typescript-eslint/parser ^8.70.0`, `@vitest/coverage-v8 ^5.0.0`, `eslint ^10.10.0`, `eslint-plugin-astro ^3.2.1`, `prettier ^3.9.8`, `prettier-plugin-astro ^0.14.1`, `serve ^14.2.6`, `typescript ^6.0.3`, `vitest ^5.0.0`.
- Declared scripts: `dev`, `build`, `preview`, `preview:e2e`, `astro`, `typecheck`, `format`, `format:check`, `lint`, `lint:fix`, `test`, `test:coverage`, `test:e2e`.

## blog-w

- Responsibility: Blog and editorial application.
- Revision: `origin/dev` `75fa3472555a777d4c2abfcfcf2f0ff6d6c11866`.
- Root lockfiles: `package-lock.json`
- CI/CD: `automerge-dev.yml`, `ci.yml`, `claude-code-review.yml`, `claude.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `pr-title.yml`, `product-ci.yml`, `promote-dev-to-stg.yml`, `release.yml`, `validate-pr-base.yml`
- Test or E2E files identified by path/name: 28; the count does not demonstrate execution or coverage.
- Declared Node: `>=20`; package manager: `not declared`.
- Direct dependencies: `@getbrevo/brevo ^6.0.3`, `@next-auth/prisma-adapter ^1.0.7`, `@prisma/client ^6.3.0`, `@supabase/supabase-js ^2.48.0`, `@vercel/analytics ^1.6.1`, `bcryptjs ^3.0.3`, `next ^15.1.0`, `next-auth ^4.24.11`, `react ^19.0.0`, `react-dom ^19.0.0`, `react-markdown ^10.1.0`, `rehype-raw ^7.0.0`, `rehype-sanitize ^6.0.0`, `remark-gfm ^4.0.1`, `sharp ^0.35.5`.
- Development dependencies: `@eslint/eslintrc ^3.3.7`, `@tailwindcss/postcss ^4.0.0`, `@types/node ^22.10.0`, `@types/react ^19.0.0`, `@types/react-dom ^19.0.0`, `eslint ^9.17.0`, `eslint-config-next ^15.1.0`, `prisma ^6.3.0`, `tailwindcss ^4.0.0`, `typescript ^5.7.0`, `vitest ^3.2.7`.
- Declared scripts: `dev`, `build`, `vercel-build`, `start`, `lint`, `test`, `test:watch`, `postinstall`.

## luminaw-page

- Responsibility: Corporate site.
- Revision: `origin/dev` `98e17efe58a3878506ad886f55833da4cdd18fa8`.
- Root lockfiles: `package-lock.json`
- CI/CD: `automerge-dev.yml`, `ci.yml`, `claude-code-review.yml`, `claude.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `pr-title.yml`, `product-ci.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Runtime or deployment files: `.nvmrc`, `vercel.json`.
- Test or E2E files identified by path/name: 0; the count does not demonstrate execution or coverage.
- `.nvmrc`: `22`.
- Declared Node: `>=22.12.0`; package manager: `not declared`.
- Direct dependencies: `@astrojs/react ^5.0.3`, `@astrojs/sitemap ^3.7.2`, `@tailwindcss/vite ^4.2.2`, `@types/react ^19.2.14`, `@types/react-dom ^19.2.3`, `astro ^6.1.5`, `react ^19.2.5`, `react-dom ^19.2.5`, `tailwindcss ^4.2.2`.
- Development dependencies: `@typescript-eslint/parser ^8.58.1`, `eslint ^10.2.0`, `eslint-plugin-astro ^1.7.0`, `prettier ^3.8.2`, `prettier-plugin-astro ^0.14.1`, `prettier-plugin-tailwindcss ^0.7.2`.
- Declared scripts: `dev`, `build`, `preview`, `astro`, `format`, `format:check`.

## luminaw-docs

- Responsibility: Corporate documentation.
- Revision: `origin/main` `0b1d554635bb45376d4ddb0a0c47ee4020005d70`.
- Root lockfiles: none of the types searched for.
- CI/CD: `automerge-dev.yml`, `ci.yml`, `commit-lint.yml`, `delete-merged-branches.yml`, `docs-daily-sync.yml`, `pr-title.yml`, `promote-dev-to-stg.yml`, `validate-pr-base.yml`
- Test or E2E files identified by path/name: 0; the count does not demonstrate execution or coverage.

## .github

- Responsibility: organization profile and documentation.
- Remote revision: `main` `169971606d67aa6d8292e5f35c49c0bbce75db3a`.
- The tree contains only `README.md`. According to that file there is no profile, organization templates, community files or workflows in this repository. It is public; it must not host internal information.

## luminaw-os

- Responsibility: Lúmina W internal application.
- Tarball revision: `main` `5e7ceeb5b8bd31b7519eb693fe5777789f17b963`.
- Declared stack: Python 3.11, Django `>=5.1,<6.0`, gunicorn `>=23,<24`, psycopg 3 and WhiteNoise 6; Tailwind CSS 3 with `package-lock.json`.
- Evidence: four tests passed on SQLite with Python 3.14 and Django 6.0.10, a combination outside the declared range. It is not equivalent to validating PostgreSQL, infrastructure or production.

## Individual technical analysis: 2026-12-02 cut

The revisions of the default branches of the 20 repositories were queried on GitHub on December 2. This analysis covers structure, direct dependencies, technical surfaces and available evidence; the execution results are limited to the commit and the conditions indicated. It does not demonstrate the effective production state, complete security or the compatibility of every integration. The reference branches and commits are listed in each entry above.

### Corporate and tooling

- **.github:** the [`main` tree](https://github.com/lumina-w/.github/tree/169971606d67aa6d8292e5f35c49c0bbce75db3a) contains only a README. There is no code, manifests or workflows in that revision. Effective governance may exist in the organization or in each repository; it is not deduced from this tree.
- **agents:** centralizes [reusable workflows](https://github.com/lumina-w/agents/tree/d9313e7b9a1ceb1d4f14c0378374b9a1adeae681/.github/workflows) for CI, security, publishing, promotion and documentation synchronization. The consumer repositories control their triggers and references; changing a shared tag can affect multiple consumers. The README describes itself as private and documents an earlier target for `v4`; both statements need updating against what was queried, without assuming the visibility intent. Its workflows were not run in this review.
- **dev-standards:** the [0.7.2 package](https://github.com/lumina-w/dev-standards/blob/2d5d848961dbb9136283874a4364a178a7bb2190/package.json) distributes commitlint configuration, hooks, rules and installation tooling; the repository also includes integration contracts and documentation. Its published files are limited to the `files` field; the presence of other files in Git does not imply that they are distributed in the package. The relationship with consumers and hooks was not tested end to end; the previous lockfile belongs to another commit.
- **wavival-coding-config:** [contains](https://github.com/lumina-w/wavival-coding-config/tree/a2c51416cfcccee30d3127792d8c306f2f7d9462) personal Claude configuration, hooks, skills and restore and sync scripts. It declares no package or suite at the root. Its effects depend on the environment where it is installed; the scripts were not run and the personal configuration was not changed.
- **luminaw-os:** Django application with the `os_ui` module, templates and server configuration; it uses PostgreSQL and WhiteNoise in its declared dependencies. The [manifest](https://github.com/lumina-w/luminaw-os/blob/5e7ceeb5b8bd31b7519eb693fe5777789f17b963/requirements.txt) excludes Django 6. The four earlier tests used SQLite and a combination outside that range. PostgreSQL operation, integrations and recovery were not validated by those tests.

### TerraCore

- **terracore-back:** Django API organized into accounts, animals, crops, inventory, finance, billing, notifications, export and synchronization; it publishes [versioned routes and API documentation](https://github.com/lumina-w/terracore-back/blob/470c9490f1bfad547e0849e1dd937139691cedbe/backend/config/urls.py). It uses PostgreSQL and Celery/Redis processes according to the manifest and configuration. The candidate suite passed 3,283 tests, with five skips, nine expected failures and numerous warnings; external services and real recovery were not verified.
- **terracore-front:** React/Vite PWA split by business features, with Dexie for local data and an API client. The [features tree](https://github.com/lumina-w/terracore-front/tree/1013805f768b07d06ffcb194b83d632e9691ff6d/src/features) covers backend domains. With Node 26 it built and 2,915 tests passed; the coexistence of two lockfiles and a Node 20 `.nvmrc` requires verifying which combination each environment uses. The tests do not certify real synchronization with the deployed backend.
- **terracore-page:** Astro site with components, pages, assets and Vercel configuration. The [manifest](https://github.com/lumina-w/terracore-page/blob/3091ba00f3567514afd1753dfd09b9be1733dfb5/package.json) pins pnpm and declares Node 22, although it was built and tested with Node 26: 149 unit tests and 34 browser tests. This is evidence from that copy, not of its publishing or of every form and integration.
- **terracore-docs:** Astro documentation site with content, sync scripts and unit and browser tests. The [source tree](https://github.com/lumina-w/terracore-docs/tree/f81a13281d1d25f2936dd6b6954bb918f142d9cc/src) separates content, views and integrations. With Node 26, the build, 15 unit tests and eight browser tests passed; the project's declaration limits Node to 22 and the real operation of the synchronization remains to be confirmed.

### OKroot

- **okroot-back:** Django API by domains: users, scanner, recipes, diary, market, payments, synchronization and indicators; it integrates providers through declared dependencies. Its [manifest](https://github.com/lumina-w/okroot-back/blob/3429fbd4eebdd56f01f8bebe192635b95d486d6e/requirements/base.txt) pins Django 5.1 by patch range and does not pin all transitive dependencies. Django 6 does not start without adapting a model constraint; in the adapted copy one error remained in the large upload test. SimpleJWT 5.5.1 passed the user tests, not the full suite or the real providers.
- **okroot-front:** React/Vite application with authentication, nutrition, market and payments modules, local storage and [Android and iOS](https://github.com/lumina-w/okroot-front/tree/59823323f3cb6f051f4d011bda6112cb582ae375) projects. React 19 passed 337 tests after adapting assertions and test storage in a copy; the test that skipped IndexedDB was repeated with simulation and an additional handler, with eight synchronization tests passing. TypeScript 6 built after adapting the alias in the copy. Native builds were not run and the real browser, IndexedDB or API were not validated; the experimental modifications do not demonstrate full compatibility.
- **okroot-page:** Astro landing and a [capture function](https://github.com/lumina-w/okroot-page/blob/3241486106f6893be25c38b833d67d85f6852db7/api/lead.ts) that uses Supabase REST; the code distinguishes production from other environments. With a temporary fonts adaptation it built on Astro 7 and `astro check` finished without errors. The experimental lockfile changed, and the fonts, the real submission and the deployment were not verified visually.
- **okroot-docs:** documentation repository, with [documents and sync configuration](https://github.com/lumina-w/okroot-docs/tree/78857599880c6a4847aab6f75f91ed5389722d55); no application manifest or tests were identified at the root. Its technical value lies in keeping product decisions and context synchronized with the sources; the effective execution and accuracy of each synchronization were not checked.

### Mikairo

- **mikairo-back:** Django/DRF with accounts, habits, tracking, integrations, sessions, notifications and reports; PostgreSQL and Celery/Redis are part of the declared stack. The current commit added an [internal commercial API, authentication, migration and contract](https://github.com/lumina-w/mikairo-back/tree/7d10704bef99843e9e71df727f6269c367d8871c/backend/commercial), plus direct PyJWT. With Python 3.14, Django 6.0.10, DRF 3.18.3 and temporary PostgreSQL 16, the suite of the current commit finished with 411 tests passed and two skipped; `pip check` passed. The environment uses the candidate manifest, PyJWT 2.15.1 resolved and unpinned transitive dependencies. Real providers, Redis and deployment remain unverified.
- **mikairo-front:** React/Vite PWA with [modules](https://github.com/lumina-w/mikairo-front/tree/da56be9db40f2995e112a4627a494f66fee3cb12/src/features) for habits, calendar, sessions, import, settings and authentication; it uses an OpenAPI contract, local persistence and PWA. With Node 26 it built and 140 unit tests and 72 browser tests passed, with two skips. Playwright used mocks; it does not validate the real connection or native devices.
- **mikairo-page:** Astro landing with content, components and tests; its [manifest](https://github.com/lumina-w/mikairo-page/blob/59f7ac07be7266e05686a9a148444421f125352e/package.json) declares pnpm and a minimum of Node 22. With Node 26 it built and 21 unit tests and 23 browser tests passed. The external forms and the deployment were not checked with real services.
- **mikairo-docs:** combines technical documentation and an Astro site; it contains [architecture, contracts, decisions, privacy and security](https://github.com/lumina-w/mikairo-docs/tree/a6718e2d68ff8de2943c07394ab036da7a395dd2/docs). The current commit built on Node 24 and passed 24 unit tests and 36 browser tests, with one skipped; Node 24 is outside the declared range and mobile was emulated. The publishing and operational accuracy of every document were not verified.

### Lúmina W and Blog W

- **luminaw-page:** Astro site with a [contact function](https://github.com/lumina-w/luminaw-page/blob/98e17efe58a3878506ad886f55833da4cdd18fa8/api/contact.ts) that covers insertion into Supabase and Brevo email. It built with the original dependencies on Node 24 and 26, and also in an Astro 7 experiment without a pinned lockfile. The real providers, visual content and deployment were not validated; the dependency advisories require independent analysis.
- **luminaw-docs:** corporate documentation repository with [business, product, brand and sync files](https://github.com/lumina-w/luminaw-docs/tree/0b1d554635bb45376d4ddb0a0c47ee4020005d70). No application manifest or suite was identified at the root. The local copy had changes at the previous cut; this reading uses the remote commit and does not verify the accuracy or effective distribution of the documents.
- **blog-w:** Next.js application with Prisma, authentication, content and interaction models; the [schema](https://github.com/lumina-w/blog-w/blob/75fa3472555a777d4c2abfcfcf2f0ff6d6c11866/prisma/schema.prisma) includes users, posts, comments and sessions. `vercel-build` covers migrations and import in production, so a production build can also modify data. In a copy with temporary PostgreSQL, the build, 185 tests and 11 integration tests passed; real providers, dependency security and production recovery were not tested.
