# Documentation Standard

How documentation is written in every Lúmina W repository, this one included:
which files each repository has, what goes in each one, the table of contents
every Markdown file carries and the templates to start from.

## Contents

<!-- toc -->
- [Principles](#principles)
- [Required files by repository kind](#required-files-by-repository-kind)
- [README.md](#readmemd)
- [AGENTS.md](#agentsmd)
- [CLAUDE.md](#claudemd)
- [SECURITY.md](#securitymd)
- [LICENSE](#license)
- [CONTRIBUTING.md](#contributingmd)
- [CHANGELOG.md](#changelogmd)
- [The docs folder](#the-docs-folder)
- [Repository metadata](#repository-metadata)
- [Table of contents](#table-of-contents)
  - [Generating and checking it](#generating-and-checking-it)
- [Enforcement](#enforcement)
- [Adopting it in a repository](#adopting-it-in-a-repository)
<!-- tocstop -->

## Principles

- **One place per fact.** A command, a rule or a decision is written once, in
  the file that owns it, and every other file links to it. A second copy
  drifts and then lies.
- **Link, do not repeat.** The agent standard, the git flow and these
  standards are linked from a repository's files, never pasted into them
  (the verbatim copies listed in the [agent standard](/docs/agent-standard.md)
  are the exception and are never edited).
- **Write for the reader of each file.** `README.md` is for a person meeting
  the repository; `AGENTS.md` is for an agent about to change it;
  `CLAUDE.md` holds only what Claude Code needs beyond that.
- **Docs are part of the change.** A change that makes a sentence false fixes
  it in the same pull request.
- English, no em dash, links from the repository root
  ([Path Standard](path-standard.md)), times for people in Colombia time.

## Required files by repository kind

| File | Backend | Frontend | Landing | Docs | Library | Tooling |
|---|---|---|---|---|---|---|
| `README.md` | required | required | required | required | required | required |
| `AGENTS.md` | required | required | required | required | required | required |
| `CLAUDE.md` | required | required | required | required | required | required |
| `SECURITY.md` | required | required | required | required | required | required |
| `LICENSE` | required | required | required | required | required | required |
| `CONTRIBUTING.md` | required | required | required | required | required | required |
| `CHANGELOG.md` | required | required | required | required | required | required |
| `.env.example` | required | when it reads env vars | when it reads env vars | when it reads env vars | no | when it reads env vars |
| `docs/architecture.md` | required | required | no | no | required | when it has more than one component |
| `docs/adr/` | when a decision is made | when a decision is made | when a decision is made | when a decision is made | when a decision is made | when a decision is made |
| `docs/runbooks/` | required | when deployed with its own server | no | no | no | when it runs on a host |

Each repository's kind is in [`rules/repo-metadata.json`](/rules/repo-metadata.json).
Kinds: **Backend** (`*-back`), **Frontend** (`*-front`), **Landing**
(`*-page`, `blog-w`), **Docs** (`*-docs`, public user guides), **Library**
(`w-ui`, `mikairo-ui`), **Tooling** (`engineering-standards`, `agents`,
`wavival-coding-config`, `.github`).

## README.md

For a person who has never seen the repository. Template:
[`templates/docs/README.md`](/templates/docs/README.md). Sections, in this
order:

| Section | Content | Required for |
|---|---|---|
| Title and summary | `# <Product> <Component>`, then the one-sentence description, identical to the repository's GitHub description | all |
| Badges | CI status, latest release, license | all |
| Contents | Generated table of contents | all |
| Overview | What it is, who uses it, which product it belongs to, how it relates to the other repositories of the product | all |
| Environments | Table of `dev`, `stg` and `prod` URLs, linking the [Environment Standard](environment-standard.md) for the hostnames | Backend, Frontend, Landing, Docs |
| Stack | Language, framework and main libraries with their versions | all |
| Getting started | Prerequisites, opening the devcontainer, first run, a link to the commands in `AGENTS.md` | all |
| Configuration | Table of environment variables (name, purpose, required, example without real values), pointing to `.env.example` | when it reads env vars |
| Architecture | Two or three sentences and a link to `docs/architecture.md` | Backend, Frontend, Library |
| API | Where the API reference is served ([API Reference Standard](api-reference-standard.md)); never a public link to it | Backend |
| Usage | Install command and a minimal example | Library |
| Deployment | How a change reaches each environment, linking the release and git flow standards | Backend, Frontend, Landing, Docs |
| Documentation | Links to `docs/`, the product's user guides and its page in the collaborator docs | all |
| Contributing | One line linking `CONTRIBUTING.md` | all |
| Security | One line linking `SECURITY.md` | all |
| License | The license name and a link to `LICENSE` | all |

The commands live in `AGENTS.md` only; the README links there.

## AGENTS.md

For any AI agent about to change the repository, read through `CLAUDE.md` by
Claude Code and natively by the other agents. Template:
[`templates/agents/AGENTS.md`](/templates/agents/AGENTS.md). Sections:

| Section | Content |
|---|---|
| Mandatory standard | Fixed text: read `.agents/agent-standard.md` first; it and the git flow copy are never edited here |
| Project | One paragraph: what the repository is, its product and kind |
| Commands | Table with the exact commands: install, test (full suite), typecheck, lint, format, build, run locally, regenerate tables of contents; each one runs inside the container. The only place these commands are written |
| Architecture map | Each top-level folder and what lives in it |
| Conventions | Only what is specific to this repository and differs from or adds to the standards (naming, layering, where new code goes) |
| Testing | How the tests are organised, fixtures, what needs a database or a service |
| Constraints | What an agent must never do here, each with the reason |
| Related repositories | The other repositories of the product and what crosses between them |

## CLAUDE.md

Only what Claude Code needs and cannot get from `AGENTS.md`, and what would
cause real damage if missed. Template:
[`templates/agents/CLAUDE.md`](/templates/agents/CLAUDE.md).

- It imports `@AGENTS.md`, `@.agents/agent-standard.md` and, in a flow
  repository, `@.claude/shared-git-flow.md`. Those are the only imports: an
  import loads the whole file into every session, so anything else is a link
  that Claude reads when it needs it.
- **Critical** section: at most ten one- or two-line items about things that
  break production, lose data or leak secrets if missed, each with a link to
  where it is explained. Not a summary of the repository, not the commands,
  not a rule from the standards.
- **Claude Code** section, only when the repository has them: its MCP
  servers, skills and hooks, and what each is for.

## SECURITY.md

Every repository has its own. Template:
[`templates/docs/SECURITY.md`](/templates/docs/SECURITY.md).

- **Reporting**: through GitHub private vulnerability reporting
  (`https://github.com/lumina-w/<repo>/security/advisories/new`), never in a
  public issue, pull request or discussion. Private vulnerability reporting is
  enabled on every repository.
- **Scope**: what is in scope (the URLs and environments of this repository,
  the code on its default branch) and what is not (third-party services,
  social engineering, denial of service, scanner output without a working
  proof).
- **Supported versions**: the latest release for deployed repositories; the
  latest minor of each supported major for libraries and tooling.
- **Response**: acknowledgement within 3 business days and a first assessment
  within 10 business days, in Colombia time; fixes follow the vulnerability
  targets of the [Engineering Standard](engineering-standard.md).
- **Safe harbor**: good-faith research within the scope is not pursued.

## LICENSE

Everything is private to Lúmina W unless it is not exclusive to a Lúmina W
product.

| License | Applies to | Text |
|---|---|---|
| Proprietary, all rights reserved | Every product repository, current or future (today TerraCore, Okroot, Mi Kairo, Lúmina W's own sites and Lúmina OS), with its docs; every UI library, current or future (today `w-ui` and `mikairo-ui`); and anything that carries a product's or Lúmina W's brand | [`templates/docs/licenses/PROPRIETARY`](/templates/docs/licenses/PROPRIETARY) |
| MIT | Only `engineering-standards`, `agents` and `wavival-coding-config`: not exclusive to a product and meant to be reusable. A new repository is MIT only if the owner says so | [`templates/docs/licenses/MIT`](/templates/docs/licenses/MIT) |

The copyright holder is `Lúmina W` and the year is the repository's first
year. A public repository under the proprietary license can be read, not
reused. A repository that changes category changes its `LICENSE` in its own
pull request, approved by the owner.

## CONTRIBUTING.md

Only what a contributor needs for this repository. Template:
[`templates/docs/CONTRIBUTING.md`](/templates/docs/CONTRIBUTING.md). It links
the git flow, the agent standard and these standards instead of restating
them, and adds the repository's own setup, the checks a pull request needs
and who reviews what.

Every `CONTRIBUTING.md` carries the "Branches and commits" section of the
template unchanged: branch name format and types, commit format, commit types
and scopes. It is the one place a contributor reads them, and a test in this
repository keeps the template's tables identical to `rules/flow.json` and
`rules/commit-format.env`.

## CHANGELOG.md

Keep a Changelog shape, written by the release workflow from the pull
request titles, as the [release standard](/docs/release-standard.md#changelog)
says. A repository that still releases by hand writes the same
`## [X.Y.Z] - YYYY-MM-DD` sections. This repository keeps its own format with
`### Adoption`, `### Owner` and `### Build host` subsections, because
`propagate-release.yml` reads them.

## The docs folder

| Path | Content | Template |
|---|---|---|
| `docs/architecture.md` | Components, data flow, external services, where each concern lives, with a diagram when it helps | [`templates/docs/docs/architecture.md`](/templates/docs/docs/architecture.md) |
| `docs/adr/NNN-title.md` | One architecture decision record per decision, numbered from `001`, never rewritten: a later decision supersedes it | [`templates/docs/docs/adr/000-template.md`](/templates/docs/docs/adr/000-template.md) |
| `docs/runbooks/<task>.md` | One operational procedure per file: when to use it, exact commands, how to verify, how to roll back | [`templates/docs/docs/runbooks/template.md`](/templates/docs/docs/runbooks/template.md) |

Public user guides live in the product's `*-docs` repository. Internal
company documentation lives in `luminaw-os-back`.

## Repository metadata

The About box of every repository, set by `repo-sync.yml` from
[`rules/repo-metadata.json`](/rules/repo-metadata.json). It is never edited by
hand on GitHub: repo-sync puts it back.

| Field | Format | Example |
|---|---|---|
| Description | `<Product> <Component>: <summary>`, English, the component in Title Case, the summary one sentence of at most 100 characters ending in a period. The README's summary line repeats it | `TerraCore Backend: multi-tenant Django REST API for farm management in Colombia.` |
| Website | Required and must answer (HTTP 200). In order of preference: the repository's public output (app, landing, docs site, Storybook); its collaborator docs page under `https://docs.luminaw.co/`; until that page exists, the product's main public URL (a backend uses its app's URL). A URL a visitor cannot open (staff-only Swagger, private preview) is never used | `https://app.terracoreapp.co` |
| Topics | Lowercase kebab-case, generated in this order (see the table below) | `luminaw`, `terracore`, `backend`, `api`, `django`, `python`, `agtech` |
| Private vulnerability reporting | Always on, so `SECURITY.md` can point to it | |
| Custom properties | `product`, `kind`, `flow` (`dev-stg-main` or `main-only`), `lifecycle` (`active`, `maintenance`, `archived`) | `product=terracore`, `kind=backend` |

Topic order:

| # | Topic | Values |
|---|---|---|
| 1 | Organization | `luminaw` |
| 2 | Product | `luminaw`, `luminaw-os`, `terracore`, `okroot`, `mikairo` |
| 3 | Type | `backend`, `frontend`, `library`, `tooling` |
| 4 | Category | `api` (backend), `pwa` (frontend), `page` (landing), `docs` (docs site), `design-system` (library); tooling: `standards`, `ai-agents`, `config` |
| 5 | Stack | closed list `stack_topics` |
| 6 | Custom | up to four, repository specific (`agtech`, `habit-tracker`) |

- The list is sent to GitHub in this order, but GitHub displays topics in
  its own order (by popularity); the order cannot be forced on the page.
- A topic is never repeated: the `luminaw` product drops its duplicate.

Products: `luminaw` (Lúmina W), `os` (Lúmina W OS), `terracore` (TerraCore),
`okroot` (OKroot), `mikairo` (Mi Kairo). Kinds (type, category): `backend` (`backend`,
`api`), `frontend` (`frontend`, `pwa`), `landing` (`frontend`, `page`), `docs`
(`frontend`, `docs`), `library` (`library`, `design-system`), `tooling`
(`tooling`, per repository). A new repository gets its entry in the same pull
request that adds it to `.github/repo-sync.config.yml`; the tests fail
otherwise.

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

### Generating and checking it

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

- `shared-docs-check.yml` checks the tables of contents on every pull
  request and fails with the list of files to fix. Each repository calls it
  from its PR checks and makes the job required; this repository calls it
  from `ci.yml`. A repository whose generated or vendored Markdown cannot
  follow the rule passes the paths in the workflow's `exclude` input.
- The required files and README sections are checked in review today; the
  check moves into `shared-docs-check.yml` next, reading each repository's
  kind from `rules/repo-metadata.json`.
- `repo-sync.yml` applies the repository metadata and its daily dry run
  reports any repository that drifts from it.

## Adopting it in a repository

1. Copy each missing required file from `templates/docs/` and
   `templates/agents/`, fill every `<placeholder>` and delete the optional
   sections that do not apply.
2. Move content that is in the wrong file: commands into `AGENTS.md`, rules
   repeated from the standards out (replaced by a link), anything in
   `CLAUDE.md` that is neither critical nor Claude-specific into `AGENTS.md`
   or `docs/`.
3. Set `LICENSE` from the table above.
4. Run `docs_toc.py --fix`.
