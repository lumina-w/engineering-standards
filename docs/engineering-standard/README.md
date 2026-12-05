# Engineering Standard

The owner approved the phase 1 policy baseline on 2026-12-02. Read the
[standard](engineering-standard-phase-1-draft.md), the [profile and compatibility matrix](engineering-standard-phase-1-profile-matrix.md),
and the [final review decisions](engineering-standard-phase-1-final-review.md)
together. The final review decisions resolve earlier text that describes
approved choices as pending. Historical observations in these documents do
not certify current compatibility or compliance.

The phase 0 diagnostic behind that baseline is kept as a historical record
in [phase-0/](phase-0/): the [audit report](phase-0/audit-report.md),
[repository inventory](phase-0/repository-inventory.md),
[dependency matrix](phase-0/dependency-matrix.md),
[migration plan](phase-0/migration-plan.md) and the installed and candidate
[dependency lists](phase-0/dependencies/) of the Django backends.

The existing [release standard](../release-standard.md),
[Git flow](../claude-git-flow.md), [internal product integration standard](../internal-product-integration/README.md),
contracts, hooks and machine-readable rules remain in their existing paths.
Their consumers must continue to work while the corporate platform evolves.
Approval of the policy does not itself migrate products or enable automation.

The corporate repository defines engineering policy. The separate agents
repository contains agent operations and currently hosts shared CI workflows.
Changes to those workflows and consumer integrations require independent
compatibility validation.

See the [workflow catalog](workflow-catalog.md) for existing and proposed
reusable workflows and their adoption limitations, and the
[React Design System Standard](react-design-system-standard.md) for the Phase 4
architecture, version matrix and package publication specification.

Every backend serves its OpenAPI reference as the
[API Reference Standard](api-reference-standard.md) defines.

Every containerized application installs its dependencies once, at image
build time, and CI tests inside that image, as the
[Container Dependencies Standard](container-dependencies-standard.md) defines.

Every environment (`local`, `dev`, `stg`, `prod`) is defined by the
[Environment Standard](environment-standard.md): roles, local hostnames
(`{role}.{product}.localhost`) and ports, hosted domains, env files and
Docker in every environment. Its values live only in the machine-readable
registry [`rules/environments.json`](../../rules/environments.json).
Everything released or deployed is versioned as the
[Versioning Standard](versioning-standard.md) defines.
