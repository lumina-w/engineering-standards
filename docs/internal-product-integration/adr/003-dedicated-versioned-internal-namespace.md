# ADR-003. Dedicated, versioned internal namespace

- **Status:** Accepted on 2026-12-01. Decision: D1.
- **Context:** Public serializers expose sensitive data (OKRoot `UserProfileSerializer` includes health fields). OKRoot API is unversioned; OKRoot schema is publicly reachable.
- **Decision:** `/internal/commercial/v{MAJOR}/` with allowlist serializers, excluded from public schemas, its own throttle and nginx location. Contract versioned with semver; MAJOR in the path.
- **Alternatives:** reuse public endpoints with an extra role (rejected: leaks fields, mixes auth models); separate internal service per product (rejected for now: more infrastructure).
- **Consequences:** small amount of duplicated query code per product; clear separation and testability.
