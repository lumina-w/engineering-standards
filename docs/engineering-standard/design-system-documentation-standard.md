# Design System Documentation Standard

- Status: approved by the owner on 2026-12-18. Component pages (section 6)
  approved by the owner on 2026-12-18. Amended on 2026-12-18: tones under
  `Variants`, inert practice samples and the relative stories import.
  Amended on 2026-12-19 by the owner: the completeness checklist of
  section 6 and its checks.
- Scope: the written Storybook documentation of every React component
  library of the `lumina-w` organization, whatever the product, whether the
  library is its own repository or the `ui/` component of a product monorepo.
  It covers `Guides/`, `Foundations/` and the page of every component, and
  details section 6 of the
  [React Design System Standard](react-design-system-standard.md), which
  stays the source of the page list and the WCAG criteria of Foundations.
- Placeholders: `<prefix>` is the library's CSS custom property prefix
  (`--<prefix>-color-action`), `<package>` its npm name, `<Product>` the
  product name a mark spells, `<library-root>` the folder that holds the
  library's `package.json`, `<Layer>` an atomic layer (`Atoms`, `Molecules`,
  `Organisms`, `Templates`) and `<layer>` its folder, `<Component>` a
  component name and `<component>` its kebab-case file name.

## Contents

<!-- toc -->
- [1. Principles](#1-principles)
- [2. Sidebar and files](#2-sidebar-and-files)
- [3. Rules every page follows](#3-rules-every-page-follows)
  - [Headings](#headings)
  - [Text forms](#text-forms)
  - [Links, paths and commands](#links-paths-and-commands)
  - [Tables](#tables)
- [4. Guides](#4-guides)
  - [Brand files](#brand-files)
  - [Installation](#installation)
- [5. Foundations](#5-foundations)
  - [Sections](#sections)
  - [Tokens and When to use which, per page](#tokens-and-when-to-use-which-per-page)
  - [Accessibility](#accessibility)
  - [In code](#in-code)
  - [Do and don't](#do-and-dont)
- [6. Component pages](#6-component-pages)
  - [Files](#files)
  - [Sidebar and stories](#sidebar-and-stories)
  - [Page sections](#page-sections)
  - [Completeness](#completeness)
  - [Variants](#variants)
  - [Tones](#tones)
  - [Light and dark](#light-and-dark)
  - [One component per page](#one-component-per-page)
- [7. Documentation blocks](#7-documentation-blocks)
- [8. Token names the documentation relies on](#8-token-names-the-documentation-relies-on)
- [9. Ready for the first atom](#9-ready-for-the-first-atom)
- [10. Enforcement](#10-enforcement)
- [11. Adoption](#11-adoption)
<!-- tocstop -->

## 1. Principles

1. **Written pages.** The documentation is Storybook MDX written by hand.
   No page is an Autodocs page without written content.
2. **English, fixed headings.** Every page, heading, column header and
   sentence is in English. Headings are the exact strings of this standard,
   in sentence case.
3. **Light theme only.** The documentation always renders in the default
   light theme, whatever the operating system prefers:
   - `.storybook/preview.tsx` sets `data-theme="light"` on the root element
     when it loads and `parameters.docs.theme` to `themes.light`.
   - `.storybook/manager.ts` sets the manager theme to `themes.light`.
   - No theme toolbar or theme decorator exists.
   - Dark values are still documented, as data: a `Light` and a `Dark` column
     (section 7). A Do and don't sample never paints a dark background.
   - A component page shows its dark rendering only inside a `ThemePreview`
     card (section 6, Light and dark), which applies the dark theme to that
     card alone; the page around it stays light.
   - Component stories are still tested in both modes (section 8 of the React
     Design System Standard): the test sets `data-theme`, not a toolbar.
4. **Generated, never copied.** Every variable name, value, Tailwind utility,
   contrast ratio and preview of a token is rendered from the token source by
   the library's documentation blocks (section 7). A block throws when a
   token it renders is not published in `tokens.css`. Hand-written content is
   limited to prose, the `uses` strings, code snippets, the two Guides
   reference tables and the Do and don't rows.
5. **Honest status.** Anything pending is written as pending, with what will
   close it: "Not yet verified by a test: the Heading component checks it
   when it is built." A page never claims a test, a style or a file that
   does not exist.
6. **Alphabetical order** (section 3, rule 6 of the React Design System
   Standard), except the fixed orders this standard defines: the sidebar
   sections, the H2 of each page, the H3 under `Tokens`, a scale, the
   variants of a component (section 6), the rows of a States table, and the
   rows of Do and don't.

## 2. Sidebar and files

`parameters.options.storySort` is
`{ method: 'alphabetical', order: ['Guides', 'Foundations', 'Atoms', 'Molecules', 'Organisms', 'Templates'] }`,
so pages sort alphabetically inside each section.

| Section | Storybook title | File |
|---|---|---|
| Guides | `Guides/Brand files` | `src/guides/brand-files.mdx` |
| Guides | `Guides/Installation` | `src/guides/installation.mdx` |
| Foundations | `Foundations/Brand` | `src/foundations/brand.mdx` |
| Foundations | `Foundations/Colors` | `src/foundations/colors.mdx` |
| Foundations | `Foundations/Elevation` | `src/foundations/elevation.mdx` |
| Foundations | `Foundations/Iconography` | `src/foundations/iconography.mdx` |
| Foundations | `Foundations/Motion` | `src/foundations/motion.mdx` |
| Foundations | `Foundations/Shape` | `src/foundations/shape.mdx` |
| Foundations | `Foundations/Spacing` | `src/foundations/spacing.mdx` |
| Foundations | `Foundations/Typography` | `src/foundations/typography.mdx` |

No other Guides or Foundations page exists. The shared files are:

| File | Holds |
|---|---|
| `src/foundations/blocks.tsx` | The documentation blocks of section 7 and the `tokens` re-export |
| `src/foundations/contrast.ts` | `contrastRatio(foreground, background)`: WCAG relative luminance, a translucent `#RRGGBBAA` foreground composited over an opaque background |
| `src/foundations/contrast-pairs.ts` | Every foreground and background pair the colour roles define, each `text` (4.5:1), `non-text` (3:1) or `decorative` |
| `.storybook/preview.tsx` | The light theme, `storySort`, the styles import |
| `.storybook/manager.ts` | The light manager theme |
| `.storybook/docs.css` | The documentation chrome restyled with the library's own tokens (surface, text, links, table borders, zebra rows, inline code) |

Every page file starts the same way:

1. `import { Meta } from '@storybook/addon-docs/blocks';`
2. The page's other imports, the blocks imported by name from
   `@/foundations/blocks` in alphabetical order.
3. `<Meta title="<Section>/<Page>" />`
4. `# <Page>`: the H1 is the last segment of the title.

## 3. Rules every page follows

### Headings

- One H1. The H2 are exactly the list of the page (sections 4, 5 and 6), in
  that order. A section with nothing to say keeps its heading and says so in
  one sentence.
- Under `## Tokens` there is one H3 per rendered block, so every table or
  grid has a heading. An installation guide's `## CSS integration` and a
  component page's `## Variants` are the only other H2 with H3.
- No H4.

### Text forms

| Content | Form |
|---|---|
| Overview | One paragraph, two or three sentences: what the foundation governs, then the principle or the source fact behind it |
| When to use which | Bullets `- **<Label>:** <sentences>`, sorted by label, role names in code formatting; an optional last bullet with no label for the general rule |
| Intro of an H3 | Optional, one or two sentences, before the block |
| Note after a block | Optional, one paragraph: what the preview shows, where related tokens live, what is pending |
| Modes and preferences | One paragraph: light and dark, `prefers-reduced-motion`, `forced-colors`, in that order, each saying what changes and what does not |
| Accessibility | One bullet per WCAG criterion (section 5) |
| In code | Code blocks (section 5), then one closing paragraph |
| Do and don't | The table of section 5 |

### Links, paths and commands

- An internal link is `[<Page title>](?path=/docs/<section>-<page>--docs)`,
  for example `[Brand files](?path=/docs/guides-brand-files--docs)`. The
  label is the exact page title, never "this guide" or a paraphrase. In an
  HTML table the same target goes in `<a href="?path=...">`.
- An external link is a plain Markdown link to a stable public page (WCAG,
  web.dev, this standard).
- A path is written from `<library-root>`: `src/tokens/...`, `tests/...`.
- A command is written exactly as the repository runs it from its root
  (`pnpm --filter <package> run <script>` in a monorepo,
  `pnpm run <script>` in a library repository).
- A token is named in prose by its role in code formatting (`action`,
  `fg-muted`, `control-md`); the full variable (`--<prefix>-color-action`)
  appears only in tables and code blocks.

### Tables

- Generated tables come from a block (section 7). Hand-written tables are
  raw HTML `<table>` with `<thead>` and `<tbody>`, never Markdown pipe
  tables, so a cell can hold a preview.
- Column headers are the exact strings of section 7.
- Rows sort ascending by value when the table is a scale, otherwise
  alphabetically by the first column.
- A preview that needs the full width (a layout width, a breakpoint) goes in
  a second row under its token, spanning every column; that table has no
  `Preview` column.

## 4. Guides

Guides are how a product integrates the library: files it copies and code it
writes. A Guides page has no Overview H2: an introduction paragraph sits
under the H1. Its last H2 is `Do and don't` (section 5), with four rows.

### Brand files

Introduction paragraph: how many browser and installation files and scalable
marks the library publishes, the package subpath that serves them
(`<package>/brands/*`), and a link to the Brand foundation page for how the
marks are used.

| H2 | Holds | Form |
|---|---|---|
| `Files` | Every file generated from the marks | The files table, then two paragraphs: how the raster files are produced (frames of the ICO, mark share, maskable safe zone, opaque Apple icon, no upscaling), and the geometry master path with the generate and check commands |
| `In a page` | The `<head>` tags and the web app manifest | Paragraph, `html` block (`icon` with `sizes` and `type`, `apple-touch-icon`, `manifest`, and when the product has share cards `og:image`, `og:image:width`, `og:image:height`, `og:image:alt`, `og:locale` and `twitter:card` `summary_large_image`), paragraph with a link to the web app manifest guidance, `json` block (the manifest `icons` array: `any` 192 and 512, `maskable` 512) |
| `Access from code` | How code reaches a file | Paragraph, `ts` block importing the SVG mark URL, a paragraph saying an interface renders the mark through the Logo component, a paragraph on how files reach each consumer (sync script or build step), a closing link to Installation |
| `Do and don't` | Four rows | Section 5 |

The files table:

| Column | Cell |
|---|---|
| `File` | A link to the served file, then the package subpath in code formatting on its own line |
| `Format and size` | `PNG, 180 × 180`, `ICO, 16 × 16, 32 × 32, 48 × 48`, `SVG, scalable` or `PNG, 1200 × 630` |
| `Use` | What reads the file: browser tab, iOS home screen, manifest `any`, manifest `maskable`, in-page mark, link preview (with its language) |
| `Preview` | The file at 48 px with `alt=""`; an ICO shows each frame at its own size; a share card at 300 px wide |

The required files, in the table's alphabetical order: `apple-touch-icon.png`
(180 × 180, opaque), `favicon.ico` (16, 32 and 48), `icon-192.png`,
`icon-512.png`, `icon-maskable-512.png`, `mark.svg`, and one
`social-card-<locale>.png` per product language (`social-card-en.png`,
`social-card-es.png`) when the product publishes pages people share.

Icon shapes: the favicon frames, `icon-192.png` and `icon-512.png` are a full
circle (radius 100 %, transparent outside it) with the mark at most 72 % of
the icon. `apple-touch-icon.png` is an opaque square and
`icon-maskable-512.png` fills its square with the mark inside the central 80 %
safe circle, because iOS and the launcher apply their own mask: a circle
drawn inside them would get black corners on iOS or be cut by the mask.

A share card follows the link preview requirements of the platforms that read
it (the [Open Graph protocol](https://ogp.me/), Meta's
[images in link shares](https://developers.facebook.com/docs/sharing/webmasters/images),
X's [summary card with large image](https://developer.x.com/en/docs/x-for-websites/cards/overview/summary-card-with-large-image)
and WhatsApp's [link previews](https://developers.facebook.com/documentation/business-messaging/whatsapp/link-previews/)):

| Rule | Value |
|---|---|
| Size and ratio | 1200 × 630 px (1.91:1), sRGB |
| Format and weight | PNG (or JPEG for a photographic background), at most 300 KB so WhatsApp shows it (its limit is 600 KB; Meta allows 8 MB, X 5 MB); never SVG, WebP or an animated image |
| Safe area | Logo and text inside the central 1080 × 510 px (60 px margins), so the 2:1 crop of X and a square thumbnail keep them |
| Content | The logo (mark and product name), one headline of at most eight words taken from the product copy in that language, optionally a short supporting line and one product visual; no URL (the platform prints the domain), no buttons, no fine print, no claims the page does not make |
| Type and colour | The library's display and text families, and only its colour tokens; headline at least 56 px and supporting text at least 32 px, so it reads at a 500 px wide preview; text contrast meets 4.5:1 |
| Language | One card per language, the same layout, the headline and `og:image:alt` translated; the page of each language points `og:image` at its own card |
| Source | Designed, not generated from the marks: the card lives in `src/brands/source/` and the brand check fails when its size, format or weight breaks this table |

### Installation

Introduction paragraph: what the package is (private workspace package or
public npm package), what it exposes (CSS tokens, a Tailwind theme, base
styles, self-hosted fonts, brand assets, components) and which kinds of
consumer read it.

| H2 | Holds | Form |
|---|---|---|
| `Workspace access` or `Package access` | `Workspace access` inside a monorepo: the build command and the `workspace:^` dependency. `Package access` for a published library: the install command | Sentence, `sh` block, sentence, `json` block of the dependency, a status paragraph |
| `Entry points` | Every subpath of `package.json` `exports` | The entry points table |
| `CSS integration` | One subsection per way of loading the styles | A paragraph, then three H3 in this order: `Framework-neutral CSS` (`css` block importing fonts, tokens and base styles, and a rule reading a variable), `Tailwind v4` (`css` block: `tailwindcss`, fonts, `tokens.css` in `layer(base)`, `theme.css`, `base.css` in `layer(base)`, and `@source` pointing at the library's `dist`, then a paragraph explaining why `@source` is needed), `Compiled stylesheet` (`ts` block importing `styles.css`, then a paragraph). Each H3 opens with a sentence ending in a colon |
| `<Frameworks>` | How each consuming framework renders the components, named after them (`React and Astro`) | Two paragraphs: server rendering and hydration, then static files that need no JavaScript, with a link to Brand files |
| `Themes and user preferences` | `data-theme` on the root, the system preference, reduced motion | Paragraph, `html` block with `<html data-theme="light">`, two paragraphs, links to Motion, Colors and Spacing |
| `Token source and verification` | The token source, what is generated from it, what fails when | Paragraph naming the source and generated files and what `build` and `test` enforce, sentence, `sh` block with the generate and check commands |
| `Do and don't` | Four rows | Section 5 |

The entry points table:

| Column | Cell |
|---|---|
| `Package entry` | The subpath in code formatting |
| `Use` | What it is for, one sentence |
| `Example` | An import, a file name or, for a stylesheet, the consumer it suits |
| `Preview` | A live sample read from that entry |

The required entries, alphabetically: `<package>`, `<package>/assets`,
`<package>/base.css`, `<package>/brands/*`, `<package>/fonts.css`,
`<package>/fonts/*`, `<package>/icons/*`, `<package>/styles.css`,
`<package>/theme.css`, `<package>/tokens.css`, and
`<package>/illustrations/*` when the library ships illustrations.

## 5. Foundations

### Sections

Every Foundations page has exactly these H2, in this order:

| H2 | Holds |
|---|---|
| `Overview` | What the foundation governs and its principle |
| `When to use which` | How to pick each role by purpose, and which to use instead |
| `Tokens` | The H3 of the page (below), semantic roles first, primitives last |
| `Modes and preferences` | What changes in dark mode, under reduced motion and under forced colors |
| `Accessibility` | The WCAG criteria of the page |
| `In code` | How a component reads the tokens |
| `Do and don't` | Four paired examples |

### Tokens and When to use which, per page

The H3 under `Tokens` are fixed and in this order. A conditional H3 exists
only when the library has that kind of token. The labels of `When to use
which` are the minimum set, sorted alphabetically; a library adds a label
for a role group of its own.

| Page | H3 under `Tokens`, in order | Labels of `When to use which` |
|---|---|---|
| Brand | `Marks`, `Mark contrast` | `Clear space and minimum size`, `Dark`, `Default`, `Monochrome`, `On-action` |
| Colors | `Semantic roles`, `Product roles` (conditional), `Category swatches` (conditional: colors a person picks), `Contrast pairs`, `Palette` | `Actions`, `Feedback`, `Focus and boundaries`, `Surfaces`, `Text`, `Tracks and placeholders` |
| Elevation | `Layers`, `Shadows`, `Opacity` | `Float`, `Focus and marker`, `Opacity`, `Small, medium and large`, `Stacking` |
| Iconography | `Sizes`, `Color variants`, `Catalog`, `Product icons` (conditional: glyphs the icon set lacks) | `Actions`, `Brand`, `Color`, `Graphics`, `Interaction`, `Sizes` |
| Motion | `Durations`, `Easings`, `Animations` | One label per duration and easing role |
| Shape | `Radii`, `Border widths` | `Border width`, then one label per radius role |
| Spacing | `Gap roles`, `Inset roles`, `Offset roles`, `Layout roles`, `Responsive values`, `Shared sizes`, `Scale`, `Breakpoints` | `Container roles`, `Control sizes`, `Gap roles`, `Gutter and sections`, `Inset roles`, `Offset roles`, `Responsive layout`, `Space scale` |
| Typography | `Text styles`, `Text sizes`, `Numeric styles` (conditional), `Families`, `Letter spacing`, `Weights` | `Code and fixed-width values`, `Display`, `Interface`, `Numbers`, `Scale` |

Notes that belong to a page:

- **Brand:** the Tokens intro names the colour roles the mark reads and says
  the brand has no colour tokens of its own. Generated files are never here:
  they are in Brand files.
- **Colors:** `Semantic roles` opens with "Each row shows the generated CSS
  custom property, its Tailwind utilities and both mode values." The
  `Palette` note says which primitives exist and that components never use
  them.
- **Motion:** the `Durations` intro says the bars share one timeline, the
  previews loop unless reduced motion is requested, and the button in the
  `Preview` header pauses them.
- **Spacing:** `Responsive values` holds the interactive block (section 7)
  and a note on which values are fixed and which are fluid. `Breakpoints`
  notes that custom properties cannot be used in media queries.
- **Typography:** the `Text styles` intro says components use a text style
  and the primitives exist to build them.

### Accessibility

One bullet per criterion, in ascending criterion number:

```md
- [<number> <name>](https://www.w3.org/TR/WCAG22/#<anchor>). <What the criterion requires.> <The value the tokens meet.> Verified by `<test file>`.
```

When no test checks it yet, the last sentence is "Not yet verified by a test:
`<what will check it, and when>`." There is no extra bullet about tests. The
criteria of each page are the table of section 6 of the React Design System
Standard; Motion carries 2.3.3, which is AAA, and says so.

### In code

1. A `css` block: a rule reading the page's custom properties, with the
   `@media (prefers-reduced-motion: reduce)` or `@media (forced-colors:
   active)` rule the page's preferences require.
2. An `html` block: the same result with Tailwind utilities.
3. Optionally a `ts` or `tsx` block: the import a consumer writes (Brand:
   the asset exports; Iconography: the icon component).
4. One closing paragraph: what has no utility and how to reach it, and a
   link to Installation for loading the styles.

### Do and don't

The last H2 of every Guides and Foundations page:

```mdx
<table>
  <thead>
    <tr>
      <th>Do</th>
      <th>Don't</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>
        <Imperative sentence.>
        <PracticeExample>...</PracticeExample>
      </td>
      <td>
        <Imperative sentence.>
        <PracticeExample>...</PracticeExample>
      </td>
    </tr>
  </tbody>
</table>
```

- Exactly four rows. Row by row, the Don't is the mistake the Do prevents.
- Each cell is one imperative sentence ending in a period, then one
  `PracticeExample` holding a rendered sample or a code snippet.
- A sample uses the light theme. One that must show a mark or a fill uses
  the light artwork on its intended background.

## 6. Component pages

Every component of `Atoms`, `Molecules`, `Organisms` and `Templates` has one
Docs page and one stories file. A story opened from the sidebar shows the
rendered component and nothing else: Storybook has no place for prose there.
So the Docs page holds everything a person needs (when to use it, its
variants, sizes, states, tokens, props, accessibility and content), and the
sidebar never sends a reader to a bare variant.

### Files

One folder per component, named after it in kebab case, inside its layer:

| File | Holds |
|---|---|
| `src/components/<layer>/<component>/<component>.tsx` | The component, its variants and its props type |
| `src/components/<layer>/<component>/<component>.stories.tsx` | `Playground`, then one story per variant, size and state |
| `src/components/<layer>/<component>/<component>.mdx` | The Docs page, from `templates/react-design-system/docs/component-docs.mdx` |
| `src/components/<layer>/<component>/<component>.test.tsx` | Unit, server rendering and interaction tests |
| `src/components/<layer>/<component>/index.ts` | The component's public exports |
| `src/components/<layer>/index.ts` | The exports of every component of the layer, alphabetically |

The Docs page imports its stories by relative path, with the
`allow-parent-path` marker and its reason on the line (an exception of the
Path Standard). Storybook's indexer resolves the CSF file named in `of={}`
without the bundler's aliases and fails to start with `@/`. Every other
import of the page uses the alias:

```js
import * as ButtonStories from './button.stories'; // allow-parent-path: Storybook's indexer resolves the CSF file of of={} without aliases
```

A file the component needs and no other component uses (a variant map, a
hook) stays in its folder. A file two components share moves to the lowest
layer both read, or to `src/lib/`.

### Sidebar and stories

Each component has exactly two sidebar entries, `Docs` first:

```text
Atoms
  Button
    Docs
    Playground
```

- The stories file sets `title: '<Layer>/<Component>'`, `component`,
  `tags` with the status of section 7 of the React Design System Standard,
  and the default `args`.
- `Playground` is the only story in the sidebar: the default variant, every
  prop editable in the Controls panel, and the accessibility panel. It has
  no `tags` of its own.
- Every other story carries `tags: ['!dev']`: it stays out of the sidebar,
  is still tested (axe, visual regression and its `play` function) and is
  shown by the Docs page.
- One story per value of each axis, with every other axis at its default:
  one per variant (`Primary`, `Danger`), per size (`Small`, `Large`) and per
  state (`Disabled`, `Loading`). The default value of an axis has no story
  of its own: `Playground` shows it. A story never combines two axes, except
  `Matrix`, which renders every variant in every size and state for the
  visual baselines and is never shown on the page.
- Story names are the value in PascalCase. The variant name comes from the
  `variant` prop, never from a colour (`Danger`, not `Red`).
- Hover, focus and active are not reachable without a pointer, so their
  stories force them with `storybook-addon-pseudo-states`, at the same
  version as `storybook`, on the control only: `parameters: { pseudo: {
  hover: ['button'] } }`, never `true`, which forces the state on every
  element of the story (the wrapper gets a focus ring, an icon gets an
  outline). Every other state is a prop.
- Behaviour (keyboard, click, focus, loading) is asserted in `play`
  functions, not only rendered.

### Page sections

The H2 of every component page, in this order. A section that does not
apply keeps its heading and says why in one sentence (`This component has
one size.`):

| H2 | Holds | Form |
|---|---|---|
| `Overview` | Status, what it is and what it does for the person using the interface | `**Status:** \`<status>\``, then one paragraph of two or three sentences. No `ThemePreview`: Anatomy shows the component, and the page never renders the same story twice in a row |
| `When to use` | The cases it is for, and the cases another component is for | Bullets `- **<Case>:** <sentence>`, sorted by case; a bullet for a case another component covers names it with a link: `Use [<Component>](?path=/docs/<layer>-<component>--docs) instead.` |
| `Anatomy` | Its named parts | A numbered list in the order the parts appear on screen (`1. **Container:** <sentence>`), then `<ThemePreview of={Stories.Playground} />` |
| `Variants` | Every value of the `variant` prop, then every value of the `tone` prop when the component has one | One H3 per variant, then one `### Tones` H3 (below). A component with no variants says so in one sentence |
| `Sizes` | Every value of the `size` prop | The sizes table |
| `States` | Every state the component has | The states table |
| `Shared tokens` | The tokens every variant reads (radius, focus ring, text style, height) | `<ComponentTokens rows={...} />` |
| `Props` | The props, generated from the TypeScript types | `<PropsTable of={Stories} />`, with `requiredWhen` for a prop a type union requires only in some cases (`{ disabledReason: 'When disabled is true' }`), then a paragraph only for a prop whose type does not explain it |
| `Accessibility` | The WCAG criteria, the keyboard, what a screen reader announces | Bullets in the form of section 5, then the keyboard table, then one paragraph naming the WAI-ARIA Authoring Practices pattern with its link |
| `Content` | How to write its labels and messages, which always come in through props | Bullets `- **<Label>:** <sentence>`, sorted by label |
| `Do and don't` | Four paired examples | The table of section 5 |

The sizes table, ascending by height:

| Column | Cell |
|---|---|
| `Size` | The prop value in code formatting |
| `Height token` | The control height role (`control-sm`) |
| `Use` | Where the size fits, one sentence |
| `Light` | The size's story in the light theme |
| `Dark` | The same story in the dark theme |

The states table, rows in this order and only those that apply: default,
hover, focus, active, pressed, selected, disabled, loading, invalid,
read-only, empty.

| Column | Cell |
|---|---|
| `State` | The state, and the prop or attribute that sets it (`disabled`, `aria-busy`) |
| `When` | When the component is in it, one sentence |
| `Light` | The state's story in the light theme |
| `Dark` | The same story in the dark theme |

The `Light` and `Dark` cells of both tables are one `ThemePreview` per row
with `layout="cells"`, which renders its two cards into the two cells.

The keyboard table:

| Column | Cell |
|---|---|
| `Key` | The key in `<kbd>` (`Enter`, `Space`, `Tab`, `Shift + Tab`, `Escape`) |
| `Action` | What it does, one sentence |

### Completeness

A page documents everything its component does, and only what it does. Its
author goes through this list against the component's source, not against
the page as it stands, when the page is written, whenever the component
changes and whenever the page is reviewed. A review of a library's pages
runs it on every component, never on a sample, and a page is not done while
an item fails:

1. **Composition.** Every library component the source renders, imported
   or received through a prop (an action slot, a trigger), is named and
   linked in `Overview` or `Anatomy` with the part it plays:
   `[Icon](?path=/docs/atoms-icon--docs): the glyph of each tone`. An atom
   or molecule that others build on says which ones use it when that helps
   a reader choose.
2. **Variants, tones and sizes.** Every value of every union prop has its
   H3 or its row, with its `Light` and `Dark` previews, the default
   included.
3. **States.** Every state the source styles or handles has its row with
   its previews: each `hover`, `focus-visible`, `active`, pressed,
   selected, disabled, loading, invalid, read-only and empty state, and
   every internal one (open, appearing, leaving). A state that cannot be
   previewed because the component keeps it inside is a defect of the
   component: it gets the prop that renders it (`defaultOpen`), never a
   paragraph in place of the preview.
4. **Props.** Every prop has a JSDoc description and a real type in the
   Props table; no row is empty, `unknown` or missing. A prop that also
   exists on the native element (`disabled`, `rows`) is omitted from the
   native props type, so the docgen filter, which drops native
   attributes, keeps it. The paragraph after the table explains only what
   the types do not: precedence between props, controlled and uncontrolled
   use, what a callback receives and when it runs.
5. **Claims.** Every sentence is true of the current source and tokens.
   Every `Verified by` names a test that asserts that exact claim; a claim
   no test asserts says `Not yet verified` and what would verify it. A
   `Verified by` that points at a suite which does not check the claim is
   a false claim, not a weaker one.
6. **Defects found while documenting.** When the source does not do what
   the page should say (an action that still runs while disabled, a value
   outside its range, focus lost when an element leaves, a state no prop
   can show), the component is fixed, with its test, in the same change.
   A defect is never written down as behaviour, and one that cannot be
   fixed in the change is reported to the owner, never left silently.

### Variants

Each variant is an H3 named after it (`### Primary`), ordered by emphasis,
from most to least, as the component's variant type lists them. Every H3
holds, in this order:

1. One sentence: what the variant is.
2. `**When to use:** <sentences>`
3. `**When not to use:** <sentences>`, naming the variant or component to
   use instead.
4. `<ThemePreview of={Stories.<Variant>} />`
5. `<ComponentTokens rows={...} />` with the tokens this variant reads and
   the others do not (fill, text, border, hover), one row per part.

### Tones

A `tone` prop is a second visual axis that only recolours the component
(the text roles of a text or an icon, the brand treatment of a logo), so it
never gets an H3 per value. It is one last H3 under `## Variants`,
`### Tones`, after the variant H3 or after the sentence of a component with
no variants: one sentence on the default and when to pick another tone,
then this table, rows in the order of the component's tone type:

| Column | Cell |
|---|---|
| `Tone` | The prop value in code formatting |
| `Use` | Where the tone fits, one sentence |
| `Role` | The colour roles it reads, in code formatting (`fg-muted`) |
| `Light` | The tone's story in the light theme |
| `Dark` | The same story in the dark theme |

The `Light` and `Dark` cells are one `ThemePreview` per row with
`layout="cells"`, as in the sizes and states tables.

### Light and dark

`ThemePreview` shows a story twice, side by side, in two cards captioned
`Light` and `Dark` (stacked below the `sm` breakpoint):

- Each card is an element with `data-theme="light"` or `data-theme="dark"`,
  the `bg` background of its theme, the `border` boundary and the `card`
  radius. Because every role is a custom property scoped to `[data-theme]`,
  the component inside the dark card resolves every token to its dark value.
  A dark background behind the light component is never used: it shows a
  rendering no person sees.
- The library's `tokens.css` declares each mode on `[data-theme="<mode>"]`,
  a selector that matches any element, not only the root (section 9).
- The page around the cards stays light: the page chrome, the prose, the
  tables and the Do and don't samples.
- The pseudo-states addon marks only the first rendering of a story, so
  each card marks the elements its story names itself; the dark card shows
  the same forced state as the light one.
- A card clips its content to its radius (`overflow: hidden`). Anything
  that floats over the page, such as a tooltip, renders in the top layer
  and is not clipped.
- axe checks both cards of every `ThemePreview` on the page. The visual
  baselines are taken from the stories in both modes, not from the page.

### One component per page

- A page renders only its own component. A pairing with another component
  (a label and its field, a checkbox and its text) is a molecule and is
  shown on the molecule's page; on the atom's page a Do and don't sample of
  it is code, not a rendering.
- Every mention of a foundation is a link to its page, such as "a text
  style of the `[Typography](?path=/docs/foundations-typography--docs)`
  foundation".
- Previews and samples carry the `sb-unstyled` class, and every rule of the
  documentation stylesheet skips it (`:not(.sb-unstyled *)`), so the page
  never recolours the component or changes its margins.
- Numbered lists keep their markers, and table cells align to the top.

## 7. Documentation blocks

`src/foundations/blocks.tsx` exports these blocks, for the Guides,
Foundations and component pages. Names, props, columns and
row order are fixed; the rendering details follow the library's tokens.

| Block | Used in | Columns, in order | Rows |
|---|---|---|---|
| `TokenTable` | Every token group with one value per token | `CSS custom property`, `Tailwind`, `Value`, `Use` (when `uses` is passed), `Preview` | Ascending by value with `scale`, otherwise alphabetical |
| `TokenTable` with `darkValues` | A token group with a value per mode (shadows) | `CSS custom property`, `Tailwind`, `Light`, `Dark`, `Use` (when passed). Each mode cell holds its preview and its value | Same |
| `ColorRoles` | Colors, `Semantic roles` and `Product roles` | A `ColorTable` of the light and dark roles, split by its `product` prop into interface roles and roles of one product | Alphabetical by role |
| `ColorTable` | Colour roles, category swatches and the palette | `CSS custom property`, `Tailwind`, then `Light` and `Dark` for roles or `Value` for the palette. Each value cell is a swatch and its hexadecimal value | Alphabetical by role |
| `ContrastPairs` | Colors, `Contrast pairs` | `Foreground / background`, `Minimum`, `Light`, `Dark`. Each mode cell is a preview on the background with the ratio to two decimals and `Pass`, `Below minimum` or `not required` | Alphabetical by foreground, then background |
| `TextStyles` | Typography, `Text styles` | `CSS custom property` (`--<prefix>-text-style-<name>-*`), `Tailwind` (`text-style-<name>`), `Value` (family, size/line height, weight, tracking, case), `Use`, `Preview` | Ascending by size, then name |
| `TypeSpecimens`, `NumericSpecimens` | Typography, `Text sizes` and `Numeric styles` | `CSS custom property` (size and line height), `Tailwind`, `Size`, `Line height`, `Preview` | Ascending by size |
| `AnimationTable` | Motion, `Animations` | `CSS custom property` (`--animate-<name>`), `Tailwind`, `Value`, `Reduced motion` (`Opacity fade`, `Stopped` or `Duration 0 ms`, read from the theme), `Use` | Alphabetical |
| `IconColors` | Iconography, `Color variants` | `Use`, `Icon / background`, `Light`, `Dark`. Each mode cell is the icon on its background with its ratio | Fixed: neutral roles, then action, then each status |
| Product icons table (hand-written) | Iconography, `Product icons` | `Export`, `File`, `Use`, `Preview` (the icon at its size, `alt=""`) | Alphabetical by export |
| `IconCatalog` | Iconography, `Catalog` | Not a table: a grid of the icon and its exact import name | Alphabetical |
| `BrandMarks` | Brand, `Marks` | Not a table: one figure per treatment on its own background, caption with the treatment name and its export name | Alphabetical by treatment |
| `BrandContrast` | Brand, `Mark contrast` | `Background`, `Ring contrast`, `Dot contrast`, `Preview` (one column per coloured part of the mark) | Alphabetical by background |
| `ResponsiveSpacing` | Spacing, `Responsive values` | A device selector (`Mobile`, `Tablet`, `Desktop`, `aria-pressed`), a live ruler of the selected role, then the table `Role`, `Mobile (<width>)`, `Tablet (<width>)`, `Desktop (<width>)` with values measured in the browser | Layout roles, then the shell sizes |
| `PracticeExample` | Every Do and don't cell | A bordered `inert` sample box marked `data-practice-example`, which the page test counts. `inert`, not `aria-hidden`: a sample may hold buttons or fields, and `aria-hidden` around a focusable control fails axe (`aria-hidden-focus`) | Not applicable |
| `ThemePreview` | Component pages: Anatomy, each variant, the sizes and states tables | Not a table: two cards captioned `Light` and `Dark`, each `data-theme` scoped and marked `data-theme-preview`, rendering the story passed in `of`. With `layout="cells"` it renders the two cards as the `Light` and `Dark` cells of a table row | Not applicable |
| `PropsTable` | Component pages: `Props` | `Name`, `Required` (`Required`, `Optional`, or the condition passed in `requiredWhen`), `Type`, `Default`, `Description`, read from the stories' argTypes. Storybook generates them with `react-docgen-typescript`, which resolves type unions that `react-docgen` reports as unknown or drops, filtered to the library's own props plus `children` | Required first, then alphabetical |
| `ComponentTokens` | Component pages: each variant and `Shared tokens` | `Part`, `CSS custom property`, `Tailwind`, `Light`, `Dark`. Each mode cell is a preview and its value, read from the token source; the `rows` prop gives the part and the token name only | In the order of the Anatomy parts |

Previews render through `var(<variable>)`, never the literal value, so a
preview shows what the published CSS produces. The cell of a token with no
utility says `CSS variable`. Motion previews loop on their own, with a pause
at each end, and stay still under reduced motion.

A table of looping previews (`TokenTable` with `duration` or `easing`
previews) has exactly one pause control, never one per row, which meets WCAG
2.2.2 Pause, Stop, Hide (the previews start on their own and run for more
than five seconds):

- a button inside the table's `Preview` header;
- labelled `Pause animations`, then `Play animations`, with a pause or play
  icon (`aria-hidden`), at least `control-sm` high;
- it pauses and resumes every preview of that table and nothing else.

## 8. Token names the documentation relies on

Role names describe purpose, never appearance or brand (no `teal`, `dark`,
`big`, or an easing named after the product). These names are
required, so every library's pages read the same way:

| Group | Required names |
|---|---|
| Colour content on a fill | `on-<fill>` for every fill that holds text or icons (`on-action`, `on-danger`, `on-success`) |
| Colour variants | `<role>-text` (text on surfaces), `<role>-subtle` (tinted surface), `<role>-strong` (filled control), `<role>-hover` |
| Colour boundaries | `border` (separates content), `border-control` (identifies a control), `focus-ring` (halo that only supplements the outline) |
| Control heights | `control-sm`, `control-md`, `control-lg`; `control-md` is at least the touch target `tap` |
| Layers, bottom to top | `header`, `sheet`, `modal`, `popover`, `toast`, `tooltip` (a library inserts its own between them) |
| Text styles | `display`, `heading-1`, `heading-2`, `heading-3`, `title`, `body`, `body-sm`, `control`, `label`, `caption`, `eyebrow` |
| Easings | `standard`, `linear` |

## 9. Ready for the first atom

A library starts its atoms only when all of these hold, each checked by a
test where one is named:

- `styles.css` includes the base styles (page colours, links, selection and
  the `:focus-visible` outline) and `base.css` is exported on its own.
- `cn` merges classes with `tailwind-merge`, configured with the theme's own
  keys, and a unit test proves the consumer's class wins.
- Every fill that holds content has its `on-<fill>` role, and its pair is in
  `contrast-pairs.ts`, passing in both modes.
- The control heights and the text styles of section 8 exist, with their
  utilities.
- The layer order puts popovers, toasts and tooltips above a modal.
- The Tailwind v4 snippet of Installation has its `@source` line.
- `tokens.css` declares each mode on `[data-theme="<mode>"]`, so a
  `ThemePreview` card can scope a mode to itself.
- `ThemePreview` and `ComponentTokens` exist in `src/foundations/blocks.tsx`.
- Every page passes the checks of section 10.

## 10. Enforcement

| Check | Where |
|---|---|
| The H2 of each Foundations and Guides page are exactly the lists of sections 4 and 5, in order | `e2e/foundations.a11y.spec.ts` |
| The last table of each page has four rows and a `PracticeExample` in every cell | `e2e/foundations.a11y.spec.ts` |
| axe (WCAG 2.2 A and AA) passes on every page, and every icon has 3:1 against its background | `e2e/foundations.a11y.spec.ts` |
| The documentation stays light under a dark operating system preference | `e2e/foundations.a11y.spec.ts` |
| Every table of looping previews has one pause button in its header and none in its rows, and pausing it stops its previews | `e2e/foundations.a11y.spec.ts` |
| Every contrast pair meets its minimum in both modes, every duration is `0ms` under reduced motion, every colour role and text style has a utility, the control heights and the layer order hold | `tests/foundations.test.ts` |
| A block throws on a token that `tokens.css` does not publish | `src/foundations/blocks.tsx`, through the page tests |
| Every component page has the H2 of section 6 in order, an H3 per variant with a `ThemePreview` and a `ComponentTokens`, a `ThemePreview` per row of `Tones`, and four Do and don't rows. The test reads only the page's own headings, never one a story renders inside a preview (a heading component shows real `h2`) | `e2e/components.a11y.spec.ts` |
| Every component's only sidebar stories are `Docs` and `Playground`: the Storybook index lists every other story with the `!dev` tag | `e2e/components.a11y.spec.ts` |
| Every `ThemePreview` has one `light` and one `dark` card, and axe passes on both | `e2e/components.a11y.spec.ts` |
| Every library component a component's source imports is linked on its page (Completeness, item 1) | `tests/component-docs.test.ts` |
| Every row of each Props table has a description and a type other than `unknown` (item 4) | `e2e/components.a11y.spec.ts` |
| No preview of a component page scrolls horizontally | `e2e/components.a11y.spec.ts` |
| Every story of every component passes axe in both modes, in one test per component so no component waits on another's time budget | `e2e/components.a11y.spec.ts` |
| The first control of each `Playground` shows a focus outline of at least 2 px on keyboard focus, on itself, its visible box or its container (WCAG 2.4.7) | `e2e/components.a11y.spec.ts` |

## 11. Adoption

A library adopts this standard in one pull request that restructures its
`src/guides/` and `src/foundations/` pages, adds the blocks and checks it
lacks, and changes nothing else.

Component pages follow section 6 from the first component. A library that
already has components moves each one into its folder and rewrites its page
in one pull request per layer. A token it lacks (section 8 or 9) is added
in the same pull request, with its pairs and tests, before the page that
documents it.
