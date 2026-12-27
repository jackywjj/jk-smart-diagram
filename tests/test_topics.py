"""Offline regression and arithmetic checks for topic diagrams."""
import json
import re
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from diagram import build
from check_diagram import SVG, check_svg
from topics import rate

DEMO = ROOT / "demo/专题图解"


def spec(kind):
    return json.loads((DEMO/kind/"spec.json").read_text(encoding="utf-8"))


class TopicTests(unittest.TestCase):
    def test_published_sources(self):
        for kind in ("agent","architecture","sequence","tree","timeline","funnel","bar","trend"):
            with self.subTest(kind=kind):
                folder = DEMO/kind
                data = folder/"data.csv"
                files = build(spec(kind), data if data.exists() else None)
                self.assertEqual(set(files), {"web-01.svg","mobile-01.svg","sources.md"})
                for name, text in files.items():
                    self.assertEqual(text, (folder/name).read_text(encoding="utf-8"))
                    if name.endswith(".svg"):
                        root = check_svg(text)
                        for node in root.iter(SVG+"g"):
                            self.assertIn(node.get("data-source"),spec(kind)["sources"])
                            self.assertIn("`"+node.get("id")+"`", files["sources.md"])
                            if node.get("data-to"):
                                self.assertIsNotNone(root.find(f"./*[@id='{node.get('data-to')}']"))

    def test_numeric_geometry(self):
        for kind, values in [("bar",[460,320,210,150]),("funnel",[1200,900,630,504])]:
            output = build(spec(kind), DEMO/kind/"data.csv")
            root = ET.fromstring(output["web-01.svg"])
            for i,value in enumerate(values,1):
                bar = root.find(f".//{SVG}g[@id='row-{i}']/{SVG}rect[@data-value]")
                self.assertAlmostEqual(float(bar.get("width")),1304*value/max(values))
        for pct in ["42.0%","75.0%","70.0%","80.0%"]:
            self.assertIn(pct,output["mobile-01.svg"])
        trend = build(spec("trend"),DEMO/"trend/data.csv")
        self.assertIn("12.5%",trend["web-01.svg"])
        ys = [int(n.get("cy")) for n in ET.fromstring(trend["web-01.svg"]).iter(SVG+"circle")]
        self.assertGreater(ys[2],ys[1])
        self.assertEqual(rate(Decimal("1"),Decimal("16")), "6.3%")
        self.assertEqual(rate(Decimal("0"),Decimal("0")), "无基数")

    def test_validation(self):
        for kind, field, key, value in [
                ("agent","human","source","unknown"),("tree","branches","optional",True),
                ("architecture","branches","name","预约 API"),
                ("sequence","messages","from","未声明"),("sequence","messages","type","n/a"),
                ("timeline","events","date","2026-09-30")]:
            draft = spec(kind)
            obj = draft[field] if field=="human" else draft[field][0]
            obj[key] = value
            with self.subTest(kind=kind),self.assertRaises(ValueError):
                build(draft)
        with self.assertRaises(ValueError):
            build(spec("bar"))
        with self.assertRaises(ValueError):
            build(dict(spec("agent"), targets=["slide"]))

    def test_bad_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)/"test.csv"
            for kind, rows in [("funnel","报名,10\n到课,12"),("funnel","报名,11\n到课,3.5"),
                               ("bar","A,0\nB,0"),("bar","A,12\nB,"),("bar","A,3\nA,2"),
                               ("bar","A,2\nB,-1"),("bar","A,1\nB,NaN"),
                               ("trend","2026-01,1\n2026-03,2")]:
                doc = spec(kind)
                path.write_text(",".join(doc["columns"])+"\n"+rows,encoding="utf-8")
                with self.subTest(rows=rows),self.assertRaises(ValueError):
                    build(doc,path)

    def test_manual(self):
        text = (ROOT/"references/topics.md").read_text(encoding="utf-8")
        doc = json.loads(re.search(r"```json\n(.*?)\n```",text,re.S)[1])
        with TemporaryDirectory() as directory:
            path = Path(directory)/"demo.csv"
            path.write_text(re.search(r"```csv\n(.*?)\n```",text,re.S)[1],encoding="utf-8")
            actual = build(doc,path)["web-01.svg"]
            self.assertIn("60.0%",actual)
            md = path.with_suffix(".md")
            md.write_text("|阶段|人数|\n|---|---|\n|报名|100|\n|到课|80|\n|结课|60|",encoding="utf-8")
            self.assertEqual(build(doc,md)["web-01.svg"],actual)

    def test_excel(self):
        try:
            from openpyxl import Workbook
        except ImportError:
            self.skipTest("optional openpyxl unavailable")
        with TemporaryDirectory() as directory:
            path = Path(directory)/"demo.xlsx"
            book = Workbook()
            doc = dict(spec("bar"),sheet=book.active.title)
            source = DEMO/"bar/data.csv"
            for row in source.read_text(encoding="utf-8").splitlines():
                book.active.append(row.split(","))
            book.active["B2"] = 460
            book.save(path)
            self.assertEqual(build(doc,path)["mobile-01.svg"],build(spec("bar"),source)["mobile-01.svg"])
            book.active["B2"] = "=400+60"
            book.save(path)
            with self.assertRaises(ValueError):
                build(doc,path)
