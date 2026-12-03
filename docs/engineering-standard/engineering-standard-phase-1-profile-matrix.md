# Phase 1: profile and compatibility matrix

**Status:** Approved as part of the phase 1 baseline by the owner on 2026-12-02, with the limits and resolutions in the [final review decisions](engineering-standard-phase-1-final-review.md). A target is not a claim of current compatibility, an approved exception, or authorization to migrate. Observations come from the phase 0 audit report, which identifies revisions and limitations. Recheck the precise deployment runtime, dependencies and support dates before changes.

## Proposed targets and minimums

- **JavaScript runtime:** Node 24 LTS target. Node 22 and 26 LTS are candidates when the exact project and hosting platform support them; minimum for each project is its framework's documented engine minimum, subject to the corporate supported-LTS rule. Node 20 is out of upstream support. Select the latest supported security patch and pin the chosen release in CI and deployment.
- **Python:** 3.14 target; 3.12 and 3.13 are transitional supported candidates where dependencies permit. Minimum for a service is the intersection of supported Python releases and all its packages' requirements. Django 5.2 supports Python 3.14 beginning with 5.2.8; Django 6.0 supports Python 3.12–3.14.
- **Django:** 5.2 LTS target or 6.0 where appropriate; 6.1 requires service-specific dependency validation. Use a current supported patch. Django 5.1 is unsupported upstream. Django 6.0 security support ends April 2027; 5.2 LTS ends April 2028. These are support dates, not evidence of product safety.
- **React / React DOM:** target matching major 19; existing 18 is transitional pending migration. Package peer ranges must be established by actual consumer tests, not inferred from this target.
- **Astro:** target major 7; majors 5 and 6 are transitional. Exact minimum Node depends on the selected Astro release and its full dependency graph. **Next.js:** target 16; 15 is transitional and upstream security support is scheduled to end 2027-01-31.
- **TypeScript:** target 6, with 5.9 transitional if needed. **Tailwind:** target 4, with 3 transitional. Check the exact framework and plugin peer requirements before approving a specific combination.
- **Package managers:** pin the existing authoritative npm or pnpm version per project. New projects may use pnpm 11 if its Node and platform compatibility is verified. Python requires a reproducible full resolved dependency set; selection of the tool remains open.
- **Tools, databases, native platforms and cloud:** use supported stable versions compatible with the service and record exact minimums and ranges in the repository profile. The audit cannot establish a defensible universal minimum for these categories.

## Profile application

- **Astro landing:** Astro, TypeScript and Tailwind where applicable; build, type, lint, accessibility and browser checks. React integration and hydration checks apply only when React components are used. Databases are tested only if the landing actually integrates one.
- **Documentation site:** Astro and its applicable build and accessibility checks; content-only repositories validate content and links without installing a site stack.
- **React application:** React, TypeScript, Tailwind where applicable; component, unit, accessibility, build and relevant browser checks. Next.js is an alternative application profile and requires server/client boundary validation where applicable.
- **React design system:** React, TypeScript, Tailwind, Vite library mode, Storybook, Vitest, Playwright, Semantic Release, GitHub Packages, GitHub Actions and Renovate. Validate compiled package, type declarations, CSS and React/Next.js/Astro consumer compatibility. Validated tool versions and package architecture are specified in the [React Design System Standard](react-design-system-standard.md) and `templates/react-design-system/`.
- **Backend:** use the approved service-specific stack; apply API, authentication, contract, database and provider checks only when those features exist. Python/Django targets apply to Django services.
- **Mobile:** apply the web profile plus native build, OS and real-device checks for supported targets. Capacitor and native SDK minimums remain unverified.
- **Infrastructure and internal tools:** select profile-specific tools and checks based on actual responsibilities; do not impose unrelated framework or data-service requirements.

## Compatibility against audited repositories

- **TerraCore Front:** React 19 and TypeScript 6 observed; two lockfiles and Node 20 declaration need reconciliation. Node 26 build and tests passed in audit; deployment, actual runtime and Node 24 remain to verify.
- **TerraCore Page and Docs:** Astro 7, Node 22 declaration and pnpm observed. Tests on Node 26 do not prove Node 24 compatibility or override their `<23` engine declaration. Validate fonts, integrations and hosting for the final target.
- **TerraCore Backend:** Django 6.0.8 and Python 3.14 observed; isolated candidate tests passed with PostgreSQL. Verify the complete dependency graph, external integrations and deployed service before adopting a newer patch.
- **OKroot Front:** React 18, Vite 5 and Capacitor observed. React 19 passed an adapted unit suite, and IndexedDB was exercised with a simulated server; native builds, real providers and deployment remain open.
- **OKroot Backend:** Django 5.1 and DRF 3.15 observed. Django 6 required code changes in an experiment and a test remained failing; no target migration is validated. Assess 5.2 LTS and full security and data compatibility.
- **OKroot Page:** Astro 5 observed; an Astro 7 experimental build needed font configuration changes. Validate rendered fonts, forms, hosting and full tests before migration. **OKroot Docs:** content-only profile; no application manifest was found in the audited revision.
- **Mikairo Front:** React 19, TypeScript 5.9 and Vite 8 observed; Node 26 build and browser tests passed with mocks. Verify TypeScript 6, backend integration and deployment.
- **Mikairo Page and Docs:** Astro 7 and TypeScript 6 observed; tested runtime and declared Node ranges differ in some cases. Validate the exact engines, output and deployment.
- **Mikairo Backend:** a Python 3.14 / Django 6.0.10 candidate passed 607 tests with temporary PostgreSQL and Redis; third-party integrations and production were not tested. Django 6.1 has an observed dependency constraint requiring resolution.
- **Blog W:** Next.js 15 and React 19 observed. Build and integration tests passed against temporary PostgreSQL; assess Next.js 16, Prisma, providers, migrations and deployment before changing the target.
- **Lúmina W Page:** Astro 6 observed; an experimental Astro 7 build did not validate provider integration or deployment. **Lúmina W Docs:** content-only profile in the audit. **Lúmina W OS:** Django application with a declared range below 6; isolated SQLite tests do not prove PostgreSQL, integrations or production compatibility.
- **dev-standards and agents:** corporate governance and automation profiles. Preserve versioned rules, hooks, contracts and shared workflows; validate their consumers and exact checks before migration. **.github and wavival-coding-config:** organization profile and personal tooling respectively; do not impose unrelated product stacks.

## Review and migration rules

Review upstream support and security at least quarterly and before each major migration. Patch updates require applicable CI; minor automerge requires explicit compatibility rules; major updates require review. A version becomes obsolete when its vendor security support ends or the corporate support window is explicitly withdrawn; record the migration deadline and exception where needed. For each repository: record baseline and effective environment, resolve compatibility and security, test in isolation, migrate through a work branch and staged environments where present, verify deployment and retain a documented rollback including data compatibility.

The list does not prove all exact tool versions or combinations. Remaining decisions include tool-specific minimums, browser and device support, accessibility conformance target, exception authority and service-specific recovery retention. Do not label the entire matrix approved until those decisions are resolved and the final standard is reviewed.

Primary references: [Node release status](https://nodejs.org/en/about/previous-releases), [Python versions](https://devguide.python.org/versions/), [Django releases](https://www.djangoproject.com/download/), [Django/Python compatibility](https://docs.djangoproject.com/en/dev/faq/install/), [Next.js support](https://nextjs.org/support-policy), [pnpm compatibility](https://pnpm.io/installation/) and [Astro upgrade documentation](https://docs.astro.build/en/guides/upgrade-to/v6/).
