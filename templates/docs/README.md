# <Product> <Component>

<One sentence, identical to the repository's GitHub description: what this repository is and does.>

[![CI](https://github.com/lumina-w/<repo>/actions/workflows/<ci-workflow>.yml/badge.svg?branch=<default-branch>)](https://github.com/lumina-w/<repo>/actions/workflows/<ci-workflow>.yml)
[![Release](https://img.shields.io/github/v/release/lumina-w/<repo>)](https://github.com/lumina-w/<repo>/releases)
[![License](https://img.shields.io/badge/license-<Proprietary%20or%20MIT>-blue)](/LICENSE)

<!--
Template from lumina-w/engineering-standards templates/docs/README.md.
Sections marked "(kind: ...)" are required only for those repository kinds;
delete them elsewhere. Delete every comment like this one.
The rules are in docs/engineering-standard/documentation-standard.md.
-->

## Contents

<!-- toc -->
- [Overview](#overview)
- [Environments](#environments)
- [Stack](#stack)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [Architecture](#architecture)
- [API](#api)
- [Usage](#usage)
- [Deployment](#deployment)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)
<!-- tocstop -->

## Overview

<What it is, who uses it and for what, which product it belongs to.>

<How it relates to the other repositories of the product, for example:>

| Repository | Relationship |
|---|---|
| [`<product>-back`](https://github.com/lumina-w/<product>-back) | <API this repository consumes> |
| [`<product>-docs`](https://github.com/lumina-w/<product>-docs) | <User guides> |

## Environments

<!-- (kind: backend, frontend, landing, docs) -->

| Environment | URL | Deployed from |
|---|---|---|
| `dev` | <https://dev.example> | `dev` |
| `stg` | <https://stg.example> | `stg` |
| `prod` | <https://example> | `main` |

Hostnames and ports follow the
[Environment Standard](https://github.com/lumina-w/engineering-standards/blob/main/docs/engineering-standard/environment-standard.md).

## Stack

| Layer | Technology | Version |
|---|---|---|
| Language | <Python, TypeScript> | <x.y> |
| Framework | <Django, React, Astro> | <x.y> |
| <Database, UI library, ...> | <...> | <x.y> |

## Getting started

Prerequisites: Docker and an editor with Dev Containers support.

1. Clone the repository and open it in its devcontainer.
2. <Copy `.env.example` to `.env` and fill the values marked required.>
3. <First run: the command that starts the application or the docs site.>

Every command (install, tests, lint, build, run) is in
[`AGENTS.md`, Commands](/AGENTS.md#commands).

## Configuration

<!-- (when it reads environment variables) -->

The full list, with example values, is in [`.env.example`](/.env.example).

| Variable | Purpose | Required |
|---|---|---|
| `<NAME>` | <What it controls> | <yes or no> |

## Architecture

<!-- (kind: backend, frontend, library) -->

<Two or three sentences: the main components and how a request or a render
flows through them.> Details in [docs/architecture.md](/docs/architecture.md).

## API

<!-- (kind: backend) -->

<Where the OpenAPI reference is served in each environment and who can open
it, per the API Reference Standard. Never a public link.>

## Usage

<!-- (kind: library) -->

```sh
<install command>
```

```<language>
<minimal example>
```

## Deployment

<!-- (kind: backend, frontend, landing, docs) -->

<How a change reaches each environment: merge into `dev` deploys `dev`, the
promotion to `stg` and the owner's merge into `main` deploy `stg` and `prod`.
Link the release standard and any runbook.>

## Documentation

- [docs/](/docs): architecture, decision records and runbooks.
- <User guides: https://github.com/lumina-w/<product>-docs>
- <Collaborator page: https://docs.luminaw.co/<path>>

## Contributing

See [CONTRIBUTING.md](/CONTRIBUTING.md).

## Security

Report vulnerabilities privately as [SECURITY.md](/SECURITY.md) explains,
never in a public issue.

## License

<Proprietary: all rights reserved by Lúmina W. or MIT.> See [LICENSE](/LICENSE).
