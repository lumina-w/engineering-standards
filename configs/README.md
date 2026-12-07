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
- `renovate/default.json` is the Renovate preset every repository extends
  through its `renovate.json` (template: `templates/renovate/renovate.json`).

  | Update | Branch | What happens |
  |---|---|---|
  | Patch, minor, digest, pin | `renovate/auto-*` | The repository's auto-merge workflow arms it as `lumina-w-automerge`; it merges when the required checks pass |
  | Minor of a `0.x` package | `renovate/*` | Waits for review |
  | Major | `renovate/*` | Waits for review |
  | `engineering-standards` package and this preset's tag | `renovate/auto-*` (one grouped PR) | Proposed as soon as released; majors wait for review. Its workflow refs are left to its `propagate-release.yml` |

  - Nothing is proposed until the release is 3 days old.
  - Commits are `chore(deps)`, or `chore(ci)` for GitHub Actions.
  - Renovate never merges by itself (`platformAutomerge: false`): its own
    identity is not in the branch push allowlists.

These baselines do not assert compatibility with every existing product.
Test them against the actual tool and framework versions before adoption.
