# Engineering Standard

The owner approved the phase 1 policy baseline on 2026-12-02. Read the
[standard](engineering-standard-phase-1-draft.md), the [profile and compatibility matrix](engineering-standard-phase-1-profile-matrix.md),
and the [final review decisions](engineering-standard-phase-1-final-review.md)
together. The final review decisions resolve earlier text that describes
approved choices as pending. Historical observations in these documents do
not certify current compatibility or compliance.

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

The [Local Development Environment Standard](local-development-environments.md)
assigns stable `.localhost` hostnames and non-overlapping ports, records domain
ownership and hosting, and defines hosted app/API domains plus the proposed
routing and security baseline for staging and production.

Every backend serves its OpenAPI reference as the
[API Reference Standard](api-reference-standard.md) defines.
