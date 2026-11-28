<!--
SPDX-License-Identifier: MIT
Copyright (c) 2026 Fluxxe Enterprises LLC
-->

# Accessibility and production reference

## Digital validation

Use WCAG 2.2 as the default AA target when the user enables the accessibility choice. Test actual foreground/background combinations and each delivered theme, including body and muted text, headings, links, button labels and states, input text and placeholders, validation messages, meaningful icons, and focus indicators. Passing swatches alone does not establish conformance of a complete site or application.

- Require at least **4.5:1** for normal text and **3:1** for large text. Large text is at least **18pt regular** or **14pt bold**, approximately **24 CSS px** or **18.67 CSS px**. Assess the actual size and weight used.
- Require **3:1 against adjacent colors** for meaningful visual information identifying active UI components/states and for graphic portions necessary to understand content. Do not apply this mechanically to decorative borders. Disabled/inactive controls have exceptions, but should remain understandable.
- Calculate with the unrounded ratio; a value of 4.499 fails 4.5:1 even if the displayed ratio rounds up. Display sufficient precision and an explicit pass/fail label.
- Use the WCAG sRGB luminance formula with the **0.04045** linearization breakpoint. Resolve transparency over its actual background first. For gradients or images, inspect relevant worst-case backgrounds; do not certify them from a single arbitrary swatch.
- Keep exact identity colors and name accessible functional variants separately. Logo/brand-name text has a contrast exception; that exception does not extend to ordinary text or controls using the same color.
- Pair semantic colors with visible text, icons, patterns, underlines, or shapes. Color alone must not convey the meaning.
- Preserve visible keyboard focus and prevent author content from entirely hiding the focused component. Test authored indicators against adjacent colors. **Focus Appearance (2.4.13) is AAA**, not AA; a robust 2px or thicker outline with offset is a design recommendation, not a claim that all AA focus requirements are captured by that recipe.

If AA is disabled, keep the measurements and warnings, honor the chosen design direction, and label the result accurately. Do not remove keyboard support or basic readability from the guide. Describe results as “tested pairings meet the selected contrast criteria”; do not claim an untested implementation or future product is WCAG conformant.

Official references:

- [WCAG 2.2 specification and luminance definition](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance)
- [Contrast Minimum, including large text, exceptions, and unrounded thresholds](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- [Non-text Contrast, including authored focus indicators](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- [Use of Color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)
- [Focus Visible—AA](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
- [Focus Not Obscured Minimum—AA](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html)
- [Focus Appearance—AAA](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html)

## Print and documents

Provide HEX, RGB, HSL, and **approximate, unprofiled CMYK** for every canonical swatch unless a real profiled conversion has been performed. State that arithmetic RGB-to-CMYK values are planning references, not universal press recipes. Do not describe a CSS color preview as a reliable CMYK simulation.

For production conversion, record the source profile, destination ICC profile, rendering intent, printer/press, inks, and substrate. Use the printer's requirements for color space, total ink coverage, black generation, rich black, overprint, trim, bleed, and PDF standard. Avoid universal ink-limit or rich-black formulas. A profile applies to the printing condition for which it was created. Warn that saturated RGB colors, especially vivid blues, may shift or lose vibrancy in the target print gamut; keep the digital identity value and propose any print adaptation separately for approval.

Document typography in points as well as digital units, appropriate paragraph spacing and line lengths, a restrained print hierarchy, grayscale legibility, and letterhead/internal-document/marketing examples relevant to the brief. Embed or outline fonts only when the license and production workflow permit it; retain editable source text where appropriate. Use single-color small text when the printer advises it to avoid registration problems.

Deliver a printable reference PDF with selectable text, intentional page breaks, legible tables, and no clipped swatches. Render and inspect the pages. A PDF printed from the offline HTML may be a useful reference, but it is not automatically CMYK-separated or PDF/X compliant. Claim **press-ready** only after applying and checking the actual printer's specifications, profiles, font handling, image resolution, and required PDF standard. Otherwise label it **printable brand reference; production settings require printer confirmation**. Do not invent a production certification.

Official references:

- [International Color Consortium: profiles, printing conditions, and color management](https://www.color.org/faqs/)
- [Adobe: commercial printing and RGB/CMYK workflows](https://helpx.adobe.com/photoshop/desktop/print/prepare-images-for-commercial-printing.html)
- [Adobe: gamut warnings and output proof profiles](https://helpx.adobe.com/photoshop/desktop/adjust-color/color-modes/identify-and-correct-out-of-gamut-colors.html)

## Apparel, appliqué, signage, and vehicle graphics

Separate reproduction methods: embroidery, cut/sewn appliqué, screen print or transfer, cut vinyl, and digitally printed wraps have different materials and limits. Provide simplified one-color and reversed-use recommendations without claiming to create approved new logo artwork. Define clear space and minimum size as proposed design rules, then verify them with actual assets and the fabricator.

- Use the supplied PNG for reference and document its effective resolution at the proposed physical size. Request vector artwork or higher-resolution originals when useful. Do not represent an upscaled PNG or an automatic trace as a production master.
- Match embroidery against actual thread shade cards and approve a sew-out on the intended fabric. Digital and paper previews cannot guarantee thread color. Ask the vendor to check stitch density, line thickness, small lettering, and material distortion.
- For appliqué, check available fabric colors, cuttable detail, seam allowance, edge/stitch method, smallest elements, and layering with the fabricator. Obtain a physical sample before adopting a production minimum; do not invent exact material matches or universal stitch/cut dimensions.
- Match cut vinyl against the actual film catalog or an approved physical vendor sample. Never fabricate Pantone, RAL, thread, or vinyl product codes from a HEX value.
- For printed wraps, use the actual printer–ink–RIP–media profile and proof on the intended film/finish. Check seam placement, curves, scale, viewing distance, and legibility in a vehicle-specific layout with the installer. A generic brand guide is not a vehicle production template.

Official manufacturer references:

- [Madeira: physical thread shade cards and matching](https://www.madeira.com/embroidery-solutions/service/support)
- [Madeira: limits of Pantone-to-thread matching](https://www.madeirausa.com/pantone-color-match/)
- [Avery Dennison: material-specific printing profiles](https://graphics.averydennison.com/en/home/news/newsletter/feb-2019/print-confidently-icc-profiles.html)
- [Avery Dennison: vinyl sample approval and color matching](https://graphics.averydennison.com/en/home/services/color-matching.html)
