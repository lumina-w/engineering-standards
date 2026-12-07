# AGENTS.md: <repo-name>

Instructions for any AI coding agent working in this repository. What goes in
each section is in the Documentation Standard of `lumina-w/engineering-standards`
(`docs/engineering-standard/documentation-standard.md`, "AGENTS.md").

## Contents

<!-- toc -->
- [Mandatory standard](#mandatory-standard)
- [Project](#project)
- [Commands](#commands)
- [Architecture map](#architecture-map)
- [Conventions](#conventions)
- [Testing](#testing)
- [Constraints](#constraints)
- [Related repositories](#related-repositories)
<!-- tocstop -->

## Mandatory standard

Before any change, read `.agents/agent-standard.md` and follow it. It is the
Lúmina W agent standard, a byte-for-byte copy of `docs/agent-standard.md` in
`lumina-w/engineering-standards`: branches, commits, verification, collision
checks, pull requests, merging limits and documentation. Never edit the copy
here; change the canonical file and recopy it. This file adds only what is
specific to this repository and wins over the standard where they overlap.

The git flow of this repo is in `.claude/shared-git-flow.md`.

## Project

<One paragraph: what this repository is, which product it belongs to and its
kind (backend, frontend, landing, docs, library or tooling).>

## Commands

Every command runs inside the devcontainer. This table is the only place they
are written; the README links here.

| Task | Command |
|---|---|
| Install | `<command>` |
| Test (full suite) | `<command>` |
| Typecheck | `<command>` |
| Lint | `<command>` |
| Format | `<command>` |
| Build | `<command>` |
| Run locally | `<command>` |
| Tables of contents | `python3 <engineering-standards>/scripts/docs_toc.py --fix` |

## Architecture map

| Folder | What lives there |
|---|---|
| `<src/>` | <...> |

Details in [docs/architecture.md](/docs/architecture.md).

## Conventions

<Only what is specific to this repository and differs from or adds to the
standards: naming, layering, where new code goes. Link the standards instead of
restating them.>

## Testing

<How the tests are organised, fixtures and factories, what needs a database or
another service, how to run a single test.>

## Constraints

- Language of end-user-facing text: <language>.
- <What an agent must never do here, and why.>

## Related repositories

| Repository | What crosses between them |
|---|---|
| `<product>-<component>` | <API, events, shared contract> |
