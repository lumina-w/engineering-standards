# Path standard

Every Lúmina W repository, this one included, writes paths from a fixed root,
never by climbing out of the current directory. A path that starts with two
dots and a slash breaks as soon as a file moves, hides where it points, and
reads differently from every file. <!-- allow-parent-path -->

## Contents

<!-- toc -->
- [The rule](#the-rule)
- [The `@/` alias](#the--alias)
- [Exceptions](#exceptions)
- [Enforcement](#enforcement)
<!-- tocstop -->

## The rule

| Where | Write | Never |
|---|---|---|
| JavaScript, TypeScript, Astro, Vue, Svelte, MDX imports and re-exports | `@/lib/cn`, the alias of the project's `src/` | `../lib/cn`, `./button` <!-- allow-parent-path --> |
| CSS, SCSS and Less `@import` processed by the bundler | `@import '@/styles/tokens.css'` | `@import '../tokens.css'` <!-- allow-parent-path --> |
| Python imports | `from app.billing import invoice`, absolute from the package root | `from ..billing import invoice`, `from .models import X` <!-- allow-parent-path --> |
| Markdown links inside the repository | `[flow](/rules/flow.json)`, from the repository root | `[flow](../rules/flow.json)` <!-- allow-parent-path --> |
| Markdown links to another repository | the full `https://github.com/...` URL | a relative path that only works in one checkout |
| Shell scripts | a root computed once (`root=${here%/*}`, `$(git rev-parse --show-toplevel)`) | `"$here/../listener.sh"` <!-- allow-parent-path --> |
| Configuration that takes a path (Storybook `stories`, test fixtures) | a path from the package root (`join(process.cwd(), 'src/...')`, `readFileSync('src/...')`) | `'../src/**'` <!-- allow-parent-path --> |

Plain Node.js scripts with no bundler and no alias read files and modules
from the package root (`process.cwd()`), which is where `npm` and CI run them.

## The `@/` alias

Every JavaScript or TypeScript project maps `@/` to its `src/` directory:

- `tsconfig.json`: `"paths": { "@/*": ["./src/*"] }` under `compilerOptions`
  (Astro and Next.js resolve it from there).
- Vite and Vitest: `resolve.alias` `{ '@': <absolute path of src> }` in
  `vite.config.ts` (or `vitest.config.mts` where there is no Vite config).
- A library that emits declarations with `tsc` runs `tsc-alias` after it, so
  the published `.d.ts` files carry resolvable paths.

The starters in `templates/` are set up this way.

## Exceptions

A line that cannot be written otherwise carries the marker
`allow-parent-path` in a comment on that line, with the reason. Today there
are two:

- `setup.sh` builds relative symlink targets, which by nature climb out of
  the link's directory so the hooks work both in a container and on the
  host.
- A Storybook Docs page imports its own stories file by relative path
  (`./button.stories`): Storybook's indexer resolves the CSF file named in
  `of={}` without the bundler's aliases, and fails to start with `@/`.

Not covered: lockfiles and `CHANGELOG.md` (history, not paths), and generated
or vendored files a caller excludes.

## Enforcement

- **CI, any language:** `shared-no-parent-paths.yml` fails on a
  parent-relative path in any tracked text file, a relative import specifier
  in JavaScript-family and stylesheet files, and a relative Python import.
  Its `exclude` input takes an extended regular expression of extra paths to
  skip. Each finding is an annotation on its line and a row in the run
  summary.
- **Editor and lint, JavaScript and TypeScript:** `no-restricted-imports`
  with the pattern `^\.{1,2}/` in `configs/eslint/base.cjs` and in every
  starter's ESLint config.
- **Lint, Python:** ruff's `TID252` with
  `[tool.ruff.lint.flake8-tidy-imports] ban-relative-imports = "all"` in
  repositories that use ruff.
