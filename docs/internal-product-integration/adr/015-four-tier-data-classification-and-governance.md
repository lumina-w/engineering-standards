# ADR-015. Four-tier data classification and governance policy

- **Status:** Accepted on 2026-12-02 by the owner (register DR-22). Restructures ADR-007 without changing what is shared.
- **Context:** standard 6.5 had two columns, "may be shared" and "never shared". Contacts and acquisition data were in the first column although they are shared only under conditions, and personal data that could one day be shared had no defined path.
- **Decision:** `data-governance.md` classifies data as authorized, authorized under conditions, restricted (stays in the product; sharing needs an ADR, a legal basis and a contract MINOR) and prohibited (never leaves, no exception). It also states the single purpose of the integration, the governance rules IPI-GOV-01 to 08 and the retention table. A field not listed is restricted.
- **Alternatives:** keep two columns (rejected: hides conditions); put the policy inside `standard.md` (rejected: long, and legal review edits it independently).
- **Consequences:** no change to any response today. Retention values remain working defaults until legal review under Law 1581 of 2012.
