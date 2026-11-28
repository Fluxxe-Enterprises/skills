<!--
SPDX-License-Identifier: MIT
Copyright (c) 2026 Fluxxe Enterprises LLC
-->

# Intake and decision rules

Collect a reusable brand brief; do not start by requiring a long questionnaire. Read the current request and supplied assets first, retain answers already provided, and ask only for missing or ambiguous information. Treat examples and reference screenshots as demonstrations unless the user explicitly adopts their values. Do not infer a brand, preferred color, font, or private project from the skill's development history.

## Fields

| Field | Requirement and handling | Disclosed default |
| --- | --- | --- |
| Primary brand color | Required unless selection is explicitly delegated. Accept HEX, RGB, or HSL; validate and normalize to six-digit sRGB HEX. Clarify an ambiguous color description. Ask when neither a color nor permission to choose was supplied. | No automatic default; choose and disclose a color only when delegated. |
| Secondary brand color | Optional; accept one color. Accept HEX, RGB, or HSL and normalize to opaque six-digit sRGB HEX. Preserve an explicit value as fixed unless the user marks it flexible. Accept this independently of accent inputs. | No fixed secondary supplied; generate a suitable supporting color if useful. |
| Additional accent colors | Optional; accept zero to four colors beyond the primary and secondary. Accept HEX, RGB, or HSL for each, normalize as above, and retain the user's order. Clarify ambiguous descriptions and fixed versus flexible preferences. Accept fewer than four without requesting the remaining slots. | No fixed accents supplied; generate suitable supporting accents as needed. |
| Brand name | Optional. Accept the exact spelling supplied. | “Brand” as a clearly identified placeholder. |
| Preferred design direction | Optional. Offer modern/technology, editorial, minimal, playful, premium, or the user's own description. | Clean, modern, readable; adapt to the supplied context. |
| Typography preferences | Optional. Ask for preferred families or qualities, existing licensed fonts, or exclusions. | System sans-serif and system monospace stacks, with exact fallback stacks disclosed. |
| Intended applications | Multi-select: website/dashboard UI; print materials/documents; apparel/signage/vehicle graphics. Accept a narrower brief. | Screen and print references; add physical applications when requested or relevant to the supplied brief. |
| PNG logo | Optional attachment. Inspect supplied artwork and retain aspect ratio and transparency. Ask for an upload through the chat's attachment interface if the user wishes to provide it. | Continue without a logo, using a labeled text placeholder. |
| Include Dark Mode Theme? | Offer **Yes (recommended)** and **No** explicitly. Respect the supplied answer. | Yes when unanswered; disclose before presenting concepts. |
| Meet WCAG AA accessibility guidelines? | Offer **Yes (recommended)** and **No** explicitly. Explain that Yes targets WCAG 2.2 AA for the designed color pairings and components; full product conformance requires implementation testing. | Yes when unanswered; disclose before presenting concepts. |

Collect audience, industry, brand personality, geographic/print needs, languages, existing brand restrictions, and reference links only when they would change the design. Do not make these additional prerequisites. Request a printer's output profile or production specifications later when preparing press output; their absence does not prevent a printable reference guide.

## Compact interaction

If the main fields are missing, use a concise request such as:

> What primary brand color should anchor the guide? A HEX value is ideal. Also choose: Dark mode—Yes (recommended) / No; WCAG 2.2 AA target—Yes (recommended) / No. Optionally supply one secondary brand color and up to four additional accent colors (HEX, RGB, or HSL); either can be skipped. You can also include the brand name, design direction, preferred fonts, intended applications, and a PNG logo. I can use the stated defaults for anything optional.

If only one required answer is missing, ask only for that answer. Never re-request a logo, secondary color, or accent colors, or stop because they are absent. Accept “use defaults,” natural-language replies, and information spread across messages. Echo a short resolved brief and distinguish user choices from assumptions before design options are presented. List the supplied primary, optional secondary, and ordered accents with their normalized values; label omitted optional inputs and generated supporting colors clearly. “Use defaults” authorizes the stated optional defaults. “Choose the colors and finish” also delegates primary-color and direction selection; state those choices and continue without another approval round.

Use available conversational input controls for discrete choices where they help. Use ordinary chat as the complete fallback. Do not request an image upload through a text-only question tool. An HTML intake form may offer copy/download of its brief, but cannot silently post answers back into the conversation; explain the copy-and-paste step unless an actual supported integration exists. Do not imply that a Skill itself installs a persistent form UI.

## Color and logo decisions

Accept at most one supplied secondary color and four supplied additional accents. If the user provides more, ask which colors to retain or reclassify; do not silently truncate, discard, or promote an accent to the primary or secondary role. Accept accents without a secondary color and a secondary color without accents. These counts limit supplied brand inputs only; generated supporting shades, neutral and semantic colors, and the minimum eight dedicated chart colors per enabled theme remain separate.

Preserve the exact approved primary color, supplied secondary color, and each supplied fixed accent as identity tokens. Treat explicit values as fixed unless the user says they are flexible; resolve an ambiguous description before making it a fixed anchor. Keep supplied accent order stable through revisions and handoff. Derive separately named functional variants for readable links, buttons, text, focus, and semantic states; show their values and purpose. If an identity color fails a required pairing, flag the pairing and offer a functional variant, a different background, or a restricted use. Acknowledge the change; do not silently replace the identity color. Map supplied colors into the existing `colors` object as described in `references/data-contract.md` so every value reaches the swatches, CSS, JSON, and screen/print color references.

When AA is enabled, revise functional pairings until they pass their applicable thresholds, or mark unresolved constraints explicitly and seek a concrete choice. When AA is disabled, still calculate and display contrast failures; do not force changes or describe the result as AA conformant. Keep the guide interface itself readable and keyboard operable in either setting.

Use a PNG as supplied; do not recolor, trace, redesign, or invent logo variants without authorization. Report detected edge/background/transparency limitations and effective resolution for the proposed use. Request optional vector artwork only when it is useful to production; do not treat a missing vector logo as a blocker for generating the guide.
