"""Regression checks for the standalone player and published storyboards."""
import hashlib
import json
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from walkthrough import build

DEMO = ROOT / "demo/动态演示"


def load(kind):
    path = DEMO/kind/"spec.json" if kind!="flow" else ROOT/"demo/企业套图/current.json"
    return json.loads(path.read_text(encoding="utf-8"))


class WalkthroughTests(unittest.TestCase):
    def check_demo(self, kind):
        spec = load(kind)
        files = build(spec, DEMO/kind)
        for name, text in files.items():
            self.assertEqual(text, (DEMO/kind/name).read_text(encoding="utf-8"), name)
        self.assertEqual(len(files), 2+len(spec["steps"]))
        return files

    def test_flow_branches(self):
        files = self.check_demo("flow")
        page = ET.fromstring(files["step-02.svg"])
        self.assertEqual(page.find('.//*[@id="route-1"]').get("data-to"), "submit")
        self.assertIn("反馈渠道", files["step-04.svg"])

    def test_invalid_route_and_overflow(self):
        spec = load("flow")
        spec["steps"][1]["routes"][1]["to"] = "other"
        with self.assertRaises(ValueError):
            build(spec)
        spec = load("flow")
        spec["steps"][1]["body"] = "超长文案"*80
        with self.assertRaises(ValueError):
            build(spec)

    def test_inert_text(self):
        spec = load("flow")
        spec["sources"]["S1"] = "</script><script>alert(123)</script>"
        files = build(spec)
        self.assertEqual(files["play.html"].count("</script>"), 1)
        self.assertNotIn("<script>", files["sources.md"])

    @unittest.skipUnless(find_spec("PIL"), "optional Pillow")
    def test_software(self):
        files = self.check_demo("software")
        self.assertIn('id="focus"', files["step-01.svg"])
        self.assertIn('data:image/png;base64,', files["step-02.svg"])
        self.assertIn(hashlib.sha256((DEMO/"software/paper.png").read_bytes()).hexdigest(), files["sources.md"])

    @unittest.skipUnless(find_spec("PIL"), "optional Pillow")
    def test_screen_boundaries(self):
        for patch in ({"box":[-1,3,1,1]}, {"box":[0,0,700,200]},
                      {"screen":"../other.png"}, {"screen":"https://example.org/a.png"}):
            spec = load("software")
            spec["steps"][0].update(patch)
            with self.assertRaises(ValueError):
                build(spec, DEMO/"software")

    def test_layer_motion(self):
        files = self.check_demo("assembly")
        for i in range(1,4):
            frame = ET.fromstring(files[f"step-{i:02}.svg"])
            layers = frame.findall('.//*[@data-layer]')
            self.assertEqual(len(layers), 3)
            for j, layer in enumerate(layers):
                y = float(layer.get("transform").split()[1][:-1])
                self.assertEqual(y==0, j<i)

    def test_reject_unsupported_geometry(self):
        for dims in ([0,1,3], [300,66,2], [1,2], [True,1,2]):
            spec = load("assembly")
            spec["steps"][1]["size"] = dims
            with self.assertRaises(ValueError):
                build(spec)
