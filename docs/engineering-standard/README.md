# Engineering Standard

The [Lúmina W Engineering Standard](engineering-standard.md) is the general
policy, approved by the owner on 2026-12-02 and consolidated on 2026-12-05:
profiles, technology targets, testing gates and coverage, accessibility,
security and vulnerability targets, recovery targets, lifecycle, and who
approves exceptions. These standards define their subjects in detail:

- [Environment Standard](environment-standard.md): every environment
  (`local`, `dev`, `stg`, `prod`), roles, local hostnames
  (`{role}.{product}.localhost`) and ports, hosted domains, env files and
  Docker in every environment. Its values live only in the machine-readable
  registry [`rules/environments.json`](/rules/environments.json).
- [Container Dependencies Standard](container-dependencies-standard.md):
  every containerized application installs its dependencies once, at image
  build time, and CI tests inside that image.
- [Versioning Standard](versioning-standard.md): everything released or
  deployed is versioned; the mechanics are in the
  [release standard](/docs/release-standard.md).
- [API Reference Standard](api-reference-standard.md): every backend serves
  its OpenAPI reference.
- [Design System Documentation Standard](design-system-documentation-standard.md):
  the Guides and Foundations pages of every component library, their
  headings, tables, columns, wording and the checks that enforce them.
- [React Design System Standard](react-design-system-standard.md): the
  `@lumina-w/*-ui` libraries, their version matrix and publication.
- [Path Standard](path-standard.md): imports through the `@/` alias and
  links from the repository root, never a parent-relative path.
- [Documentation Standard](documentation-standard.md): the documentation
  files of each kind of repository and what goes in each, the license rule,
  the templates in `templates/docs/` and the generated table of contents.
- [Security Testing Standard](security-testing-standard.md): SAST and DAST
  by repository type, the manual permission review before a release, and how
  findings are handled.
- [Monorepo Standard](monorepo-standard.md) (pilot): one repository per
  product with a folder per component, each versioned and released on its
  own; how a product migrates into it. Its commands are in
  [Monorepo Commands](monorepo-commands.md).
- [Workflow catalog](workflow-catalog.md): the reusable workflows, with the
  status of each against these standards.

The [Git flow](/docs/claude-git-flow.md), the
[internal product integration standard](/docs/internal-product-integration/README.md),
the contracts, hooks and machine-readable rules keep their paths, and their
consumers keep working while the standards are adopted. Approving a policy
does not by itself migrate a product: each standard tracks its adoption.
