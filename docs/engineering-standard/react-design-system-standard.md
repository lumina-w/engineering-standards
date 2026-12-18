# React Design System Standard

- Status:
  - Approved by the owner on 2026-12-05 (shared workflows from this
    repository, Docker, Renovate auto-merge, major versions only in the
    matrix, `w-ui` and product libraries).
  - Amended on 2026-12-09: libraries are main-only and published to the
    public npm registry with trusted publishing, no token.
  - Amended on 2026-12-13: design tokens, component API, documentation,
    component status and definition of done, interaction and visual tests,
    deprecation, design and code parity, libraries inside a product monorepo.
  - Amended on 2026-12-16: the Brand foundation holds the marks only; the
    files generated from them are documented under `Guides/` (section 6).
  - Amended on 2026-12-18: the documentation of `Guides/` and
    `Foundations/` follows the
    [Design System Documentation Standard](design-system-documentation-standard.md),
    always in the light theme; text styles, control heights and an
    `on-<fill>` role per fill are required semantic tokens; `cn` merges
    classes with `tailwind-merge`; the package exports `./base.css`.
  - Amended again on 2026-12-18: one folder per component; the sidebar
    shows only `Docs` and `Playground` per component, the other stories are
    hidden with `!dev` and shown by the Docs page; every variant has its own
    block on the Docs page; dark rendering is shown in `ThemePreview` cards
    (section 6).
  - Amended a third time on 2026-12-18: buttons lead with an icon except
    the ghost variants, and a group puts its primary button at the right
    end; every disabled or loading control stays focusable and says why in
    a tooltip; interactive controls show the pointer cursor (section 5). The
    Overview of a Docs page shows no rendering, and its Props table has a
    `Required` column (section 6).
  - Amended a fourth time on 2026-12-18: every state change eases in and
    out; links carry no resting underline and no icon but the external
    one; a field requires a name, says why it is read-only and holds its
    own password toggle, a `field` icon button with no fill; a tooltip
    takes four sides (section 5). A component page shows only its
    component, and every foundation it names is a link (section 6 of the
    Design System Documentation Standard).
- Scope: every UI library of the `lumina-w` organization, the role `ui` in
  [`rules/environments.json`](/rules/environments.json). The template is
  `templates/react-design-system/`.

## Contents

<!-- toc -->
- [1. Purpose and scope](#1-purpose-and-scope)
  - [Using the library in a product](#using-the-library-in-a-product)
- [2. Validated version matrix](#2-validated-version-matrix)
- [3. Architecture and boundaries](#3-architecture-and-boundaries)
- [4. Design tokens](#4-design-tokens)
- [5. Component API conventions](#5-component-api-conventions)
- [6. Component documentation](#6-component-documentation)
- [7. Component status and definition of done](#7-component-status-and-definition-of-done)
- [8. Quality and accessibility gates](#8-quality-and-accessibility-gates)
- [9. Deprecation and breaking changes](#9-deprecation-and-breaking-changes)
- [10. Design and code parity](#10-design-and-code-parity)
- [11. Branch, release and registry model](#11-branch-release-and-registry-model)
- [12. Containers and local development](#12-containers-and-local-development)
- [13. Adoption](#13-adoption)
<!-- tocstop -->

## 1. Purpose and scope

Two kinds of library exist, and every Lúmina W interface is built from one of them:

- **`@lumina-w/w-ui`** (repository `lumina-w/w-ui`): the Lúmina W brand library, used by every Lúmina W-branded surface: `luminaw-page`, Blog W, Lúmina OS and wavival.dev.
- **`@lumina-w/<product>-ui`** (repository `lumina-w/<product>-ui`): the library of each commercial product with its own brand (Mi Kairo, TerraCore, OKroot), used by that product's application, page and documentation site.

The library is the source of truth. A consumer composes its screens from the library's tokens, icons and components and never builds a local look-alike of one; a missing component is added to the library first.

### Using the library in a product

These rules bind every person and every AI agent, in every repository that renders an interface: application (`*-front`), page (`*-page`, Blog W), docs site (`*-docs`) and backend templates and emails (`*-back`).

1. **Library only.** Every interface element comes from the product's library: its components, icons, tokens, base styles and layout primitives.
2. **No custom components in products.** A product repository never contains a local look-alike of a library component, a copied or forked library component, a new visual element with its own CSS, hard-coded colours, spacing, radii or fonts, or an override of the library's styles. Composing library components into screens, feature views and page layouts is the product's job and is allowed.
3. **Missing component: proposal, approval, library, then use.** When a needed component does not exist, an issue is opened in the library repository with the proposal (name, atomic level, props, variants, states, accessibility, where it will be used) and the owner approves or rejects it there. Once approved it is built in the library under section 3, released, and the product upgrades and uses it. It is never built in the product meanwhile, not even as a temporary copy.
4. **A product with no library yet** (today TerraCore and OKroot) keeps its existing components; a new reusable component there is proposed as the first piece of its `@lumina-w/<product>-ui`, under the same approval.

The package owns visual tokens, base styles, icons, layout primitives and reusable UI components following Atomic Design. Product business rules, API contracts, routing, state persistence and copy translations remain in the consuming repositories.

## 2. Validated version matrix

The matrix fixes major versions only. The exact versions live in the lockfile and the `packageManager` field, and Renovate moves them; a new major is a reviewed change to this table and to the template together.

| Capability | Major | Notes |
|---|---|---|
| Node.js runtime | `24` LTS | `.nvmrc` and `package.json#engines` (`>=24 <25`) |
| Package manager | `pnpm` 11 | Exact version in `packageManager`, enabled with Corepack; one `pnpm-lock.yaml`, `--frozen-lockfile` |
| React / React DOM | `19` | Peer `^19.0.0`, externalized in the library build |
| TypeScript | `6` | Strict mode plus declaration emit (`tsconfig.build.json`) |
| Tailwind CSS | `4` | CSS variable tokens in `./tokens.css`, `@theme` in `./theme.css` |
| Bundler | Vite `8` | Library mode (`es`), `preserveModules: true` |
| Component catalog | Storybook `10` | `@storybook/react-vite`, `addon-docs`, `addon-a11y`, `addon-vitest`; no theme addon, the catalog renders light |
| Class merging | tailwind-merge `3` | `cn` in `src/lib/cn.ts`, extended with the theme's own keys (section 5, rule 3) |
| Headless primitives | Radix UI `1` | One `@radix-ui/react-*` package per complex widget, plus `@radix-ui/react-slot` for `asChild` |
| Design tokens | DTCG `2025.10` | The Design Tokens Community Group format, the single source of every token |
| Unit and SSR tests | Vitest `5` | `@vitest/coverage-v8`, Testing Library, `jsdom` |
| Browser, a11y and visual tests | Playwright `1` | With `@axe-core/playwright` (WCAG 2.2 AA) and `toHaveScreenshot` for visual regression |
| Linting and formatting | ESLint `10`, Prettier `3` | `typescript-eslint`, `eslint-plugin-jsx-a11y` strict |
| Release automation | semantic-release `26` | See section 11 |
| Dependency updates | Renovate | Extends `configs/renovate/default.json`: patch and minor merge themselves once CI passes, majors wait for review |

## 3. Architecture and boundaries

1. **Atomic Design hierarchy:** `src/components/atoms/`, `src/components/molecules/`, `src/components/organisms/`, `src/components/templates/`, plus `src/foundations/` and `src/guides/` (documentation), `src/styles/` and `src/lib/`. A layer only imports from layers below it (`atoms` -> `molecules` -> `organisms` -> `templates`). Each component is a folder inside its layer (`src/components/atoms/button/`) holding the component, its stories, its Docs page, its tests and an `index.ts`; each layer has an `index.ts` that exports its components ([Design System Documentation Standard](design-system-documentation-standard.md), section 6).
2. **Zero business coupling:** Never import product OpenAPI schemas, IndexedDB/outbox modules, application routers (`react-router`, `next/navigation`), global state stores, environment singletons or `react-i18next`. Pass labels, accessible names and polymorphic link renderers through explicit props.
3. **SSR and hydration safety:** Components must render cleanly via `renderToStaticMarkup` in Node without reading `window`, `document` or `localStorage` during render. Browser APIs belong inside `useEffect` or event handlers.
4. **Tree-shakeable package exports:**
   - `.`: ESM module graph (`preserveModules: true`) and `.d.ts` declarations.
   - `./tokens.css`: framework-neutral CSS custom properties (light, dark, system preference and reduced-motion rules) consumable by React, Next.js and Astro without JavaScript.
   - `./theme.css`: Tailwind v4 `@theme` mapping and utilities for Tailwind v4 consumers.
   - `./base.css`: the page defaults (page colours, links, `::selection`, the `:focus-visible` outline), imported in `layer(base)`.
   - `./styles.css`: precompiled stylesheet fallback when a consumer does not run Tailwind v4 over library sources; it includes the base styles.
   - Declare `"sideEffects": ["**/*.css"]` so bundlers preserve consumer bundle budgets.
5. **Composition only:** a new component is built from the library's foundation tokens (colour, motion, radius, shadow, spacing, typography) and its existing atoms and, for an organism or template, its molecules. It never carries one-off styles: no hard-coded values, no CSS outside the tokens, no visual that does not come from a lower layer. A new atom uses foundation tokens only. When a component needs a value the foundations do not have, the token is proposed and added to the foundations first.
6. **Alphabetical order:** every list of names is sorted alphabetically (case-insensitive, by the English name), in the documentation and in the code, so a person or an agent finds an entry without reading the whole list, and two pull requests that add entries do not fight over where to put them:
   - **Storybook:** inside `Foundations/` and inside each atomic layer, pages and components sort alphabetically (`parameters.options.storySort` with `method: 'alphabetical'`).
   - **Documentation:** every list or table of components, Foundations pages, token groups, props or files in a README, a Docs page or `docs/` (the WCAG table of section 6 included).
   - **Code:** the exports of every barrel file (`src/index.ts` and each layer's index), the specifiers of every `import` and `export`, the subpath keys of `package.json` `exports`, and the props of every component's props type. ESLint enforces it with `eslint-plugin-perfectionist` (`sort-imports`, `sort-named-imports`, `sort-exports`, `sort-named-exports`, `sort-object-types` and `sort-interfaces`, all with `type: 'alphabetical'`), so `pnpm run lint --fix` sorts and CI fails on an unsorted list.

   Five orders carry meaning and keep it: the top-level sections (`Guides`, `Foundations`, `Atoms`, `Molecules`, `Organisms`, `Templates`), a scale (`xs` to `xl`, palette steps, durations, sizes), the fixed sections of a Foundations or Docs page (section 6), the parts of an Anatomy section, in the order they appear on screen, and the variants of a component, by emphasis from most to least, as its variant type lists them (`primary` first). Inside an `exports` entry, the condition keys keep Node's resolution order (`types` first).

## 4. Design tokens

Tokens are the foundations: every visual value a component uses comes from
one.

1. **One source, in the standard format.** The tokens live in one file in the
   [Design Tokens Community Group format 2025.10](https://www.designtokens.org/tr/2025.10/format/)
   (`src/tokens/tokens.tokens.json`: `$value`, `$type`, `$description`,
   aliases written `{palette.green.600}`). `tokens.css`, the Tailwind
   `@theme` and the TypeScript types are generated from it, never edited by
   hand, and CI fails when a generated file differs from what the source
   produces.
2. **Three tiers, used in one direction.**

   | Tier | Holds | Named by | Example |
   |---|---|---|---|
   | Primitive | Raw values: the palette, the type, spacing and radius scales | What it is | `palette.green.600`, `space.4` |
   | Semantic | A role in the interface, as an alias of a primitive | What it is for | `color.action`, `color.fg-muted`, `radius.control` |
   | Component | A value one component needs apart from the semantic tier (optional) | Component, part, property | `button.bg`, `input.border` |

   Components use semantic or component tokens, never a primitive: a theme
   or a rebrand then repoints aliases instead of editing components. A test
   fails when a component's source references a primitive. A library starts
   with primitive and semantic tokens and adds a component token only when
   a component must diverge from its role.
3. **Names.** CSS custom properties are `--<library>-<category>-<role>[-<variant>][-<state>]`
   in kebab-case, with the library prefix (`--w-`, `--okroot-`). A semantic
   name never describes its appearance (`green`, `dark`, `big`): it
   describes its purpose, so it survives a change of value.
4. **Categories.** Breakpoints, colour, motion (duration and easing),
   radius, shadow (elevation), spacing, typography (family, size, line
   height, weight, letter spacing as composite styles) and z-index layers. A value
   outside them is proposed as a token first (section 3, rule 5).
5. **Modes.** Light and dark (and the system preference) change semantic
   tokens only, and set `color-scheme` so native controls follow. Every
   text and background pair the semantic tier defines meets WCAG 2.2 AA
   contrast (4.5:1 for text, 3:1 for large text, non-text UI and focus
   indicators) in every mode, checked by a test over the token pairs, not by
   eye.
6. **User preferences.** Under `prefers-reduced-motion: reduce` the motion
   tokens remove non-essential movement (durations to `0ms`), not only slow
   it. Under `forced-colors: active` every component stays usable: states
   that relied on a shadow, a background or colour alone get a border or
   outline in system colours.
7. **Required semantic tokens.** Besides the categories above, every
   library defines these before its first atom, with the names fixed in
   section 7 of the
   [Design System Documentation Standard](design-system-documentation-standard.md):
   - an `on-<fill>` colour role for every fill that holds text or icons,
     with its pair in the contrast test;
   - the control heights `control-sm`, `control-md` and `control-lg`, with
     `control-md` at least the touch target `tap`;
   - the composite text styles (`display`, `heading-1` to `heading-3`,
     `title`, `body`, `body-sm`, `control`, `label`, `caption`, `eyebrow`),
     each with a `text-style-<name>` utility;
   - a layer order that puts popovers, toasts and tooltips above a modal.

## 5. Component API conventions

Every component of a library follows the same API, so a consumer, a person or
an agent can predict a component it has never used.

1. **Names.** `variant` for visual emphasis (`primary`, `secondary`,
   `tertiary`, `danger`, the set each component documents), `size` for
   scale (`sm`, `md`, `lg`), boolean props as plain adjectives (`disabled`,
   `required`, `loading`, never `isDisabled`), events as `on<Event>`
   (`onOpenChange`, `onValueChange`).
2. **Controlled and uncontrolled.** A component with state supports both:
   `value`, `defaultValue` and `onValueChange` (or the native `onChange` for
   a form field), `open`, `defaultOpen` and `onOpenChange` for anything that
   opens.
3. **Native element contract.** A component accepts `ref` (a regular prop in
   React 19), spreads the remaining native attributes on its root element and
   merges `className` through the library's `cn`, built on `tailwind-merge`
   and extended with every key the theme adds (text sizes, radii, spacing,
   shadows, text styles), so the consumer's class wins; a unit test proves
   it.
   A component renders one root element.
4. **Polymorphism.** One mechanism: `asChild` (`@radix-ui/react-slot`), so a
   product renders a library button as its router's link. No `as` prop.
5. **Accessible by construction.** A dialog, menu, popover, tooltip, tabs,
   select, combobox or any widget with focus management is built on its
   Radix UI primitive, never re-implemented. An icon-only control requires an
   accessible name in its type (`label` or `aria-label`), so it does not
   compile without one. Every visible and accessible string is a prop (section
   3, rule 2).
6. **Composition over configuration.** A component with more than three
   optional regions exposes them as composed parts (`Card`, `CardHeader`,
   `CardBody`) instead of more props.
7. **Buttons.**
   - A filled or outlined button (`primary`, `secondary`, `danger`) leads
     with an icon on the left of its label; its type requires `icon`.
   - The ghost variants (`ghost`, `dangerGhost`) carry no icon; their type
     refuses it.
   - In a group, the primary button sits at the right end. From right to
     left the order follows emphasis: primary, secondary, then the rest.
   - Every interactive control shows the pointer cursor on hover, and the
     `not-allowed` cursor while disabled.
8. **Unavailable controls say why.**
   - A disabled control sets `aria-disabled`, not the native `disabled`
     attribute: it stays focusable and ignores activation, so keyboard and
     screen reader users still reach it.
   - Its type requires the reason when it is disabled (`{ disabled: true;
     disabledReason: string }`), and the component shows it in a tooltip on
     hover and on focus, linked with `aria-describedby`.
   - A loading button is disabled the same way: it looks disabled, ignores
     clicks, sets `aria-busy` and requires a `loadingReason` for its tooltip.
   - The tooltip meets WCAG 2.2 1.4.13 Content on Hover or Focus (Escape
     closes it, the pointer can move onto it) and renders in the top layer
     (the popover API), so no container with hidden overflow clips it.
   - A read-only field is not a disabled one: its value is selected,
     copied and sent with the form, and its text keeps full contrast. Its
     type still requires a `readOnlyReason`, shown in the same tooltip.
9. **State changes ease in and out.**
   - Every visual state change of a control (hover, focus, press, checked,
     pressed, shown, hidden) is a transition on the way in and on the way
     out, with the `micro` duration and the `standard` easing tokens; one
     utility (such as `transition-control`) lists the animated properties.
   - A pressed control gives feedback: a button scales down slightly while
     pressed (about 97%, 94% for an icon button), a checkbox box shrinks
     and its check grows and fades in.
   - A toggle that swaps two glyphs (eye and eye-off) keeps both mounted and
     cross-fades them; revealed text fades in.
   - Under reduced motion only the colour changes: no scale and no
     movement.
10. **Links.**
    - No resting underline. On hover and on focus an underline draws from
      left to right and leaves towards the right, with the `base` duration.
    - The underline belongs to an inner span around the text, so it keeps
      the same distance from the text in every variant, whatever the height
      of the hit area.
    - A link never carries an icon, except the external link icon, centred
      vertically on the text.
    - When the link colour has less than 3:1 against the body text, an
      inline link is set semibold, so it is not told apart by colour alone
      (WCAG 2.2 1.4.1).
11. **Fields.**
    - A text field requires an accessible name in its type: `aria-label`,
      `aria-labelledby` or an `id` a label points at.
    - A password field holds its own reveal toggle, named by a prop, with
      `aria-pressed`.
    - A control inside a field is an icon button of the `field` variant,
      kept for that use only: it has no fill in any state, so it never
      covers the field; hover and pressed only darken the icon.
12. **Tooltip sides.** A tooltip takes `top` (the default), `right`,
    `bottom` or `left`, centred on its trigger; the documentation shows it
    on a neutral trigger, not on another atom.

## 6. Component documentation

Storybook is the documentation site: there is no separate docs site, which
drifts from the code.

1. **Foundations** are the visual decisions every component reads and no component owns: the token categories of section 4 and the brand marks, documented as written MDX pages under `Foundations/`. There are exactly these eight pages, in this order (alphabetical, section 3, rule 6):

   | Page | Holds | Does not hold |
   |---|---|---|
   | Brand | Each brand mark rendered from its master, when to use which, its clear space and minimum size, the colour roles and backgrounds it may sit on, its text alternative | The files generated from the marks (favicons, app and maskable icons, social card image, logo rasters: `Guides/Brand files`), the `Logo` component (its Docs page), product copy, voice and tone, illustrations and marketing imagery |
   | Colors | The palette (primitive), the colour roles (semantic) with their light and dark values, the contrast pairs, the focus ring and selection colours | Chart palettes of one product, a component's own colours (component tokens live with the component) |
   | Elevation | Shadows, the z-index layer order, blur and opacity | The animation of what floats (Motion) |
   | Iconography | The icon set, its sizes, how an icon gets an accessible name, the catalog | Illustrations, the brand mark (Brand) |
   | Motion | Durations, easings, reduced-motion behaviour, the loops that exist | The transitions of one component (its Docs page) |
   | Shape | Radii, border widths, the focus outline | Shadows (Elevation), space (Spacing) |
   | Spacing | The spacing scale, the layout tokens (container, gutter, section padding, reading width), sizes (control heights, touch target, icon boxes), the gap, inset and offset roles, breakpoints | Grids or page layouts of one product (templates) |
   | Typography | Typefaces, the primitive families and weights, the text styles (size, line height, tracking, weight, case) and the type scale | Guidelines for writing labels and messages (each Docs page's Content section) |

   Anything else is not a foundation: a component, a pattern or a template has its own Docs page, and product guidance lives in the product. A value a component needs that no foundation has is proposed as a token first (section 3, rule 5) and then documented on its page.

   The test for a foundation is that it is a decision components or people apply when they design: a token, a scale, a rule of use. A file a product copies into its build is not a decision but a delivery, so it is documented where a product integrates the library:

   - **`Guides/`** is the first Storybook section, before `Foundations/`, with exactly two written MDX pages on how a product installs and wires up the library: `Guides/Brand files` and `Guides/Installation` (built from `templates/react-design-system/docs/guide-docs.mdx`). `Guides/Brand files` lists every file the library generates from the marks: its package subpath, its size and format, what it is for (browser tab, iOS home screen, web app manifest `any` or `maskable`, Open Graph card, in-page raster) and the `<head>` and manifest snippet that uses it. The Brand page links to it and repeats none of it.
   - **A mark shown in an interface** goes through a component (the `Logo` molecule), never an `<img>` of a generated file, so its alternative text and clear space are applied once.
   - **The brand itself** (voice and tone, illustration, photography, marketing layouts) is not part of a component library: it lives in the brand guidelines of the organization.

   This follows the split the large public systems make. Material 3 keeps colour, type, icons, motion and shape as [styles](https://m3.material.io/styles), and Carbon calls them [elements](https://carbondesignsystem.com/elements/color/overview/). Atlassian documents its [logo use](https://atlassian.design/foundations/logos) (clearance, colour, alignment) apart from the [Logo component](https://atlassian.design/components/logo/) that renders it in a product. GitHub keeps [Primer foundations](https://primer.style/foundations) apart from its [brand toolkit](https://brand.github.com/). GOV.UK Frontend documents its favicons and manifest icons in the [page template](https://design-system.service.gov.uk/styles/page-template) a service copies, not among its styles.

   Each page is built from `templates/react-design-system/docs/foundation-docs.mdx` and keeps these sections in this order; a section is never deleted, and one with nothing to say says so in one sentence. The [Design System Documentation Standard](design-system-documentation-standard.md) fixes the rest: the H3 under Tokens, the tables and their columns, the wording of each section and the checks that enforce them:

   | Section | Holds |
   |---|---|
   | Overview | What the foundation governs and the principle behind it, one paragraph |
   | When to use which | How to pick each role by purpose, and which role to use instead |
   | Tokens | Semantic roles first, then the primitives they point at, with tables, swatches and specimens rendered from the token source, never copied by hand. Colors also renders its contrast pairs |
   | Modes and preferences | What changes in dark mode, under `prefers-reduced-motion` and under `forced-colors`, and what does not |
   | Accessibility | The WCAG 2.2 success criteria the foundation carries (table below), each with the value the tokens meet and the test that checks it |
   | In code | The CSS custom property, the Tailwind utility and the atom that read the tokens |
   | Do and don't | Paired examples of correct and incorrect use |

   The criteria each page names, at least:

   | Page | WCAG 2.2 success criteria |
   |---|---|
   | Brand | 1.1.1 Non-text Content (the mark's text alternative), 1.4.11 Non-text Contrast (the mark on its backgrounds) |
   | Colors | 1.4.1 Use of Color, 1.4.3 Contrast (Minimum), 1.4.11 Non-text Contrast |
   | Elevation | 1.4.11 Non-text Contrast (a floating surface keeps a border under forced colours), 2.4.11 Focus Not Obscured (Minimum) (the layer order) |
   | Iconography | 1.1.1 Non-text Content, 1.4.11 Non-text Contrast, 2.5.3 Label in Name |
   | Motion | 2.2.2 Pause, Stop, Hide, 2.3.1 Three Flashes or Below Threshold, 2.3.3 Animation from Interactions |
   | Shape | 1.4.11 Non-text Contrast (borders and the focus outline), 2.4.7 Focus Visible |
   | Spacing | 1.4.10 Reflow, 2.5.8 Target Size (Minimum) |
   | Typography | 1.3.1 Info and Relationships (heading level follows the outline, not the size), 1.4.4 Resize Text, 1.4.12 Text Spacing |
2. **Every component has a Docs page** from
   `templates/react-design-system/docs/component-docs.mdx`, copied into the
   component's folder as `<component>.mdx` with its name, import and
   placeholders replaced. It holds everything a person needs, because a
   story opened from the sidebar shows only the rendered component.

   It keeps these sections in this order; a States row that does not apply
   is deleted, a section never is. The
   [Design System Documentation Standard](design-system-documentation-standard.md),
   section 6, fixes the form of each section, the tables and their columns:

   | Section | Holds |
   |---|---|
   | Overview | Its status (section 7) and what it is in one paragraph; no rendering, since Anatomy shows the component |
   | When to use | The cases it is for, and when to use another component instead |
   | Anatomy | Its named parts and the default rendering in light and dark |
   | Variants | One block per `variant`: what it is, when to use it, when not to, its rendering in light and dark, and the tokens it reads |
   | Sizes | Every `size` with its height token, in light and dark |
   | States | Default, hover, focus, active, pressed, selected, disabled, loading, invalid, read-only, empty, as they apply, in light and dark |
   | Shared tokens | The tokens every variant reads, with their light and dark values |
   | Props | The table generated from the TypeScript types (`PropsTable`), with a `Required` column that names when a conditionally required prop is required |
   | Accessibility | The WCAG criteria it meets, keyboard interaction, focus order, what a screen reader announces, the WAI-ARIA pattern it follows, common misuses |
   | Content | How to write its labels and messages, which come in through props |
   | Do and don't | Four paired examples of correct and incorrect use |

   The page stays in the light theme; the dark rendering is shown inside
   `ThemePreview` cards that apply the dark theme to themselves only.

3. **Stories** cover every variant, size and state as separate stories, so
   each one is tested (section 8). The sidebar shows two entries per
   component, `Docs` and `Playground` (every prop editable in Controls);
   every other story is tagged `!dev`, so it is tested and shown by the Docs
   page but not listed. Autodocs pages generated with no written content are
   not used: a Docs page always carries the sections above.
4. **Docs are part of the change.** A pull request that changes a
   component's props, behaviour or appearance updates its Docs page and
   stories in the same pull request.

## 7. Component status and definition of done

Every exported component carries a status, shown at the top of its Docs page
and as a Storybook tag (`experimental`, `beta`, `stable`, `deprecated`). A
component moves up only when it meets every criterion of the next status.

| Status | Meaning | Criteria |
|---|---|---|
| `experimental` | Being built; its API changes without notice | Uses tokens only (section 4); follows section 5; has a story |
| `beta` | Safe in production; its API may still change in a minor release, with a changelog note | The above, plus: every variant, size and state has a story; unit, SSR and interaction tests; axe passes in light and dark |
| `stable` | Its API changes only in a major release | The above, plus: complete Docs page (section 6); visual baselines; a manual keyboard and screen reader review recorded in the pull request; `forced-colors` and reduced-motion checked; its Figma component linked, when the library has a Figma library (section 10) |
| `deprecated` | Will be removed in the next major release | See section 9 |

A product may use an `experimental` component only with the owner's approval
on the component's issue. "Done" for a new component means `beta`; the
library aims to have every component `stable`.

## 8. Quality and accessibility gates

Every pull request into `dev`, and every promotion into `stg` and `main`, must pass these blocking checks:

- **Formatting and linting:** `pnpm run format:check` and `pnpm run lint` (`--max-warnings=0`, including strict `jsx-a11y` rules).
- **Type and declaration check:** `pnpm run typecheck` and `pnpm run build` (verifying emitted `.d.ts` files).
- **Unit, interaction and SSR coverage:** `pnpm run test:coverage` with minimum thresholds of **80% lines, 80% functions, 80% statements and 75% branches**, including `renderToStaticMarkup` SSR assertions.
- **Storybook build and WCAG 2.2 AA audit:** `pnpm run build-storybook` followed by `pnpm run test:a11y` (Playwright + `axe-core`; every story in light and dark, set through `data-theme` on the root element, every documentation page in light, and both cards of every `ThemePreview`).
- **Interaction tests:** every story with a `play` function runs as a test through `@storybook/addon-vitest`, from the library's `test:stories` script. Behaviour (keyboard, focus, open and close, form state) is asserted in `play` functions, not only rendered.
- **Visual regression:** the library's `test:visual` script screenshots every story of the built Storybook with Playwright `toHaveScreenshot` in light and dark and compares them with the committed baselines. Baselines are generated and checked only inside the `dev` image, so fonts and rendering match between a workstation and CI; a pull request that changes a baseline shows the image diff for review.
- **WCAG layout checks:** three criteria axe cannot measure are asserted by Playwright on the built Storybook, in the library's `test:a11y`:
  - **1.4.10 Reflow:** every story at a 320 CSS pixel wide viewport scrolls only vertically (`document.documentElement.scrollWidth` is at most `window.innerWidth`). A story whose content the criterion exempts (a data table, a map, code) is listed by id with that reason.
  - **1.4.12 Text Spacing:** with line height 1.5, paragraph spacing 2em, letter spacing 0.12em and word spacing 0.16em injected on every element, no element that holds text has a `scrollHeight` or `scrollWidth` larger than its client box, unless it is a scroll container (`overflow` `auto` or `scroll`). This catches text clipped by `overflow: hidden` and text that spills visibly out of a fixed-height control.
  - **2.4.11 Focus Not Obscured (Minimum):** in every story, tabbing through every focusable element leaves each one at least partly visible: `document.elementFromPoint` returns the element or a descendant at some point of its box, so a sticky header or a floating layer never covers it entirely.
  - Each of the three checks fails when it selects no story, so an empty run is never green.
- **Token checks:** the generated token files match the source, no component references a primitive token, and every semantic contrast pair passes (section 4).
- **Package tarball verification:** `pnpm pack --dry-run` confirming only compiled `dist/` artifacts and metadata ship.
- **Security gates:** Gitleaks secret scan and blocking `pnpm audit --audit-level=high`.

Automated checks catch only part of the WCAG failures, so a component reaches
`stable` only after the manual review section 7 asks for.

## 9. Deprecation and breaking changes

1. A breaking change to a `stable` component (a removed or renamed prop,
   variant or token, a changed default, a changed DOM or accessible name) is
   released only in a major version, with a migration note in the changelog.
2. A component, prop or token is deprecated in a minor release before it is
   removed: its Docs page says `deprecated`, names the replacement and the
   major version that removes it; a development-only console warning fires
   when it is used; the JSDoc `@deprecated` tag makes editors and the
   `@typescript-eslint/no-deprecated` lint rule flag it in consumers.
3. It is removed in the next major release, never in the minor that
   deprecates it.

## 10. Design and code parity

When the library has a Figma library, design and code are one system:

1. Components, variants, props and tokens carry the same names in Figma and
   in code (Figma variables mirror the token tiers of section 4).
2. Every `stable` component is linked to its Figma component with
   [Figma Code Connect](https://developers.figma.com/docs/code-connect)
   (`*.figma.tsx` next to the component), so Dev Mode and coding agents
   reading Figma through its MCP server get the library's real import and
   props instead of generated markup.
3. A component or token that changes in code changes in Figma in the same
   release, and the other way round; the pull request links the Figma change.

## 11. Branch, release and registry model


- **Branches:** every library is a main-only repository (`main_only_repos` in `.github/repo-sync.config.yml`, protected through `rules/main-only.json`). Work branches (`<type>/<description>`) start from `main` and merge into `main` through auto-merge once the required checks pass; there are no `dev` or `stg` branches.
- **Release:** semantic-release derives the version from the Conventional Commit titles, as the [release standard](/docs/release-standard.md) defines for libraries: every merge into `main` with a versionable change publishes `X.Y.Z` on `latest`. There are no pre-releases; a consumer tests a new version in its own `dev` and `stg` before promoting it. The semantic-release config is `"branches": ["main"]` with the plugins `@semantic-release/commit-analyzer`, `@semantic-release/release-notes-generator`, `@semantic-release/npm` and `@semantic-release/github`; nothing is pushed back to the branch.
- **Workflows:** the shared workflows of this repository, pinned to an exact release tag (`lumina-w/engineering-standards/.github/workflows/<file>@vX.Y.Z`): `shared-ci-design-system.yml` (with `test-image-target: dev`), `shared-docs-check.yml`, `shared-commitlint.yml`, `shared-pr-title.yml`, `shared-gitleaks.yml`, `shared-security-audit-node.yml` and `shared-release-design-system.yml`. The release builds the package in the `build` stage and runs semantic-release in the `dev` stage, so nothing is installed on the runner.
- **Registry:** the public npm registry (`https://registry.npmjs.org/`) under `@lumina-w`, `publishConfig.access = "public"`. Publication uses npm trusted publishing (OIDC from the repository's release workflow, with provenance): no npm token exists in the repository, its secrets or any workflow. Each package registers its repository and release workflow as its trusted publisher on npmjs.com.
- **Consumers:** install the packages from the public registry with no `.npmrc` entry, token or BuildKit secret for `@lumina-w`.
- **A library inside a product monorepo** (the `ui/` component of the [Monorepo Standard](monorepo-standard.md#the-ui-library)) follows that standard instead of this section: it lives in the product repository and its `dev -> stg -> main` flow, is consumed with `workspace:^`, is versioned with `ui-vX.Y.Z` tags and is not published to a registry. Sections 1 to 10 and 12 apply to it unchanged.

## 12. Containers and local development

A library follows the [Container Dependencies Standard](container-dependencies-standard.md) like every other repository:

- One Dockerfile with the `deps`, `dev`, `build` and `runtime` stages. Storybook and the tests run from `dev`; the package and its Storybook are built in `build` and published from that output, with semantic-release running in `dev` (which holds git); `runtime` serves the built Storybook as a static site.
- Locally, Storybook runs in Compose at `ui.<product>.localhost:<port>`, with the port of the library's `ui` entry in [`rules/environments.json`](/rules/environments.json) (`w-ui` is 6006).
- Each published version has its Storybook built from the same commit, attached to the release.

## 13. Adoption

A library adopts the 2026-12-09 amendment in one PR into `main`:

- `.releaserc.json` with `"branches": ["main"]` and `publishConfig` pointing at `https://registry.npmjs.org/` with `access: public`; no `.npmrc` entry for `@lumina-w`.
- `release.yml` calls `shared-release-design-system.yml` on `push` to `main`, granting `contents: write`, `issues: write`, `pull-requests: write` and `id-token: write` and passing `RELEASE_APP_PRIVATE_KEY` by name, instead of installing and publishing on the runner.
- The package registers the repository and `release.yml` as its trusted publisher on npmjs.com.

A library adopts alphabetical order (section 3, rule 6) and the Foundations scope (section 6) in one PR: `storySort` alphabetical inside each layer, `eslint-plugin-perfectionist` with the rules of rule 6 and `lint --fix` applied, the lists and tables of its docs sorted, and anything on a Foundations page that rule 1 of section 6 does not list moved to the component or product that owns it.

A library adopts the WCAG layout checks of section 8 in one PR that adds the three checks to `test:a11y`, fixes what they find (or lists an exempt story with its reason) and updates the Accessibility section of the Elevation, Spacing and Typography pages to name these tests.

A library adopts the 2026-12-15 amendment (the Foundations page structure of section 6) in one PR that restructures its `src/foundations/` pages and changes nothing else.

A library adopts the 2026-12-16 amendment (Brand holds the marks, `Guides/Brand files` holds what is generated from them) in one PR that adds `Guides` first in `storySort`, moves the generated files table and their usage out of the Brand page into `Guides/Brand files`, and changes nothing else.

A library adopts the 2026-12-18 amendment in one PR: the documentation restructured as the [Design System Documentation Standard](design-system-documentation-standard.md) says (section 11 there), the theme addon removed and the catalog forced light, the required semantic tokens of section 4, rule 7, `cn` on `tailwind-merge` with its test, `./base.css` exported and included in `styles.css`, and its components moved under `src/components/`.

A library adopts the 2026-12-13 amendment (sections 4 to 10) in its own pull requests, foundations first, then one atomic layer at a time: every existing component starts as `experimental` or `beta` by the criteria of section 7, and moves up as it meets them.

Known gaps: the template has no Dockerfile yet, so a new library adds the four stages before its first release; it has no `src/foundations/blocks.tsx` (the documentation blocks of section 6 of the Design System Documentation Standard) and no token source, so a new library writes them before it copies `docs/foundation-docs.mdx` and `docs/guide-docs.mdx`; and it does not have the `test:stories`, `test:visual` and token checks of section 8 or a Docs page yet, so a new library adds them with its first component.
