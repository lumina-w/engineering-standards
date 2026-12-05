# Preliminary migration plan per repository

Historical record of the phase 0 diagnostic (cut 2026-12-02). It describes the state at that date; it does not certify current compatibility or compliance.

Cut date: 2026-12-02, Bogotá time. This plan is an audit proposal, not an approval or a deployment instruction. Not every service, environment or version has been validated. The [matrix](dependency-matrix.md) and the [report](audit-report.md) contain the revisions and limits.

Six default branches advanced relative to part of the initial inventory. The recent SHAs and the new checks are recorded in the [report](audit-report.md#branch-and-test-update-2026-12-02). Confirm the revisions again before planning or executing a migration.

## Cross-cutting conditions

- Before each change: pin the remote SHA, identify environments and consumers, review direct and transitive dependencies, security status, recoverable backup and repository requirements.
- Validate reproducible installation, build, existing tests, contracts, accessibility where applicable and the flow in a test environment. Frontend tests with mocks do not replace real integrations.
- Keep changes independent per repository and record the previous version, evidence and decision. Do not promote the 20 repositories at the same time.
- Proposed rollback: revert the code change or go back to the previous verified image or deployment. Data changes require a specific plan; reverting code does not revert database migrations.
- The candidate versions in the report remain subject to compatibility and to the user's decision.

## Corporate and tooling

1. **dev-standards:** inventory consumers, hooks, commitlint and existing rules; define the future scope without breaking current functionality. Validate installation and hooks in representative repositories. Rollback: previous package version and previous configuration of each consumer. Verify the existing internal integration work before any change.
2. **agents:** inventory each workflow and consumer, permissions, required secrets and references. Test changes with test repositories before publishing a new version. Rollback: consumers pinned to a previous verified version. The visibility and documentation discrepancy requires clarification.
3. **.github:** review organization policies and documents, owners and protections; check how they apply to the products. Rollback: restore the previous revision of its files.
4. **wavival-coding-config:** identify personal hooks still in use and their relationship with `dev-standards`; validate on a copy of the profile, without changing the personal configuration during the audit. Rollback: restore the previous documented configuration.
5. **luminaw-os:** check the effective configuration and deployment, CI, backup and restore. Test the candidate Python and Django with PostgreSQL and complete dependencies; its current manifest excludes Django 6. Rollback: previous deployment and image; prepare data recovery before migrations.

## TerraCore

6. **terracore-back:** review the nine expected failures, five skips, warnings and vulnerable dependencies; complete tests of services, tasks, off-site copy and restore. Evaluate the mutable reference of the SSH action used by its CD. Confirm differences between revisions and environments. Rollback: previous image and a plan for PostgreSQL and file migrations and recovery.
7. **terracore-front:** review the critical advisory and the lockfile used by CI; test the candidate Node, accessibility, synchronization and integration with the backend. Its 2,915 tests and build are partial evidence. Rollback: previous image and compatibility with the deployed API.
8. **terracore-page:** investigate the advisories, the Node 22 restriction and the deployment process; repeat build and E2E with the chosen versions. Rollback: previous verified deployment at the provider.
9. **terracore-docs:** review the critical advisory `GHSA-ghv9-86vm-4v8m` of `cross-spawn` and the Node 22 restriction; check links, E2E, search and publishing. Rollback: previous documentation deployment.

## OKroot

10. **okroot-back:** with `CheckConstraint` adapted only in the copy and the default upload limit, Django 6 responded with an HTML 400 to the test image; with a raised limit, the specific test and the suite of 566 passed on SQLite. Validate the effective contract and the 14 Python advisories, migrations, Stripe, OAuth and recovery with test services. Rollback: previous compatible image and schema, with a recoverable copy.
11. **okroot-front:** the experimental adaptations allowed running 337 tests; with simulated IndexedDB and an additional handler, the eight synchronization tests passed, after discovering two failures caused by missing mocks. Evaluate TypeScript 6, critical advisories, real API and synchronization, and Android/iOS builds in authorized environments. Rollback: previous image and mobile artifacts compatible with the backend.
12. **okroot-page:** Astro 7 generated 26 pages after adapting fonts in a copy. Axe detected contrast, accessible name and scrollable region focus problems on the three routes reviewed. Review advisories and validate the fonts visually, content, accessibility and publishing. Rollback: previous deployment.
13. **okroot-docs:** inventory content, automation, documentation dependencies and relationship with the products; test links and publishing. Rollback: previous documentation revision or deployment.

## Mikairo

14. **mikairo-back:** at commit `7d10704bef99`, the candidate Django passed 411 tests with PostgreSQL and skipped two. Investigate the skips and validate Redis, test providers, CI, encrypted backups and restore. Do not assume that the PostgreSQL tests validate every integration. Rollback: image and tested data procedure.
15. **mikairo-front:** review advisories and complement unit and E2E tests with a real test backend, accessibility and mobile capabilities. Rollback: previous image or deployment and API compatibility.
16. **mikairo-page:** review advisories, validate external forms without sending real data, accessibility and deployment; preserve the product's visual identity. Rollback: previous deployment.
17. **mikairo-docs:** review the Node 22 restriction and advisories; the specific axe test passed 23 cases and skipped the mobile menu on desktop by design. Validate links, publishing and manual accessibility with the chosen combination. Rollback: previous documentation deployment.

## Lúmina W and Blog W

18. **luminaw-page:** address Astro and dependency advisories; validate the candidate Astro with the updated lockfile, contact, security tests and deployment. Do not use production services as a test. Rollback: previous deployment and function compatibility.
19. **luminaw-docs:** inventory corporate documentation, sync and references to standards; validate publishing and links. Preserve the identified local changes and verify their state again. Rollback: previous documentation revision.
20. **blog-w:** investigate the critical advisories of Next, Vitest and transitive dependencies; validate Next, Prisma and NextAuth with a temporary database and test providers. Study Supabase backups and recovery and the effect of migrations in the build. Rollback: previous deployment plus an explicit data and schema plan.

## Pending decisions and verifications

- Select the final versions and their exceptions based on the validated matrix.
- Confirm the availability of accounts, providers and test environments for integrations and mobile.
- Check on the platforms whether backups, restores, observability, protections and rollbacks are active and tested. The script paths do not demonstrate it.
- Establish the final order, owners and acceptance criteria after completing the missing evidence.
