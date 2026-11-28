<!--
SPDX-License-Identifier: MIT
Copyright (c) 2026 Fluxxe Enterprises LLC
-->

# Design-system data contract

Use one UTF-8 JSON object as the source for `scripts/build_guide.py`. Write real brand choices into this structure; `assets/example-system.json` is a synthetic renderer exercise, not a preset or an approved identity. Pass a local PNG separately with `--logo "path/to/logo.png"`; do not put filesystem paths or image URLs into the JSON.

## Required fields

| Field | Type | Meaning |
| --- | --- | --- |
| `brand` | string | Resolved brand name; use a disclosed neutral label if omitted. |
| `primary` | string | Exact approved opaque sRGB `#RRGGBB`; preserve this even when UI variants differ. |
| `include_dark_mode` | boolean | Explicit dark-mode choice. |
| `enforce_wcag_aa` | boolean | Whether failed required contrast pairings block final output. Always calculate and display results. |
| `version` | string | User-facing version, such as `1.0`. |
| `date` | string | Resolved user-facing date, preferably `YYYY-MM-DD`. |
| `design_direction` | string | Short description of the selected visual direction. |
| `applications` | array of strings | Selected uses, such as website/UI, print/documents, and apparel/signage/vehicle graphics. |
| `colors` | object of slug → HEX | Named palette colors, including the exact primary, any supplied secondary and fixed accents, and separately named functional variants. |
| `themes` | object | Required `light` role map and `dark` only when selected. |
| `typography` | array of objects | Explicit text-role definitions described below. |
| `spacing` | object of slug → CSS length | Spacing scale; include `1`, `2`, `3`, `4`, `6`, `8`, `12`, `16`. |
| `radii` | object of slug → CSS length | Include `sm`, `md`, `lg`. |
| `shadows` | object of slug → CSS shadow | Include `card`. |
| `guidance` | array of objects | Brand-specific sections with `title` string and `body` array of plain-text paragraphs. |

Use actual JSON booleans `true`/`false`, not strings. Use lowercase hyphen-separated slugs for color and token names; spacing-scale numeric keys are strings. Color fields must be opaque six-digit HEX. Normalize shorthand/RGB/HSL inputs before writing this file. Resolve alpha against its actual background and test gradients/images separately; the renderer cannot infer their appearance.

## Optional secondary and accent inputs

Keep the existing JSON structure: store these optional inputs in `colors`, with no new required top-level fields or renderer arguments. For new datasets, use the following color-independent names:

| Intake input | Quantity | Palette key | Generated CSS token |
| --- | --- | --- | --- |
| Secondary brand color | Zero or one | `colors.secondary` | `--palette-secondary` |
| Additional accent colors | Zero to four, in supplied order | `colors["accent-01"]` through `colors["accent-04"]` | `--palette-accent-01` through `--palette-accent-04` |

Keep each supplied fixed value as an opaque six-digit HEX color. Preserve existing approved palette-token names when updating a guide and document their mapping to these input roles rather than renaming them automatically. Record the user-supplied colors, flexible preferences, and generated supporting colors in the resolved brief and `guidance` so their provenance and intended uses remain clear.

Omitted inputs require no placeholder, empty string, or null color entries. Generate supporting colors and scales as needed; the four-input limit does not restrict the size of `colors` or the separate chart palette. Give derived variants distinct descriptive slugs, such as `secondary-link-light` or `accent-01-surface-dark`, and assign validated functional values to the existing theme roles where appropriate. Do not overwrite fixed identity values to make a theme pairing pass.

The renderer already exports every `colors` entry to palette swatches, CSS tokens, `design-tokens.json`, `color-reference.csv`, and the screen/print color reference tables. Check that supplied colors are present in those outputs and document their allowed uses. Validate actual functional pairings in `themes`; arbitrary palette swatches alone do not constitute an accessibility audit. Keep at least eight dedicated chart categories per enabled theme independently of the optional brand inputs.

## Theme roles

Provide each role below as an opaque HEX value. These are semantic roles, so a dark theme can adapt functional colors while retaining `primary` at the top level as the original brand color.

| Roles | Purpose |
| --- | --- |
| `bg`, `surface` | Page and raised/panel backgrounds. |
| `text`, `text-muted` | Ordinary and supporting text on both backgrounds. |
| `primary`, `on-primary` | Primary action fill and its text. |
| `primary-hover`, `on-primary-hover` | Hovered action fill and text. |
| `primary-active`, `on-primary-active` | Pressed/selected action fill and text. |
| `link`, `link-hover`, `link-visited` | Link states on both backgrounds. |
| `border-strong`, `focus` | Meaningful control edges and focus indicators against adjacent backgrounds. |
| `success`, `success-surface` | Success text/icon and message background. |
| `warning`, `warning-surface` | Warning text/icon and message background. |
| `danger`, `danger-surface` | Error text/icon and message background. |
| `info`, `info-surface` | Informational text/icon and message background. |
| `disabled`, `disabled-text` | Disabled background and text; disclose contrast results without imposing active-control thresholds. |

When `include_dark_mode` is `false`, omit `themes.dark` entirely. Generated tokens, theme controls, examples, and validation rows must omit dark mode as well. Do not emit an empty theme, a hidden duplicate, or dark values copied from the example. A selected dark theme requires its own complete, measured map.

## Typography objects

For each text role provide strings for **all** these keys:

```json
{
  "role": "body",
  "family": "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
  "size": "1rem",
  "weight": "400",
  "line_height": "1.6",
  "letter_spacing": "0em",
  "color_role": "text",
  "print_size": "11pt"
}
```

Cover `h1` through `h6`, `body`, `lead`, `label`, `caption`, `blockquote`, `list`, `link`, `table`, `pre`, `code`, and `kbd`. Link `color_role` to a role supplied by each theme. Use a readable body size such as `1rem`; use print sizes in points. Prefer available system stacks for the self-contained offline file. Supply license-cleared local font assets only when they can actually be embedded; naming a font does not package it.

Use valid CSS values without semicolons, braces, or angle brackets. Keep guidance plain text; the renderer escapes it, so HTML/Markdown formatting is not a layout API. Do not store scripts, remote imports, CSS `url()` values, or third-party embeds in these fields.

## Guidance and handoff

Write concise, brand-specific paragraphs covering the selected direction, color allocation, typography, logo handling, and the selected applications. Include print/physical-production constraints as applicable; read `references/production.md` for the rules. Do not use generic placeholders such as “insert logo here” or write the creator's instructions into a final guide.

Keep palette values and theme-role values consistent across the JSON, HTML, CSS, CSV, and validation report. Rebuild after every change. A draft run may expose failed ratios; a final AA-enforced run must resolve them before release. When the user chooses not to enforce AA, keep the warnings visible rather than altering or suppressing the results.

## Reserved chart colors and editorial specimens

Supply these fields when building a new guide or rebuilding an older dataset. Add them to existing JSON before running this version of the renderer. Retain the approved brand and theme values while adding the new sections.

| Field | Structure |
| --- | --- |
| `chart` | Object with nonempty `title`, `unit`, `guidance`, and at least eight ordered `categories`. |
| `chart.categories[]` | Object with a unique nonempty `label`, a whole-number `value` from 0 to 1,000,000,000, and a `colors` object with one opaque HEX color per enabled theme. Values are illustrative. |
| `editorial.screen` | Object with `kicker`, `headline`, `deck`, `quote`, `caption`, and at least two plain-text `paragraphs`. |
| `editorial.print` | Object with `format`, `kicker`, `headline`, `deck`, `caption`, `layout_note`, and at least two plain-text `paragraphs`. |

Keep each series color distinct within its theme, including from primary action fills, status foregrounds, and the disabled fill. Keep category ordering stable so an index names the same series in both themes. The renderer creates `--chart-01` and subsequent theme variables, includes them in the CSV, and checks each bar against its chart surface at 3:1. Review the actual chart for category distinctions, including with color-vision simulations where available. Bar labels, values, and the equivalent table carry the data independently of color.
