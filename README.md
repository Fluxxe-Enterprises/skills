# Fluxxe Agent Skills

Free, open-source Agent Skills from [Fluxxe Enterprises LLC](https://fluxxe.com/).

## Brand Style Guide Generator

Turn a primary color, optional supporting colors, and an optional logo into an offline brand guide with light and dark themes, typography, UI recipes, an interactive Contrast Lab, and print references. The skill also produces CSS and JSON design tokens. The renderer uses Python 3.10+ and its standard library.

### Try the Example Studio guide

The fictional brief uses a green primary, a violet secondary, and a teal accent. The [worked example](brand-style-guide-generator/demo/index.html) includes the original briefing prompt, the [full input JSON](brand-style-guide-generator/demo/example-system.json), both themes, and a live Contrast Lab.

**To try it right away**, open the [sample HTML](brand-style-guide-generator/demo/index.html), select **Download raw file**, and open the downloaded `index.html` in a browser. Use **Light guide** and **Dark guide** to switch views. In the Contrast Lab, try `#777` on `#FFF` to see a pairing that narrowly misses the WCAG AA threshold for normal text.

| Light guide | Dark guide |
| --- | --- |
| ![Light theme of the Example Studio guide with the input brief and palette](brand-style-guide-generator/demo/preview-light.jpg) | ![Dark theme of the Example Studio guide with the same input brief and palette](brand-style-guide-generator/demo/preview-dark.jpg) |

### Install

```sh
npx skills add Fluxxe-Enterprises/skills --skill brand-style-guide-generator
```

For assistants that accept a skill ZIP, use the [standalone v1.0.0 download](https://github.com/Fluxxe-Enterprises/skills/releases/download/v1.0.0/brand-style-guide-generator-1.0.0.zip).

[Skill documentation](brand-style-guide-generator/README.md) · [Skill source](brand-style-guide-generator/skills/brand-style-guide-generator/) · [Report an issue](https://github.com/Fluxxe-Enterprises/skills/issues)

The skill is distributed under the [MIT License](brand-style-guide-generator/LICENSE).
