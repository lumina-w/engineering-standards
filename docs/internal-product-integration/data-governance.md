# Data sharing and governance policy

Normative part of LW-STD-IPI 1.2.0 (standard section 6.5). Decision: ADR-015.
It states which data may move from a product to Lúmina OS, under which
conditions, and how that data is governed once it is there.

## Contents

<!-- toc -->
- [1. Purpose](#1-purpose)
- [2. Classification](#2-classification)
- [3. Rules](#3-rules)
- [4. Retention](#4-retention)
- [5. Legal requirements (Colombia)](#5-legal-requirements-colombia)
<!-- tocstop -->

## 1. Purpose

The only purpose of the integration is commercial analytics and account
management of Lúmina W's own products: counting customers, subscriptions,
payments and adoption, and following their evolution. Any other use of the
replicated data needs a new ADR and a privacy review.

## 2. Classification

| Tier | Rule | Content |
|---|---|---|
| Authorized | MAY leave the product under the base scopes (standard 8). | Opaque account, subscription and payment ids; account type, status, creation, update and deletion times; country; members count of an organization; plan, subscription and payment facts of the contract; daily activity aggregates and feature adoption counts. |
| Authorized under conditions | MAY leave the product only when the condition holds. | Organization display name and billing contact name and email: scope `commercial.contacts:read`, off by default, granted per product by configuration, `organization` accounts only. First-touch acquisition (source, medium, campaign): only when the product's privacy notice covers it. Payment `failure_code`: only as a normalized contract value, never provider text. |
| Restricted | MUST NOT leave the product today. Sharing needs a new ADR, a documented legal basis and a contract MINOR. | Names and emails of `individual` accounts; IP addresses; user agents; geolocation; per-user activity or event streams. |
| Prohibited | MUST NOT leave the product, with no exception and no ADR able to allow it. | Credentials, sessions, OAuth and API tokens; card, bank account and payment instrument data; payment tokens and raw provider payloads; health and any other special-category data; product domain data (farm records, food scans, habit and focus logs, finance); free text written by users; sequential database ids. |

A field not listed is restricted until a MINOR of the standard classifies it.

## 3. Rules

| ID | Level | Requirement |
|---|---|---|
| IPI-GOV-01 | MUST | A producer serves only authorized data and conditional data whose condition holds (IPI-DATA-02). |
| IPI-GOV-02 | MUST | Each product documents its mapping of internal fields to the contract and its qualifying activity actions, and names the purpose of section 1 in its privacy notice before production enablement. |
| IPI-GOV-03 | MUST | Lúmina OS limits access by role: account-level data and exports to `analyst` or above, integration settings and keys to `admin` (IPI-LOS-02). |
| IPI-GOV-04 | MUST | Lúmina OS logs every staff access to account-level data and every sync run (IPI-LOS-09), kept at least 1 year. |
| IPI-GOV-05 | MUST | Erasure: a product emits `account.erased`; Lúmina OS removes or pseudonymizes the account in every table and derived store within 30 days (target 72 hours), keeping only pseudonymous financial facts required by law (IPI-LOS-07). |
| IPI-GOV-06 | MUST | Rectification: an `account.updated` event or an incremental pull overwrites the replicated values; Lúmina OS keeps no older copy of personal fields. |
| IPI-GOV-07 | MUST | Retention follows section 4. A purge job enforces it; nothing is kept "just in case". |
| IPI-GOV-08 | SHOULD | Requests from data subjects are answered by the product that holds the relationship; Lúmina OS follows through the events above and never answers them directly. |

## 4. Retention

Working values approved by the owner on 2026-12-01 and 2026-12-02. They stand
until confirmed by legal review under Law 1581 of 2012.

| Data | Where | Retention |
|---|---|---|
| Outbox events | Product | At least 90 days (IPI-DATA-05) |
| Payment facts and their events | Product and Lúmina OS | Legal accounting period (10 years proposed) |
| Organization contacts | Lúmina OS | Until erasure, or 24 months after churn |
| Sync runs | Lúmina OS | 180 days |
| Internal request audit | Product | At least 1 year (IPI-SEC-14) |
| Staff access and sync audit | Lúmina OS | 365 days |

## 5. Legal requirements (Colombia)

- Law 1581 of 2012 and Decree 1377 of 2013 apply to every product with
  Colombian users; GDPR applies where EU residents are served.
- Lúmina W is expected to be the controller of every product's data; counsel
  confirms it, and whether Lúmina OS is a database to register in the RNBD.
- The hosting provider of the VPS is a processor; its data processing terms
  and the international transfer basis are confirmed by counsel.
- Special-category data (health in OKRoot, habit data treated as sensitive in
  Mikairo) is prohibited by section 2, so no explicit consent for this
  integration is required for it.
- A security incident affecting replicated data is notified to the SIC within
  the legal deadline, following the product's incident procedure.
