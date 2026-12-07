# AGENTS.md: <repo-name>

Instructions for any AI coding agent working in this repository.

## Contents

<!-- toc -->
- [Mandatory standard](#mandatory-standard)
- [Project](#project)
- [Commands](#commands)
- [Architecture](#architecture)
- [Constraints](#constraints)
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

<One paragraph: what this repository is and which product it belongs to.>

## Commands

| Task | Command |
|---|---|
| Install | `<command>` |
| Test (full suite) | `<command>` |
| Typecheck | `<command>` |
| Lint | `<command>` |
| Build | `<command>` |
| Run locally | `<command>` |

## Architecture

<Main folders and what lives in each one.>

## Constraints

- Language of end-user-facing text: <language>.
- <Anything an agent must never do here, and why.>
