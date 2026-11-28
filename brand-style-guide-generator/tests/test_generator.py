#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fluxxe Enterprises LLC
"""Portable, standard-library regression tests for the brand guide generator.

Run from any directory:
    python tests/test_generator.py
    python tests/test_generator.py --skill-dir path/to/skill -v
    python tests/test_generator.py GeneratorRegressions.test_theme_order_is_not_semantic

The default target is skills/brand-style-guide-generator relative to the
publishing repository. Remaining command-line arguments go to unittest.
Builds and test inputs use temporary directories; the skill is not modified.
These checks inspect generated files and do not require a browser.
"""

import argparse
import base64
import copy
import csv
import html
import json
import re
import struct
import subprocess
import sys
import tempfile
import types
import unittest
import zlib
from html.parser import HTMLParser
from pathlib import Path


DEFAULT_SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "brand-style-guide-generator"
SKILL_DIR = DEFAULT_SKILL_DIR
HTML_FILES = ("brand-style-guide.html", "brand-print-reference.html", "components.html")


class HTMLDocument(HTMLParser):
    """Inspect markup and ordinary body text, without executing CSS or JavaScript.

    Comments, head/style/script/template content, hidden elements, and the
    nonsummary content of closed details are excluded from ordinary text.
    Code blocks are captured separately so copied standalone recipes can also
    be checked, including notices intentionally shown only in source snippets.
    """

    VOID_ELEMENTS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr",
    }

    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.elements = []
        self.comments = []
        self.text_parts = []
        self.code_blocks = []
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.elements.append((tag, attributes))
        element = {"tag": tag, "attrs": attributes}
        if tag == "code":
            element["code_index"] = len(self.code_blocks)
            self.code_blocks.append("")
        if tag not in self.VOID_ELEMENTS:
            self.stack.append(element)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID_ELEMENTS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                del self.stack[index:]
                break

    def handle_comment(self, data):
        self.comments.append(data)

    def handle_data(self, data):
        for element in reversed(self.stack):
            if "code_index" in element:
                self.code_blocks[element["code_index"]] += data
                break
        for index, element in enumerate(self.stack):
            tag, attrs = element["tag"], element["attrs"]
            if tag in {"head", "style", "script", "template"} or "hidden" in attrs:
                return
            if tag == "details" and "open" not in attrs:
                if not any(parent["tag"] == "summary" for parent in self.stack[index + 1:]):
                    return
        self.text_parts.append(data)

    @property
    def ordinary_text(self):
        return "".join(self.text_parts)


def png_bytes():
    """Create one valid opaque RGBA pixel with standard PNG chunks."""
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0)
    scanline = b"\x00\x12\x34\x56\xff"
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(scanline)) + chunk(b"IEND", b""))


class GeneratorRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = SKILL_DIR.expanduser().resolve()
        cls.source = cls.package / "scripts" / "build_guide.py"
        # Execute the module without creating __pycache__ in the skill package.
        cls.generator = types.ModuleType("brand_guide_under_test")
        cls.generator.__file__ = str(cls.source)
        exec(compile(cls.source.read_text(encoding="utf-8"), str(cls.source), "exec"),
             cls.generator.__dict__)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="brand-guide-regression-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.example = json.loads((self.package / "assets" / "example-system.json")
                                  .read_text(encoding="utf-8"))

    def load(self, data, name="source"):
        source = self.root / f"{name}.json"
        source.write_text(json.dumps(data), encoding="utf-8")
        return self.generator.load_system(source)

    def build(self, data, name="output", draft=False, logo=None):
        source = self.root / f"{name}-input.json"
        source.write_text(json.dumps(data), encoding="utf-8")
        output = self.root / name
        command = [sys.executable, str(self.source), str(source), "--output", str(output)]
        if draft:
            command.append("--draft")
        if logo is not None:
            command.extend(["--logo", str(logo)])
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        return result, output

    def test_baseline_build_emits_eight_artifacts_and_no_external_runtime_urls(self):
        result, output = self.build(self.example)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({path.name for path in output.iterdir()}, {
            *HTML_FILES, "design-tokens.json", "validation-report.json",
            "brand-tokens.css", "components.css", "color-reference.csv",
        })
        report = json.loads((output / "validation-report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["failed_pairings"], 0)
        for filename in HTML_FILES:
            with self.subTest(filename=filename):
                markup = (output / filename).read_text(encoding="utf-8")
                document = HTMLDocument(markup)
                for tag, attrs in document.elements:
                    for attr in ("src", "href"):
                        self.assertNotRegex(attrs.get(attr, ""), r"^(?:https?:)?//",
                                            f"External {tag} {attr} in {filename}")
                self.assertNotIn("@@CONTENT@@", markup)

    def test_theme_order_is_not_semantic(self):
        reversed_data = copy.deepcopy(self.example)
        reversed_data["themes"] = {name: reversed_data["themes"][name]
                                   for name in ("dark", "light")}
        normal = self.generator.tokens_css(self.load(self.example, "normal"))
        reversed_css = self.generator.tokens_css(self.load(reversed_data, "reversed"))
        self.assertEqual(normal, reversed_css)

    def test_print_uses_light_semantic_roles(self):
        css = self.generator.tokens_css(self.load(self.example))
        print_block = re.search(r"@media\s+print\s*\{(.*)\}\s*$", css, re.S)
        self.assertIsNotNone(print_block, "Printed guides must override an active dark theme.")
        for role, color in self.example["themes"]["light"].items():
            self.assertIn(f"--{role}: {color.upper()};", print_block.group(1))
        self.assertIn("color-scheme: light;", print_block.group(1))

    def test_authored_text_colors_reach_every_role(self):
        data = copy.deepcopy(self.example)
        for item in data["typography"]:
            item["color_role"] = "text-muted"
        css = self.generator.type_css(self.load(data))
        for role in self.generator.TYPE_ROLES:
            self.assertIn(f"color: var(--type-{role}-color);", css, role)

    def test_draft_round_trip_preserves_source_version(self):
        result, output = self.build(self.example, "draft", draft=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        source = json.loads((output / "design-tokens.json").read_text(encoding="utf-8"))
        self.assertEqual(source["version"], self.example["version"])
        rebuilt, final_output = self.build(source, "rebuilt")
        self.assertEqual(rebuilt.returncode, 0, rebuilt.stderr)
        report = json.loads((final_output / "validation-report.json").read_text(encoding="utf-8"))
        self.assertFalse(report["draft"])
        final_document = HTMLDocument((final_output / "brand-style-guide.html")
                                      .read_text(encoding="utf-8"))
        self.assertNotIn("DRAFT", final_document.ordinary_text)

    def test_each_draft_html_deliverable_is_labeled(self):
        result, output = self.build(self.example, draft=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for filename in HTML_FILES:
            with self.subTest(filename=filename):
                document = HTMLDocument((output / filename).read_text(encoding="utf-8"))
                self.assertIn("DRAFT", document.ordinary_text)

    def test_light_only_omits_dark_theme(self):
        data = copy.deepcopy(self.example)
        data["include_dark_mode"] = False
        del data["themes"]["dark"]
        for category in data["chart"]["categories"]:
            del category["colors"]["dark"]
        result, output = self.build(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        css = (output / "brand-tokens.css").read_text(encoding="utf-8")
        guide = (output / "brand-style-guide.html").read_text(encoding="utf-8")
        self.assertNotIn('[data-theme="dark"]', css)
        self.assertNotIn('id="theme"', guide)
        report = json.loads((output / "validation-report.json").read_text(encoding="utf-8"))
        self.assertEqual({row["theme"] for row in report["pairings"]}, {"light"})

    def test_enforced_failures_block_final_but_allow_labeled_draft(self):
        data = copy.deepcopy(self.example)
        data["enforce_wcag_aa"] = True
        data["themes"]["light"]["text"] = data["themes"]["light"]["bg"]
        result, output = self.build(data, "invalid-final")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(output.exists())
        result, output = self.build(data, "invalid-draft", draft=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads((output / "validation-report.json").read_text(encoding="utf-8"))
        self.assertGreater(report["failed_pairings"], 0)
        self.assertTrue(report["draft"])

    def test_secondary_and_four_fixed_accents_survive_all_exports(self):
        data = copy.deepcopy(self.example)
        supplied = {"secondary": "#325D79", "accent-01": "#C95B44", "accent-02": "#D5A13A",
                    "accent-03": "#657B48", "accent-04": "#8E6C96"}
        data["colors"].update(supplied)
        result, output = self.build(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        exported = json.loads((output / "design-tokens.json").read_text(encoding="utf-8"))
        css = (output / "brand-tokens.css").read_text(encoding="utf-8")
        with (output / "color-reference.csv").open(newline="", encoding="utf-8") as stream:
            csv_colors = {row["role"]: row["hex"] for row in csv.DictReader(stream)}
        self.assertEqual(exported["primary"], self.example["primary"].upper())
        for name, value in supplied.items():
            with self.subTest(color=name):
                self.assertEqual(exported["colors"][name], value)
                self.assertIn(f"--palette-{name}: {value};", css)
                self.assertEqual(csv_colors[f"palette/{name}"], value)
                for filename in HTML_FILES:
                    markup = (output / filename).read_text(encoding="utf-8")
                    self.assertIn(f"--palette-{name}: {value};", markup, filename)
                    if filename != "components.html":
                        document = HTMLDocument(markup)
                        self.assertIn(name, document.ordinary_text, filename)
                        self.assertIn(value, document.ordinary_text, filename)

    def test_authored_html_is_escaped_as_literal_text(self):
        data = copy.deepcopy(self.example)
        payload = ('Literal </style><script data-test-injection="authored">alert("x")</script>'
                   '<img data-test-injection="authored" src="https://example.invalid/image" '
                   'onerror="alert(1)"> & @@CONTENT@@')
        data["brand"] = payload
        data["design_direction"] = payload
        data["guidance"][0]["title"] = payload
        data["guidance"][0]["body"][0] = payload
        data["editorial"]["screen"]["headline"] = payload
        data["editorial"]["print"]["deck"] = payload
        data["chart"]["categories"][0]["label"] = payload
        result, output = self.build(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        exported = json.loads((output / "design-tokens.json").read_text(encoding="utf-8"))
        self.assertEqual(exported["brand"], payload)
        for filename in HTML_FILES:
            with self.subTest(filename=filename):
                markup = (output / filename).read_text(encoding="utf-8")
                document = HTMLDocument(markup)
                self.assertIn(html.escape(payload, quote=True), markup)
                self.assertNotIn(payload, markup)
                self.assertIn(payload, document.ordinary_text)
                self.assertFalse(any("data-test-injection" in attrs
                                     for _, attrs in document.elements))
                expected_scripts = 0 if filename == "brand-print-reference.html" else 1
                self.assertEqual(sum(tag == "script" for tag, _ in document.elements),
                                 expected_scripts)

    def test_actual_local_png_is_embedded_without_its_filesystem_path(self):
        image_bytes = png_bytes()
        logo = self.root / "local-logo.png"
        logo.write_bytes(image_bytes)
        result, output = self.build(self.example, logo=logo)
        self.assertEqual(result.returncode, 0, result.stderr)
        for filename in ("brand-style-guide.html", "brand-print-reference.html"):
            with self.subTest(filename=filename):
                markup = (output / filename).read_text(encoding="utf-8")
                document = HTMLDocument(markup)
                logos = [attrs for tag, attrs in document.elements
                         if tag == "img" and "logo" in attrs.get("class", "").split()]
                self.assertEqual(len(logos), 1)
                prefix, encoded = logos[0]["src"].split(",", 1)
                self.assertEqual(prefix, "data:image/png;base64")
                self.assertEqual(base64.b64decode(encoded, validate=True), image_bytes)
                self.assertNotIn(str(logo), markup)

    def test_non_png_truncated_and_corrupt_logos_are_rejected(self):
        valid = png_bytes()
        malformed = {
            "disguised-svg": b'<svg xmlns="http://www.w3.org/2000/svg"></svg>',
            "truncated-png": valid[:-2],
            "corrupt-crc": valid[:-1] + bytes([valid[-1] ^ 1]),
        }
        for name, data in malformed.items():
            with self.subTest(case=name):
                logo = self.root / f"{name}.png"
                logo.write_bytes(data)
                result, output = self.build(self.example, name=name, logo=logo)
                self.assertEqual(result.returncode, 2)
                self.assertIn("PNG", result.stderr)
                self.assertFalse(output.exists())

    def test_copied_mit_notices_are_present_and_hidden_from_ordinary_text(self):
        result, output = self.build(self.example)
        self.assertEqual(result.returncode, 0, result.stderr)
        license_text = (self.package / "LICENSE").read_text(encoding="utf-8").strip()
        self.assertIn("Copyright (c) 2026 Fluxxe Enterprises LLC", license_text)
        markers = ("Fluxxe Enterprises LLC", "fluxxe.com",
                   "Permission is hereby granted", 'THE SOFTWARE IS PROVIDED "AS IS"')

        def assert_notice(markup, label):
            document = HTMLDocument(markup)
            self.assertTrue(any(license_text in comment for comment in document.comments), label)
            for marker in markers:
                self.assertNotIn(marker, document.ordinary_text, label)
            return document

        guide = None
        for filename in HTML_FILES:
            with self.subTest(filename=filename):
                document = assert_notice((output / filename).read_text(encoding="utf-8"), filename)
                if filename == "brand-style-guide.html":
                    guide = document
        standalone = [block for block in guide.code_blocks
                      if block.lstrip().lower().startswith("<!doctype html>")]
        self.assertEqual(len(standalone), len(self.generator.RECIPES))
        for index, markup in enumerate(standalone):
            assert_notice(markup, f"Standalone recipe {index + 1}")
        css = (output / "components.css").read_text(encoding="utf-8")
        comments = re.findall(r"/\*(.*?)\*/", css, re.S)
        self.assertTrue(any(license_text in comment for comment in comments))
        without_comments = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        for marker in markers:
            self.assertNotIn(marker, without_comments)


def main():
    global SKILL_DIR
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--skill-dir", type=Path, default=DEFAULT_SKILL_DIR)
    options, unittest_args = parser.parse_known_args()
    SKILL_DIR = options.skill_dir
    if "-h" in unittest_args or "--help" in unittest_args:
        print("Skill option: --skill-dir PATH (default: skills/brand-style-guide-generator)\n")
    elif not (SKILL_DIR.expanduser() / "scripts" / "build_guide.py").is_file():
        parser.error(f"--skill-dir does not contain scripts/build_guide.py: {SKILL_DIR}")
    unittest.main(argv=[sys.argv[0], *unittest_args], verbosity=2)


if __name__ == "__main__":
    main()
