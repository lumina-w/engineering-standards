# Lúmina W Engineering Standard: Phase 1 Draft

**Status:** Approved as part of the phase 1 baseline by the owner on 2026-12-02, together with the [profile matrix](engineering-standard-phase-1-profile-matrix.md) and [final review decisions](engineering-standard-phase-1-final-review.md). Where this document labels decisions pending, the approved final review decisions take precedence. No migration or exception is approved by that acceptance. Existing repository rules continue to apply until explicitly replaced. Evidence is dated 2026-12-02 and refers to the revisions identified in the phase 0 audit report. The repository inventory, dependency matrix, and migration plan are supporting evidence; the report records six revisions newer than the inventory.

## Scope and application

Engineering Standards is the proposed normative source. Agents contains operational instructions and references to it. Product-specific architecture, visual identity, integrations and deployment remain independent. Apply a requirement only where its capability exists: a static site does not need a database test; a backend without a visual interface does not need visual regression testing. A repository may have several profiles. Existing controls and internal integration contracts must be preserved and reconciled before replacement.

The terms **must**, **should** and **may** below express proposed requirements, recommendations and options respectively, subject to approval. An exception records its scope, justification, risk, owner, compensating control and review date. A draft requirement does not constitute an approved exception or permission to modify a repository.

## 1. Technology stack

### Proposed profiles

- **Landing:** Astro, TypeScript and Tailwind where applicable; static rendering or an explicitly documented server runtime.
- **Documentation site:** Astro, TypeScript and Tailwind where applicable; content-only repositories do not need a site runtime.
- **Web application:** React or Next.js, TypeScript and Tailwind where applicable.
- **Web design system:** React, TypeScript, Tailwind, Atomic Design, Vite library mode, Storybook, Vitest, Playwright, Semantic Release, GitHub Packages, GitHub Actions and Renovate, as proposed in the roadmap. Detailed architecture and adoption belong to phase 4.
- **Backend:** Python and Django/DRF where appropriate to the existing service; alternative stacks require explicit selection. API, data and workers are covered only when present.
- **Mobile:** existing Capacitor integrations need a separately approved native toolchain and device support matrix.
- **Infrastructure and internal tools:** select tools according to the actual provider, runtime and operational responsibility; no universal provider is established here.

### Version decision record

For every selected runtime, framework, package manager and major tool, the final matrix must record recommended version, supported range, minimum version, support end date, compatibility evidence, review date, update rule and migration path. Prefer supported stable releases and an LTS runtime when applicable. Verify vendor support and peer requirements at selection time; the audit is historical evidence, not a current support or security attestation. Never infer universal compatibility from one successful build.

**Pending selection:** Node, Python, React, Next.js, Astro, TypeScript, Tailwind, Django, DRF, npm/pnpm, testing tools, mobile toolchains, databases and infrastructure versions. Phase 0 identified incompatible or unverified combinations, including OKroot's Django migration, multiple lockfiles in TerraCore Front, differing Node declarations and SSR/mobile coverage gaps. Resolve each supported combination against its consumers before approving it. React/Astro interoperability must be tested per package and consumer, including server rendering and hydration where used.

## 2. Architecture

- Separate business rules, interfaces, infrastructure and integration boundaries; document dependencies and ownership.
- Define versioned API and event contracts where services communicate. Preserve existing internal commercial contracts and ADRs until their impact has been assessed.
- Manage configuration by environment without embedding credentials. Avoid sharing databases across services unless explicitly documented and approved.
- Record significant architectural choices as ADRs with context, decision, alternatives, consequences and status. Document rollback or replacement for changes with operational impact.
- Keep reusable components independent of product business logic; a component's SSR safety, accessibility and public API require evidence, not assumptions based on its framework.

## 3. Development

- Retain existing Conventional Commits, commitlint, branch guards and pull request conventions until their current behavior and consumers are reconciled. The audit found consumers referencing `dev-standards` v0.6.0 while a newer package exists; versions and rollout need review.
- Work in scoped branches and integrate through pull requests. Protect production branches with applicable required checks and least-privilege access. Existing multi-branch flows are not replaced by the design-system `main` model without a repository-specific decision.
- Apply repository-appropriate formatting, linting, type checking and error handling. PRs describe purpose, impact, verification and operational implications; review ownership and required approvers remain to be decided.
- Use consistent, documented naming conventions. Never commit secrets; changes to external contracts or persistent data include compatibility and recovery considerations.

## 4. Testing and integration gates

The following gates are proposed for changes affecting the corresponding capability. Required check names and enforcement are defined per repository; a missing or skipped required check is not a pass.

- **All code:** reproducible installation, applicable lint and type checks, relevant unit tests, build and dependency/security checks. Documentation-only changes validate links and generated output where present.
- **Interfaces:** component behavior, keyboard and accessible names, automated accessibility checks on relevant flows, browser checks and visual regression where baselines exist. Automated checks do not certify accessibility; use manual assistive-technology checks for relevant changes.
- **APIs and backend:** contract, authorization and integration tests against isolated dependencies where applicable; database migration tests only when persistent schema or data behavior is affected.
- **Offline, mobile and external services:** verify relevant offline/reconnection behavior, supported native builds/devices and provider integration. Mocks and emulators must be identified and cannot establish real provider or device compatibility.
- **Packages:** test compiled artifacts, types, styles and peer dependencies in representative React, Next.js and Astro consumers before stable publication.

An applicable failed build, test, type check, security gate or contract check blocks integration or release until corrected or covered by an approved, time-bounded exception. Failed deployment verification blocks promotion. The browser/device matrix, accessibility standard and exception authority remain pending.

**Owner-accepted initial coverage targets:** at least 80% line coverage for new or changed code, and 90% for authentication, authorization, billing and critical logic, with failure-case tests. Apply incrementally to existing code. The mechanism for measuring changed-code coverage and the definition of critical logic must be documented per repository before enforcement; line coverage alone does not establish functional correctness.

## 5. Security

- Use least privilege and separate credentials by environment and automation. Store secrets in an appropriate secret manager; never include values in logs or documentation.
- Scan dependencies, code and committed secrets; assess exposure, exploitability, affected environment and remediation rather than treating package presence alone as exploitation.
- Record vulnerability owner, severity, remediation, interim controls and target date. Define escalation separately; no risk is accepted by this draft.
- **Owner-accepted initial vulnerability targets**, measured from identification and confirmation of applicability: critical containment within 24 hours and remediation within 7 days; high within 30 days; medium within 90 days; low within 180 days. If a fix is unavailable, document mitigation, owner and review date. Classification and an exception do not imply that exposure has been independently verified.
- Secure build and release supply chains with reviewed dependencies, controlled publishing credentials and versioned action references. Define verification and pinning policy after checking compatibility with existing shared workflows.
- Apply authentication, authorization, data minimization and incident handling where relevant. Maintain an incident procedure and test recovery mechanisms appropriate to the service.

## 6. Dependencies

- Declare the package manager and runtime for each project; commit one authoritative lockfile per dependency graph and install reproducibly in CI. For Python, use a reproducible resolved dependency set with an identified tool and update process; the tool is undecided.
- Record direct dependencies and review transitives, licenses and supply-chain risk. Avoid unnecessary production dependencies. Prereleases and experimental versions require a documented exception.
- Proposed Renovate policy: patch updates can merge automatically after all required checks; minor updates can do so only after defined compatibility conditions and checks; major updates require manual review. Security updates receive priority and do not bypass failing gates.
- Define grouped updates, review schedule, allowed ranges, exception handling, package registry permissions and the exact automerge authority before enabling automation.

## 7. Releases

- Use Conventional Commits and Semantic Versioning for versioned deliverables. Generate changelogs, tags and releases from reviewed commits; document breaking changes and affected consumers.
- Package publication follows successful required checks on the released revision, with scoped credentials and immutable version references. Prereleases use explicitly designated channels.
- Each deployable service documents a compatible rollback, including database migration constraints and recovery for irreversible changes. A previous application version is not automatically compatible with a newer schema.
- The exact release branch model, version bump mapping and exceptions for non-package repositories remain to be approved. Preserve existing release automation until a tested replacement is adopted.

## 8. Infrastructure and operations

- Document environment purpose, ownership, domain, certificate, provider, deployment route, configuration and access without recording secret values. Separate production from development and staging where they exist.
- Version infrastructure definitions and deployment procedures when practical; use immutable, traceable artifacts and least-privilege deployment identities.
- Define monitoring, actionable alerts, log retention and incident contacts per service. Establish backup scope, schedule, retention, encryption, restoration procedure, recovery point and recovery time targets where persistent data exists.
- Test restoration in an isolated environment and record the evidence. A backup file or a script is not proof of recoverability. DNS, container, database and rollback controls apply only to the relevant profile.
- **Owner-accepted initial recovery targets for services with data:** maximum recovery point objective of 24 hours, recovery time objective of 8 hours, daily backups and quarterly isolated restoration tests. Validate that schedules, retention, off-site storage, dependencies and staffing meet these objectives for each service; these targets do not establish current capability.
- Provider-specific settings, retention schedules and operational ownership remain pending verification.

## 9. Documentation

Corporate technical documentation is written in English. Each repository documents its purpose, setup, supported runtime, commands, configuration names without values, testing and release or deployment process where applicable. Document architecture, APIs, ADRs, operational procedures, changelogs and component behavior when relevant. Keep documentation synchronized with changes and identify owners. Existing product documentation language and migration are separate decisions.

## 10. Product lifecycle

Record evidence and an accountable decision for each applicable stage: requirements, functional design, architecture, visual design, technical planning, implementation, testing, security validation, release, deployment, monitoring, maintenance, evolution and retirement. A stage can be marked not applicable with justification. Define acceptance criteria and handoffs before work proceeds; retirement includes data retention, access removal and consumer communication where relevant.

## 11. Approval and adoption

Before this draft becomes normative, review its requirements alongside existing corporate rules, approve profile applicability, select the technology version matrix, establish security and testing thresholds, name the decision maker and define exception and review procedures. Validate compatibility against repository-specific evidence and document unresolved cases. Adoption occurs through later phases and repository-specific plans; this document does not authorize dependency changes, automated merges, deployments or modification of remote repositories.

**Review checklist:**

- [ ] Reconcile existing `dev-standards` rules and internal integration contracts.
- [ ] Approve profiles and applicability, including mobile and content-only documentation.
- [ ] Verify supported versions and publish the complete version and compatibility matrix.
- [ ] Define branch protection, PR review, release and automation authority.
- [ ] Define test, accessibility, security and vulnerability response thresholds.
- [ ] Define operational ownership, backup and recovery targets.
- [ ] Review exceptions and migration sequencing per repository.
- [ ] Approve and version the standard.
