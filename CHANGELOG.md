# Changelog

## 0.11.1 (unreleased)

- Runner standard: per-product build listeners (`gha-listener-<product>.service`), their configuration layout and the adoption state after the first private repos.
- `register-deploy-runner.sh` also treats a `.runner_migrated` file as an existing registration, as left by newer runner versions.
- Update the runner adoption state after the deploy runners moved to organization groups.

## 0.11.0 (unreleased)

- Add `docs/claude-instructions.md`, the canonical copy of the owner's global Claude Code instructions, read by the `lumina-w/agents` dev and QA agents before every run.
- Add the container dependencies standard (`docs/engineering-standard/container-dependencies-standard.md`): dependencies are installed once at image build from a lockfile, never at container start or per test run, and CI tests inside the built image with a layer cache.
- Add `runners/register-deploy-runner.sh`, which registers or migrates a product deploy runner on the VPS at the organization level.
- Add the runner standard (`docs/runner-standard.md`): organization-level runner groups per product, build and deploy runner rules, and the current adoption state.

## 0.10.0 (2026-12-04)

- Add the approved engineering policy baseline alongside the existing rules.
- Add opt-in TypeScript, ESLint, Prettier and Renovate configuration baselines.
- Add repository regression checks, a reusable npm CI workflow, and a gated GitHub release workflow.
- Add Astro landing, Astro documentation, React and Next.js starters, and the complete Phase 4 React design system template (`pnpm`, Storybook, Vitest coverage + SSR, Playwright + axe, Semantic Release and GitHub Packages configuration) with its normative specification.
- Add Django backend and Python internal tool starters and a provider-neutral infrastructure structure.
- Include corporate documentation and existing contracts in the package.
- Preserve existing package entry points and hooks.
- Internal commercial contract 1.1.0 (standard 1.3.0): optional `GET /profile` resource (capability `profile`) for each product's commercial profile.
- Internal product integration standard 1.3.1: the commercial model and ADR-014 moved to Lúmina OS's internal documentation; commercial and business documentation never lives in this public repository.
- Add the API reference standard: every backend serves a staff-only OpenAPI reference on its app domain in every environment. The Django backend template serves it with `drf-spectacular` (`/api/v1/schema/`, `/api/v1/docs/`, `/api/v1/redoc/`, self-hosted assets, `/internal/` routes excluded) and tests it.

Earlier versions are documented in the repository history and tags.
