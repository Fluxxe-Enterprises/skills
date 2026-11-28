<!--
SPDX-License-Identifier: MIT
Copyright (c) 2026 Fluxxe Enterprises LLC
-->

# Offline guide layout and specimens

Use a clear editorial sequence: brand narrative and design decisions, foundations, live interfaces, charting, accessibility, production, and handoff. Adapt typography, color, visual rhythm, examples, and language to the current brand. The bundled guide template supplies the layout and the synthetic dataset demonstrates its schema. No external brand guide or private reference file is required. Use only artwork, colors, slogans, and examples appropriate to the current user's brief.

## Design decisions to document

- Start with the brand name, a concise positioning statement, the signature color, and supplied logo artwork if available. Create a clear navigation path through the guide and keep it usable at mobile widths.
- Explain how to use the logo and signature color, when to use functional color variants, and how accents, surfaces, illustrations or photography, and geometry support the brand. Specify composition, spacing, readability, editorial voice, and off-brand treatments. Include clear space and minimum size guidance with its basis when artwork is supplied.
- Show realistic applications of hierarchy, accents, and semantic UI states. Include navigation, buttons and links, fields and validation, selection, feedback, cards, tables, and structured content. State which style takes precedence when hover, focus, error, selected, loading, or disabled states coincide. Extend the recipe library with the relevant complex components if the brief calls for them.
- Pair each recipe with a live specimen, usage guidance, copyable HTML and shared CSS, JavaScript where it affects behavior, and a runnable offline example. Use real component semantics and local-only demo state. Keep copy status visible and offer selectable text when clipboard access is unavailable.
- Reserve at least eight categorical colors. Demonstrate them in the same chart with direct labels, values, and a matching table. Describe when to prefer categorical, sequential, or diverging scales if the brand uses data visualization. For charts with touching or overlapping series, pair color with patterns, marker shapes, labels, or spacing and measure the colors against the actual adjacent marks and backgrounds.

## Screen and paper

- Write an article in the brand’s voice with a kicker, display headline, deck, running text, pull quote, and caption. Use the defined font stacks, measures, spacing, and semantic text colors. Inspect the piece at narrow and wide widths and in each enabled theme.
- Typeset a different print sample such as a letterhead, studio brief, or newsletter opening. Include a format, headline, deck, readable body copy, footnote or caption, and a layout note covering columns, margins, or grid. Use the chosen point sizes on a light paper canvas. Choose content, hierarchy, ink uses, and logo placement based on the approved brief.
- Document print and physical applications selected by the user. Give profile/stock/ink and proof requirements, vendor-spec checks for physical applications, and a release checklist sized to the job. Treat converter values as unprofiled estimates. Use [production.md](production.md) for production validation.

## Functional review

- Check that the Contrast Lab provides editable foreground and background values, visible swatches and a live specimen, audited presets, a swap action, unrounded AA threshold decisions, and searchable measured pairings.
- Check the production reference in both directions with black, white, a chromatic color, shorthand HEX, and empty or out-of-range CMYK channels. Label screen previews and table values as approximate until a destination ICC workflow and proof are established.
- Confirm that the chart CSS variables, chart legend, values, and contrast rows match the authored JSON. Generate the light-only version when selected and verify that no dark chart tokens, controls, or audit rows appear.
- Open the generated guide directly as a local file and test in narrow and wide viewports. Check keyboard focus, source copying, filters, readable table headings, and print pagination. Record what you actually verified.
