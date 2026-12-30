# Changelog

## 4.4.0 (2026-12-30)

- `shared-security-audit-python.yml`: new input `pip-audit-ignore-vulns`, a space-separated list of advisory ids that `pip-audit` ignores, each one validated and reported as a warning. It is for an exception the owner accepted while no fixed version exists. Callers that do not set it are unchanged.

## 4.3.11 (2026-12-25)

- `shared-release-flow.yml`: a merge commit whose PR number does not exist in the repo (HTTP 404), such as the ones a monorepo keeps from the repos it was built from, is left out of the release with a warning instead of failing it. Any other API error still stops the release.

## 4.3.10 (2026-12-22)

- Global agent instructions (`docs/claude-instructions.md`), "Local servers and containers are stopped when the work ends": the WSL2 workstation runs Ubuntu's own Docker Engine (context `default`), not Docker Desktop or a rootless daemon; on another machine an agent checks every context `docker context ls` lists.

## 4.3.9 (2026-12-19)

- Design System Documentation Standard, section 6, new "Completeness": a component page is checked against the component's source when it is written, when the component changes and when it is reviewed, on every component: every library component it renders is named and linked with its role; every variant, tone, size and state has its previews, and a state the component keeps inside gets the prop that renders it; every prop has a description and a real type (a prop that shadows a native attribute is omitted from the native type so docgen keeps it); every claim is true and every `Verified by` names a test that asserts it; a defect found while documenting is fixed in the component with its test, never written down as behaviour. Section 10 adds the checks: composition links, Props rows, no horizontal scroll, axe per component's stories, and the 2.4.7 focus outline.
- React design system template: `docs/component-docs.mdx` lists the library components the component is built from, with links, after the Overview paragraph.
- Agent standard, "User interface": inside a library, every component an agent creates or changes leaves with a page that passes that checklist, and a review or documentation task runs it on every component and reports the work done only once the page checks pass.

## 4.3.8 (2026-12-18)

- React Design System Standard, section 5, new rules 7 and 8: a filled or outlined button leads with a required icon on the left and the ghost variants carry none; a group of buttons puts the primary one at the right end, ordered from right to left by emphasis; interactive controls show the pointer cursor; every disabled control stays focusable with `aria-disabled`, requires a `disabledReason` in its type and shows it in a tooltip on hover and focus; a loading button is disabled the same way and requires a `loadingReason`; the tooltip renders in the top layer so no clipping container hides it.
- Design System Documentation Standard, section 6: the component Overview shows no rendering (Anatomy shows it); the Props section uses the new `PropsTable` block (`Name`, `Required`, `Type`, `Default`, `Description`, with `requiredWhen` for conditionally required props), fed by `react-docgen-typescript`; pseudo-state stories name the control (`pseudo: { hover: ['button'] }`), never `true`; `ThemePreview` forces those states in both cards and clips to its radius.
- React Design System Standard, section 5, new rules 9 to 12 and an amended rule 8: every state change of a control eases in and out with the `micro` duration, with press feedback and cross-faded glyphs, and only the colour changes under reduced motion; links carry no resting underline (an underline on an inner span draws from left to right on hover and focus), no icon but the external one, and inline links are semibold when their colour has less than 3:1 against the text; a field requires a name in its type, a read-only field requires a `readOnlyReason`, a password field holds its own toggle, and a control inside a field is a fill-less `field` icon button; a tooltip takes four sides.
- Design System Documentation Standard, section 6, new "One component per page": a page renders only its component (pairings are molecules), every foundation it names is a link, previews carry `sb-unstyled`, numbered lists keep their markers and table cells align to the top.
- React design system template: `docs/component-docs.mdx` drops the Overview preview and uses `PropsTable`; Storybook generates argTypes with `react-docgen-typescript`.

## 4.3.7 (2026-12-18)

- Design System Documentation Standard, section 6, amended from the first fourteen atoms built with it: a `tone` prop is documented as one last `### Tones` H3 under `## Variants`, a table `Tone`, `Use`, `Role`, `Light`, `Dark` with a `ThemePreview` per row, instead of an H3 per tone; a Docs page imports its stories by relative path with the `allow-parent-path` marker, because Storybook's indexer resolves the CSF file of `of={}` without the bundler's aliases (Path Standard, second exception); `PracticeExample` is `inert` instead of `aria-hidden`, which fails axe (`aria-hidden-focus`) as soon as a sample holds a button or a field; the page test reads only the page's own headings, never one a story renders inside a preview. The template `docs/component-docs.mdx` imports its stories that way.

## 4.3.6 (2026-12-18)

- Design System Documentation Standard, new section 6, Component pages: one folder per component (`<component>.tsx`, `.stories.tsx`, `.mdx`, `.test.tsx`, `index.ts`) and an `index.ts` per layer; the sidebar shows only `Docs` and `Playground` per component, every other story is tagged `!dev`, still tested and shown by the Docs page; the H2 of a component page (`Overview`, `When to use`, `Anatomy`, `Variants`, `Sizes`, `States`, `Shared tokens`, `Props`, `Accessibility`, `Content`, `Do and don't`) with their forms, a fixed block per variant (what it is, when to use, when not to use, `ThemePreview`, `ComponentTokens`), the sizes, states and keyboard tables; hover, focus and active forced with `storybook-addon-pseudo-states`. The dark rendering is shown in `ThemePreview` cards that scope `data-theme="dark"` to themselves, so every token inside resolves to its dark value; the page stays light. New blocks `ThemePreview` and `ComponentTokens`, readiness items and checks (`e2e/components.a11y.spec.ts`); former sections 6 to 10 are now 7 to 11.
- React Design System Standard, amended: folder per component (section 3, rule 1), variants ordered by emphasis (rule 6), the Docs page sections and the `Docs` and `Playground` sidebar (section 6), axe on both `ThemePreview` cards (section 8).
- React design system template: the Button atom lives in `src/components/atoms/button/` with its tests and an `index.ts`, `src/components/atoms/index.ts` exports the layer, the stories add `Playground` and hide the others with `!dev`, and `docs/component-docs.mdx` follows the new page structure.

## 4.3.5 (2026-12-18)

- Design System Documentation Standard, section 6, corrected to the blocks a library actually has: `ResponsiveSpacing` (was `ResponsiveValues`), the missing `ColorRoles` block, the columns of the hand-written Product icons table, and the `data-practice-example` attribute the page test counts in every Do and don't cell. The Foundations template imports `ResponsiveSpacing`.
- Design System Documentation Standard: a table of looping motion previews has one pause control, a button in its `Preview` header (`Pause animations` / `Play animations`), never one per row (WCAG 2.2.2). Brand files: one share card per product language (`social-card-<locale>.png`) with the link preview rules of Open Graph, Meta, X and WhatsApp: 1200 × 630 px, PNG of at most 300 KB, a 1080 × 510 px safe area, logo and one headline from the product copy, the library's type and colour tokens, and the `og:image` and `twitter:card` tags in `In a page`. Icon shapes: the favicon and `any` icons are full circles; the Apple touch and maskable icons stay full squares because the platform masks them.

## 4.3.4 (2026-12-18)

- Workstation requirement: the Agent standard ("Develop inside the container"), the Container Dependencies Standard (section 5) and the Environment Standard ("Running every environment in Docker") now say the workstation has Docker Engine with the Compose v2 and Buildx plugins, and git. Without Buildx, Compose falls back to the classic builder and reuses the layer cache poorly.
- Container Dependencies Standard, section 5: the `dev` images (`<product>-<component>:dev`) and the BuildKit cache persist between sessions and an unchanged lockfile reuses them; cleanup is `docker builder prune` or removing one product's images, never a routine `docker system prune -a`.
- Agent standard, "Develop inside the container": before `docker compose up` an agent checks for a Compose project of the same product already running or building (`docker compose ls`, running `docker compose` processes) and does not start a second one on it; it starts only the services or profiles the task needs, never extra profiles.
- New Design System Documentation Standard (`docs/engineering-standard/design-system-documentation-standard.md`): how every React component library documents `Guides/` (exactly `Brand files` and `Installation`) and `Foundations/` (the eight pages). It fixes the sidebar and files, the H2 of each page and the H3 under Tokens in order, when to write text and when a table, the columns and row order of every documentation block, the Accessibility, In code and Do and don't patterns (four rows, a sentence and a sample per cell), the token names the pages rely on, a readiness checklist before the first atom and the checks that enforce it. The documentation renders only in the light theme; dark values are documented as data.
- React Design System Standard, amended (2026-12-18). Section 2: no theme addon, and `tailwind-merge` 3 for `cn`. Section 3: components live under `src/components/<layer>/`, and the package exports `./base.css` (page colours, links, selection, focus outline), included in `styles.css`. Section 4, new rule 7: an `on-<fill>` role per fill, the control heights `control-sm`, `control-md` and `control-lg`, the composite text styles and a layer order with popovers, toasts and tooltips above a modal are required. Section 5: `cn` merges classes with `tailwind-merge` extended with the theme's keys, proven by a test. Sections 6 and 8: documentation pages follow the new standard and are tested in light; stories are still tested in light and dark through `data-theme`.
- `templates/react-design-system`: `docs/foundation-docs.mdx` rewritten to the new structure, new `docs/guide-docs.mdx`, `cn` on `tailwind-merge` with a test, `src/styles/base.css` exported as `./base.css`, Storybook forced light (`addon-themes` removed, `manager.ts` added, `storySort` set), the accessibility test sets `data-theme` per mode, and the `primary-on` role renamed `on-primary`.

### Adoption

- Design system documentation: applies to the repos with a design system library: `luminaw` (`ui/`) and `terracore` (`ui/`).
- One PR per library, as section 10 of the Design System Documentation Standard and section 13 of the React Design System Standard say.

## 4.3.3 (2026-12-16)

- Global agent instructions (`docs/claude-instructions.md`), "Git: push and PR only when I authorize": Claude commits on the task branch but never pushes or opens a PR until the owner explicitly authorizes it, even when everything is green; then it opens one single PR per repo. Before pushing to a task's open PR it checks the PR is still open, and never pushes to a branch whose PR merged. A server kept up for review runs from the task's worktree, not the main checkout.

## 4.4.0 (2026-12-16)

- React Design System Standard, amended. Section 6: the Brand foundation holds the marks only (each mark from its master, when to use which, clear space, minimum size, the colour roles and backgrounds it may sit on, its text alternative). The files generated from the marks (favicons, app and maskable icons, social card image, logo rasters) are a delivery, not a design decision, so they move to a new first Storybook section, `Guides/`, as `Guides/Brand files` with each file's subpath, size, purpose and the `<head>` and manifest snippet. A mark in an interface goes through the `Logo` component; voice, illustration and marketing imagery stay in the brand guidelines. The section cites the split made by Material 3, Carbon, Atlassian, Primer and GOV.UK Frontend.

### Adoption

- Applies to the repos with a design system library: `luminaw` (`ui/`) and `terracore` (`ui/`).
- Set `parameters.options.storySort` order to `['Guides', 'Foundations', 'Atoms', 'Molecules', 'Organisms', 'Templates']`.
- Move the generated files table and their usage from the Brand page into `Guides/Brand files`, and link it from Brand.
- One PR per library, changing nothing else.

## 4.3.2 (2026-12-15)

- Global agent instructions (`docs/claude-instructions.md`), "Git: one branch per task": a task is everything asked for in one request, so it goes in one branch and one single PR, never split by its parts; a part that cannot share the PR (another repository, a blocked dependency) is split only after saying why and asking.

## 4.3.1 (2026-12-15)

- Documentation references to `luminaw-os-back`, renamed to `luminaw`: the Documentation Standard sends internal company documentation and work that belongs to no repository to `luminaw`, and the Internal Product Integration Standard (1.4.1, editorial) and its README point to the commercial model and ADR-014 at `api/docs/ipi-program/` of `lumina-w/luminaw`.

## 4.3.0 (2026-12-15)

- React Design System Standard, amended. Section 3, new rule 6: every list of names is alphabetical, in the documentation (the Storybook sidebar inside each layer, lists and tables in READMEs, Docs pages and `docs/`) and in the code (barrel exports, import and export specifiers, `package.json` subpath exports, component props), enforced by `eslint-plugin-perfectionist`; the atomic layer order, scales, the fixed sections of a page and Anatomy parts keep their own order. Section 6: Foundations are defined as exactly eight pages, now listed alphabetically (Brand, Colors, Elevation, Iconography, Motion, Shape, Spacing, Typography), each with what it holds and what it does not; Brand includes the logo files, favicons, app icons and social card image the library publishes.

### Adoption

- Applies to the repos with a design system library: `luminaw` (`ui/`) and `terracore` (`ui/`).
- Set `parameters.options.storySort` to `{ method: 'alphabetical', order: ['Foundations', 'Atoms', 'Molecules', 'Organisms', 'Templates'] }` in `.storybook/preview`.
- Add `eslint-plugin-perfectionist` with `sort-imports`, `sort-named-imports`, `sort-exports`, `sort-named-exports`, `sort-object-types` and `sort-interfaces` (`type: 'alphabetical'`), run `pnpm run lint --fix` and commit the result.
- Sort the lists and tables of components, pages, props and files in the library's README, Docs pages and `docs/`.
- Check every Foundations page against the table of section 6, and move what it does not list to the component or product that owns it.
- One PR per library.

## 4.2.1 (2026-12-15)

- React Design System Standard, WCAG layout checks (section 8) corrected before any library adopted them: 1.4.12 Text Spacing now flags any element whose content outgrows its box, not only one with `overflow: hidden`, so text that spills out of a fixed-height control fails too (scroll containers excepted); 2.4.11 Focus Not Obscured runs on every story, not only templates and pages, which a library with atoms only does not have yet; and each check fails when it selects no story.

## 4.2.0 (2026-12-15)

- React Design System Standard, amended (section 8): new blocking **WCAG layout checks** in `test:a11y` for three criteria axe cannot measure: 1.4.10 Reflow (no horizontal scroll at 320 CSS pixels), 1.4.12 Text Spacing (no clipped text with the criterion's spacing injected) and 2.4.11 Focus Not Obscured (no focused element entirely covered while tabbing through templates and pages). Both libraries documented these criteria as reviewed by hand only.

### Adoption

- Applies to the repos with a design system library: `luminaw` (`ui/`) and `terracore` (`ui/`).
- Add the three checks of section 8 to `test:a11y`, run against the built Storybook inside the `dev` image, as Playwright tests that fail the job.
- Fix every story they flag, or list a story the criterion exempts by id with its reason, next to the test.
- Update the Accessibility section of the Typography (1.4.12), Spacing (1.4.10) and Elevation (2.4.11) Foundations pages to name the new test instead of "reviewed per component".
- One PR per library.

## 4.1.0 (2026-12-15)

- React Design System Standard, amended (section 6): every Foundations page follows the new `templates/react-design-system/docs/foundation-docs.mdx` with fixed sections in a fixed order (Overview, When to use which, Tokens, Modes and preferences, Accessibility, In code, Do and don't), and names the WCAG 2.2 success criteria its foundation carries, listed per page. Until now the standard named the eight pages but not their structure, so the libraries drifted apart.

### Adoption

- Applies to the repos with a design system library: `luminaw` (`ui/`) and `terracore` (`ui/`).
- Restructure each page under `src/foundations/` with the sections of `templates/react-design-system/docs/foundation-docs.mdx`, in that order, keeping the token tables and swatches rendered from the token source. A section with nothing to say keeps its heading and says so in one sentence.
- In each page's Accessibility section, name the WCAG 2.2 success criteria of its row in section 6 of the standard, with the value the tokens meet and the test that checks it.
- One PR per library, foundations only, before any component work that depends on them.

## 4.0.1 (2026-12-15)

- Roadmap (`docs/roadmap.md`): records the local tooling gaps found on the workstation and the owner's file naming guard, which a hook in `wavival-coding-config` enforces but the global instructions do not describe.

## 4.0.0 (2026-12-14)

- The agent standard is enforced, not only written. New Claude Code hooks: `guard_container_only.sh` denies the project toolchain on the host in a repo with a Compose file ("Develop inside the container"); `guard_no_em_dash.sh` denies writes, edits and commands with the em-dash, and `guard_reply_em_dash.sh` sends back a chat reply that has one; `inject_agent_standard.sh` adds the whole agent standard and the Docker environment's state to the session at every start and after every compaction. The pre-commit hook rejects added lines with the em-dash (`hooks/guard_no_em_dash.sh`).
- The Claude Code hooks are committed in `.claude/standards/` instead of linked from `node_modules` into a git-ignored `.claude/hooks/`. The links never existed in a worktree, a fresh clone or a cloud session, so until now the registered hooks did not run there. `setup.sh` and the release upgrade PR copy them, rewrite `.claude/settings.json` and drop the old links and registrations.
- `shared-agent-standard.yml`: on every pull request, no added line may contain the em-dash, and `.claude/standards/` must match its release and be registered in `.claude/settings.json`.

### Adoption

- Merge the upgrade PR: it commits `.claude/standards/` and the new `.claude/settings.json`. Remove the `.claude/hooks/guard_*.sh` lines from `.gitignore`.
- Call `shared-agent-standard.yml` on `pull_request` and make its `em-dash` and `claude-hooks` jobs required checks.
- Agents that ran tests, linters or installs on the host now get a `deny` with the `docker compose` command to use: bring the repo's Compose environment up first (`docker compose --env-file .env.local up --build -d`).

## 3.1.5 (2026-12-14)

- Global agent instructions (`docs/claude-instructions.md`): new mandatory section "Local servers and containers are stopped when the work ends". Before handing work back, an agent stops the dev servers, background processes and containers it started locally or in dev (`docker compose down`, never `-v`), checks both Docker engines, reports any stack it was asked to keep up, and never touches deployed environments or stacks started by others.

## 3.1.4 (2026-12-14)

- Container Dependencies Standard, amended: section 8 sets the baseline majors of the shared services and workflows (PostgreSQL 19, Redis 8, certbot v5, `lumina-w/agents` v6), pinned the same in local Compose, CI and deploy, and the procedure for a major upgrade per tool. A Renovate major PR that conflicts or needs a migration is closed with a link to the section and replaced by an own PR.

## 3.1.3 (2026-12-13)

- React Design System Standard, amended: design tokens in the DTCG 2025.10 format with primitive, semantic and component tiers (components never use a primitive), naming, modes with tested contrast pairs, reduced motion and forced colors (section 4); one component API (names, controlled and uncontrolled state, `ref` and `className`, `asChild`, Radix UI for widgets with focus management) (section 5); written Foundations pages and a Docs page per component from `templates/react-design-system/docs/component-docs.mdx` (section 6); component status `experimental`, `beta`, `stable`, `deprecated` with the criteria to move up (section 7); interaction tests with `@storybook/addon-vitest`, visual regression with Playwright in the `dev` image, token checks and a manual accessibility review for `stable` (section 8); deprecation in a minor and removal in a major (section 9); Figma parity with Code Connect (section 10). A library inside a product monorepo follows the Monorepo Standard for branches, release and registry (section 11).

## 3.1.2 (2026-12-12)

- okroot is one monorepo: repo-sync manages `okroot` instead of `okroot-back`, `okroot-front`, `okroot-page` and `okroot-docs` (the last three are archived, and a sync against them would fail). `rules/repo-metadata.json` gains the `monorepo` kind. For a repository of that kind repo-sync requires `gate` wherever `rules/flow.json` says `ci / gate`, as the Monorepo Standard asks, so a sync no longer puts back the `ci / gate` check the monorepo never reports.
- `rules/environments.json`: every okroot service names the `okroot` repository and its folder in the new `path` field; the `ui` Storybook port is active.

## 3.1.1 (2026-12-11)

- Monorepo Standard: a product's internal documentation that changes with the code stays in its repository (`api/docs/` for the API notes and the roadmap, `deploy/` for the deploy runbook); only business and historical material goes to Lúmina OS. The migration of a product travels as one pull request per repository, with each step as a commit on that branch.

## 3.1.0 (2026-12-11)

- Monorepo Standard (pilot) and Monorepo Commands: one repository per product with a folder per component (`api`, `web`, `ui`, `page`, `docs`), each versioned and released on its own, the UI library consumed with `workspace:^` instead of npm, one CI with a `gate` check, one CD, and the migration procedure. okroot migrates first; the standard becomes final after the owner reviews it. The Versioning and release standards gain their monorepo sections, and `templates/monorepo/` the files to copy.
- `shared-release-flow.yml` takes a `components` input: each component gets `<name>-vX.Y.Z-rc.N` and `<name>-vX.Y.Z` tags from the PRs that touched its paths, a pre-release on `stg` only when it changed, and one `chore(release)` PR with every changelog section, version file and the `product-manifest` (`docs/versions.json`). Version files can be a `pyproject.toml`. A new `image-tags` output feeds `shared-release-image-tags.yml`, which now accepts component tags. Without `components` the workflow behaves as before.

## 3.0.5 (2026-12-09)

- `shared-release-image-tags.yml` takes the job timeout from a new `timeout-minutes` input (default 40) instead of `${{ inputs.wait-minutes + 10 }}`. Actions expressions have no `+` operator, so GitHub rejected the file: every push to `main` since 2026-12-07 left a failed run with no jobs (e.g. run 48423626100), and no caller could have run it. A caller that raises `wait-minutes` above 30 raises `timeout-minutes` with it.

## 3.0.4 (2026-12-09)

- `shared-release-design-system.yml` passes `GITHUB_REPOSITORY_ID`, `GITHUB_REPOSITORY_OWNER_ID` and `GITHUB_REPOSITORY_OWNER` into the semantic-release container. npm builds the provenance statement from them, so without them `npm publish` failed with E422 ("repository_id: <empty> does not match") and w-ui 3.10.0 never reached npm (lumina-w/w-ui run 48426596918).

## 3.0.3 (2026-12-09)

- `shared-release-design-system.yml` gives semantic-release `GIT_CREDENTIALS=x-access-token:<App token>`. semantic-release puts `GH_TOKEN` in the push URL with no user, which GitHub refuses for an App token ("Invalid username or token"), so 3.0.0 still could not release (lumina-w/w-ui run 48422624269).
- `propagate-release.yml` adds `RELEASE_APP_PRIVATE_KEY` to callers of `shared-release-design-system.yml` that do not pass it, as it already did for `shared-release-main-only.yml`: the 3.0.0 upgrade PR of lumina-w/w-ui left it out and its release failed at startup.

## 3.0.2 (2026-12-09)

- repo-sync copies `CLAUDE_CODE_OAUTH_TOKEN` into the personal repos with the other shared secrets: Claude Code Review and the dev agent need it, and an organization secret never reaches a personal account, so `wavival/wavival-coding-config` (and the other personal repos) would otherwise need a token set by hand. The organization secret must be shared with `engineering-standards` for repo-sync to read it; when it is not, the copy reports it and writes nothing.

## 3.0.1 (2026-12-09)

- `wavival-coding-config` moves to the owner's personal account as `wavival/wavival-coding-config`: it is the owner's personal Claude Code config, not company code. `main_only_repos` accepts `owner/name` entries for main-only repos of the personal account, handled like `personal_repos` (same single owner, the second App token minted for that account, no About metadata or custom properties, the shared secrets and variables copied in). `extra_required_checks` keys it as `wavival/wavival-coding-config`.
- `repo-sync.yml` validates `main_only_repos` entries (name or `owner/name`) and derives the personal owner from both lists; `propagate-release.yml` and `merge-release-upgrades.yml` mint the personal `lumina-w-release` token when either list has an `owner/name` entry.
- `propagate-release.yml` sends the `engineering-standards-release` event to the repo resolved from the config (`repos/wavival/wavival-coding-config/dispatches`) with the personal account token; `merge-release-upgrades.yml` merges the `chore/sync-global-instructions` PR only in `wavival/wavival-coding-config`.
- `rules/repo-metadata.json` drops `wavival-coding-config` (repo-sync never manages a personal repo's About), and the `/coding-config` page leaves the `docs.luminaw.co` collaborator pages in `docs/roadmap.md`.

### Owner

1. Transfer `lumina-w/wavival-coding-config` to the `wavival` account (Settings, General, Transfer ownership). Done on 2026-12-09.
2. On the `wavival` account (Settings, Applications, Installed GitHub Apps), add `wavival-coding-config` to the selected repositories of the `lumina-w-automerge`, `lumina-w-release` and `lumina-w-repo-sync` installations.
3. After the release, repo-sync copies the shared secrets and variables into it: `AUTOMERGE_APP_PRIVATE_KEY`, `AUTOMERGE_APP_CLIENT_ID`, `RELEASE_APP_PRIVATE_KEY`, `RELEASE_APP_CLIENT_ID` (what `automerge.yml`, `update-behind-prs.yml` and `sync-instructions.yml` read), plus `STANDARDS_READ_APP_*`, `NPM_PACKAGES_TOKEN` and `AGENT_TRUSTED_BOTS`. Check the run summary.
4. Set by hand on `wavival/wavival-coding-config`, since repo-sync never copies them: `CLAUDE_CODE_OAUTH_TOKEN` (`claude-code-review.yml` and the dev agent in `claude.yml`). `GITLEAKS_LICENSE` (`ci.yml`) is optional there: `shared-gitleaks.yml` declares it not required, and gitleaks only asks for a license in organization repos.
5. In `wavival-coding-config`, `claude.yml` calls `lumina-w/agents` with `secrets: inherit`, which does not cross from a personal account to the organization: pass `CLAUDE_CODE_OAUTH_TOKEN` (and any other secret the dev agent needs) by name instead.
6. Move or delete the `docs.luminaw.co/coding-config` page wherever `luminaw-docs` plans it, and point the repo's About website elsewhere by hand if wanted.

## 3.0.0 (2026-12-09)

- `shared-release-design-system.yml` runs semantic-release with a `lumina-w-release` App token. With the workflow token, 2.0.0 could not release: `main` of a main-only repo only admits the owner and the lumina-w Apps, so semantic-release's push check failed ("Cannot push to the Git repository", lumina-w/w-ui run 48335882484). The checkout no longer persists the workflow token.

### Adoption

- Callers of `shared-release-design-system.yml` pass `RELEASE_APP_PRIVATE_KEY: ${{ secrets.RELEASE_APP_PRIVATE_KEY }}` by name. The `lumina-w-release` App must be installed on the library repository, and the `RELEASE_APP_CLIENT_ID` organization variable and `RELEASE_APP_PRIVATE_KEY` organization secret must be available to it.

## 2.1.0 (2026-12-09)

- Registers `wavival/wavival-os` (Wavival OS, `os.wavival.dev`): a flow repo in the owner's personal account (`personal_repos`) and the full-stack `app` service of the `wavival` product on port 3001 in `rules/environments.json`.

## 2.0.0 (2026-12-09)

- UI libraries are main-only and public. `shared-release-design-system.yml` publishes to the public npm registry (`registry.npmjs.org`) with npm trusted publishing (OIDC, provenance), only from `main`: no `stg` pre-releases, no GitHub Packages, no `RELEASE_TOKEN` or npm token. It installs nothing on the runner: it builds the `build` stage of the caller's Dockerfile, copies the package and the Storybook (zipped for the release assets) out of it, and runs semantic-release inside the `dev` stage. The React Design System, Release and Versioning standards, the workflow docs and catalog, and the `templates/react-design-system` starter (`.releaserc.json` `"branches": ["main"]`, public `publishConfig`, no `.npmrc`) say the same.

### Adoption

- Callers of `shared-release-design-system.yml` trigger it on `push` to `main` only, grant `id-token: write` (besides `contents`, `issues` and `pull-requests: write`) and stop passing `RELEASE_TOKEN`.
- Set `.releaserc.json` to `"branches": ["main"]` and `publishConfig` to `{"registry": "https://registry.npmjs.org/", "access": "public"}`; remove any `@lumina-w` line from `.npmrc`.
- Register the repository and its `release.yml` as the package's trusted publisher on npmjs.com.
- A library whose `release.yml` installs and publishes on the runner replaces it with a caller of this workflow.

## 1.15.8 (2026-12-09)

- Documentation standard: every repository keeps its pending work in `docs/roadmap.md` (English, one file, no root `ROADMAP.md`, no dated copies, no other repository's roadmap inside it); work that belongs to no repository goes to the `luminaw-os-back` roadmap. This repository's own `ROADMAP.md` moves to `docs/roadmap.md`, and its "Sites that do not exist yet" section keeps only the collaborator pages it writes: each missing site is tracked by the repository that serves it.

### Adoption

- Move the roadmap to `docs/roadmap.md` (`git mv ROADMAP.md docs/roadmap.md`, or merge dated `roadmap-*.md` files into it) and update the links to it.
- Move items about this repository out of other repositories' roadmaps into its own.

## 1.15.7 (2026-12-08)

- repo-sync requires `paths / paths` (the path standard check) on `lumina-w/wavival-coding-config` `main` (`extra_required_checks`). Its PR #106 merged with that check red, and the fix needed a follow-up PR (#108).

## 1.15.6 (2026-12-08)

- repo-sync requires `version` on this repository's `main` (`extra_required_checks`). #135 merged with its `version` job red (no `## Unreleased` entry), so it got no version commit and no release; the removal it carried only shipped after a follow-up PR (#136).

## 1.15.5 (2026-12-08)

- Remove the "Credentials and remote access" section added to the agent standard in 1.15.4 (PR #135). The owner decided the rule (no SSH, no reads of local credential files) is personal to the owner's machine; it is documented in `lumina-w/wavival-coding-config` (PR #99) instead.

## 1.15.4 (2026-12-08)

- Agent standard, new section "Credentials and remote access": agents reach GitHub only through the API over HTTPS with their own token and never use SSH, which stays for the owner. They never read `~/.ssh/`, `~/.cloudflared/`, `~/.railway/`, `~/.git-credentials` or `~/.netrc`; `~/.npmrc`, `~/.docker/` and `~/.config/gh/` stay readable for installs, the Docker CLI and `gh`. On the owner's machine Claude Code enforces it with `permissions.deny` `Read` rules (`lumina-w/wavival-coding-config` PR #99).

## 1.15.3 (2026-12-08)

- Agent worktrees move from `.worktrees/` to `.agents/worktrees/`, in the agent standard, the owner instructions, this repo's `.gitignore` and every template's. The folder belongs to agents in general (Claude Code, Codex or any other), next to `.agents/agent-standard.md`, instead of a top-level folder or a tool's own such as `.claude/worktrees/`.

### Adoption

- In `.gitignore`, replace `.worktrees/` with `.agents/worktrees/`.
- On each machine, move existing worktrees with `git worktree move <old path> .agents/worktrees/<name>`.

## 1.15.2 (2026-12-08)

- Release the worktree rule of PR #130 under its own version. #129 and #130 both computed `1.15.1` because #130's version commit ran before #129's tag existed, so `CHANGELOG.md` had two `1.15.1` sections and #130 got no release.
- Agent standard and owner instructions: local work happens only in worktrees of a single clone per repo and machine, created under `.worktrees/` on a branch that follows the naming convention. A second clone, a copied folder or a sibling directory of the same code (`<repo>-dev`, `<repo>-billing`) is not allowed: its work is invisible to the collision checks and the cleanup. `.gitignore` of this repo and of every template lists `.worktrees/`.

### Adoption

- Add `.worktrees/` to the repository's `.gitignore`.
- On each machine, push the branches of any extra clone or copied folder of the repo, recreate that work as a worktree of the main clone, then remove the copy.

## 1.15.1 (2026-12-08)

- repo-sync requires `quality / gate` on w-ui's `main` (`extra_required_checks`). w-ui's CI moved from its own `quality` job to `shared-ci-design-system.yml`, whose required result is `quality / gate`; the old `quality` check no longer reports, so a PR waits on it forever unless the protection names the new check.

## 1.15.0 (2026-12-08)

- `shared-ci-design-system.yml`, `shared-ci-astro.yml`, `shared-ci-node.yml` and `shared-ci-vite-react.yml` pass the Node version to their image builds. A new step reads `node-version-file` and hands its content to `docker/build-push-action` as the `NODE_VERSION` build argument, together with the lines of the new `build-args` input. A Dockerfile that follows the container dependencies standard (`ARG NODE_VERSION` with no default, the version only in `.nvmrc`) could not build in `test-in-image` before: the image resolved to `node:-bookworm-slim` (w-ui PR #113). `shared-ci-design-system.yml` and `shared-ci-astro.yml` already default `node-version-file` to `.nvmrc`, so their callers get it without changes; a missing file only logs a warning. `shared-ci-node.yml` and `shared-ci-vite-react.yml` gain `node-version-file` with an empty default, so existing callers are unchanged.

### Adoption

- Repositories that call `shared-ci-node.yml` or `shared-ci-vite-react.yml` with a Dockerfile that declares `ARG NODE_VERSION`: pass `node-version-file: .nvmrc`. Callers of `shared-ci-design-system.yml` and `shared-ci-astro.yml` have nothing to do.

## 1.14.1 (2026-12-07)

- repo-sync counts a website as published when its server answers with any status below 500. An API's base path answers 404 or redirects, so the 1.12.0 probe listed the four backends as missing in the drift issue; only no answer (DNS, TLS, timeout) or a server error counts now.

## 1.14.0 (2026-12-07)

- `shared-dast-zap.yml` can scan behind the login. With `auth-login-url` it signs the environment's test account in (`DAST_AUTH_USERNAME`, `DAST_AUTH_PASSWORD`), hands its session to ZAP as a bearer token or a session cookie on every request to the target's host, and excludes the sign-out URL (`auth-exclude`). Without `auth-login-url` nothing changes.

### Adoption

- Apps that run DAST: create a test account in each scanned environment (non-admin, seeded data, its own tenant), store its credentials as the environment secrets `DAST_AUTH_USERNAME` and `DAST_AUTH_PASSWORD`, and pass them to `shared-dast-zap.yml` with `auth-login-url` (and the `auth-token-*` inputs if the login does not answer a JSON `access` token). Until then, list the unauthenticated scan as a gap in the adoption table.

## 1.13.0 (2026-12-07)

- **Release image tags.** New `shared-release-image-tags.yml`, the second job of a flow repository's `release.yml`: it adds `vX.Y.Z-rc.N` to the images the `stg` CD pushed for that commit (waiting for the build of the same push) and, on `main`, `vX.Y.Z` to the same digests, without rebuilding, so production gets exactly what staging ran. It never moves a version tag that points at another digest.

### Adoption

Flow repositories that publish images with `shared-cd-docker-publish.yml` add the `images` job to their `release.yml` (caller in `docs/shared-workflows.md`, "shared-release-flow.yml"), listing their images in `images` when there is more than the repository image. Repositories without images have nothing to do.

## 1.12.0 (2026-12-07)

- **Automatic release of the flow repositories.** New `shared-release-flow.yml`: on each push to `stg` it publishes the pre-release `vX.Y.Z-rc.N` computed from the titles of the PRs merged into `dev`; on each push to `main` it publishes `vX.Y.Z`, the version of the last pre-release, and opens `chore(release): vX.Y.Z` into `dev` with the changelog section and the version file. It refuses a release on `main` without a pre-release on `stg`, and before the first `1.x` release the version is `1.0.0`, as the release standard says.
- **Scheduled workflows no longer depend on GitHub's schedule.** New `schedulers/dispatch/`: systemd timers on the build host dispatch the daily repo-sync dry run and the hourly `merge-release-upgrades.yml` as the new `lumina-w-scheduler` App (Actions only, this repository only). A dispatched full dry run now updates the drift issue like the scheduled one; the drift issue lists `merge-release-upgrades.yml` when it last succeeded more than 3 hours ago, and its new `watch-repo-sync` job fails when repo-sync last succeeded more than 26 hours ago. On 2026-12-07 GitHub ran the 20-minute schedule twice and the daily dry run not at all.
- **Websites are set only when they respond.** repo-sync leaves a repository's website unchanged while the URL in `rules/repo-metadata.json` does not answer, and lists it in the drift issue, so no About links to a site that is not published.
- **This repository meets its own documentation standard.** New `AGENTS.md`; `README.md` follows the template (title, description, badges, Overview, Stack, Getting started, Documentation, Security, License); `CONTRIBUTING.md` says who reviews what; `ci.yml` checks the repository (`check-repository: true`). `ROADMAP.md` keeps only this repository's pending work.

### Adoption

Flow repositories (`dev -> stg -> main`) replace their manual `shared-release.yml` caller with a `release.yml` that runs on push to `stg` and `main` and calls `shared-release-flow.yml` at this tag, passing `RELEASE_APP_PRIVATE_KEY` (caller in `docs/shared-workflows.md`, "shared-release-flow.yml"). Main-only repositories have nothing to do.

### Build host

The owner creates the `lumina-w-scheduler` App and installs the timers as root: `schedulers/dispatch/README.md`, "Installing".

## 1.11.3 (2026-12-07)

- Docs: callers in the personal account repos (`personal_repos`) pass secrets by name, never with `secrets: inherit`, which GitHub only honours within one organization: `nullbreach`'s auto-merge failed with the key missing although repo-sync had copied it.

## 1.11.2 (2026-12-07)

- `merge-release-upgrades.yml` and `propagate-release.yml` go on with the organization's repos when the App token for the personal account cannot be minted (its installation has not accepted new permissions yet): only the personal repos fail, each reported with what to do. The v1.11.1 merge run stopped before any repo because of it.

## 1.11.1 (2026-12-07)

- `release.yml` dispatches `merge-release-upgrades.yml` right after each release with the new `wait-minutes` input (45): it passes over the repos every 2 minutes while an upgrade PR still waits for its checks. The 20-minute schedule stays as a fallback; GitHub ran it twice in 24 hours on 2026-12-07, so the v1.11.0 upgrade PRs sat green and unmerged.
- Every release folds stray adoption issues into the single `Adopt engineering-standards` issue, not only a release with `### Adoption` (v1.11.0 had none, so the per-release issues stayed open).
- `docs/agent-standard.md` and `docs/claude-git-flow.md` are Prettier-clean, and CI checks it: their verbatim copies failed `format:check` in w-ui and mikairo-ui, which run Prettier over every Markdown file.
- `scripts/docs_toc.py` (and its copy in `shared-docs-check.yml`) keeps the blank line Prettier puts on each side of the table of contents, so both tools accept the same file.

## 1.11.0 (2026-12-07)

Closes the refinement of the standards flow: source and versioning, release, propagation, adoption, copies, instruction sync, enforcement and identities.

- **Versioning.** The version is no longer bumped by hand: the new `version.yml` sets it in each PR into `main` from the PR title (`!` or `BREAKING CHANGE` major, `feat` minor, anything else patch) with `scripts/next_version.py`, and commits it as `lumina-w-release`. Changelog entries go under `## Unreleased`.
- **One part, one PR.** Every change of a part of the standards accumulates in one PR that merges once: one release and one round of upgrade PRs, not one per change.
- **One upgrade PR carries everything mechanical.** Besides the workflow refs, `propagate-release.yml` now:

  | File | Change |
  |---|---|
  | `.agents/agent-standard.md` | Recopied from the tag; created when missing |
  | `.claude/shared-git-flow.md` | Recopied from the tag where it exists |
  | `renovate.json` | Renovate preset pinned to the tag (forward only); created from the template when missing, which makes the Renovate onboarding PRs unnecessary |
  | `.devcontainer/install-standards.sh` | `STANDARDS_REF` moved to the tag (forward only) |
  | `.github/dependabot.yml` | Deleted: Renovate replaces it and both opened the same updates |

- **Merging generated PRs.** `merge-release-upgrades.yml` accepts exactly those changes (each verified against the tag) and also merges the `chore/sync-global-instructions` PR of `wavival-coding-config` while it touches only `claude/CLAUDE.md`, since automerge leaves `lumina-w-release` PRs alone.
- **One adoption issue per repo.** A release with `### Adoption` adds its section to the single open `Adopt engineering-standards` issue; older open adoption issues, including the per-release ones, are folded into it and closed.
- **Renovate preset.** The `engineering-standards` npm package (the two OS repos) is proposed as soon as released; its workflow refs and the preset pin stay with `propagate-release.yml`, which the code owner review lets through. `templates/renovate/renovate.json` pins the preset.
- **Identities.** `docs/shared-workflows.md` gets the table of which identity does what. Claude Code Review skips the generated PRs (`lumina-w/agents` #128).
- CONTRIBUTING "Releasing", the release standard and `CLAUDE.md` describe the new flow; the outdated "minor while 0.x" table is gone.

### Owner

1. `lumina-w-release` App: give it the repository permissions "Checks: read" and "Commit statuses: read" and accept them on the installation. `merge-release-upgrades.yml` asks for both and fails every run without them ("The permissions requested are not granted to this installation").
2. Let repository actors set the custom properties: repo-sync is refused with "Actor doesn't have permissions to edit properties" (HTTP 422) while only the organization can edit them.

   ```sh
   gh api --method PATCH orgs/lumina-w/properties/schema --input - <<'JSON'
   {"properties": [
     {"property_name": "product", "value_type": "single_select", "values_editable_by": "org_and_repo_actors", "allowed_values": ["luminaw", "os", "terracore", "okroot", "mikairo"]},
     {"property_name": "kind", "value_type": "single_select", "values_editable_by": "org_and_repo_actors", "allowed_values": ["backend", "frontend", "landing", "docs", "library", "tooling"]},
     {"property_name": "flow", "value_type": "single_select", "values_editable_by": "org_and_repo_actors", "allowed_values": ["dev-stg-main", "main-only"]},
     {"property_name": "lifecycle", "value_type": "single_select", "values_editable_by": "org_and_repo_actors", "allowed_values": ["active", "maintenance", "archived"]}
   ]}
   JSON
   ```

## 1.10.0 (2026-12-07)

- **Personal account repos**: `.github/repo-sync.config.yml` gets `personal_repos`, flow repos that stay in the owner's personal account (`wavival/wavival.dev`, `wavival/nullbreach`). `repo-sync.yml`, `propagate-release.yml` and `merge-release-upgrades.yml` cover them with tokens minted for the Apps' installation on that account. Organization-only features are left out for them: push allowlist, review bypass for apps, custom properties and the managed About.
- `repo-sync.yml` copies the organization's shared Actions secrets and variables (`AUTOMERGE_APP_*`, `RELEASE_APP_*`, `STANDARDS_READ_APP_*`, `NPM_PACKAGES_TOKEN`, `AGENT_TRUSTED_BOTS`) into the personal repos on every applying run, since organization secrets never reach a repo outside the organization. Values are passed to `gh` on stdin, and a value this repo cannot see is reported, never written empty.

### Owner

1. Done on 2026-12-07: the three Apps are public and installed on the `wavival` account for `wavival.dev` and `nullbreach`; `lumina-w-repo-sync` has Secrets and Variables: write.
2. Check that the organization secrets and variables listed above are visible to `engineering-standards` (repository access "All repositories", or this repo selected). Anything it cannot see is reported in the repo-sync summary.

## 1.9.1 (2026-12-07)

- `repo-sync.yml` spends far less of the `lumina-w-repo-sync` App's hourly API quota, which ran out during the 1.9.0 apply and left the last repositories unapplied:
  - new `scope` input; `release.yml` passes `metadata` when a release changes only `rules/repo-metadata.json`, so branch protection and repo settings are not read or written;
  - GETs use an ETag cache kept between runs (`actions/cache`): unchanged resources answer 304, which does not count against the quota;
  - workflow files are read by blob sha, once per distinct file across `dev`, `stg` and `main`;
  - a run that hits the quota waits for the reset (timeout raised to 90 minutes) instead of failing halfway;
  - the duplicate dry run on pushes to `main` is gone; the summary reports the requests made.

## 1.9.0 (2026-12-07)

- **Websites**: every repository has its own, set even before the site is live (1.8.0 used the product's main URL for the ones without a site) (`docs.luminaw.co` pages for tooling, `docs.okroot.co`, `docs.mikairo.co`, `ui.luminaw.co`, `ui.mikairo.co`, the API base URL for backends). The tests fail on a missing website.
- **Documentation checks**: `shared-docs-check.yml` gets a `content` job (`scripts/docs_check.py`) that checks links and anchors, external URLs (401 fails: staff-only URLs are never links), `.env.example` against the docs, documented `npm`/`pnpm`/`yarn` scripts and `make` targets, the required files of the repository's kind and the README title and description from `rules/repo-metadata.json`, and warns about paragraphs over 6 lines. Warnings only until the caller sets `enforce: true`. New inputs: `enforce`, `link-ignore`, `check-repository`.
- **Format for reading**: the Documentation Standard and the agent standard prefer tables, numbered lists and bullets to running prose; paragraphs of at most 6 lines.
- **Renovate**: the preset no longer merges by itself (`platformAutomerge: false`). Patch, minor, digest and pin updates open on a `renovate/auto-` branch, and `automerge-dev.yml` and `automerge-main.yml` arm those PRs as `lumina-w-automerge`; majors and `0.x` minors wait for review. New template `templates/renovate/renovate.json`.

### Adoption

1. Add `renovate.json` from `templates/renovate/renovate.json` (keep repository-specific `customManagers` if it already has one) and delete `.github/dependabot.yml`.
2. Run `python3 scripts/docs_check.py --enforce` from this release, fix what it reports (missing required files, README title and description, broken links, `.env.example`), then set `enforce: true` on the `shared-docs-check.yml` caller.
3. Recopy `.agents/agent-standard.md` from this release.

### Owner

1. Install the Renovate GitHub App (`https://github.com/apps/renovate`) on the `lumina-w` organization, all repositories.
2. If not done yet, the custom properties steps of 1.5.0.

## 1.8.0 (2026-12-07)

- Topics follow a fixed order: organization (`luminaw`, was `lumina-w`), product, type (`backend`, `frontend`, `library`, `tooling`), category (`api`, `pwa`, `page`, `docs`, `design-system`, or `standards`, `ai-agents`, `config` for tooling), stack, then up to four custom topics. `landing-page`, `documentation` and `ui-library` are replaced by type plus category.
- Every repository has a website that answers: the ones that were pending now use the product's main public URL (a backend, its app) until their collaborator docs page under `https://docs.luminaw.co/` exists. The tests fail on a missing website.
- Documentation Standard, "Repository metadata": topic order table and the website order of preference; staff-only URLs are never a website.

## 1.7.0 (2026-12-07)

- `CONTRIBUTING.md`, here and in `templates/docs/`, gets a "Branches and commits" section: the branch name format and types, the commit format, and every commit type and scope with what it is for, in tables. A new test keeps both files identical to `rules/flow.json` (`branch_naming`) and `rules/commit-format.env`. The Documentation Standard makes the section mandatory in every repository's `CONTRIBUTING.md`.
- `docs/claude-instructions.md` listed 12 commit scopes while the hooks accept 16; it now lists `seo`, `a11y`, `billing` and `release` too and names its source.

### Adoption

1. Copy the "Branches and commits" section of `templates/docs/CONTRIBUTING.md` into the repository's `CONTRIBUTING.md` unchanged (create the file from the template if it has none), then run `docs_toc.py --fix`.

## 1.6.0 (2026-12-07)

- The product's UI library is the only source of its interface, for people and every AI agent. `docs/agent-standard.md` gets a "User interface" section and the React Design System Standard a "Using the library in a product" section: every repository that renders an interface (application, page, docs site, backend templates and emails) builds it only from its library (`@lumina-w/w-ui` for Lúmina W-branded surfaces, `@lumina-w/<product>-ui` otherwise); no custom component, look-alike, fork, own CSS, hard-coded value or style override in a product; a missing component is proposed as an issue in the library, built there only after the owner approves it, released and then used, never built in the product, not even temporarily. TerraCore and OKroot, with no library yet, keep their existing components and propose new ones as the first pieces of their own library.
- Inside a library, a new component is composed only from the foundation tokens and the existing atoms and molecules, never with one-off styles; a missing value is added to the foundations first (React Design System Standard, section 3).

### Adoption

1. Recopy `.agents/agent-standard.md` from this release.

## 1.5.0 (2026-12-07)

- New `rules/repo-metadata.json`: product, kind, component, one-sentence summary, website, stack and extra topics of every repository repo-sync manages, with the closed vocabularies (products, kinds, stack topics, lifecycles). The tests fail when a managed repository has no entry or an entry breaks the format.
- `repo-sync.yml` applies it to every managed repository: the About description `<Product> <Component>: <summary>`, the website (a `null` website is pending and left alone), the topics, private vulnerability reporting on, and the custom properties `product`, `kind`, `flow` and `lifecycle`. The daily dry run reports description, website, topics and private vulnerability reporting drift. Custom properties are reported, never fail the run, until the organization schema and the App permission exist.
- `release.yml` dispatches repo-sync when `rules/repo-metadata.json` changes.
- Documentation Standard, new "Repository metadata" section with the format of each field.

### Owner

1. Create the organization custom properties schema (Settings, Custom properties, or the command below), all single select and not required (GitHub refuses a default value on a property that is not required; repo-sync sets `lifecycle` on every repository):

   ```sh
   gh api --method PATCH orgs/lumina-w/properties/schema --input - <<'JSON'
   {"properties": [
     {"property_name": "product", "value_type": "single_select", "allowed_values": ["luminaw", "os", "terracore", "okroot", "mikairo"]},
     {"property_name": "kind", "value_type": "single_select", "allowed_values": ["backend", "frontend", "landing", "docs", "library", "tooling"]},
     {"property_name": "flow", "value_type": "single_select", "allowed_values": ["dev-stg-main", "main-only"]},
     {"property_name": "lifecycle", "value_type": "single_select", "allowed_values": ["active", "maintenance", "archived"]}
   ]}
   JSON
   ```

2. Give the `lumina-w-repo-sync` App the repository permission "Custom properties: read and write" and accept it on the installation. Then dispatch `gh workflow run repo-sync.yml --ref v1.5.0 -f dry_run=false` once.

## 1.4.0 (2026-12-07)

- Agents tell the person operating them as soon as a PR waits on a person (code owner review, approval, promotion into `stg` or `main`, a merge only the owner makes), with the direct link and what it needs; the PR is handed over ready (checks finished, branch up to date, description complete), and a missing `stg -> main` promotion PR is opened first. In CI the agent requests the code owner's review and comments the link on the issue (`docs/agent-standard.md`, "Merging"). The owner's instructions add that a task ending with several such PRs closes with their list (`docs/claude-instructions.md`). PRs that needed the owner's review sat unnoticed until she found them.
- License rule: every product repository and every UI library, current or future, is proprietary; MIT stays only for `engineering-standards`, `agents` and `wavival-coding-config`, and a new repository is MIT only by the owner's decision.

### Adoption

1. Recopy `.agents/agent-standard.md` from this release.

## 1.3.0 (2026-12-07)

- The Documentation Standard now defines every documentation file, not only the table of contents: the files each kind of repository has (backend, frontend, landing, docs, library, tooling), the sections of `README.md` and `AGENTS.md`, a `CLAUDE.md` that imports only `AGENTS.md`, the agent standard and the git flow and adds only critical and Claude-specific notes, a mandatory `SECURITY.md` per repository with private vulnerability reporting, `CONTRIBUTING.md`, `CHANGELOG.md` and the `docs/` folder (architecture, ADRs, runbooks).
- License rule: every product repository, its docs and UI libraries are proprietary to Lúmina W (all rights reserved); repositories that are not exclusive to a product (`engineering-standards`, `agents`, `wavival-coding-config`) are MIT.
- New `templates/docs/`: `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `licenses/PROPRIETARY`, `licenses/MIT`, `docs/architecture.md`, `docs/adr/000-template.md` and `docs/runbooks/template.md`. `templates/agents/AGENTS.md` gains the Architecture map, Conventions, Testing and Related repositories sections and the format and table of contents commands; `templates/agents/CLAUDE.md` gains the Critical and Claude Code sections.
- This repository gets its `SECURITY.md`. What it still lacks against the standard is in `ROADMAP.md`.
- `scripts/docs_toc.py` repairs a `## Contents` section whose closing marker is missing instead of adding a second one.

### Adoption

1. Follow "Adopting it in a repository" in `docs/engineering-standard/documentation-standard.md`: add the missing required files from `templates/docs/` and `templates/agents/`, move misplaced content (commands into `AGENTS.md`, repeated rules out, `CLAUDE.md` down to critical and Claude-specific notes), and set `LICENSE` from the standard's table.
2. Run `python3 <engineering-standards>/scripts/docs_toc.py --fix`.

## 1.2.0 (2026-12-07)

- New `docs/engineering-standard/documentation-standard.md`, for every repository including this one: every tracked Markdown file with two or more `##` sections carries a `## Contents` table right after its introduction, listing its `##` and `###` headings, generated between `<!-- toc -->` and `<!-- tocstop -->` and never written by hand. `CHANGELOG.md` is exempt.
- New `scripts/docs_toc.py` (Python standard library only) writes the tables with `--fix` and checks them without it; it ships in the package (`scripts/` added to `files`).
- New `shared-docs-check.yml` runs the check on every tracked Markdown file and fails with the files to fix; it embeds `scripts/docs_toc.py`, and a test fails when the two differ. This repo's `ci.yml` calls it.
- Every Markdown file of this repository with two or more sections has its table, `docs/agent-standard.md` and `docs/claude-instructions.md` included, so the copies in the consumers and in `wavival-coding-config` get it too. The agent standard tells agents to regenerate the table after changing a heading.

### Adoption

1. Add a `docs` job calling `shared-docs-check.yml` to the repo's PR checks (pass `exclude` for generated or vendored Markdown) and make it required. Copy the caller from `docs/shared-workflows.md`, "`shared-docs-check.yml`".
2. Run `python3 <engineering-standards>/scripts/docs_toc.py --fix` from the repository root (`node_modules/@lumina-w/dev-standards` or `.lumina/engineering-standards`, as installed) and commit the tables it writes.
3. Recopy `.agents/agent-standard.md` from this release.

## 1.1.0 (2026-12-07)

- Times and dates for people are in Colombia time. `docs/claude-instructions.md` gets a "Times and dates" section: every time given to the owner (chat, issue and PR comments, reports) is in `America/Bogota` (UTC-5) with the zone written next to it, UTC values from tools and logs are converted first, and UTC stays only in cron expressions, code, logs and stored timestamps. `docs/agent-standard.md`, "Language and writing", makes the same rule a team rule for anything written for people in a repository. Agents reported times in UTC, which the owner had to convert by hand.

### Adoption

1. Recopy `.agents/agent-standard.md` from this release (byte-for-byte; formatters must keep skipping `.agents/`).

## 1.0.1 (2026-12-06)

- `propagate-release.yml` adapts each caller to the 1.0.0 secrets in the upgrade PR itself: in every job that calls this repo it drops `PROMOTE_TOKEN`, `DEV_STANDARDS_DEPLOY_KEY` and `BRANCH_PROTECTION_TOKEN` and adds `AUTOMERGE_APP_PRIVATE_KEY` (auto-merge, promotion, update-behind) or `RELEASE_APP_PRIVATE_KEY` (main-only release) where missing; `secrets: inherit` is left alone. The 1.0.0 upgrade PRs only changed the refs, so the callers that still passed the dropped secrets failed to start their commit lint, PR title, auto-merge and promotion runs.
- An upgrade whose refs cross a major version is breaking even when the tag's own changelog section is not, so its PR waits for review.

## 1.0.0 (2026-12-06)

BREAKING: the first stable release. From here a change a caller must adapt to is a new major version.

- No workflow uses a personal token any more; each automation acts as its own GitHub App and fails with an explicit error when its credentials are missing, with no fallback to another identity:
  - `automerge-dev.yml`, `automerge-main.yml` and `shared-promote-dev-to-stg.yml` require `AUTOMERGE_APP_PRIVATE_KEY` (the `lumina-w-automerge` App) and no longer declare `PROMOTE_TOKEN`.
  - `shared-release-main-only.yml` requires `RELEASE_APP_PRIVATE_KEY` and creates the tag and the release with the `lumina-w-release` App, so tag workflows still run; it no longer declares `PROMOTE_TOKEN` and its job needs only `contents: read`.
  - `repo-sync.yml` runs only as the `lumina-w-repo-sync` App; the `BRANCH_PROTECTION_TOKEN` fallback is gone.
  - This repo's own `automerge.yml` passes the App key instead of `PROMOTE_TOKEN`.
- `shared-commitlint.yml`, `shared-pr-title.yml` and `shared-validate-pr-base.yml` no longer declare `DEV_STANDARDS_DEPLOY_KEY`, unused since 0.27.0.
- `docs/claude-git-flow.md` and `rules/` describe the App identities only (the `dev` allowlist text was still the one from before 0.25.0).
- This repo stops tracking how other repositories adopt it: `ROADMAP.md` keeps only its own pending work, `docs/adoption-checklist.md` keeps only the definition of adopted, and the per-repository tables leave `README.md` and `docs/shared-workflows.md`. The README introduction describes the repository as it is.

### Adoption

1. Pass `AUTOMERGE_APP_PRIVATE_KEY: ${{ secrets.AUTOMERGE_APP_PRIVATE_KEY }}` to `automerge-dev.yml` or `automerge-main.yml` and to `shared-promote-dev-to-stg.yml`, and `RELEASE_APP_PRIVATE_KEY: ${{ secrets.RELEASE_APP_PRIVATE_KEY }}` to `shared-release-main-only.yml`.
2. Remove `PROMOTE_TOKEN` and `DEV_STANDARDS_DEPLOY_KEY` from every caller's `secrets:`: a secret the called workflow does not declare fails the run.
3. Recopy `.claude/shared-git-flow.md` from this release.

### Owner

Once every caller is on 1.0.0, delete the organization secrets `PROMOTE_TOKEN` and `BRANCH_PROTECTION_TOKEN`, every repository's `DEV_STANDARDS_DEPLOY_KEY` secret and this repository's deploy keys. Nothing in 1.0.0 reads them.

## 0.36.0 (2026-12-06)

- New `shared-update-behind-prs.yml`: on every push to the base branch it updates (merges the base into) each open PR into it that is behind, and on `pull_request` opened, reopened or ready for review it updates that PR. Branch protection requires a PR to be up to date, so each merge left the other PRs `BEHIND` and their auto-merge stalled until a person or an agent pressed "Update branch". It runs as `lumina-w-automerge`, so the new commit triggers the PR's checks; drafts, fork PRs and PRs labelled `no-auto-update` are skipped, and a conflict is left for a person with a warning. This repo calls it from `update-behind-prs.yml`.

### Adoption

1. Add `.github/workflows/update-behind-prs.yml` calling `shared-update-behind-prs.yml` on `push` to the integration branch (`dev` in flow repos, `main` in main-only repos) and on `pull_request` into it with `types: [opened, reopened, ready_for_review]`, passing `AUTOMERGE_APP_PRIVATE_KEY: ${{ secrets.AUTOMERGE_APP_PRIVATE_KEY }}`. Copy the caller from `docs/shared-workflows.md`, "`shared-update-behind-prs.yml`".

## 0.35.1 (2026-12-06)

- `ROADMAP.md`, "Make engineering-standards private": the owner decided this repo stays public for now; going private is postponed until every consumer goes private too. No rule or workflow changes.

## 0.35.0 (2026-12-06)

- New `docs/engineering-standard/path-standard.md`, for every repository including this one: code imports through the `@/` alias of `src/` (JavaScript, TypeScript, Astro, Vue, Svelte, MDX, CSS), Python imports are absolute, Markdown links start at the repository root, shell scripts compute their root; a parent-relative path (`../`) is never written. A line that cannot avoid one carries the `allow-parent-path` marker; the only one today is `setup.sh` building relative symlink targets.
- New `shared-no-parent-paths.yml`, which enforces it on every tracked file; this repo's `ci.yml` calls it. `configs/eslint/base.cjs` and every starter's ESLint config forbid relative imports (`no-restricted-imports`).
- This repo follows it: Markdown links rewritten from the repository root, the hooks and runner installers compute their root without `../`, the commitlint test requires from the package root, and the starters map `@/` (tsconfig plus Vite or Vitest; the design system runs `tsc-alias` after emitting declarations).
- The agent standard tells agents never to write a parent-relative path.

### Adoption

1. Add a `paths` job calling `shared-no-parent-paths.yml` to the repo's PR checks (pass `exclude` for generated or vendored paths) and make it required.
2. JavaScript and TypeScript: map `@/` to `src/` in `tsconfig.json` and in Vite or Vitest, rewrite relative imports to `@/`, and add the `no-restricted-imports` pattern `^\.{1,2}/` to the ESLint config (or extend `configs/eslint/base.cjs`). A library that emits declarations with `tsc` adds `tsc-alias`.
3. Python with ruff: `[tool.ruff.lint.flake8-tidy-imports] ban-relative-imports = "all"` with `TID252` selected, and rewrite relative imports as absolute.
4. Markdown: rewrite parent-relative links from the repository root (`/docs/x.md`), or as full URLs when they point at another repository.
5. Recopy `.agents/agent-standard.md` from this release.

## 0.33.0 (2026-12-06)

- New `merge-release-upgrades.yml`: every 20 minutes it merges, as `lumina-w-release`, the open `chore/engineering-standards-v*` upgrade PRs that `propagate-release.yml` opened, once every check is green (updating the branch first when it is behind). GitHub honours the code owner review bypass of `lumina-w-release` only when that app merges the PR itself, not through auto-merge, so the v0.32.0 upgrade PRs of luminaw-os-back and luminaw-os-front stayed blocked waiting for the owner. It skips breaking upgrades and any PR whose diff is more than engineering-standards refs changing version, so a commit pushed onto an upgrade branch never merges without review.

## 0.32.0 (2026-12-06)

- New `docs/engineering-standard/security-testing-standard.md`, approved by the owner: SAST and DAST by repository type (app, page, docs, library), the manual permission review before an app's `stg` to `main` promotion, and how findings are triaged and fixed. Section 6 of the Engineering Standard points to it.
- New `shared-dast-zap.yml`: OWASP ZAP against a deployed https URL, `mode: baseline` (passive, pages, docs and apps) or `mode: full` (active, apps, staging only: refused unless `non-production: true`). With the optional `DAST_BYPASS_HEADER` secret every request carries `X-Lumina-Security-Scan`, which each Cloudflare zone's WAF skip rule matches. Third-party ZAP actions pinned by commit. Informational by default; findings go to the job summary, an artifact and one issue per target.

### Adoption

1. Call the SAST workflows the repository's type needs (security testing standard, section 2), with a weekly schedule besides the PR triggers.
2. Apps: call `shared-dast-zap.yml` with `mode: baseline` after each staging deploy and `mode: full` plus `non-production: true` weekly against staging. Pages and docs: `mode: baseline` after each deploy and weekly against the published site. Pass `DAST_BYPASS_HEADER: ${{ secrets.DAST_BYPASS_HEADER }}`.
3. Before the first DAST run, the owner creates the organization secret `DAST_BYPASS_HEADER` and, in every Cloudflare zone, a WAF custom rule that skips rate limiting and Bot Fight Mode when that header carries that value.

## 0.31.0 (2026-12-06)

Owner decisions of 2026-12-06 on how the standard applies before per-repo adoption reopens (ROADMAP, "Finish the standard before any more per-repo adoption"):

- New `templates/devcontainer/install-standards.sh`: a repository with no root `package.json` installs layer 1 and layer 2 from its dev container's `postCreateCommand`. It clones the pinned release into the gitignored `.lumina/engineering-standards` and runs `setup.sh --claude`, so the hook symlinks are relative to the repo and work in the container and on the host. README "Repos without a root `package.json`", container dependencies standard and adoption checklist updated.
- Documentation repos carry the shared git flow copy and the same `CLAUDE.md` imports as every flow repo; main-only repos carry `AGENTS.md`, the agent standard copy and `.claude/settings.json`, import only `@AGENTS.md`, and w-ui, mikairo-ui and `.github` get `automerge.yml` (agent standard, "How a repository carries it").

## 0.30.2 (2026-12-06)

- New `docs/adoption-checklist.md`: the end-to-end flows to run in a repository to call it adopted, and the state of `luminaw-os-back` and `luminaw-os-front` after their container adoption, with the gaps left (agent and git flow copies, automerge App key, `CODEOWNERS`, unprocessed adoption issues).

## 0.30.1 (2026-12-06)

- `release.yml` dispatches the repo-sync apply only when the release changes `rules/flow.json`, `rules/main-only.json`, `.github/repo-sync.config.yml` or `.github/workflows/repo-sync.yml` since the previous tag; a manual dispatch of `release.yml` always applies. Six releases in 30 minutes on 2026-12-06 each ran a full apply, spent the `lumina-w-repo-sync` App's hourly API quota, and the 0.30.0 apply failed with every call rate limited.

## 0.30.0 (2026-12-06)

- `automerge-dev.yml`, `automerge-main.yml` and `shared-promote-dev-to-stg.yml` mint a token of the `lumina-w-automerge` GitHub App (organization variable `AUTOMERGE_APP_CLIENT_ID`, secret `AUTOMERGE_APP_PRIVATE_KEY`, new optional `workflow_call` secret), scoped to the calling repository, and arm auto-merge, open and merge the promotion with it. `PROMOTE_TOKEN`, the owner's token that every workflow on `dev` can read, is now only the fallback, with a warning, while a caller does not pass the App key; it is no longer required. `rules/flow.json` admits `lumina-w-automerge` on `dev` and `stg`, `rules/main-only.json` on `main`; `main` of a flow repo still admits only the owner (agent identity plan, ROADMAP item 1).

### Adoption

1. Pass `AUTOMERGE_APP_PRIVATE_KEY: ${{ secrets.AUTOMERGE_APP_PRIVATE_KEY }}` in the `secrets:` of the caller of `automerge-dev.yml` or `automerge-main.yml`, and of `shared-promote-dev-to-stg.yml` in a flow repo. Keep `PROMOTE_TOKEN` there for now: it is the fallback until every repo passes the App key.
2. In a flow repo, recopy `docs/claude-git-flow.md` of v0.30.0 to `.claude/shared-git-flow.md`.
## 0.29.2 (2026-12-06)

- `ROADMAP.md`, "Make engineering-standards private": the read-only App `lumina-w-standards-read` exists with its organization secret and variable; callers adopt the secret only with their migration, after the per-repo rollout freeze lifts. No rule or workflow changes.

## 0.29.1 (2026-12-06)

- `shared-commitlint.yml`, `shared-pr-title.yml` and `shared-validate-pr-base.yml` mint the read-only token only when both the organization variable `STANDARDS_READ_APP_CLIENT_ID` and the secret `STANDARDS_READ_APP_PRIVATE_KEY` reach the job. Before, setting the variable alone made every caller that does not pass the secret fail at the token step; now such a caller keeps reading this public repo anonymously.

## 0.29.0 (2026-12-06)

- Owner review of CI changes. `rules/flow.json` (`dev`) and `rules/main-only.json` (`main`) gain `require_code_owner_reviews` and `pull_request_bypass_apps: ["lumina-w-release"]`. repo-sync turns on code owner review, with that bypass app, on each branch whose `CODEOWNERS` covers `/.github/workflows/`, and leaves it off (saying so in the plan) until it does; the drift check compares both. A PR that changes `.github/workflows/`, `.github/actions/` or `CODEOWNERS` then waits for the owner's approval instead of auto-merging, so no workflow an agent writes lands unreviewed (agent identity plan, ROADMAP item 2). New canonical file `templates/codeowners/CODEOWNERS`; this repo carries it as `.github/CODEOWNERS`.
- `automerge-dev.yml` and `automerge-main.yml` skip PRs opened by `lumina-w-release[bot]`: `propagate-release.yml` already arms the upgrade PRs with that App, and arming them again with `PROMOTE_TOKEN` would make the owner's token the merger, which the code owner review does not exempt.

### Adoption

1. Copy `templates/codeowners/CODEOWNERS` from engineering-standards v0.29.0 to `.github/CODEOWNERS`, unchanged. This PR itself is the last workflow change that merges without the owner's review: after the next repo-sync run, every PR that touches `.github/workflows/` waits for the owner.
2. In a flow repo, recopy `docs/claude-git-flow.md` of v0.29.0 to `.claude/shared-git-flow.md`.
## 0.28.1 (2026-12-06)

- `ROADMAP.md`, "Make engineering-standards private": public consumers cannot call reusable workflows from a private repo, so this repo can only go private with (or after) every consumer, and pnpm/Docker installs of `github:lumina-w/engineering-standards` need credentials. No rule or workflow changes.

## 0.28.0 (2026-12-06)

- `shared-commitlint.yml`, `shared-pr-title.yml` and `shared-validate-pr-base.yml` can read this repo once it is private. When the organization variable `STANDARDS_READ_APP_CLIENT_ID` is set, they mint a GitHub App token scoped to `lumina-w/engineering-standards` with `contents: read` (secret `STANDARDS_READ_APP_PRIVATE_KEY`, passed by the caller) and rewrite every git URL of this repo to HTTPS with that token, so the `dev-standards-ref` clones, the branch policy clone and `npm ci` of a `git+ssh` dependency all work. While the variable is unset, nothing changes: the repo is read anonymously.
- `ROADMAP.md`: "Make engineering-standards private", what must be ready before the switch.

### Adoption

Pass the new secret to the shared commitlint, PR title and validate-base workflows: `STANDARDS_READ_APP_PRIVATE_KEY: ${{ secrets.STANDARDS_READ_APP_PRIVATE_KEY }}` under `secrets:` (and drop `DEV_STANDARDS_DEPLOY_KEY` there). It is harmless before the App exists.

## 0.27.0 (2026-12-06)

- `shared-commitlint.yml` and `shared-pr-title.yml` with `install-dependencies: true` no longer load `DEV_STANDARDS_DEPLOY_KEY` into an SSH agent (`webfactory/ssh-agent`) before `npm ci`: npm fetches a `git+ssh` dependency on this public repo over HTTPS with no key (checked with SSH disabled). The secret is still declared (also in `shared-validate-pr-base.yml`) so callers that pass it keep working, but no workflow reads it. On 2026-12-06 it stopped authenticating in every consumer when the owner deleted their personal GitHub SSH key, so it held that key and not a read-only deploy key.
- Docs: README "Access" now says the repo is public and needs no key, and that a private repo would need a GitHub App token, never a personal key. `CONTRIBUTING.md` and `docs/shared-workflows.md` match.

### Adoption

Remove `DEV_STANDARDS_DEPLOY_KEY` from the caller's `secrets:` of the shared commitlint, PR title and validate-base workflows. The owner then deletes the `DEV_STANDARDS_DEPLOY_KEY` secret from the repo (and from its Dependabot secrets, if any).

## 0.26.0 (2026-12-06)

- `repo-sync.yml` mints its token from the `lumina-w-repo-sync` GitHub App (organization variable `REPO_SYNC_APP_CLIENT_ID`, secret `REPO_SYNC_APP_PRIVATE_KEY`) instead of `BRANCH_PROTECTION_TOKEN`, the owner's token, whose shared API quota made repo-sync fail on 2026-12-05 and 2026-12-06. Until both App credentials exist it falls back to `BRANCH_PROTECTION_TOKEN` with a warning, so nothing breaks while the owner adds them.

## 0.25.1 (2026-12-06)

- `shared-commitlint.yml`, `shared-pr-title.yml` (with `dev-standards-ref`) and `shared-validate-pr-base.yml` (with `enforce-branch-name`) clone this repo over anonymous HTTPS instead of `git@github.com:` with `DEV_STANDARDS_DEPLOY_KEY`. The repo is public, and the SSH clone started failing with `Permission denied (publickey)` in every consumer on 2026-12-06, failing commit lint and PR title on every PR. Callers change nothing; the secret is still read for `install-dependencies: true`, whose `npm ci` resolves a `git+ssh` dependency.

## 0.25.0 (2026-12-06)

- AI agents never merge into a default branch. `rules/flow.json` gives `dev` a `push_allowlist` (user `wavival`, app `lumina-w-release`) and `rules/main-only.json` gives `main` the same one; repo-sync applies both as branch protection `restrictions` and checks them for drift. The auto-merge workflows arm with `PROMOTE_TOKEN` (the owner's token), so a green PR still merges on its own; the `luminaw-agents` App, the identity every AI agent now uses, is in no allowlist, so GitHub refuses any merge it attempts.
- `automerge-main.yml` no longer falls back to the workflow token when `PROMOTE_TOKEN` is missing: `main`'s allowlist would refuse that merge and leave the PR open silently, so the job now fails with an error. **Caller check:** every main-only repo calling it must have `PROMOTE_TOKEN`.
- Docs: `docs/claude-instructions.md` (the global CLAUDE.md) no longer lets an agent merge or arm auto-merge in main-only repos; agents open PRs and stop. `docs/claude-git-flow.md`, `docs/agent-standard.md`, `docs/shared-workflows.md` and `README.md` say the same, and `ROADMAP.md` tracks the rest of the plan (an automerge App to replace `PROMOTE_TOKEN`, owner review on workflow changes, repo-sync on its App).

## 0.24.0 (2026-12-06)

- `shared-security-audit-python.yml`: new input `uv-lock`. With it, `pip-audit` audits the `uv.lock` of `working-directory` (exported with `uv export --frozen --all-groups`, checked with `--no-deps --disable-pip`) instead of a requirements file, which the container dependencies standard forbids in `uv` repos. Callers that do not set it are unchanged.

## 0.23.0 (2026-12-06)

- Runners: light and heavy slots per product. `runners/build-runner/` brings the build runner into this repo (it lived only on the build host): 4 light slots per product of 0.5 CPU and 512 MB, each job in a `--rm` container of the host user's rootless Docker with every capability dropped, the JIT config by environment, never on the command line. It replaces the single-slot `gha-listener-<product>.service`, under which light jobs of seconds queued 4 to 20 minutes behind image builds on mikairo-back.
- `runners/listener.sh` is shared by the build and image runners (`KIND=build` or `image`), replacing `runners/image-runner/listener.sh`. Image runners default to 2 slots of 2 CPU and 4 GB.
- Persistent caches: each image runner slot keeps its inner `/var/lib/docker` in a volume (base images and build cache, capped by `--cache-keep`, default 10 GB); each product's build runners keep pip and npm downloads in volumes the weekly rebuild empties.
- Runner standard: light and heavy slots, the shared `web` pool for the private page, docs and UI repos of every product (group `web-build`, no cache, the one exception to "never another product's runner"), build host sizing (8 vCPU and 32 GB recommended for two products) and the build runner install steps.
- `shared-ci-django.yml`, `shared-ci-vite-react.yml`, `shared-ci-astro.yml` and `shared-ci-design-system.yml`: new input `light-runner-label` for the `gate` job, default `runner-label`, so callers that do not set it are unchanged. Check names do not change.

### Build host

Copy `runners/` of this tag to the build host. Install the light slots first, per product: `bash runners/build-runner/install.sh --product <product> --group-id <id of <product>-build> --token-file /etc/image-runner/lumina-w.token` (it stops the old `gha-listener-<product>.service`). Then rerun `runners/image-runner/install.sh` with its current arguments to get the shared listener and the per-slot cache, and restart the image slots while they are idle (a restart stops the job a slot is running). On the current 2 vCPU host, keep the heavy slots small or move them to a larger host (see the runner standard, "Capacity").

## 0.22.0 (2026-12-06)

- `rules/flow.json`: `stg` and `main` gain `push_allowlist` (users `wavival`, no teams, no apps). `repo-sync.yml` applies it as the branch protection's `restrictions`, enforced for admins too, and the daily drift check compares it. Only the owner's account can push or merge into `stg` and `main` of a flow repo; the dev -> stg promotion keeps working because `PROMOTE_TOKEN` is the owner's token. The Claude GitHub App and every other app or bot account is refused by GitHub. `dev` and the main-only repos are unchanged.
- `ROADMAP.md`: what is left for a separate agent identity (machine user, its token for every agent, the owner's token off agent machines, `PROMOTE_TOKEN` exposure to workflows on `dev`, repo-sync on its App).

## 0.21.1 (2026-12-06)

- `propagate-release.yml` sends the `engineering-standards-release` `repository_dispatch` event to wavival-coding-config after every release, so its `sync-instructions.yml` copies `docs/claude-instructions.md` into `claude/CLAUDE.md` within minutes instead of at its next daily run. Needs wavival-coding-config's `sync-instructions.yml` to listen to that event (wavival-coding-config #18).
- `ROADMAP.md`: the owner's freeze on per-repo adoption until the standard is finished, the adoption audit of 2026-12-06 for every repo, and the decisions needed before rollout reopens.

## 0.21.0 (2026-12-06)

- `shared-ci-django.yml`: new inputs `python-version-file` and `build-args`. With `python-version-file: .python-version`, `test-in-image` and `docker-build` pass the file's content as the `PYTHON_VERSION` build argument to the image build and to every compose service, and export it so compose interpolation resolves. A Dockerfile that follows the container dependencies standard (`ARG PYTHON_VERSION` with no default) could not build in this workflow before. Both inputs default to empty, so existing callers are unchanged.

## 0.20.0 (2026-12-06)

- Image runner: `install.sh` installs `rebuild.sh` and enables `image-runner-rebuild.timer`, which rebuilds the runner image weekly from the latest `ghcr.io/actions/actions-runner` release and prunes the old images (label `org.lumina-w.image-runner=1`). The image was only built at install time, so the runner release went stale: it updated itself at the start of every job and would eventually be refused by GitHub.
- `CONTRIBUTING.md`: a change that must be installed on the build host says so in a `### Build host` subsection of its changelog section; `docs/runner-standard.md` says how the owner applies it. The runner standard's adoption table is brought up to date (2026-12-06).

### Build host

Copy `runners/image-runner/` of this tag to the build host and, for each product with image runners, rerun `install.sh` with its current arguments; then restart its slots while they are idle. This also installs 0.19.5 (JIT config off the command line). For Mi Kairo: `--product mikairo --group-id 10 --token-file /etc/image-runner/lumina-w.token --slots 2 --memory 2g --cpus 1`.

## 0.19.6 (2026-12-06)

- `propagate-release.yml` closes the open `chore/engineering-standards-v*` upgrade PRs of older releases in each consumer, with a comment, and deletes their branches. PRs of newer releases are left alone. The run summary lists the closed PRs. Removes the item from `ROADMAP.md`.

## 0.19.5 (2026-12-06)

- Image runner: `listener.sh` hands the JIT config to the container through the `RUNNER_JITCONFIG` environment variable, and `entrypoint.sh` hands it to the runner as `ACTIONS_RUNNER_INPUT_JITCONFIG`, which the runner reads and removes from its environment. It was a command line argument of `docker run`, `run.sh` and `Runner.Listener`, which every user of the build host could read with `ps`, and it holds the runner's private key. Reinstall with `install.sh` to apply: the image and the listener change together.
- `ROADMAP.md`: the runner alignment of 2026-12-05, what is done and what is left (0.19.5 on the build host, the build listeners, TerraCore image runners, re-registering `okroot-vps` and `terracore-vps`, build host capacity).

## 0.19.4 (2026-12-05)

- Docs: `ROADMAP.md` records terracore-front as migrated off `lumina-w/agents`, the open mikairo-page migration PR, which PR each remaining repo waits for, why the migration PRs pin `v0.14.0`, and the docs pass that renamed `lumina-w/agents` to this repo in the repos migrated first. `docs/shared-workflows.md` no longer says every caller still points to `agents@v4`. No rule or workflow changes.

## 0.19.3 (2026-12-05)

- `ROADMAP.md`: records the adoption of the container dependencies standard per repository (phase 1 merged and open PRs, phase 2 order and the okroot-back pilot) and what the pilot taught for the other repositories. No rule or workflow changes.

## 0.19.2 (2026-12-05)

- Docs: README records which product repos carry the agent standard and the
  shared git flow copy, from which tag and through which PRs; ROADMAP adds
  the remaining agent standard rollout (seven repos, then the layer 2
  hooks). No rule or workflow changes.

## 0.19.1 (2026-12-05)

- `ROADMAP.md`: the caller migration off `lumina-w/agents` is recorded with each repo's state (14 repos migrated, terracore-back, terracore-front and the four Mikairo repos still on `agents@v4`), and a new item lists what the first release propagation run left pending: the dev agent ignores the adoption issues until `lumina-w-release[bot]` is in `AGENT_TRUSTED_BOTS`, older upgrade PRs are not closed, and package consumers and copied texts are not upgraded.
- `docs/shared-workflows.md`: release propagation documents that the dev agent needs `lumina-w-release[bot]` in `AGENT_TRUSTED_BOTS` to act on the adoption issues.

## 0.19.0 (2026-12-05)

- Only the owner merges into `stg` and `main` of a flow repo, by hand, by any path (owner decision of 2026-12-05, after three `stg -> main` PRs were merged with her account without her): `rules/flow.json` says so and sets `branches.main.promotion.auto_merge_allowed: false`; `shared-validate-pr-base.yml` fails its required check while auto-merge is armed on a PR into `stg` or `main` (callers add the `auto_merge_enabled` type); `shared-promote-dev-to-stg.yml` refuses any pair but `dev -> stg`; `docs/claude-git-flow.md` and `docs/claude-instructions.md` name every merge path.

## 0.18.1 (2026-12-05)

- `docs/claude-git-flow.md`: the `dev -> stg` promotion merges only when every check on its head is green, as `shared-promote-dev-to-stg.yml` does since 0.12.0; it said "once the required checks pass".

## 0.18.0 (2026-12-05)

- `propagate-release.yml`: after every release, `release.yml` dispatches it, and it opens `ci(ci): use engineering-standards vX.Y.Z` in every repo of `.github/repo-sync.config.yml` that calls these workflows (auto-merge unless the release is breaking) and, when the release has an `### Adoption` subsection, the `dev-ft-ready` issue `Adopt engineering-standards vX.Y.Z` that the dev agent applies. It uses the `lumina-w-release` App, which now also needs `issues: write` and `workflows: write`.

### Adoption

Apply what fits this repository, from the releases 0.14.0 to 0.18.0, and say in the PR which items do not apply and why:

1. **CI inside the `dev` image** (container dependencies standard, rule 6). If the repository has a Dockerfile with a `dev` stage that holds the dependencies, the test tooling and the source, pass `test-image-target: dev` to the shared CI workflow it calls (`shared-ci-django.yml`, `shared-ci-vite-react.yml`, `shared-ci-astro.yml`, `shared-ci-design-system.yml` or `shared-ci-node.yml`), plus `docker-runner-label` with the product's image runner when the repository is private. If it has no `dev` stage yet, do not add the input: note it as pending in the PR.
2. **Image scan** (0.15.0). If the repository calls `shared-cd-docker-publish.yml`, remove its `trivy-scan` input, and if a fixable `CRITICAL` or `HIGH` finding cannot be fixed now, accept it in `.trivyignore` with a comment giving the reason and an `exp:YYYY-MM-DD` expiry.
3. **Design system releases** (0.16.0). In an `@lumina-w/*-ui` library on `dev -> stg -> main`, the release workflow's `push` trigger covers `stg` and `main`, and the semantic-release config has `"branches": ["main", {"name": "stg", "channel": "next", "prerelease": "rc"}]`.
4. **Main-only release PR** (0.17.0). In a main-only repository that calls `shared-release-main-only.yml`, pass `secrets: RELEASE_APP_PRIVATE_KEY: ${{ secrets.RELEASE_APP_PRIVATE_KEY }}` so it opens the `chore(release)` PR.

## 0.17.3 (2026-12-05)

- `runners/image-runner/listener.sh` only waits 5 minutes when the runner container fails within 30 s. A runner that exits 0 ran its job, however short, so the next one is registered at once; before, every short job left the slot without a runner for 5 minutes and private repo CI queued for hours.

## 0.17.2 (2026-12-05)

- The approved phase 1 policy (standard, profile matrix and final review decisions) is consolidated into `docs/engineering-standard/engineering-standard.md`, with the parts later standards replaced pointing to them. The phase 0 audit, the phase 2 checkpoint and the three phase 1 drafts are removed (they stay in the git history), and the docs no longer refer to phases.

## 0.17.1 (2026-12-05)

- `docs/shared-workflows.md`: the flow callers (`automerge-dev.yml`, `delete-merged-branches.yml`, commitlint, PR title, base validation, `promote-dev-to-stg.yml`) are in use by the 17 flow repos listed in `.github/repo-sync.config.yml`, not 8.

## 0.17.0 (2026-12-05)

- `shared-release-main-only.yml` opens the `chore(release): vX.Y.Z` PR after each release, with the changelog section and the version file, through the `lumina-w-release` GitHub App (`RELEASE_APP_CLIENT_ID` variable, optional `RELEASE_APP_PRIVATE_KEY` secret) and with auto-merge. New inputs `changelog-file` and `version-file`, new output `release-pr`.
- New commit scope `release`, for the `chore(release): vX.Y.Z` PR the release workflows open (the release standard's title, which the scope list rejected).

## 0.16.1 (2026-12-05)

- Agent standard: formatters and linters skip `.agents/`, so the copy in each product repo stays byte-for-byte (Prettier rewrapped it in luminaw-page#48).

## 0.16.0 (2026-12-05)

- `shared-release-design-system.yml` also publishes from `stg`: `X.Y.Z-rc.N` on the `next` dist-tag, with `X.Y.Z` on `latest` from `main`, as the React design system standard requires. The channels come from the library's semantic-release config.

## 0.15.0 (2026-12-05)

- BREAKING: `shared-cd-docker-publish.yml` always scans the image with Trivy and fails on any fixable `CRITICAL` or `HIGH` finding (it was optional and `CRITICAL` only), as the container dependencies standard requires. The `trivy-scan` input is ignored and `false` only logs a warning. Accepted findings go in `.trivyignore` with an `exp:YYYY-MM-DD` expiry; an entry without one fails the job.

## 0.14.0 (2026-12-05)

- `shared-ci-vite-react.yml`, `shared-ci-astro.yml`, `shared-ci-design-system.yml` and `shared-ci-node.yml` accept `test-image-target` (with `test-commands`, `context`, `dockerfile` and `docker-runner-label`): the host jobs are skipped and a `test-in-image` job builds the `dev` stage with the layer cache and runs every check inside it, as `shared-ci-django.yml` already did. `shared-ci-node.yml` installs with `pnpm` instead of `npm`, and its `node-version` input is optional.

## 0.13.1 (2026-12-05)

- Workflow catalog rewritten as an inventory with a status per workflow (released, gap, legacy, planned): adds `automerge-main.yml`, `shared-release-main-only.yml`, this repository's own workflows and the planned automatic release of the flow repos, `check-environment` and OpenAPI contract check; marks `shared-release.yml` legacy, the design system release as still `main`-only, the host installs of the Node CI workflows and the optional, `CRITICAL`-only Trivy scan as gaps, and the missing release changelog PR as a gap; `repo-sync.yml` is no longer described as manual only.

## 0.13.0 (2026-12-05)

- engineering-standards releases itself: when CI passes on a push to `main` whose `package.json` version has no tag yet, `release.yml` tags that commit, creates the GitHub release and dispatches `repo-sync.yml` from the tag with `dry_run: false`. No manual tag or release run any more.
- `repo-sync.yml` applies the released policy on every release tag push instead of only reporting drift (owner decision of 2026-12-05); the schedule and pushes to `main` stay dry runs.
- Add `shared-release-main-only.yml`: on every push to `main` of a main-only repo it computes the next version from the PR titles merged since the last `vX.Y.Z` tag, creates the tag and its GitHub release with grouped notes, and optionally moves the major tag. `lumina-w/agents` calls it with `move-major-tag: true`. The `chore(release)` changelog PR is not automated yet.
- Internal product integration standard 1.4.0: the internal API also runs `stg` to `stg` with seeded data, on its own `luminaw-os-<product>-stg` network and keys (ADR-013 amended); restores are tested monthly; the 6-month MAJOR overlap is an explicit exception to the 90-day deprecation period.

## 0.12.0 (2026-12-05)

0.11.0 was never tagged; its changes ship in 0.12.0.

- React design system standard approved: `@lumina-w/w-ui` for Lúmina W-branded surfaces and `@lumina-w/<product>-ui` for each commercial product, always the source of truth; libraries follow `dev -> stg -> main` (`rc` on `next` from `stg`, `latest` from `main`), use this repository's shared workflows by exact tag, follow the container standard with Storybook at `ui.<product>.localhost`, take Renovate's patch and minor auto-merge, and the version matrix keeps majors only.
- API reference standard: the committed `openapi.yaml` is the contract (generated in Django, checked against the code in CI and by `oasdiff` against `dev`), one document covers every served major version with retiring operations marked deprecated, `info.version` comes from the release tag, dependencies are in `uv`, the reference is served in `dev` too and never published in the public documentation sites, and the status became an adoption section with the known gaps.
- Runner standard: a private repo's CI runs on its image runner, since lint, type checks and tests run inside the `dev` image; the build runner keeps only light jobs without Docker. Deploy runners never deploy `dev`, images are built on `ubuntu-latest` or the image runner, and the deploy job lives in the product repo's own workflow so the runner group allowlist does not follow shared workflow tags. The scope is the registry plus the shared repos, and registry 1.4.0 adds each product's `runner_slug` (`lumina-os` for `os`, `lumina-w` for `luminaw` and `blog`).
- Every repo is always protected (owner decision of 2026-12-05). Add `rules/main-only.json` for the repos with no `dev` or `stg` (`agents`, `engineering-standards`, `wavival-coding-config`, `w-ui`, `mikairo-ui`, `.github`, listed as `main_only_repos` in `.github/repo-sync.config.yml`): `main` is their default branch and is protected with a pull request, administrators included, up to date before a merge, no force push or deletion and merge commits only. `repo-sync.yml` applies and drift-checks it next to `rules/flow.json`, whose repos keep `dev` as their default branch.
- `repo-sync.yml` also runs its dry-run drift check at once on a push to `main` that changes `rules/flow.json`, its config or the workflow (drift reported in the run summary), instead of only on the daily schedule.
- Agent standard and container dependencies standard: every work branch is developed inside the repository's Docker environment, started right after the branch is created; dependencies, toolchains and env files live in the image and Compose, and nothing is installed on the workstation.
- Add `automerge-main.yml`, the `automerge-dev.yml` counterpart for main-only repos: it arms merge-commit auto-merge on every ready PR into `main`, skipping forks and dependency bots like `automerge-dev.yml`, and refusing in a repo with `dev` or when `main` has no required checks. This repo calls it from `automerge.yml`.
- `shared-promote-dev-to-stg.yml` merges the promotion PR only when every check on it is green (passed or skipped), not just the required ones, and only if the head did not move while waiting. A missing, failed or pending check leaves it open; the auto-merge fallback, which waited only for the required checks, is gone. `rules/flow.json` records the condition as `merge_condition`.
- Add the agent standard (`docs/agent-standard.md`): how any AI coding agent, on the owner's or a collaborator's machine or in CI, works in a Lúmina W repo, with team rules only, plus `AGENTS.md` and `CLAUDE.md` templates in `templates/agents/`. `setup.sh` now registers the layer 2 hooks in the committed `.claude/settings.json` when `jq` is available, keeping the file's other settings.
- Git flow: Renovate is the dependency bot. `renovate/*` branches are exempt from the naming rule, `renovate[bot]` PRs are left out of the auto-merge into `dev`, and its PR titles and commits are linted without the header length rules, as Dependabot's were (Dependabot keeps the same treatment while a repo still has it). The Renovate baseline writes `chore(deps)` and `chore(ci)` commits and merges patch and minor updates by itself once CI passes and the release is 3 days old; majors and `0.x` minors wait for review. The relaxed commitlint configs are now `.commitlintrc.bot-title.json` and `.commitlintrc.bot-commits.json`.
- Release standard: `lumina-w/agents` and `lumina-w/engineering-standards` release automatically on every merge into `main` (the agents major tag moves with them); pull requests are opened with the organization GitHub App `lumina-w-release` instead of `GITHUB_TOKEN`; hotfixes follow `dev -> stg -> main`; rollbacks redeploy the previous image without a new version; promotions with no versionable change deploy by commit SHA; pages, documentation sites and libraries still cut `rc` pre-releases on `stg`.
- `.github/repo-sync.config.yml` lists the managed repos by their current names (`mikairo-*`, `luminaw-os-back`, `luminaw-os-front`), as lumina-w/agents#54 did before the move.
- `repo-sync.yml` runs a daily read-only drift check: a dry run against the latest release of `rules/flow.json` that compares the plan with each managed repo's live settings and branch protection and keeps the issue `repo-sync: drift detected` open while anything differs.
- Versioning and release standards: every product has a documentation repository holding its `versions.json` manifest, updated by the release workflow; the product version rises by its repositories' largest increment; reaching production is `v1.0.0` (no more owner-declared `1.0.0` or new `0.x` versions); 90-day API deprecation for outside consumers; libraries publish `-rc.N` from `stg` and releases from `main`; breaking environment or schema changes carry `!`; the public health endpoint returns only status and version. Registry 1.3.0 reserves a docs port for Lúmina OS.
- Container dependencies standard: `uv` with `uv.lock` for Python and `pnpm` for Node only, Renovate as the only dependency bot, toolchain versions read from `.python-version` and `.nvmrc`, a hardened non-root `runtime` image with a health check, a mandatory `.dockerignore`, Trivy scans in CD and a dev container per repository. Pages and documentation sites stay on Vercel, deployed prebuilt.
- Environment registry 1.1.0: `db` and `cache` roles with a reserved port for every product (`db.<product>.localhost`, `cache.<product>.localhost`), checked for repetition with every other port. The environment standard defines `dev` as an environment rather than a test stage (testing happens in `stg`), one container per process, health checks in Compose, servers listening on every interface inside the container, and the `check-environment` CI job.
- Environment registry 1.2.0: a `mail` port (Mailpit) for every product. The environment standard adds product networks (`<product>-net`), fixed Compose project names, `APP_ENV`, sandboxed external services, seed data, backups with monthly restore tests, JSON logs, stg and prod parity, the `America/Bogota` time zone and resource limits.
- Host the shared workflows moved from `lumina-w/agents`: the `shared-*.yml` CI/CD workflows (except the Claude code review), `automerge-dev.yml`, `delete-merged-branches.yml`, `repo-sync.yml` with its config, and the `start-postgres` action. `repo-sync.yml` now reads `rules/flow.json` from its own checkout at the dispatched ref instead of a `dev_standards_ref` input. Reference in `docs/shared-workflows.md`; caller migration plan in `ROADMAP.md`.
- Runner standard: per-product build listeners (`gha-listener-<product>.service`), their configuration layout and the adoption state after the first private repos.
- `register-deploy-runner.sh` also treats a `.runner_migrated` file as an existing registration, as left by newer runner versions.
- Update the runner adoption state after the deploy runners moved to organization groups.
- Add the environment standard (`docs/engineering-standard/environment-standard.md`) and its registry `rules/environments.json`, the single source of truth for environments (`local`, `dev`, `stg`, `prod`), service roles, local hostnames `{role}.{product}.localhost`, local ports, database port blocks and hosted domains of every product. One committed `.env.example` per repository and `.env.<environment>` files that are never committed. A regression test checks the registry for port collisions and ranges.
- Add the versioning standard (`docs/engineering-standard/versioning-standard.md`): semantic versions per repository, product manifests, images by version and digest, API major versions in the URL with a committed OpenAPI contract, libraries published by semantic-release, and versioned schema, env contract, toolchain, base images and infrastructure.
- Amend the container dependencies standard: Docker is mandatory in every environment including `local` and `dev`, every repository has the `deps`, `dev`, `build` and `runtime` stages, and Vercel sites deploy prebuilt from the `build` stage.
- Extend the release standard scope to every product repository in the environment registry.
- Make releases automatic in the release standard: the version is computed from the PR titles that reach each branch, a promotion to `stg` publishes `vX.Y.Z-rc.N`, a promotion to `main` publishes `vX.Y.Z` on the same image digest, and the workflow writes the notes and opens the changelog PR. Only `1.0.0` stays an owner decision.
- Add the image runner to the runner standard: ephemeral `[self-hosted, image, <product>]` runners with their own Docker engine under sysbox, for the Docker jobs of private repos, and `runners/image-runner/` to install them on the build host.
- Add `docs/claude-instructions.md`, the canonical copy of the owner's global Claude Code instructions, read by the `lumina-w/agents` dev and QA agents before every run.
- `docs/claude-instructions.md` holds a byte-for-byte copy of the owner's `~/.claude/CLAUDE.md` below a marker line, so `wavival-coding-config` can check the two copies mechanically instead of by hand.
- Add the container dependencies standard (`docs/engineering-standard/container-dependencies-standard.md`): dependencies are installed once at image build from a lockfile, never at container start or per test run, and CI tests inside the built image with a layer cache.
- Add `runners/register-deploy-runner.sh`, which registers or migrates a product deploy runner on the VPS at the organization level.
- Add the runner standard (`docs/runner-standard.md`): organization-level runner groups per product, build and deploy runner rules, and the current adoption state.

## 0.10.0 (2026-12-04)

- Add the approved engineering policy baseline alongside the existing rules.
- Add opt-in TypeScript, ESLint, Prettier and Renovate configuration baselines.
- Add repository regression checks, a reusable npm CI workflow, and a gated GitHub release workflow.
- Add Astro landing, Astro documentation, React and Next.js starters, and the complete Phase 4 React design system template (`pnpm`, Storybook, Vitest coverage + SSR, Playwright + axe, Semantic Release and GitHub Packages configuration) with its normative specification.
- Add Django backend and Python internal tool starters and a provider-neutral infrastructure structure.
- Include corporate documentation and existing contracts in the package.
- Preserve existing package entry points and hooks.
- Internal commercial contract 1.1.0 (standard 1.3.0): optional `GET /profile` resource (capability `profile`) for each product's commercial profile.
- Internal product integration standard 1.3.1: the commercial model and ADR-014 moved to Lúmina OS's internal documentation; commercial and business documentation never lives in this public repository.
- Add the API reference standard: every backend serves a staff-only OpenAPI reference on its app domain in every environment. The Django backend template serves it with `drf-spectacular` (`/api/v1/schema/`, `/api/v1/docs/`, `/api/v1/redoc/`, self-hosted assets, `/internal/` routes excluded) and tests it.

Earlier versions are documented in the repository history and tags.
