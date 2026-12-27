"""Offline regression checks. Run with python3 -B -m unittest discover -s tests."""
import json
import re
import sys
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from diagram import build, STYLES, verify
from check_diagram import check_svg, SVG

DEMO = ROOT / "demo/多端图解"


class DiagramTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((DEMO/"spec.json").read_text(encoding="utf-8"))

    def test_demo_matches_spec(self):
        result = build(self.spec)
        verify(result, DEMO)
        for target in self.spec["targets"]:
            nodes = []
            for name, data in result.items():
                if name.startswith(target+"-"):
                    root = check_svg(data)
                    nodes += [n.get("id") for n in root.findall(SVG+"g") if n.get("id")]
            self.assertEqual(nodes, ["submit","review","resolve","close"])
        for i in (1,2):
            root = check_svg(result[f"social-0{i}.svg"])
            self.assertEqual(len(root.findall(SVG+"g")), 2)
        self.assertIn('data-to="submit"',result["mobile-01.svg"])
        self.assertIn("重提 → 01",result["mobile-01.svg"])

    def test_styles_keep_facts(self):
        expected = None
        for style in STYLES:
            files = build(dict(self.spec, styleId=style, targets=["web"]))
            root = check_svg(files["web-01.svg"])
            actual = [(n.get("id"),n.get("data-source"),n.get("data-to"),n.text)
                      for n in root.iter() if n.get("id") or (n.tag==SVG+"text" and n.text!=style)]
            expected = expected or actual
            self.assertEqual(expected, actual)
            if style!="DG-01":
                self.assertEqual(files["web-01.svg"], (DEMO/(style+".svg")).read_text(encoding="utf-8"))

    def test_bad_spec(self):
        for index,key,value in [(0,"owner",""), (2,"id","review"), (0,"routes",[]),
                                (3,"routes",[{"to":"submit"}]), (0,"source",["missing"]),
                                (1,"body","过长"*300)]:
            bad = deepcopy(self.spec)
            bad["steps"][index][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                build(bad)
        for index,key,value in [(0,"to","close"),(1,"to","missing"),(1,"to","review"),
                                (1,"source",[]),(1,"label","资料齐全")]:
            bad = deepcopy(self.spec)
            bad["steps"][1]["routes"][index][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                build(bad)

    def test_static_subset(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><text id="t">x</text>{}</svg>'
        for bad in ['<script/>','<g onload="x"/>','<use href="#missing"/>','<g id="t"/>',
                    '<image href="https://example.invalid/x.png"/>','<style>@import "file";</style>',
                    '<g style="fill:url(https://example.invalid)"/>','<foreignObject/>',
                    '<text fill="#eeeeee" data-bg="#ffffff">low</text>']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check_svg(svg.format(bad))
        for path in (ROOT/"demo").glob("*/*/figure.svg"):
            check_svg(path.read_text(encoding="utf-8"))

    def test_documented_input(self):
        doc = (ROOT/"references/diagram.md").read_text(encoding="utf-8")
        spec = json.loads(re.search(r"```json\n(.*?)\n```",doc,re.S)[1])
        self.assertIn("mobile-01.svg",build(spec))
        changed = build(self.spec)
        changed["mobile-01.svg"] = changed["mobile-01.svg"].replace('data-to="submit"', 'data-to="close"')
        with self.assertRaises(ValueError):
            verify(changed,DEMO)
