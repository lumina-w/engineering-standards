# Architecture: <repo>

<One paragraph: what this repository does at runtime and its main constraints
(latency, offline support, tenancy, data sensitivity).>

<!--
Template from lumina-w/engineering-standards templates/docs/docs/architecture.md.
Delete this comment.
-->

## Contents

<!-- toc -->
- [Components](#components)
- [Data flow](#data-flow)
- [External services](#external-services)
- [Data and storage](#data-and-storage)
- [Security](#security)
- [Decisions](#decisions)
<!-- tocstop -->

## Components

| Component | Folder | Responsibility |
|---|---|---|
| <API> | `<src/api/>` | <What it owns> |

## Data flow

<How a typical request, job or render moves through the components. Add a
Mermaid diagram when the flow has more than three steps.>

```mermaid
flowchart LR
  client[Client] --> api[API] --> db[(Database)]
```

## External services

| Service | Used for | Configured by |
|---|---|---|
| <Service> | <Purpose> | `<ENV_VAR>` |

## Data and storage

<Databases, caches, files and queues; what each holds, its retention and its
backups.>

## Security

<Authentication, authorization, tenancy boundaries and where secrets come
from.>

## Decisions

Decision records are in [docs/adr/](/docs/adr).
