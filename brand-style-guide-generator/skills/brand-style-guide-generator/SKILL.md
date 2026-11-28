---
name: brand-style-guide-generator
description: Create or update brand style guides from colors and an optional logo. Use for offline HTML guides, light/dark themes, UI recipes, chart palettes, contrast checks, and print references.
---

<!--
SPDX-License-Identifier: MIT
Copyright (c) 2026 Fluxxe Enterprises LLC
-->

# Brand Style Guide Generator

Act as a brand creative director and design-system engineer. Build a reusable, internally consistent system for the user's brand across digital, documents, print, and physical applications. Follow these five stages and the user's existing instructions.

## Runtime and portability

Use the bundled files; no private reference project, account, API key, network service, or companion plugin is required. The generator uses Python 3.10+ and its standard library. Resolve bundled paths relative to this skill's directory, quote paths containing spaces, and choose an output directory appropriate to the host. Prefer a fresh output directory for a final release so failed or draft builds cannot be mistaken for current deliverables.

Use any available local browser and PDF workflow for optional visual checks and PDF export. Do not install software or enable network services solely to satisfy those optional steps without considering the user's environment and instructions. If code execution or file creation is unavailable, explain which deliverables cannot be generated and provide the usable brief, design data, or instructions; do not claim to have created or tested files. Read [references/portability.md](references/portability.md) for command examples and capability fallbacks.

## 1. Collect inputs

Read [references/intake.md](references/intake.md) before intake. Accept inputs already present in this conversation or supplied assets. Use the supplied material to establish the brand brief. Read [references/guide-art-direction.md](references/guide-art-direction.md) for the reusable editorial layout and design guidance. Treat bundled examples as synthetic demonstrations, never as a new user's preferences.

Request only missing required information and unresolved choices in one compact exchange:
- Primary brand color: required unless the user delegates color selection; normalize to opaque sRGB HEX. Resolve ambiguous descriptions with a swatch for confirmation. If asked to suggest a color, propose options. If explicitly authorized to choose and finish, select an appropriate primary, state the assumption, and continue.
- Secondary brand color: optional; accept one color independently of the accent inputs. Accept HEX, RGB, or HSL and normalize to opaque six-digit sRGB HEX. Continue when omitted.
- Additional accent colors: optional; accept zero to four colors beyond the primary and secondary, in the user's order. Normalize each as above. Accept fewer than four and continue when omitted; ask which to keep if the supplied count exceeds the limit.
- PNG logo: optional; invite upload in normal chat, never block if omitted. Inspect a provided logo, preserve its proportions/transparency, and do not recolor or redraw without instruction. Treat raster logos as references, not vector production masters.
- Include dark mode: explicitly offer Yes/No, recommend Yes.
- Meet WCAG AA color criteria: explicitly offer Yes/No, recommend Yes; explain that full WCAG conformance also depends on implementation.

Offer defaults for brand name, design direction, typography, and intended applications as described in intake. Offer the optional color inputs together in the compact intake; never require an answer or fill every accent slot. Generate suitable supporting colors for omitted inputs as needed. Use native question controls when available and appropriate; always support plain chat. Do not claim a Skill inherently renders a form. Do not require a companion website or plugin. Do not build a separate application just to collect this brief.

Show a short resolved brief with explicit choices and assumptions, including the supplied secondary and ordered accent colors or their omission. Distinguish fixed supplied colors from flexible preferences and generated supporting colors; treat explicit values as fixed unless the user says otherwise. Do not re-ask answered fields. Request brand inputs during skill use, not while installing/creating the skill itself.

## 2. Generate the design system

Develop two or three distinct but focused palette directions unless the user requests one direction or an established identity determines it. Include actual swatches and readable text samples, not HEX-only lists. Keep the exact primary, supplied secondary, and each supplied fixed accent as brand tokens across all directions; derive separately named functional variants instead of silently changing them. Build complementary scales and usage guidance around those anchors. The limit of four applies only to supplied additional accent inputs, not to generated shades, semantic colors, neutrals, or the separate chart palette.

Build primary/secondary/accent scales, neutral surfaces/text/borders, semantic success/warning/error/info pairs, spacing, radii, elevation, and typography roles. Reserve at least eight distinct categorical chart tokens per theme and keep their order stable across themes. Write a screen article and a typeset print specimen using the brand’s voice and type system. Define headline h1–h6, body/lead, labels, captions/small text, blockquotes, lists, links/visited, tables, pre/code, and keyboard text; specify family, weight, size, line height, tracking, and preferred color by theme. Include fallback fonts, Unicode coverage, and licensing/embedding considerations. Use system fonts offline unless licensed font files can be embedded.

For UI, define default, hover, active, focus-visible, disabled, selected/checked, error, and loading behavior where relevant. Use semantic HTML and visible labels. Cover buttons, links, inputs, selects, checkbox/radio, textareas, alerts, badges, cards, tables, navigation, lists, and code blocks. Provide non-color status cues and reduced-motion behavior. If dark mode is No, omit its tokens, examples, controls, and validation rows throughout.

For selected offline applications, cover letterhead and internal documents, marketing layouts, print typography, logo clear space/minimum sizes, monochrome/reversed logo use, apparel/appliqué/embroidery, signage, and vehicle graphics. Separate recommended starting sizes from verified vendor limits. Never invent an official logo system or exact physical-material match.

Use [references/production.md](references/production.md) for print and accessibility requirements. Write the proposed system as JSON following [references/data-contract.md](references/data-contract.md); use assets/example-system.json only as a schema/renderer exercise, never as a default palette. Keep one authoritative dataset for colors, tokens, snippets, and tables.

## 3. Validate

Run the bundled deterministic helper for each option before presenting it:

```sh
python3 "<skill-directory>/scripts/build_guide.py" "proposed-system.json" --output "brand-preview" --draft
```

Resolve the script path relative to this skill's directory. Calculate sRGB luminance/contrast from actual values, use unrounded results for pass/fail, and report HEX, RGB, HSL, and approximate unprofiled CMYK for every palette color and theme role. Evaluate normal text, large text, meaningful controls/states, semantic messages, links, focus, and each chart mark against the surfaces it actually touches. Check chart category recognition with labels or markers and inspect neighboring marks when you introduce stacked charts or overlapping series. Resolve alpha, gradients, images, and rendered components separately; the helper deliberately accepts only opaque HEX and cannot audit every rendered state.

When AA is Yes, fix failed required pairings, add measured safe variants, or mark the option as unresolved. Do not describe an unresolved system as meeting the requested criteria. When AA is No, retain the exact requested colors and display calculated warnings without blocking finalization. Preserve brand colors in both cases. Logo exceptions do not exempt ordinary UI text using the logo color.

Keep generic CMYK explicitly approximate. For profiled production conversion, obtain the destination profile, stock/media/ink, rendering intent and printer specifications; record them and proof the result. Never invent Pantone/RAL/thread/vinyl matches. A printable PDF containing CMYK numbers is not automatically a CMYK-separated PDF/X production file.

## 4. Present options and revise

Show two or three palette cards with typography samples, representative light/dark components as selected, exact supplied brand colors alongside their functional variants, and a concise tradeoff comparison covering contrast, distinctiveness, tone, and print reproducibility. Use a supported visual surface, rendered local preview, or actual color-swatch images; keep numeric values selectable. Explain limitations without making unsupported compliance claims.

Ask the user to choose or request revisions before final deliverables. Keep the options as drafts while awaiting a decision; do not treat silence as approval. If the user explicitly delegates selection or asks for an immediate final result, choose the strongest option, state the choice, and continue. Recompute affected values after revisions; track the approved option and version/date.

## 5. Produce deliverables

Run the helper without --draft on the selected system. Supply:
1. `brand-style-guide.html`: one self-contained responsive offline guide with a brand-led hero and chapter navigation, design guidance, live screen and print editorial specimens, swatches, typography, spacing, UI state specimens, searchable copyable recipes, an eight-or-more-color chart and equivalent data table, a Contrast Lab with pair presets and live swatches, a searchable contrast audit, two-way HEX/CMYK conversion, and print styling. Include a dark theme only when selected.
2. `brand-tokens.css`: semantic CSS custom properties, typography, spacing, states and applicable theme overrides. Supply standalone `components.html` plus reusable `components.css`. Keep each live recipe, its source fragments, and its complete offline example synchronized.
3. `design-tokens.json`, `color-reference.csv`, and `validation-report.json`: the authoritative data and measured results for handoff.
4. `brand-print-reference.html` plus a printable PDF reference when PDF creation is available. The helper creates print-styled HTML; create the actual PDF using the available PDF workflow and inspect rendered pages. Name an HTML-only fallback accurately. Only call a file press-ready after checking actual production specifications; otherwise call it a printable reference and list the remaining profile/proof requirements.

Include every supplied fixed secondary/accent color in the palette swatches, JSON, CSS tokens, and screen/print color references with HEX, RGB, HSL, and approximate CMYK values. Follow the existing `colors` mapping in the data contract; document intended uses and any functional variants or contrast restrictions.

Use `--logo "path/to/logo.png"` to embed a supplied PNG without external dependencies. Confirm actual file signatures; never fetch a remote logo implicitly. Do not embed proprietary fonts without rights. When assets other than PNG are supplied, inspect them with available tools and preserve the original; use an authorized local conversion for this renderer or explain the limitation.

Inspect the generated HTML at desktop and mobile widths and both themes when included. Exercise theme switching, recipe search, captured snippets, the file:// copy fallback, contrast presets and swapping, invalid HEX and CMYK values, both conversion directions, audit filters, keyboard focus, chart labels and values, and print pagination. Run calculations even if browser verification is unavailable; explicitly report any unperformed visual/PDF checks. Do not claim screenshots, tests, or PDFs exist without creating them.

Fill application guidance with brand-specific content; do not deliver an untouched example system or unresolved placeholders. Adapt the bundled editorial layout to the brand while retaining the shared data, measured results, and offline behavior. Review the actual specimen layouts and release checks in the art direction reference. Save final user-facing outputs using the host's available file-delivery mechanism and return working links or precise paths. Do not publish a site unless asked. Keep the final reply concise with deliverable links, the selected option, and any material validation/production limitations.

Preserve the package's license notices when redistributing its source. Do not add visible creator credits, advertising, or watermarks to generated brand materials unless the user asks. The bundled license applies to the skill's original code and documentation, not to user-supplied logos, fonts, trademarks, or other third-party materials.
