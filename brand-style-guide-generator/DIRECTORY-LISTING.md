# Directory listing copy

## Name

Brand Style Guide Generator

## Identifier

`brand-style-guide-generator`

## Short description

Create offline brand guides with theme-aware palettes, typography, UI recipes, contrast tools, chart colors, design tokens, and print references.

## Full description

Turn a primary brand color, optional secondary and accent colors, and an optional logo into a comprehensive brand style guide. The workflow develops palette directions, preserves fixed brand colors, checks functional contrast, and produces an interactive HTML reference that opens locally.

The guide includes light and optional dark themes, at least eight dedicated chart colors, typography and spacing, live component examples with copyable recipes, an interactive Contrast Lab, approximate two-way HEX/CMYK conversion, and editorial specimens for screen and print. Outputs also include CSS and JSON tokens, a color-reference CSV, a validation report, and a print-reference HTML file. A PDF can be added when the host provides suitable export and verification tools.

The bundled Python renderer uses only the standard library. No account, API key, companion plugin, or runtime network service is required. The core Skill follows the Agent Skills format; full generation requires a host with file access and Python execution.

## Suggested categories and tags

Design; branding; design systems; typography; color; accessibility; HTML; CSS; offline tools; print reference; Agent Skills.

## Runtime

Python 3.10+ and local file access. Browser inspection and PDF export are optional host capabilities. No Python package installation is required.

## License and credit

MIT License. Created by [Fluxxe Enterprises LLC](https://fluxxe.com/).

## Release

Version 1.0.0. Use the included Skill ZIP for archive uploads, or the actual published repository URL for repository-based directories.

## Example prompt

Create a brand guide for Example Studio with #3A6251 as the primary, #6C3CA6 as the secondary, and #167D8D as an accent. Include light and dark themes, target AA color criteria, use system fonts, and show two palette directions before producing the final offline guide.

## Scope note

Contrast measurements apply to declared opaque color pairings; a complete product requires implementation testing. CMYK values are approximate and unprofiled. Printable references require printer-specific settings and proofs before production.
