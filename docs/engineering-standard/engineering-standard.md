# Lúmina W Engineering Standard

- Status: Approved by the owner on 2026-12-02 as the phase 1 policy baseline;
  consolidated on 2026-12-05 from the phase 1 standard, profile matrix and
  final review decisions, with the parts that later standards replaced
  pointing to them.
- Scope: every Lúmina W repository. A requirement applies only where its
  capability exists: a repository without persistent data has no backup
  target, a content-only repository installs no site stack.

This is the general policy. The specific standards listed in
[Related standards](#related-standards) define their subjects in detail; where
they are more specific, they win.

The terms **must**, **should** and **may** express requirements,
recommendations and options.

## Contents

<!-- toc -->
- [1. Profiles](#1-profiles)
- [2. Technology targets](#2-technology-targets)
- [3. Architecture](#3-architecture)
- [4. Development](#4-development)
- [5. Testing and integration gates](#5-testing-and-integration-gates)
  - [Coverage](#coverage)
  - [Accessibility and browsers](#accessibility-and-browsers)
- [6. Security](#6-security)
- [7. Dependencies](#7-dependencies)
- [8. Releases and versions](#8-releases-and-versions)
- [9. Infrastructure and operations](#9-infrastructure-and-operations)
- [10. Documentation](#10-documentation)
- [11. Product lifecycle](#11-product-lifecycle)
- [12. Technology lifecycle](#12-technology-lifecycle)
- [13. Authority and exceptions](#13-authority-and-exceptions)
- [Related standards](#related-standards)
<!-- tocstop -->

## 1. Profiles

| Profile | Stack | Checks that apply |
|---|---|---|
| Landing | Astro, TypeScript, Tailwind where applicable; static rendering or a documented server runtime | Build, types, lint, accessibility, browsers; React hydration checks only when React components are used |
| Documentation site | Astro and its checks; a content-only repository validates content and links without a site stack | Build, accessibility, links |
| Web application | React (or Next.js, with server and client boundary checks), TypeScript, Tailwind where applicable | Components, unit, accessibility, build, browsers |
| Web design system | The [React Design System Standard](react-design-system-standard.md) | Compiled package, declarations, CSS, accessibility, consumers |
| Backend | Python and Django/DRF; another stack needs an explicit decision | API, authentication, contract, database and provider checks, each only when the feature exists |
| Mobile | The web profile plus Capacitor and the native toolchain | Native build, OS and real-device checks for supported targets |
| Infrastructure and internal tools | Chosen by the provider, runtime and responsibility at hand | Only what the tool actually does |

## 2. Technology targets

A target is the version new work uses and existing work migrates to; a
transitional version is allowed while its migration is planned. Each
repository pins the exact versions it runs, in `.nvmrc`, `.python-version` and
the `packageManager` field ([Container Dependencies
Standard](container-dependencies-standard.md)).

| Technology | Target | Transitional |
|---|---|---|
| Node | 24 LTS (22 and 26 LTS when the project and its host support them) | Node 20 is out of upstream support and must be migrated |
| Python | 3.14 | 3.12, 3.13 where dependencies require it |
| Django | 5.2 LTS (security support to April 2028) or 6.0 (to April 2027) | 5.1 is unsupported upstream and must be migrated |
| React and React DOM | 19 | 18 |
| Next.js | 16 | 15 (upstream support ends 2027-01-31) |
| Astro | 7 | 5, 6 |
| TypeScript | 6 | 5.9 |
| Tailwind | 4 | 3 |
| Package managers | `pnpm` for Node, `uv` for Python ([Container Dependencies Standard](container-dependencies-standard.md)) | Existing `npm` lockfiles until the repository adopts `pnpm` |

The minimum for a framework or tool is its documented minimum that is still
compatible with a supported runtime, plus its exact peer constraints, proven
by tests, not inferred from these targets. Databases, native SDKs and cloud
services use supported stable versions recorded per repository; there is no
universal minimum for them.

## 3. Architecture

- Separate business rules, interfaces, infrastructure and integration
  boundaries; document dependencies and ownership.
- Services communicate through versioned API and event contracts
  ([Versioning Standard](versioning-standard.md), [internal product
  integration](/docs/internal-product-integration/README.md)).
- Configuration is per environment and never embeds credentials
  ([Environment Standard](environment-standard.md)). Services do not share a
  database unless the decision is documented and approved.
- Significant decisions are ADRs with context, decision, alternatives,
  consequences and status; a change with operational impact documents its
  rollback.
- Reusable components stay independent of product business logic; their SSR
  safety, accessibility and public API are proven by tests.

## 4. Development

- Conventional Commits, branch naming and the `dev -> stg -> main` flow follow
  the [Git flow](/docs/claude-git-flow.md); agents also follow the [agent
  standard](/docs/agent-standard.md).
- Work happens in scoped branches and reaches integration branches only
  through pull requests, with protected branches and least-privilege access.
- Paths are written from a fixed root, never by climbing out of the current
  directory: code imports through the `@/` alias and Markdown links from the
  repository root, as the [Path Standard](path-standard.md) defines.
- Each repository applies its formatter, linter, type checker and error
  handling. A pull request states purpose, impact, verification and what it
  did not verify.
- Secrets are never committed. A change to an external contract or to
  persistent data states its compatibility and recovery.

## 5. Testing and integration gates

A required check that fails, is missing or is skipped is not a pass. A failed
build, test, type check, security gate or contract check blocks integration
or release until it is fixed or covered by an approved exception.

- **All code:** reproducible install, lint and type checks, unit tests, build,
  dependency and security checks. Documentation-only changes validate links
  and generated output where present.
- **Interfaces:** component behavior, keyboard access and accessible names,
  automated accessibility checks on relevant flows, browser checks, and
  visual regression where baselines exist.
- **APIs and backends:** contract, authorization and integration tests
  against isolated dependencies; migration tests when persistent schema or
  data changes.
- **Offline, mobile and external services:** offline and reconnection
  behavior, native builds on supported devices and provider integration.
  Mocks and emulators are named as such and do not prove real provider or
  device compatibility.
- **Packages:** compiled artifacts, types, styles and peer dependencies are
  tested in representative React, Next.js and Astro consumers before a stable
  release.

### Coverage

- At least 80% line coverage of new or changed code, and 90% for
  authentication, authorization, payments and critical logic, with
  failure-case tests. Applied incrementally to existing code.
- Coverage is measured on the executable changed lines against the pull
  request base, excluding generated code; each repository documents its tool
  and what it counts as critical logic. Where no reliable changed-code metric
  exists yet, the gap is recorded and the relevant tests are reviewed by
  hand. Line coverage does not prove functional correctness.

### Accessibility and browsers

- New or changed web experiences target WCAG 2.2 AA: keyboard access, labels,
  contrast, zoom and assistive technology. Automated checks are a gate but do
  not establish conformance; existing deviations are documented and fixed by
  risk.
- Supported web flows are validated on the current stable Chrome, Firefox,
  Safari and Edge on desktop, Safari on iOS and Chrome on Android. Playwright
  Chromium, Firefox and WebKit in CI approximate them; they do not replace
  branded browsers or physical devices. The browser versions and any device
  check that could not run are recorded.
- Native mobile keeps a product-specific Android and iOS version and device
  matrix before release, and tests changed native integrations on at least
  one supported physical device per operating system.

## 6. Security

- Least privilege everywhere; credentials are separate per environment and
  per automation, kept in a secret manager, and never appear in logs or
  documentation.
- Dependencies, code, committed secrets, images and deployed surfaces are
  scanned as the [Security Testing Standard](security-testing-standard.md)
  defines (SAST and DAST by repository type); a finding is
  assessed by exposure, exploitability and affected environment, not by the
  package's presence alone.
- Vulnerability targets, measured from identification and confirmed
  applicability:

  | Severity | Target |
  |---|---|
  | Critical | Contained within 24 hours, fixed within 7 days |
  | High | 30 days |
  | Medium | 90 days |
  | Low | 180 days |

  Each finding records owner, severity, remediation, interim controls and
  target date. When no fix exists, the mitigation, owner and review date are
  documented.
- Build and release supply chains use reviewed dependencies, scoped publishing
  credentials and actions pinned by version or commit.
- Authentication, authorization, data minimization and incident handling apply
  where relevant; each service has an incident procedure and tested recovery.

## 7. Dependencies

Lockfiles, the package managers, image builds, Renovate and its auto-merge
rules are defined by the [Container Dependencies
Standard](container-dependencies-standard.md). Direct dependencies are
reviewed for license and supply-chain risk; unnecessary production
dependencies are avoided; pre-releases and experimental versions need an
exception.

## 8. Releases and versions

Versions, changelogs, tags, pre-releases and rollbacks follow the [release
standard](/docs/release-standard.md) and the [Versioning
Standard](versioning-standard.md). Each deployable service documents a
rollback that is compatible with its database migrations; a previous
application version is not assumed to work with a newer schema.

## 9. Infrastructure and operations

- Each environment documents its purpose, owner, domain, certificate,
  provider, deployment route, configuration and access, without secret
  values ([Environment Standard](environment-standard.md)). Production is
  separate from development and staging.
- Infrastructure definitions and deployment procedures are versioned;
  artifacts are immutable and traceable; deployment identities have least
  privilege ([runner standard](/docs/runner-standard.md)).
- Each service defines monitoring, actionable alerts, log retention and
  incident contacts.
- Services with persistent data meet these recovery targets:

  | Target | Value |
  |---|---|
  | Recovery point objective (RPO) | 24 hours at most |
  | Recovery time objective (RTO) | 8 hours at most |
  | Backups | Daily, 30 days of retention as the initial baseline, encrypted and off-site |
  | Restoration test | Quarterly, in an isolated environment, with recorded evidence |

  A restoration test restores configuration and dependencies as well as data.
  A backup file or a script is not proof of recoverability.

## 10. Documentation

Corporate technical documentation is written in English. Each repository
documents its purpose, setup, supported runtime, commands, configuration names
without values, testing and release or deployment process. Architecture,
APIs, ADRs, operational procedures, changelogs and component behavior are
documented where relevant and kept in sync with the change that affects them.
Public user guides live in the product's `*-docs` repository. How Markdown
files are structured is in the
[Documentation Standard](documentation-standard.md).

## 11. Product lifecycle

Each applicable stage records its evidence and an accountable decision:
requirements, functional design, architecture, visual design, technical
planning, implementation, testing, security validation, release, deployment,
monitoring, maintenance, evolution and retirement. A stage can be marked not
applicable with a reason. Acceptance criteria and handoffs are defined before
the work proceeds; retirement covers data retention, access removal and
consumer communication.

## 12. Technology lifecycle

- Upstream support and security are reviewed quarterly and before every major
  migration. A version becomes obsolete when its vendor security support ends.
- Unsupported software is replaced on a risk-based plan, exposed security
  issues first, within the vulnerability targets.
- Every upgrade goes through a branch, reproducible dependencies, the
  applicable tests, deployment verification and a documented rollback,
  including data compatibility.

## 13. Authority and exceptions

- Changes to this policy, and exceptions to it, are approved by the owner.
- The owner, or someone the owner explicitly delegates, may approve a
  time-limited exception. It records the rule, the affected repositories, the
  reason, the risk, the compensating controls, an owner and an expiry or
  review date. An exception cannot approve itself.
- A rule that a repository does not meet yet is not an exception: it is an
  adoption gap, tracked in the adoption section of the standard that defines
  it.

## Related standards

- [Environment Standard](environment-standard.md) and its registry
  [`rules/environments.json`](/rules/environments.json)
- [Container Dependencies Standard](container-dependencies-standard.md)
- [Versioning Standard](versioning-standard.md) and the [release
  standard](/docs/release-standard.md)
- [API Reference Standard](api-reference-standard.md)
- [Path Standard](path-standard.md)
- [React Design System Standard](react-design-system-standard.md)
- [Internal product integration](/docs/internal-product-integration/README.md)
- [Runner standard](/docs/runner-standard.md)
- [Git flow](/docs/claude-git-flow.md) and [agent standard](/docs/agent-standard.md)
- [Workflow catalog](workflow-catalog.md)
