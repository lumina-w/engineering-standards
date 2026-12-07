# Documentation Standard

How Markdown documentation is written in every Lúmina W repository, this one
included. It covers the structure every Markdown file shares; the templates
for each kind of file build on it.

## Contents

<!-- toc -->
- [Table of contents](#table-of-contents)
- [Generating and checking it](#generating-and-checking-it)
- [Enforcement](#enforcement)
<!-- tocstop -->

## Table of contents

Every Markdown file tracked in a repository with two or more `##` sections
carries a table of contents:

- It is a `## Contents` section placed right after the introduction, before
  the first other `##` heading.
- It lists every `##` and `###` heading of the file, in order, `###` entries
  nested under their `##`, each one a link to the heading's anchor.
- It sits between the markers `<!-- toc -->` and `<!-- tocstop -->` and is
  generated, never written by hand. Editing a heading means regenerating it.

Exempt:

- `CHANGELOG.md`: its headings are versions, and the list would grow with
  every release without helping anyone find anything.
- A file with fewer than two `##` sections, such as a `CLAUDE.md` that only
  imports other files.

A verbatim copy of a file from another repository (`.agents/agent-standard.md`,
`.claude/shared-git-flow.md`) carries the table of its original, so the copy
stays byte for byte identical and still passes the check.

## Generating and checking it

`scripts/docs_toc.py` in this repository generates and checks the tables. It
needs Python 3 and nothing else.

```sh
# Write or refresh every table in the repository.
python3 <engineering-standards>/scripts/docs_toc.py --fix

# Check only; exits 1 when a table is missing or out of date.
python3 <engineering-standards>/scripts/docs_toc.py
```

`<engineering-standards>` is where the repository has this package:
`node_modules/@lumina-w/dev-standards` in a repository with a root
`package.json`, `.lumina/engineering-standards` in one installed with
`templates/devcontainer/install-standards.sh`.

The anchors follow GitHub's rules: lowercase, punctuation removed except `-`
and `_`, each space turned into `-`, and `-1`, `-2` appended to repeated
headings. Headings inside fenced code blocks are not headings.

## Enforcement

`shared-docs-check.yml` runs the check on every pull request and fails with
the list of files to fix. Each repository calls it from its PR checks and
makes the job required. This repository calls it from `ci.yml`.

A repository whose generated or vendored Markdown cannot follow the rule
passes the paths in the workflow's `exclude` input.
