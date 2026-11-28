# Brand Style Guide Generator

**Version 1.0.0 · MIT License**

An Agent Skill for creating complete brand style guides from a primary color, optional supporting colors, and an optional logo. It combines a design workflow with a small, dependency-free Python renderer that produces interactive, offline reference files.

## What it creates

- A self-contained HTML brand guide with light and optional dark themes.
- An exact primary color, one optional secondary color, and up to four supplied accent colors, with separately named functional variants.
- At least eight dedicated chart colors per theme, a labeled chart, and an equivalent data table.
- Typography, spacing, component states, screen and print editorial specimens, and practical production guidance.
- Live UI examples, searchable recipes, copyable source, and standalone component HTML and CSS.
- An interactive Contrast Lab, measured color-pair audits, and approximate two-way HEX/CMYK conversion.
- JSON design tokens, CSS custom properties, a color-reference CSV, a validation report, and print-reference HTML. An inspected PDF can be added when the host provides a PDF workflow.

The assistant develops the identity and authors the design data. The Python renderer builds and measures that data; it is not an autonomous palette designer and does not call an AI API.

## Requirements and compatibility

The full workflow needs an assistant that can read an Agent Skill folder, create local files, and run **Python 3.10 or newer**. The renderer uses only the standard library. It does not require pip packages, Node, a web server, API credentials, or network access. The generated HTML contains its own styles and scripts and opens directly as a local file.

A browser is useful for visual and interaction checks. A PDF exporter and renderer are needed only for the optional PDF deliverable. When either is unavailable, the workflow reports the checks it could not perform and supplies the usable HTML files. Browser rendering and PDF export are host capabilities, not services supplied by this package.

The package follows the [Agent Skills format](https://agentskills.io/specification). Its core instructions do not require a named assistant vendor. `agents/openai.yaml` supplies optional UI metadata for compatible hosts; other hosts can ignore it. Format compatibility does not guarantee that every host exposes file creation or Python execution.

## Install

### Upload an archive

Use `brand-style-guide-generator-1.0.0.zip` where a platform accepts custom Skill ZIPs. It contains one top-level `brand-style-guide-generator/` directory with `SKILL.md` and its resources. Upload that small Skill archive, not the entire publishing kit.

For example, [Claude's custom-skill guide](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) documents folder-inside-ZIP uploads. Follow the destination's current installation interface and capability requirements.

### Copy a folder

Copy the complete `skills/brand-style-guide-generator/` folder into the destination assistant's documented skill location. Keep its directory name and relative resources together. Consult the host's documentation for its installation path; there is no universal filesystem path for every assistant.

### Install from a published repository

Once this source tree has been published as a GitHub repository, users of the [Skills CLI](https://github.com/vercel-labs/skills) can install it with:

```sh
npx skills add YOUR-ACCOUNT/brand-style-guide-generator --skill brand-style-guide-generator
```

Replace `YOUR-ACCOUNT` with the actual public account or organization. This command is an installation example, not an existing repository address.

## Example requests

> Create a brand guide for Example Studio. Primary color: #3A6251. Secondary: #6C3CA6. Accent: #167D8D. Include light and dark themes, target WCAG AA color criteria, and use system fonts. Show two directions before making the final guide.

> Create a light-only brand guide for a small educational publisher. Choose the colors yourself and finish one direction. I have no logo. Use serif headlines, sans-serif body text, and target AA color criteria.

Users may supply fewer accents, omit a secondary color or logo, restrict the applications, decline dark mode, or ask the assistant to choose the palette. The workflow preserves exact supplied fixed colors and documents separately named functional variants.

## Exercise the renderer

From this repository's root:

```sh
python3 skills/brand-style-guide-generator/scripts/build_guide.py skills/brand-style-guide-generator/assets/example-system.json --output example-output --draft
python3 tests/test_generator.py
```

On Windows, `py -3` may be used in place of `python3`. The test runner also accepts `--skill-dir PATH` for an existing installation.

The example is fictional schema and renderer data. It is not a recommended identity for a new user. Replace it with the user's approved JSON for real work. Read `references/data-contract.md` inside the Skill for the data structure. Use a fresh output directory for each draft or final release.

The renderer emits eight files: `brand-style-guide.html`, `brand-print-reference.html`, `components.html`, `components.css`, `brand-tokens.css`, `design-tokens.json`, `color-reference.csv`, and `validation-report.json`. Optional logo embedding accepts a local PNG. Other asset formats need a suitable local conversion or a different authorized asset workflow.

## Validation scope

Color validation measures declared opaque sRGB pairings. It is not a certification of an entire website's WCAG conformance. Check the final rendered components, keyboard behavior, focus, content, and the actual surfaces where colors are used.

CMYK values are approximate and unprofiled. They do not establish a press match, a material match, or a PDF/X production file. Obtain the printer's output profile, material specifications, and proofs for production work.

Automated checks accompany this release. They exercise generation, themes, draft/final behavior, fixed-color exports, local assets, escaping, and license notices. Browser layout, interactive control behavior, and PDF pagination require separate verification in the destination environment. See `RELEASE-VERIFICATION.json` for the checks performed for this release.

## Publish or submit

The source tree is ready to use as a public repository: keep this README and the root license, the `skills/brand-style-guide-generator/` folder, and the test runner. Use the companion Skill ZIP as a release download or manual-upload artifact.

The [skills.sh FAQ](https://www.skills.sh/docs/faq) describes GitHub-hosted skills and discovery through installations using the Skills CLI. Its leaderboard is driven by installation telemetry, so preparing a ZIP alone does not create a directory listing. Other directories may accept a ZIP, a repository URL, or a submission form; follow their current rules. `DIRECTORY-LISTING.md` supplies reusable listing copy.

## Credit and license

Created by [Fluxxe Enterprises LLC](https://fluxxe.com/). The workflow and implementation were prepared with AI assistance.

The original Skill code and documentation are available under the [MIT License](LICENSE). Preserve its copyright and permission notices when redistributing the Skill or substantial portions of its code. Brief SPDX comments identify the license in source files; they complement the full license text.

Generated brand guides do not display a creator badge, promotional link, or watermark. Standalone HTML and shared CSS retain a non-rendered notice for the template code they contain. The Skill's license does not relicense a user's brand content, logos, trademarks, fonts, or other third-party materials.
