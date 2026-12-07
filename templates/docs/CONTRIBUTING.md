# Contributing to <repo>

<!--
Template from lumina-w/engineering-standards templates/docs/CONTRIBUTING.md.
Write only what is specific to this repository; link the standards for the
rest. Delete this comment.
-->

## Contents

<!-- toc -->
- [Before you start](#before-you-start)
- [Setup](#setup)
- [Making a change](#making-a-change)
- [Checks a pull request needs](#checks-a-pull-request-needs)
- [Review](#review)
<!-- tocstop -->

## Before you start

Every contributor, person or AI agent, follows the
[agent standard](/.agents/agent-standard.md) and the
[git flow](/.claude/shared-git-flow.md) of this repository. They cover
branches, commits, pull requests, verification and merging; this file only
adds what is specific here.

## Setup

<What a new contributor needs beyond the README's Getting started: access to
a service, seed data, a local certificate.>

## Making a change

1. Branch from `<dev or main>` as the git flow says.
2. Make the change with its test, and update any doc it makes false.
3. Run the checks below, then open the pull request into `<dev or main>`.

The exact commands are in [`AGENTS.md`, Commands](/AGENTS.md#commands).

## Checks a pull request needs

| Check | What it verifies |
|---|---|
| `<job name>` | <Tests, lint, types, build> |
| `docs / toc` | Tables of contents are up to date |

## Review

<Who reviews what: code owners from `.github/CODEOWNERS`, areas that need a
second reviewer, anything that waits for the owner.>
