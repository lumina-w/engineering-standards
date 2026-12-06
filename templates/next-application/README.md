# Next.js application starter

This Next.js, TypeScript and Tailwind starter requires Node 24.

```sh
npm ci
npm run lint
npm run typecheck
npm test
npm run build
```

Replace the sample interface and add accessibility, browser and other tests
appropriate to the product before use.

The starter has no API route handlers. When a product adds one, it must also
serve the admin-only OpenAPI reference and drift test defined in the
[API Reference Standard](https://github.com/lumina-w/engineering-standards/blob/main/docs/engineering-standard/api-reference-standard.md).
