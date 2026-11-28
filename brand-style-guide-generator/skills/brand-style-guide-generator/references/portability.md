<!--
SPDX-License-Identifier: MIT
Copyright (c) 2026 Fluxxe Enterprises LLC
-->

# Runtime and host portability

## Required capabilities

The full file-generation workflow needs local file access and Python 3.10 or newer. `scripts/build_guide.py` imports only the Python standard library; there is no pip installation, Node build, API key, account, or network service to configure. Use the host's available Python command (`python3`, `python`, or `py -3` on Windows), and resolve paths relative to the installed skill directory rather than the current working directory.

The assistant supplies the design decisions and writes the JSON. The renderer calculates color values, audits declared pairings, and builds the offline files. It does not invent a brand or provide an AI API client.

## Commands

Replace `<skill-directory>` with the actual installed directory. Quoted relative or absolute paths are supported. Choose a new destination for each release or draft.

```sh
python3 "<skill-directory>/scripts/build_guide.py" "proposed-system.json" --output "brand-preview" --draft
python3 "<skill-directory>/scripts/build_guide.py" "approved-system.json" --output "brand-release"
python3 "<skill-directory>/scripts/build_guide.py" "approved-system.json" --output "brand-release-with-logo" --logo "path/to/logo.png"
```

On Windows, the equivalent invocation can begin with `py -3`. The bundled example can exercise the renderer, but its synthetic identity must not become the user's final design.

## Capability fallbacks

| Capability | Available | Unavailable |
| --- | --- | --- |
| Files and Python | Run the generator and inspect its outputs. | Provide the brief, design data, or commands that can be used elsewhere. State that files and measurements were not generated. |
| Browser inspection | Open the HTML locally, exercise the controls, and inspect each enabled theme and viewport. | Complete the deterministic checks and state that rendered layout and interactions remain unverified. |
| PDF export | Export the print reference, render its pages, and inspect the result. | Deliver the accurately named print-reference HTML; it can be printed to PDF by the recipient. |
| Question controls | Use them for short discrete choices when helpful. | Use ordinary chat; attachments remain optional. |
| Persistent storage | Save through the host's supported file-delivery mechanism. | Give precise available paths or downloadable attachments and explain any delivery limitation. |

Do not substitute a web deployment for an offline deliverable. External documentation links are optional references, not runtime dependencies. Generated guides use embedded styles and scripts; licensed local fonts and supplied PNG data may also be embedded. They must remain usable when opened directly as local files.

## Packaging expectations

Keep `SKILL.md` and its relative `scripts/`, `references/`, and `assets/` resources together. `agents/openai.yaml` is optional UI metadata for compatible hosts; the core workflow must not depend on it. Other hosts can ignore it. Do not add host-specific tool allowlists, credentials, absolute installation paths, or private project references.

Preserve source license notices when sharing or adapting the skill. Do not insert visible author branding into a user's brand guide by default.
