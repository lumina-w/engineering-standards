# Shared configurations

These opt-in baselines preserve existing consumer configuration until each
repository validates adoption. They do not install tools or change any repo.
The private package remains available at its existing name and entry points.

- `typescript/base.json` contains options shared by TypeScript profiles.
  Extend it from the project configuration and select framework-specific
  compiler options, includes and output settings locally.
- `prettier/base.json` contains common formatting options. Extend it from a
  JavaScript configuration when plugins or local overrides are needed.
- `eslint/base.cjs` is a minimal ESLint flat-config baseline. Add the
  appropriate language and framework configurations in the consumer.
- `renovate/default.json` is a repository preset. Patch, minor, digest and pin
  updates merge themselves (GitHub auto-merge, merge commit) once the
  repository's required checks pass and the release is at least 3 days old;
  major updates and minor updates of `0.x` packages wait for review. A
  repository adopts it only after its target branch has required checks.
  Commits are `chore(deps)`, or `chore(ci)` for GitHub Actions. Use a
  versioned repository reference once a tag containing this preset exists.

These baselines do not assert compatibility with every existing product.
Test them against the actual tool and framework versions before adoption.
