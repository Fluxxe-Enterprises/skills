#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fluxxe Enterprises LLC
"""Build an offline brand reference from an approved, agent-authored system.

Standard library only. This renders and measures; it does not design palettes or
claim full WCAG conformance. See references/data-contract.md.
"""
import argparse
import base64
import colorsys
import csv
import html
import json
import re
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def license_notice(kind="html"):
    """Keep copied template code licensed without adding visible brand credits."""
    notice = (
        "Reusable guide and component code: Brand Style Guide Generator.\n"
        "The following license covers the bundled code; user-supplied brand content\n"
        "and third-party assets retain their own terms.\n\n"
        + (ROOT / "LICENSE").read_text(encoding="utf-8").strip()
    )
    return "<!--\n" + notice + "\n-->" if kind == "html" else "/*\n" + notice + "\n*/"


ROLES = (
    "bg surface text text-muted primary on-primary primary-hover on-primary-hover "
    "primary-active on-primary-active link link-hover link-visited border-strong "
    "focus success success-surface warning warning-surface danger danger-surface "
    "info info-surface disabled disabled-text"
).split()
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
TYPE_ROLES = "h1 h2 h3 h4 h5 h6 body lead label caption blockquote list link table pre code kbd".split()
CAVEAT = (
    "CMYK values are approximate, unprofiled arithmetic references. Production color "
    "requires a destination ICC profile, printer/ink/substrate specifications and an "
    "approved proof. This printable reference is not a CMYK-separated or PDF/X press file. "
    "Do not infer Pantone, RAL, vinyl, fabric or thread matches from HEX."
)


def hex_color(value):
    if not isinstance(value, str) or not HEX.fullmatch(value):
        raise ValueError(f"Expected opaque #RRGGBB color, got {value!r}")
    return value.upper()


def rgb(value):
    value = hex_color(value)
    return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))


def luminance(value):
    def linear(n):
        s = n / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4
    return sum(w * linear(c) for w, c in zip((0.2126, 0.7152, 0.0722), rgb(value)))


def contrast(a, b):
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + 0.05) / (lo + 0.05)


def color_record(name, value):
    value = hex_color(value)
    r, g, b = rgb(value)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    k = 1 - max(r, g, b) / 255
    cmyk = (0, 0, 0, 100) if k == 1 else tuple(
        (1 - x / 255 - k) / (1 - k) * 100 for x in (r, g, b)
    ) + (k * 100,)
    return {"name": name, "hex": value, "rgb": [r, g, b],
            "hsl": [round(h * 360, 2), round(s * 100, 2), round(l * 100, 2)],
            "cmyk_approx": [round(x, 2) for x in cmyk]}


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    return value


def css_value(value):
    text(value, "CSS value")
    if re.search(r"[;{}<>\\\x00-\x1f]|url\s*\(|@import|/\*", value, re.I):
        raise ValueError("Unsafe or external CSS value")
    return value


def load_system(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(d, dict):
        raise ValueError("System must be a JSON object")
    for name in ("brand", "version", "date", "design_direction"):
        text(d.get(name), name)
    for name in ("include_dark_mode", "enforce_wcag_aa"):
        if type(d.get(name)) is not bool:
            raise ValueError(f"{name} must be an explicit boolean")
    d["primary"] = hex_color(d["primary"])
    if not isinstance(d.get("applications"), list) or not d["applications"]:
        raise ValueError("Select at least one application")
    for value in d["applications"]:
        text(value, "application")
    if not isinstance(d.get("colors"), dict) or not d["colors"]:
        raise ValueError("colors must contain the proposed palette")
    for name, value in d["colors"].items():
        if not SLUG.fullmatch(name):
            raise ValueError(f"Invalid color name: {name}")
        d["colors"][name] = hex_color(value)
    if d["primary"] not in d["colors"].values():
        raise ValueError("Keep the exact primary in colors as a brand token")
    expected = {"light", "dark"} if d["include_dark_mode"] else {"light"}
    if not isinstance(d.get("themes"), dict) or set(d["themes"]) != expected:
        raise ValueError(f"themes must be exactly {sorted(expected)}")
    # JSON object order is not a design choice. Emit the light fallback before
    # dark overrides so :root cannot override an active dark theme.
    d["themes"] = {name: d["themes"][name] for name in ("light", "dark") if name in expected}
    for name, theme in d["themes"].items():
        if set(theme) != set(ROLES):
            raise ValueError(f"Theme {name} requires exactly these roles: {', '.join(ROLES)}")
        for role, value in theme.items():
            theme[role] = hex_color(value)
    chart = d.get("chart")
    if not isinstance(chart, dict):
        raise ValueError("Add a chart with at least eight dedicated theme-aware categories")
    for key in ("title", "unit", "guidance"):
        text(chart.get(key), f"chart {key}")
    categories = chart.get("categories")
    if not isinstance(categories, list) or len(categories) < 8:
        raise ValueError("Chart requires at least eight categories")
    labels = set()
    used = {theme: set() for theme in expected}
    reserved_roles = ("primary", "primary-hover", "primary-active",
                      "success", "warning", "danger", "info", "disabled")
    reserved = {theme: {d["themes"][theme][role] for role in reserved_roles}
                for theme in expected}
    for category in categories:
        if not isinstance(category, dict):
            raise ValueError("Each chart category must be an object")
        label = text(category.get("label"), "chart category label").strip().casefold()
        if label in labels:
            raise ValueError("Chart category labels must be unique")
        labels.add(label)
        value = category.get("value")
        if type(value) is not int or not 0 <= value <= 1_000_000_000:
            raise ValueError("Chart values must be whole numbers from 0 to 1,000,000,000")
        if not isinstance(category.get("colors"), dict) or set(category["colors"]) != expected:
            raise ValueError(f"Chart category colors must cover {sorted(expected)}")
        for theme, color in category["colors"].items():
            color = hex_color(color)
            if color in used[theme]:
                raise ValueError(f"Chart category colors must be distinct in {theme} mode")
            if color in reserved[theme]:
                raise ValueError(f"Reserve a dedicated chart color in {theme} mode for {category['label']}")
            used[theme].add(color)
            category["colors"][theme] = color
    editorial = d.get("editorial")
    if not isinstance(editorial, dict):
        raise ValueError("Add brand-specific screen and print editorial specimens")
    for name in ("screen", "print"):
        specimen = editorial.get(name)
        if not isinstance(specimen, dict):
            raise ValueError(f"Add the {name} editorial specimen")
        fields = ("kicker", "headline", "deck", "quote", "caption") if name == "screen" else (
            "format", "kicker", "headline", "deck", "caption", "layout_note")
        for field in fields:
            text(specimen.get(field), f"{name} editorial {field}")
        paragraphs = specimen.get("paragraphs")
        if not isinstance(paragraphs, list) or len(paragraphs) < 2:
            raise ValueError(f"Add at least two {name} editorial body paragraphs")
        for paragraph in paragraphs:
            text(paragraph, f"{name} editorial paragraph")
    if not isinstance(d.get("typography"), list):
        raise ValueError("typography must be a list")
    if sorted(t.get("role", "") for t in d["typography"]) != sorted(TYPE_ROLES):
        raise ValueError("Define each typography role once: " + ", ".join(TYPE_ROLES))
    for item in d["typography"]:
        for key in ("family", "size", "weight", "line_height", "letter_spacing", "print_size"):
            css_value(item.get(key))
        if item.get("color_role") not in ROLES:
            raise ValueError("Typography color_role must be a theme role")
    required_scales = {"spacing": {"1", "2", "3", "4", "6", "8", "12", "16"},
                       "radii": {"sm", "md", "lg"}, "shadows": {"card"}}
    for name, required in required_scales.items():
        values = d.get(name)
        if not isinstance(values, dict) or not required.issubset(values):
            raise ValueError(f"{name} must define {sorted(required)}")
        for key, value in values.items():
            if not SLUG.fullmatch(key):
                raise ValueError(f"Invalid token name: {key}")
            css_value(value)
    if not isinstance(d.get("guidance"), list) or not d["guidance"]:
        raise ValueError("Add brand-specific usage and production guidance")
    for item in d["guidance"]:
        text(item.get("title"), "guidance title")
        if not isinstance(item.get("body"), list) or not item["body"]:
            raise ValueError("Guidance body must be a nonempty string list")
        for paragraph in item["body"]:
            text(paragraph, "guidance paragraph")
    return d


def validation(d):
    rows = []
    for name, t in d["themes"].items():
        pairs = []
        for fg in ("text", "text-muted", "link", "link-hover", "link-visited"):
            pairs += [(fg, bg, "normal text", 4.5) for bg in ("bg", "surface")]
        for fg, bg in (("on-primary", "primary"), ("on-primary-hover", "primary-hover"),
                       ("on-primary-active", "primary-active")):
            pairs.append((fg, bg, "normal text", 4.5))
        pairs += [(s, s + "-surface", "semantic text", 4.5)
                  for s in ("success", "warning", "danger", "info")]
        for fg in ("border-strong", "focus"):
            pairs += [(fg, bg, "meaningful UI cue", 3.0) for bg in ("bg", "surface")]
        for fg in ("primary", "primary-hover", "primary-active"):
            pairs += [(fg, bg, "action fill identification", 3.0) for bg in ("bg", "surface")]
        pairs += [("danger", bg, "inline error text", 4.5) for bg in ("bg", "surface")]
        # Every authored typography color is conservatively tested as normal text.
        for role in sorted({i["color_role"] for i in d["typography"]}):
            for bg in ("bg", "surface"):
                if not any(p[0] == role and p[1] == bg for p in pairs):
                    pairs.append((role, bg, "typography text", 4.5))
        for fg, bg, use, threshold in pairs:
            ratio = contrast(t[fg], t[bg])
            rows.append({"theme": name, "foreground_role": fg, "background_role": bg,
                         "foreground": t[fg], "background": t[bg], "use": use,
                         "ratio": ratio, "threshold": threshold, "pass": ratio >= threshold,
                         "normal_text_aa": ratio >= 4.5, "large_text_aa": ratio >= 3})
        for index, category in enumerate(d["chart"]["categories"], 1):
            color = category["colors"][name]
            ratio = contrast(color, t["surface"])
            rows.append({"theme": name, "foreground_role": f"chart-{index:02}", "background_role": "surface",
                         "foreground": color, "background": t["surface"], "use": "chart mark on canvas",
                         "ratio": ratio, "threshold": 3.0, "pass": ratio >= 3,
                         "normal_text_aa": ratio >= 4.5, "large_text_aa": ratio >= 3})
        ratio = contrast(t["disabled-text"], t["disabled"])
        rows.append({"theme": name, "foreground_role": "disabled-text", "background_role": "disabled",
                     "foreground": t["disabled-text"], "background": t["disabled"], "use": "inactive control (exempt)",
                     "ratio": ratio, "threshold": None, "pass": None,
                     "normal_text_aa": ratio >= 4.5, "large_text_aa": ratio >= 3})
    return {"enforce_wcag_aa": d["enforce_wcag_aa"], "pairings": rows,
            "failed_pairings": sum(r["pass"] is False for r in rows),
            "scope": "Opaque token pairings only; not full WCAG conformance. Disabled states are exempt. "
                     "Rendered components, focus visibility/obscuration, contrast on images, keyboard use, "
                     "color-independent cues and other accessibility criteria require separate review.",
            "print_note": CAVEAT}


def tokens_css(d):
    lines = ["/* Generated from design-tokens.json. Values share one authoritative source. */", ":root {"]
    lines.append("  --brand-primary: " + d["primary"] + ";")
    for key, value in d["colors"].items():
        lines.append(f"  --palette-{key}: {value};")
    for category, prefix in (("spacing", "space"), ("radii", "radius"), ("shadows", "shadow")):
        lines += [f"  --{prefix}-{k}: {v};" for k, v in d[category].items()]
    for t in d["typography"]:
        for key in ("family", "size", "weight", "line_height", "letter_spacing"):
            lines.append(f"  --type-{t['role']}-{key.replace('_', '-')}: {t[key]};")
        lines.append(f"  --type-{t['role']}-color: var(--{t['color_role']});")
    lines.append("}")
    for name, theme in d["themes"].items():
        selector = ':root, [data-theme="light"]' if name == "light" else '[data-theme="dark"]'
        lines += [selector + " {", f"  color-scheme: {name};"]
        lines += [f"  --{k}: {v};" for k, v in theme.items()]
        for index, category in enumerate(d["chart"]["categories"], 1):
            lines.append(f"  --chart-{index:02}: {category['colors'][name]};")
        lines.append("}")
    theme_selectors = ', '.join('[data-theme="' + name + '"]' for name in d['themes'])
    lines.append(theme_selectors + ' { color: var(--text); background: var(--bg); }')
    # Printing must not depend on the theme selected on screen.
    lines += ["@media print {", "  :root, " + theme_selectors + " {", "    color-scheme: light;"]
    lines += [f"    --{key}: {value};" for key, value in d["themes"]["light"].items()]
    for index, category in enumerate(d["chart"]["categories"], 1):
        lines.append(f"    --chart-{index:02}: {category['colors']['light']};")
    lines += ["  }", "}"]
    return "\n".join(lines) + "\n"


def color_rows(d):
    rows = [color_record("palette/" + k, v) for k, v in d["colors"].items()]
    for name, theme in d["themes"].items():
        rows += [color_record(name + "/" + k, v) for k, v in theme.items()]
        rows += [color_record(f"{name}/chart-{index:02}", category["colors"][name])
                 for index, category in enumerate(d["chart"]["categories"], 1)]
    return rows


def esc(value):
    return html.escape(str(value), quote=True)


def swatch(value):
    return f'<span class="chip" style="background:{hex_color(value)}" aria-hidden="true"></span>'


def color_table(rows):
    cells = []
    for r in rows:
        group = esc(r["name"].split("/", 1)[0])
        cells.append(f'<tr data-group="{group}"><th scope="row">' + esc(r["name"]) + '</th><td>' + swatch(r["hex"]) +
                     '<code>' + r["hex"] + '</code></td><td>' + esc(', '.join(map(str, r["rgb"]))) +
                     '</td><td>' + esc(f'{r["hsl"][0]}°, {r["hsl"][1]}%, {r["hsl"][2]}%') +
                     '</td><td>' + esc(', '.join(str(x) + '%' for x in r["cmyk_approx"])) + '</td></tr>')
    return '<div class="table-wrap"><table><caption>Palette and semantic roles • CMYK is approximate</caption><thead><tr><th scope="col">Role</th><th scope="col">HEX</th><th scope="col">RGB</th><th scope="col">HSL</th><th scope="col">Approx. C, M, Y, K</th></tr></thead><tbody>' + ''.join(cells) + '</tbody></table></div>'


def logo_data(path):
    if not path:
        return ""
    if Path(path).stat().st_size > 10 * 1024 * 1024:
        raise ValueError("Logo exceeds the 10 MiB embedding limit")
    data = Path(path).read_bytes()
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("Logo must contain an actual PNG signature and IHDR")
    offset, chunks = 8, []
    while offset + 12 <= len(data):
        size = struct.unpack(">I", data[offset:offset+4])[0]
        kind = data[offset+4:offset+8]
        end = offset + 12 + size
        if end > len(data):
            raise ValueError("Truncated PNG chunk")
        payload = data[offset+8:offset+8+size]
        crc = struct.unpack(">I", data[offset+8+size:end])[0]
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != crc:
            raise ValueError("PNG chunk checksum failed")
        chunks.append(kind)
        if kind == b"IHDR" and (len(chunks) != 1 or size != 13):
            raise ValueError("Invalid PNG IHDR")
        offset = end
        if kind == b"IEND":
            break
    if not chunks or chunks[-1] != b"IEND" or b"IDAT" not in chunks or offset != len(data):
        raise ValueError("Incomplete PNG structure")
    width, height = struct.unpack(">II", data[16:24])
    if not width or not height or width * height > 100_000_000:
        raise ValueError("Invalid or excessively large PNG dimensions")
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


RECIPES = (
    ("actions", "Navigation and actions", "Use one visually prominent action. Disabled and busy buttons preserve their state and label.",
     """<nav class="brand-nav" aria-label="Example navigation"><a href="#demo-card">Card</a><a href="#demo-card-notes">Details</a></nav>
<div class="brand-card" id="demo-card"><h3>Build something distinctive</h3><p>Use this sample to inspect color, type and spacing together.</p>
<div class="button-row"><button class="brand-button" type="button">Primary action</button><button class="brand-button secondary" type="button">Secondary</button><button class="brand-button" type="button" disabled>Unavailable</button><button class="brand-button" type="button" disabled aria-busy="true">Loading…</button></div>
<p><a class="brand-link" href="#demo-card-notes">Read the component notes</a> · <span class="brand-badge">Information</span></p><p id="demo-card-notes">Use action hierarchy to distinguish the next step from optional information.</p></div>""",
     """"""),
    ("forms", "Form fields and selection", "Keep labels visible. Enter a valid email to clear the prefilled validation error.",
     """<form class="brand-form" id="demo-form" aria-label="Component demonstration">
<p id="demo-help">Demonstration only; these values stay on this page.</p>
<label for="demo-name">Name<input id="demo-name" autocomplete="name" placeholder="Your name" aria-describedby="demo-help"></label>
<label for="demo-select">Application<select id="demo-select"><option>Website</option><option>Print</option><option>Apparel</option></select></label>
<label for="demo-message">Message<textarea id="demo-message" rows="3"></textarea></label>
<label for="demo-error">Email<input id="demo-error" type="email" aria-invalid="true" aria-describedby="demo-error-msg" value="example"></label><p class="error-text" id="demo-error-msg" aria-live="polite">Error: enter a complete email address.</p>
<label class="check-label"><input type="checkbox" checked> Include updates</label><fieldset><legend>Reference format</legend><label class="check-label"><input type="radio" name="format" checked> HTML</label><label class="check-label"><input type="radio" name="format"> PDF</label></fieldset></form>""",
     """const email = document.getElementById('demo-error');
const message = document.getElementById('demo-error-msg');
email.form.addEventListener('submit', event => event.preventDefault());
email.required = true;
email.addEventListener('input', () => {
  const invalid = !email.validity.valid;
  email.setAttribute('aria-invalid', String(invalid));
  message.textContent = invalid ? 'Error: enter a complete email address.' : '';
});"""),
    ("feedback", "Status and feedback", "Pair status colors with a visible severity label and a specific next step when relevant.",
     """<div class="brand-alert success" id="demo-alerts"><strong>Success:</strong> Your changes were saved.</div><div class="brand-alert warning"><strong>Warning:</strong> Review the production proof.</div><div class="brand-alert danger"><strong>Error:</strong> A required field needs attention.</div><div class="brand-alert info"><strong>Information:</strong> Color is accompanied by a visible text label.</div>""",
     """"""),
    ("content", "Editorial content and data tables", "Use semantic quotes, lists, row and column headings, and code elements to structure content.",
     """<blockquote class="brand-quote">A coherent system gives each element a clear purpose.</blockquote><ul><li>Use consistent spacing.</li><li>Pair color with readable labels.</li></ul>
<div class="table-wrap"><table><caption>Example reference table</caption><thead><tr><th scope="col">Element</th><th scope="col">Purpose</th></tr></thead><tbody><tr><th scope="row">Primary</th><td>Key actions</td></tr><tr><th scope="row">Surface</th><td>Content grouping</td></tr></tbody></table></div>
<pre class="brand-pre"><code>color: var(--text);\nbackground: var(--surface);</code></pre><p>Press <kbd>Tab</kbd> to inspect focus states.</p>""",
     """"""),
)


def type_css(d):
    selectors = {"body": "body", "lead": ".brand-lead", "label": ".brand-form label",
                 "caption": "figcaption, caption, .brand-caption", "blockquote": ".brand-quote",
                 "list": "ul, ol", "link": ".brand-link", "table": "table", "pre": ".brand-pre",
                 "code": ".brand-pre code, .brand-inline-code", "kbd": "kbd"}
    lines = []
    for t in d["typography"]:
        r = t["role"]
        sel = selectors.get(r, r)
        props = {"font-family": "family", "font-size": "size", "font-weight": "weight",
                 "line-height": "line_height", "letter-spacing": "letter_spacing"}
        color = " color: var(--type-" + r + "-color);"
        lines.append(sel + " { " + " ".join(k + ": var(--type-" + r + "-" + v.replace('_', '-') + ");" for k, v in props.items()) + color + " }")
        lines.append("@media print { " + sel + " { font-size: " + t["print_size"] + "; } }")
    return "\n".join(lines)


def editorial_specimen(d, kind):
    sample = d["editorial"][kind]
    sizes = {t["role"]: esc(t["print_size"]) for t in d["typography"]}
    paragraphs = "".join(f'<p>{esc(paragraph)}</p>' for paragraph in sample["paragraphs"])
    if kind == "screen":
        quote = esc(sample["quote"])
        return f'''<article class="editorial screen-specimen">
  <p class="eyebrow">{esc(sample["kicker"])}</p>
  <h3>{esc(sample["headline"])}</h3>
  <p class="brand-lead">{esc(sample["deck"])}</p>
  {paragraphs}
  <blockquote class="brand-quote">{quote}</blockquote>
  <p class="brand-caption">{esc(sample["caption"])}</p>
</article>'''
    return f'''<figure class="paper-preview">
  <figcaption>{esc(sample["format"])} · {esc(sample["layout_note"])}</figcaption>
  <article class="editorial paper-specimen" style="--paper-head:{sizes['h1']};--paper-body:{sizes['body']};--paper-deck:{sizes['lead']};--paper-caption:{sizes['caption']}">
    <p class="paper-kicker">{esc(d["brand"])} · {esc(sample["kicker"])}</p>
    <h3>{esc(sample["headline"])}</h3>
    <p class="paper-deck">{esc(sample["deck"])}</p>
    <div class="paper-copy">{paragraphs}</div>
    <p class="paper-caption">{esc(sample["caption"])}</p>
  </article>
</figure>'''


def chart_specimen(d):
    chart = d["chart"]
    categories = chart["categories"]
    maximum = max(category["value"] for category in categories) or 1
    names = {"light": "Light", "dark": "Dark"}
    bars, rows = [], []
    for i, category in enumerate(categories, 1):
        token = f"chart-{i:02}"
        label, value = esc(category["label"]), category["value"]
        percent = f"{100 * value / maximum:.5f}%"
        bars.append(f'''<li class="chart-row"><span>{label}</span>
<span class="chart-track" aria-hidden="true"><span style="--bar-length:{percent};--series:var(--{token})"></span></span>
<span>{value:,}</span></li>''')
        colors = "".join(f'<td>{swatch(category["colors"][theme])}<code>{category["colors"][theme]}</code></td>'
                         for theme in d["themes"])
        rows.append(f'<tr><th scope="row">{label}</th><td>{value:,}</td><td><code>--{token}</code></td>{colors}</tr>')
    headings = "".join(f'<th scope="col">{names[theme]} HEX</th>' for theme in d["themes"])
    return f'''<section id="charts"><h2>Data visualization</h2>
<p>{esc(chart["guidance"])}</p>
<figure class="chart"><figcaption>{esc(chart["title"])} · {esc(chart["unit"])} · illustrative data</figcaption>
<ul class="chart-bars">{''.join(bars)}</ul></figure>
<p>Give categories stable color assignments across views. Keep labels and values visible. Add markers, patterns or separation when marks overlap or touch.</p>
<div class="table-wrap"><table><caption>Equivalent data and reserved category colors</caption>
<thead><tr><th scope="col">Category</th><th scope="col">Value</th><th scope="col">Token</th>{headings}</tr></thead>
<tbody>{''.join(rows)}</tbody></table></div></section>'''


def recipe_document(title, markup, script, tokens, components_css, dark_mode, draft=False):
    theme = """<button type="button" id="recipe-theme" aria-pressed="false">Dark theme</button>""" if dark_mode else ""
    draft_notice = '<p><strong>DRAFT — awaiting selection.</strong> Review this preview before using it as an approved reference.</p>' if draft else ''
    if dark_mode:
        script += """
document.getElementById('recipe-theme').addEventListener('click', event => {
  const dark = document.documentElement.dataset.theme !== 'dark';
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  event.currentTarget.setAttribute('aria-pressed', String(dark));
});"""
    script_tag = f"<script>\n{script}\n</script>" if script else ""
    return f'''<!doctype html>
{license_notice()}
<html lang="en" data-theme="light">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>
{tokens}
{components_css}
main {{ max-width: 72rem; margin: auto; padding: 1.5rem; }}
</style></head>
<body><main><h1>{esc(title)}</h1>{draft_notice}{theme}
{markup}
</main>{script_tag}</body></html>'''


def snippet(label, code):
    return f'''<details><summary>{esc(label)}</summary>
<button class="copy" type="button" aria-label="Copy {esc(label)}">Copy code</button>
<pre class="snippet" tabindex="0"><code>{esc(code)}</code></pre>
<p class="copy-status" role="status"></p></details>'''


def recipes_section(d, tokens, components_css, draft=False):
    cards = []
    for key, title, guidance, markup, script in RECIPES:
        standalone = recipe_document(title, markup, script, tokens, components_css, d["include_dark_mode"], draft)
        fragments = snippet(title + " HTML", markup)
        if script:
            fragments += snippet(title + " JavaScript", script)
        cards.append(f'''<article class="recipe" id="recipe-{key}">
<h3>{esc(title)}</h3><p>{esc(guidance)}</p><div class="component-preview">{markup}</div>
{fragments}{snippet(title + " standalone HTML", standalone)}</article>''')
    return f'''<section id="components"><h2>Components and code recipes</h2>
<p>Try each live example with a mouse or keyboard. For integration, use the shared CSS with the recipe’s HTML and JavaScript. To run one example in isolation, save its standalone HTML and open it locally.</p>
{snippet("Brand CSS variables", tokens)}{snippet("Shared component CSS", components_css)}
<label>Search recipes <input type="search" id="recipe-search"></label><p id="recipe-count" role="status"></p>
<div class="recipe-grid">{''.join(cards)}</div></section>'''


def labs_sections(d, rows, audit_table):
    approved = ['<option value="">Custom colors</option>']
    for r in rows:
        pair = f'{r["foreground"]},{r["background"]}'
        label = f'{r["theme"].title()} · {r["foreground_role"]} on {r["background_role"]}'
        default = r["foreground_role"] == "text" and r["background_role"] == "bg"
        marker = ' data-theme-default' if default else ''
        approved.append(f'<option{marker} data-theme="{r["theme"]}" value="{pair}">{esc(label)}</option>')
    t = d["themes"]["light"]
    groups = '<option value="palette">Brand palette</option>' + "".join(
        f'<option value="{theme}">{theme.title()} theme</option>' for theme in d["themes"])
    cmyk_fields = ''.join(f'''<label>{label} %<input id="cmyk-{channel}" type="number" min="0" max="100"
step="any" inputmode="decimal" value="{default}"></label>'''
                         for channel, label, default in zip("cmyk", ("Cyan", "Magenta", "Yellow", "Black"), (0, 0, 0, 100)))
    return f'''<section id="labs"><h2>Contrast lab</h2>
<p>Measure opaque sRGB pairs. WCAG AA contrast thresholds are 4.5:1 for normal text and 3:1 for large text or meaningful UI cues. Large text is at least 18 pt regular or 14 pt bold.</p>
<div class="lab-grid"><div>
<label>Audited pairing <select id="contrast-pair">{''.join(approved)}</select></label>
<div class="lab-inputs">
<label>Foreground HEX <span class="chip" id="fg-chip" aria-hidden="true"></span><input id="fg" value="{t['text']}" spellcheck="false" aria-describedby="contrast-result"></label>
<label>Background HEX <span class="chip" id="bg-chip" aria-hidden="true"></span><input id="bg" value="{t['bg']}" spellcheck="false" aria-describedby="contrast-result"></label>
</div><button type="button" id="swap-colors">Swap colors</button>
<p id="contrast-result" role="status"></p></div>
<div id="contrast-preview"><strong>Large-text specimen</strong><p>Normal text and a sample control outline</p><span>UI cue</span></div></div>
<details><summary>Audited color pairings</summary>
<div class="lab-inputs"><label>Search pairings <input type="search" id="audit-search"></label>
<label class="lab-check"><input id="audit-fails" type="checkbox"> Show failures only</label></div>
<p id="audit-count" role="status"></p>{audit_table}</details></section>
<section id="production-colors"><h2>Production color reference</h2><p>{esc(CAVEAT)}</p>
<div class="lab-grid converter-grid">
<article><h3>HEX to CMYK</h3><label>sRGB HEX color <span class="chip" id="convert-chip" aria-hidden="true"></span>
<input id="convert" value="{d['primary']}" spellcheck="false" aria-describedby="convert-result"></label>
<p id="convert-result" role="status"></p></article>
<article><h3>CMYK to HEX</h3><div class="cmyk-fields">{cmyk_fields}</div>
<p><span class="chip" id="reverse-chip" aria-hidden="true"></span> <span id="reverse-result" role="status"></span></p></article>
</div>
<details><summary>Look up HEX, RGB, HSL and CMYK values</summary>
<div class="lab-inputs"><label>Search production colors <input type="search" id="color-search"></label>
<label>Color group <select id="color-group"><option value="">All</option>{groups}</select></label></div>
<p id="color-count" role="status"></p>{color_table(color_rows(d))}</details></section>'''


def document(d, report, tokens, components_css, logo, print_only=False):
    version = d["version"] + (" · DRAFT — awaiting selection" if report.get("draft") else "")
    palette = ''.join('<article class="palette-card">' + '<div class="swatch" style="background:' + v + '"></div><h3>' + esc(k) + '</h3><code>' + v + '</code></article>' for k, v in d["colors"].items())
    typography = ''.join('<article class="type-sample"><strong>' + esc(t["role"]) + '</strong><p style="font-family:' + esc(t["family"]) + ';font-size:' + esc(t["size"]) + ';--sample-print-size:' + esc(t["print_size"]) + ';font-weight:' + esc(t["weight"]) + ';line-height:' + esc(t["line_height"]) + ';letter-spacing:' + esc(t["letter_spacing"]) + ';color:var(--' + t["color_role"] + ')">The quick brown fox builds a bright future.</p><small>' + esc(f'{t["family"]} • {t["size"]} / {t["line_height"]} • weight {t["weight"]} • tracking {t["letter_spacing"]} • {t["color_role"]} • print {t["print_size"]}') + '</small></article>' for t in d["typography"])
    guidance = ''.join('<article><h3>' + esc(g["title"]) + '</h3>' + ''.join('<p>' + esc(p) + '</p>' for p in g["body"]) + '</article>' for g in d["guidance"])
    scales = ''.join('<h3>' + esc(cat.title()) + '</h3><dl class="tokens">' + ''.join('<div><dt>' + esc(key) + '</dt><dd><code>' + esc(val) + '</code></dd></div>' for key, val in d[cat].items()) + '</dl>' for cat in ("spacing", "radii", "shadows"))
    failed = report["failed_pairings"]
    validation_text = f'{len(report["pairings"])} token pairings measured; {failed} below their stated threshold. ' + ("AA contrast enforcement selected." if d["enforce_wcag_aa"] else "AA enforcement not selected; warnings remain visible.")
    audit_rows = ''.join('<tr data-failed="' + str(r["pass"] is False).lower() + '"><td>' + esc(r["theme"]) + '</td><th scope="row">' + esc(r["foreground_role"] + ' / ' + r["background_role"]) + '</th><td>' + swatch(r["foreground"]) + r["foreground"] + '</td><td>' + swatch(r["background"]) + r["background"] + '</td><td>' + f'{r["ratio"]:.4f}:1' + '</td><td>' + (str(r["threshold"]) + ':1' if r["threshold"] is not None else 'Exempt') + '</td><td>' + ('Inactive control' if r["pass"] is None else 'Pass' if r["pass"] else 'Below threshold') + '</td></tr>' for r in report["pairings"])
    audit_table = '<div id="audit-table" class="table-wrap"><table><caption>Measured pairings • decisions use unrounded ratios</caption><thead><tr><th scope="col">Theme</th><th scope="col">Roles</th><th scope="col">Foreground</th><th scope="col">Background</th><th scope="col">Ratio</th><th scope="col">Required</th><th scope="col">Result</th></tr></thead><tbody>' + audit_rows + '</tbody></table></div>'
    logo_markup = '<img class="logo" src="' + logo + '" alt="' + esc(d["brand"]) + ' logo">' if logo else ''
    controls = '' if print_only else '<div class="guide-controls">' + ('<label>Preview theme <select id="theme"><option value="light">Light</option><option value="dark">Dark</option></select></label>' if d["include_dark_mode"] else '') + '<button type="button" id="print-guide">Print reference</button></div>'
    print_sample = editorial_specimen(d, "print")
    screen_sample = "" if print_only else editorial_specimen(d, "screen")
    interactive = "" if print_only else (
        recipes_section(d, tokens, components_css, report.get("draft", False)) + chart_specimen(d) +
        labs_sections(d, report["pairings"], audit_table))
    nav = [("usage", "Design guidance"), ("palette", "Color"), ("typography", "Typography"),
           ("foundations", "Foundations")]
    if not print_only:
        nav += [("components", "Recipes"), ("charts", "Charts"), ("labs", "Contrast lab"),
                ("production-colors", "CMYK")]
    nav += [("print", "Print"), ("validation", "Accessibility"), ("handoff", "Handoff")]
    links = "".join(f'<a href="#{target}">{label}</a>' for target, label in nav)
    color_reference = color_table(color_rows(d)) if print_only else ""
    content = f'''<a class="skip-link" href="#main">Skip to guide</a>
<header id="overview" class="hero">
<div><p class="eyebrow">Brand &amp; style guide · {esc(version)} · {esc(d['date'])}</p>
<h1>{esc(d['brand'])}</h1><p class="brand-lead">{esc(d['design_direction'])}</p>
<p>{esc(', '.join(d['applications']))}</p>{controls}</div>
<div class="signature">{logo_markup}<p>Primary brand color</p>{swatch(d['primary'])} <code>{d['primary']}</code></div>
</header>
<nav class="contents" aria-label="Guide sections">{links}</nav>
<main id="main">
<section id="usage"><h2>Brand direction and design guidance</h2><div class="guidance-grid">{guidance}</div></section>
<section id="palette"><h2>Color foundations</h2><div class="palette-grid">{palette}</div>{color_reference}</section>
<section id="typography"><h2>Typography and editorial design</h2>{screen_sample}<div class="type-grid">{typography}</div></section>
<section id="foundations"><h2>Spacing and shape</h2>{scales}</section>
{interactive}
<section id="print"><h2>Editorial design for print</h2>{print_sample}
<h3>Print handoff</h3><p>{esc(CAVEAT)}</p>
<p>Confirm output profile, rendering intent, stock or media, ink, trim, bleed, safe area, resolution and font handling with the supplier. Check a proof for critical colors and materials.</p></section>
<section id="validation"><h2>Accessibility verification</h2><p>{esc(validation_text)}</p><p>{esc(report['scope'])}</p></section>
<section id="handoff"><h2>Design-system handoff</h2><p>Use the semantic properties in <code>brand-tokens.css</code>. The JSON contains the source values, the CSV lists color references, and the validation report records measured pairings.</p></section>
</main><footer><a href="#overview">Back to top</a> <span>{esc(d['brand'])} · {esc(version)}</span></footer>'''
    template = (ROOT / "assets/guide.html").read_text(encoding="utf-8")
    script = "" if print_only else (ROOT / "assets/guide.js").read_text(encoding="utf-8")
    if not print_only:
        script += "\n" + "\n".join("{\n" + recipe[4] + "\n}" for recipe in RECIPES if recipe[4])
    # Substitute once; untrusted brand strings cannot become template slots or tags.
    guide_dark = """
[data-theme="dark"] {
  --guide-canvas: #101722;
  --guide-panel: #182232;
  --guide-text: #F1F5FC;
  --guide-muted: #C1CBDE;
  --guide-line: #8292AA;
  --guide-link: #A9C8FF;
}""" if d["include_dark_mode"] and not print_only else ""
    values = {"GUIDE_DARK": guide_dark, "TITLE": esc(d["brand"] + " — Brand Style Guide"), "TOKENS": tokens,
              "COMPONENT_CSS": components_css, "CONTENT": content, "SCRIPT": f"<script>\n{script}\n</script>" if script else ""}
    rendered = re.sub(r"@@(TITLE|TOKENS|COMPONENT_CSS|CONTENT|SCRIPT|GUIDE_DARK)@@", lambda m: values[m[1]], template)
    return rendered.replace("<!doctype html>", "<!doctype html>\n" + license_notice(), 1)


def build(args):
    d = load_system(args.system)
    report = validation(d)
    if d["enforce_wcag_aa"] and report["failed_pairings"] and not args.draft:
        raise ValueError(f"{report['failed_pairings']} required pairings fail. Revise the system or use --draft for a labeled preview.")
    logo = logo_data(args.logo)
    tokens = tokens_css(d)
    components_css = license_notice("css") + '\n' + (ROOT / "assets/components.css").read_text(encoding="utf-8") + '\n' + type_css(d)
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    report["draft"] = args.draft
    (output / "design-tokens.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "validation-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (output / "brand-tokens.css").write_text(tokens, encoding="utf-8")
    (output / "components.css").write_text(components_css, encoding="utf-8")
    markup = "\n".join(recipe[3] for recipe in RECIPES)
    script = "\n".join("{\n" + recipe[4] + "\n}" for recipe in RECIPES if recipe[4])
    component_doc = recipe_document(d["brand"] + " components", markup, script, tokens,
                                    components_css, d["include_dark_mode"], args.draft)
    (output / "components.html").write_text(component_doc, encoding="utf-8")
    for filename, print_only in (("brand-style-guide.html", False), ("brand-print-reference.html", True)):
        (output / filename).write_text(document(d, report, tokens, components_css, logo, print_only), encoding="utf-8")
    with (output / "color-reference.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["role", "hex", "red", "green", "blue", "hue_degrees", "saturation_pct", "lightness_pct", "cyan_pct_approx", "magenta_pct_approx", "yellow_pct_approx", "black_pct_approx"])
        for r in color_rows(d):
            w.writerow([r["name"], r["hex"], *r["rgb"], *r["hsl"], *r["cmyk_approx"]])
    print(json.dumps({"output": str(output), "draft": args.draft, "files": 8,
                      "tested_pairings": len(report["pairings"]), "failed_pairings": report["failed_pairings"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("system", help="JSON design system following references/data-contract.md")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--logo", help="Optional local PNG to embed")
    parser.add_argument("--draft", action="store_true", help="Label the output as draft and permit failing pairings")
    args = parser.parse_args()
    try:
        build(args)
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
