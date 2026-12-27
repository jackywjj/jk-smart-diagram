"""Offline tests for the enterprise demo and editable formats."""
import json
import sys
import unittest
from copy import deepcopy
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from enterprise import build_kit, pages_for, read_logo

DEMO = ROOT / "demo/企业套图"


def load(key):
    return json.loads((DEMO/(key+".json")).read_text(encoding="utf-8"))


class EnterpriseTests(unittest.TestCase):
    def setUp(self):
        self.spec = load("current")
        self.old = load("previous")
        self.brand = load("brand")

    def test_demo_and_impact(self):
        files = build_kit(self.spec, self.brand, self.old)
        for name, text in files.items():
            self.assertEqual(text, (DEMO/name).read_text(encoding="utf-8"), name)
        report = files["changes.md"]
        self.assertEqual(report.count("内容或布局变动"), 4)
        self.assertEqual(report.count("仅关联条款需复核"), 3)
        self.assertEqual(report.count("正文与布局沿用"), 3)
        self.assertIn("action-close", report)
        self.assertNotIn("反馈渠道", files["role-2-1.svg"])
        self.assertIn("反馈渠道", files["role-1-1.svg"])

    def test_no_branch_and_clause_diff(self):
        self.spec["steps"][1]["routes"].pop()
        self.spec["sources"].pop("S4")
        self.spec["sources"]["S5"] = "新关单规则"
        self.spec["steps"][-1]["source"] = ["S5"]
        files = build_kit(self.spec, self.brand, self.old)
        self.assertNotIn("branch-1.svg", files)
        for item in ("S4 · 删除", "S5 · 新增", "branch-1 · 撤下旧页", "退一线"):
            self.assertIn(item, files["changes.md"])

    def test_brand_keeps_geometry(self):
        old = pages_for(self.spec, self.brand)
        new = pages_for(self.spec, load("academy"))
        for name, page in old.items():
            self.assertEqual(page["edges"], new[name]["edges"])
            for key, a in page["nodes"].items():
                b = new[name]["nodes"][key]
                for field in ("x", "y", "w", "h", "refs"):
                    self.assertEqual(a[field], b[field])
                if key not in ("brand", "review"):
                    self.assertEqual(a["lines"], b["lines"])

    def test_block_invalid_input(self):
        for previous in (self.spec, dict(self.old, document="XX")):
            with self.assertRaises(ValueError):
                build_kit(self.spec, self.brand, previous)
        for color in ("#FFFFFF", "url(test)"):
            with self.assertRaises(ValueError):
                build_kit(self.spec, dict(self.brand, color=color))
        for patch in (dict(body="文"*300), dict(source=["unknown"]), dict(routes=[])):
            spec = deepcopy(self.spec)
            spec["steps"][0].update(patch)
            with self.assertRaises(ValueError):
                build_kit(spec, self.brand)

    def test_drawio_edit(self):
        doc = ET.parse(DEMO/"kit.drawio")
        self.assertEqual(len(doc.findall("diagram")), 10)
        for sheet in doc.findall("diagram"):
            cells = sheet.findall(".//mxCell")
            ids = {c.get("id") for c in cells if c.get("vertex")}
            for edge in sheet.findall('.//mxCell[@edge="1"]'):
                self.assertIn(edge.get("source"), ids)
                self.assertIn(edge.get("target"), ids)
        node = doc.find('.//mxCell[@id="action-close"]')
        node.set("value", "修改测试")
        edited = ET.fromstring(ET.tostring(doc.getroot()))
        self.assertEqual(edited.find('.//mxCell[@id="action-close"]').get("value"), "修改测试")

    @unittest.skipUnless(find_spec("PIL"), "optional Pillow")
    def test_logo(self):
        from PIL import Image, PngImagePlugin
        meta = PngImagePlugin.PngInfo()
        meta.add_text("Comment", "private note")
        with NamedTemporaryFile(suffix=".png") as temp:
            Image.new("RGBA", (40, 20), "red").save(temp.name, pnginfo=meta)
            logo = read_logo(temp.name)
        self.assertNotIn(b"private note", logo)
        files = build_kit(self.spec, self.brand, logo=logo)
        self.assertIn("data:image/png;base64,", files["overview.svg"])
        self.assertEqual(files["kit.drawio"].count("shape=image;"), 10)

    def test_native_slides(self):
        with ZipFile(DEMO/"kit.pptx") as z:
            self.assertIsNone(z.testzip())
            self.assertFalse(any(p.startswith("ppt/media/") for p in z.namelist()))
            lines = 0
            for i in range(1, 10):
                xml = ET.fromstring(z.read(f"ppt/slides/slide{i}.xml"))
                ids = {n.get("id") for n in xml.findall(".//{*}sp/{*}nvSpPr/{*}cNvPr")}
                self.assertTrue(ids)
                for edge in xml.findall(".//{*}cxnSp"):
                    lines += 1
                    for end in ("stCxn", "endCxn"):
                        self.assertIn(edge.find(".//{*}"+end).get("id"), ids)
                    self.assertEqual(edge.find(".//{*}tailEnd").get("type"), "triangle")
            self.assertEqual(lines, 10)

    @unittest.skipUnless(find_spec("pptx"), "optional python-pptx")
    def test_pptx_reopen(self):
        from pptx import Presentation
        data = build_kit(self.spec, self.brand, pptx=True)["kit.pptx"]
        self.assertEqual(data, (DEMO/"kit.pptx").read_bytes())
        pres = Presentation(BytesIO(data))
        self.assertEqual(len(pres.slides), 9)
        def action(deck):
            return next(s for s in deck.slides[2].shapes if s.name == "action-close")
        self.assertIn("反馈渠道", action(pres).text)
        action(pres).text = "修改测试"
        buf = BytesIO()
        pres.save(buf)
        self.assertEqual(action(Presentation(buf)).text, "修改测试")
