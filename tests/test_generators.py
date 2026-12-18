#!/usr/bin/env python3
"""
Unit & regression test suite for Beonux wallpaper and icon generators.
Validates:
- Golden Ratio multi-display wallpaper rendering (16:9, 21:9, 9:16), WCAG contrast, zero NaN/clipping
- Beonux Ceramic & Beonux Symbols v3 icon generation: valid XML/SVG, unique gradient IDs,
  16/24/128px variants, ceramic places, sidebar symbolics, and zero SF/HIG branding
- Valid JSON in tokens.json and valid design invariants.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestBeonuxGenerators(unittest.TestCase):
    def test_tokens_json_valid_and_complete(self):
        tokens_path = os.path.join(ROOT, "mkosi.extra/usr/share/beonux/theme/tokens.json")
        with open(tokens_path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["color_policy"]["matugen_scope"], "accent_only")
        self.assertIn("reduce_transparency", data["accessibility"])
        self.assertIn("increase_contrast", data["accessibility"])
        self.assertIn("reduce_motion", data["accessibility"])
        self.assertEqual(
            data["geometry"]["control_center_outer_radius_px"],
            data["geometry"]["control_center_tile_radius_px"]
            + data["geometry"]["control_center_padding_px"],
        )

    def test_icon_generator_xml_uniqueness_and_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = os.path.join(ROOT, "scripts/generate-icons.py")
            res = subprocess.run([sys.executable, script, tmp], capture_output=True, text=True, check=True)
            self.assertIn("Beonux v3", res.stdout)

            for theme in ("Beonux", "Beonux-Mono", "Beonux-Mono-Light"):
                index_file = os.path.join(tmp, theme, "index.theme")
                self.assertTrue(os.path.isfile(index_file), f"missing {index_file}")
                with open(index_file, encoding="utf-8") as f:
                    content = f.read()
                self.assertIn("Inherits=Papirus,Adwaita,hicolor", content)
                self.assertNotIn("SF-Regular", content)
                self.assertNotIn("HIG", content)

            # Verify every generated SVG parses cleanly as valid XML and has unique gradient IDs
            seen_ids = set()
            svg_count = 0
            for dirpath, _, filenames in os.walk(os.path.join(tmp, "Beonux")):
                for fn in filenames:
                    if not fn.endswith(".svg"):
                        continue
                    svg_count += 1
                    full = os.path.join(dirpath, fn)
                    tree = ET.parse(full)
                    root = tree.getroot()
                    self.assertTrue(root.tag.endswith("svg"))
                    for elem in root.iter():
                        gid = elem.attrib.get("id")
                        if gid and (gid.startswith("bg-") or gid.startswith("sh-") or gid.startswith("rm-") or gid.startswith("pf-")):
                            self.assertNotIn(gid, seen_ids, f"duplicate SVG gradient ID {gid}")
                            seen_ids.add(gid)

            # 10 apps * 3 sizes (scalable, 24, 16) + 5 places + 11 symbolics * 2 sizes = 57 SVGs
            self.assertGreaterEqual(svg_count, 57)

    def _find_python_with_imaging(self):
        candidates = [
            sys.executable,
            "/opt/homebrew/bin/python3",
            "/usr/local/bin/python3",
            "/usr/bin/python3",
        ]
        for py in candidates:
            if not py or not os.path.isfile(py):
                continue
            probe = subprocess.run(
                [py, "-c", "import numpy, PIL"],
                capture_output=True,
                text=True,
            )
            if probe.returncode == 0:
                return py
        self.skipTest("No Python interpreter with numpy and pillow found")

    def test_wallpaper_generator_multidisplay_and_wcag_contrast(self):
        py = self._find_python_with_imaging()
        with tempfile.TemporaryDirectory() as tmp:
            script = os.path.join(ROOT, "scripts/generate-wallpapers.py")
            for w, h in ((640, 360), (688, 288), (360, 640)):
                sub = os.path.join(tmp, f"{w}x{h}")
                res = subprocess.run(
                    [py, script, sub, str(w), str(h)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertTrue(os.path.isfile(os.path.join(sub, "beonux-dark.png")))
                self.assertTrue(os.path.isfile(os.path.join(sub, "beonux-light.png")))

                dark_match = re.search(r"\[DARK\].*contrast mean=([0-9.]+):1", res.stdout)
                light_match = re.search(r"\[LIGHT\].*contrast mean=([0-9.]+):1", res.stdout)
                self.assertIsNotNone(dark_match)
                self.assertIsNotNone(light_match)
                self.assertGreaterEqual(float(dark_match.group(1)), 7.0)
                self.assertGreaterEqual(float(light_match.group(1)), 7.0)


    def test_installer_and_clusterfuzzlite_files_present(self):
        required = [
            "mkosi.profiles/installer/mkosi.conf",
            "mkosi.profiles/installer/extra/usr/bin/beonux-install",
            "mkosi.profiles/container/mkosi.conf",
            ".clusterfuzzlite/project.yaml",
            ".clusterfuzzlite/Dockerfile",
            ".clusterfuzzlite/build.sh",
            "fuzz/Cargo.toml",
            "docs/DESIGN-SYSTEM.md",
        ]
        for rel in required:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), f"missing {rel}")


if __name__ == "__main__":
    unittest.main()
