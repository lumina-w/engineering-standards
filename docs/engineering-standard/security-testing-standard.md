# Security Testing Standard

Approved by the owner on 2026-12-06. It defines the static (SAST) and dynamic
(DAST) security testing every Lúmina W repository runs, by repository type,
and what happens with a finding. Section 6 of the
[Engineering Standard](engineering-standard.md) sets the remediation targets;
this standard sets how findings are produced.

Every scan is a reusable workflow of this repository. A repository never
writes its own scanner job: it calls the shared workflow, pinned to a release
of engineering-standards, like every other shared workflow
([`docs/shared-workflows.md`](/docs/shared-workflows.md)).

## Contents

<!-- toc -->
- [1. Repository types](#1-repository-types)
- [2. SAST](#2-sast)
- [3. DAST](#3-dast)
- [4. Manual permission review](#4-manual-permission-review)
- [5. Findings](#5-findings)
- [6. Adoption](#6-adoption)
<!-- tocstop -->

## 1. Repository types

| Type | Examples | What it exposes |
|---|---|---|
| App | `*-back`, `*-front`, `luminaw-os-*` | An authenticated application or API |
| Page | `*-page`, `blog-w` | A public marketing site |
| Docs | `*-docs` | A public documentation site |
| Library or tooling | `w-ui`, `mikairo-ui`, `agents`, `engineering-standards` | No deployed surface |

## 2. SAST

| Check | Shared workflow | App | Page | Docs | Library | When | Blocking |
|---|---|---|---|---|---|---|---|
| Secret scan | `shared-gitleaks.yml` | yes | yes | yes | yes | Every PR and push | Yes |
| Code analysis | `shared-codeql.yml` (one job per language) | yes | yes | no | yes | Every PR into `dev` (or `main` in a main-only repo) and weekly | No; findings go to Code scanning |
| Python dependencies and code | `shared-security-audit-python.yml` (`pip-audit`, `bandit`) | Python apps | no | no | Python | Every PR and weekly | `pip-audit` yes, `bandit` no |
| Node dependencies | `shared-security-audit-node.yml` | Node apps | yes | yes | Node | Every PR and weekly | No |
| Container image | `shared-cd-docker-publish.yml` (Trivy) | Apps with an image | Pages with an image | Docs with an image | no | Every image build | Yes, fixable `CRITICAL` and `HIGH` |

The weekly run catches advisories published after the code merged. The
caller schedules it on Mondays at 06:00 UTC.

## 3. DAST

All DAST runs through `shared-dast-zap.yml` (OWASP ZAP). An app's scan runs
signed in as the environment's test account; a page or docs site, which has
no login, scans unauthenticated.

| Type | Passive (`mode: baseline`) | Active (`mode: full`) |
|---|---|---|
| App | After every deploy to staging, against staging | Weekly, against staging only |
| Page, Docs | After every deploy and weekly, against the published site | Not applicable: a static site has no inputs. Forms post to an app's API, which that app's active scan covers |
| Library or tooling | Not applicable | Not applicable |

- **Passive** sends ordinary requests and reports what the responses show:
  missing security headers (CSP, HSTS, frame options), cookies without
  `Secure` or `HttpOnly`, exposed files (`.env`, `.git`, source maps), mixed
  content. It is safe against production.
- **Active** sends attack payloads (injection, cross-site scripting, path
  traversal) and can write data. It never runs against production: the
  workflow refuses `mode: full` unless the caller sets
  `non-production: true`, and the target must be a staging hostname.
- **An app without a staging environment** runs only the passive scan,
  against production, until it has staging. The gap is listed in the
  adoption table of that repository.
- **Signed in.** An anonymous scan only reaches the login page of an app,
  so an app's scan signs in first:
  - Each scanned app environment has a test account: a non-admin user with
    seeded data in its own tenant, created by the app's seed, never a real
    person's account.
  - Its credentials are the environment secrets `DAST_AUTH_USERNAME` and
    `DAST_AUTH_PASSWORD`, which the caller passes with `auth-login-url`.
  - The workflow hands the session (a bearer token or a session cookie) to
    ZAP for every request to the target's host and never requests the
    sign-out URL.
  - An active scan signed in can change that account's data, one more reason
    it runs against staging only.
  - An app without a test account yet scans unauthenticated, and the gap is
    listed in its adoption table.
- **Cloudflare.** Rate limits and Bot Fight Mode block a scanner. Each zone
  has a WAF custom rule that skips them for requests carrying the header
  `X-Lumina-Security-Scan` with the value of the organization secret
  `DAST_BYPASS_HEADER`, and nothing else. The caller passes that secret to
  the workflow. Rotate the value if it ever appears outside GitHub secrets
  and the Cloudflare rule.

## 4. Manual permission review

Automated scans do not find broken authorization. Before every promotion of
an app from `stg` to `main` that adds or changes an endpoint, a person or an
agent reviews the changed endpoints for:

1. Tenant isolation: every query is scoped to the caller's tenant or account.
2. Object access (IDOR): an id in the URL or body is checked against the
   caller, not only looked up.
3. Roles: each endpoint enforces the role the product's permission matrix
   gives it, including the write paths.
4. Exposure: responses carry no field the caller's role must not see.

The review is recorded in the promotion PR (a checklist with the endpoints
reviewed). A finding is filed like any other.

## 5. Findings

- Every finding is triaged within 2 business days: confirmed, false positive
  (rule ignored in the repository's ZAP rules file or dismissed in Code
  scanning, with the reason) or accepted risk (owner approval, review date).
- A confirmed finding becomes an issue labelled `bug` and `security` in the
  affected repository, with the severity, and is fixed within the targets of
  section 6 of the Engineering Standard. Lúmina OS tracks it as a
  vulnerability (`security` module).
- A blocking check that fails stops the merge or the deploy. Never disable a
  check to unblock a merge: fix the finding, or record the exception.

## 6. Adoption

A repository adopts this standard by calling every workflow its type needs
(sections 2 and 3), with the triggers above, and by adding its ZAP rules file
(`.zap/rules.tsv`) when it needs to ignore a reviewed rule. Adoption is per
repository, against [`docs/adoption-checklist.md`](/docs/adoption-checklist.md),
and its state is recorded in that repository.
