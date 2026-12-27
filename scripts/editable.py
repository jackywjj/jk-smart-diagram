"""Render the same positioned shapes to SVG, diagrams.net XML and PowerPoint."""
from base64 import b64encode
from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def read_logo(path):
    from PIL import Image
    with Image.open(path) as im:
        if im.format != "PNG" or im.width*im.height > 16000000 or im.is_animated:
            raise ValueError("请提供已获授权的静态 PNG 标志，最多 1600 万像素")
        logo = im.convert("RGBA")
        logo.thumbnail((168, 168))
        canvas = Image.new("RGBA", (168, 168))
        canvas.paste(logo, ((168-logo.width)//2, (168-logo.height)//2))
        buf = BytesIO()
        canvas.save(buf, "PNG")
        return buf.getvalue()


def xml(root):
    ET.indent(root)
    return ET.tostring(root, encoding="unicode")+"\n"


def bounds(node):
    return {k: str(node[k]) for k in ("x", "y", "w", "h")}


def endpoints(page, edge):
    a, b = (page["nodes"][edge[k]] for k in ("src", "dst"))
    return a["x"]+a["w"], a["y"]+a["h"]//2, b["x"], b["y"]+b["h"]//2


def svg(page, brand, logo):
    w, h = page["width"], page["height"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                      viewBox=f"0 0 {w} {h}")
    ET.SubElement(root, "title").text = page["title"]
    ET.SubElement(root, "rect", width=str(w), height=str(h), fill="#FFFFFF")
    marker = ET.SubElement(ET.SubElement(root, "defs"), "marker", id="tip", markerUnits="userSpaceOnUse",
                           orient="auto", refX="11", refY="6", markerWidth="12", markerHeight="12")
    ET.SubElement(marker, "path", d="M0 0L12 6L0 12Z", fill=brand["color"])
    for key, node in page["nodes"].items():
        n = ET.SubElement(root, "g", id=key, attrib={"data-source": " ".join(node["refs"])})
        x, y, width, height = bounds(node).values()
        ET.SubElement(n, "rect", x=x, y=y, width=width, height=height, fill=node["bg"])
        size = node["size"]
        x = node["x"]+(12 if node["left"] else node["w"]/2)
        y = node["y"]+node["h"]/2+size*.35-size*.75*(len(node["lines"])-1)
        for i, line in enumerate(node["lines"]):
            if line:
                ET.SubElement(n, "text", x=str(x), y=f"{y+i*size*1.5:.2f}", fill=node["ink"], attrib={
                    "font-family": brand["font"]+", sans-serif", "font-size": str(size),
                    "font-weight": "700" if node["bold"] else "400", "data-bg": node["bg"],
                    "text-anchor": "start" if node["left"] else "middle"}).text = line
    for key, edge in page["edges"].items():
        x, y, u, v = endpoints(page, edge)
        group = ET.SubElement(root, "g", id=key, attrib={"data-to": edge["dst"], "data-source": " ".join(edge["refs"])})
        ET.SubElement(group, "title").text = edge["label"]
        ET.SubElement(group, "path", d=f"M{x} {y}L{u} {v}", stroke=brand["color"],
                      attrib={"stroke-width": "3", "marker-end": "url(#tip)"})
    if logo:
        ET.SubElement(root, "image", x="40", y="13", width="42", height="42",
                      href="data:image/png;base64,"+b64encode(logo).decode())
    return xml(root)


def drawio(pages, brand, logo):
    doc = ET.Element("mxfile", compressed="false")
    for name, page in pages.items():
        sheet = ET.SubElement(doc, "diagram", id=name, name=name+" · "+page["title"])
        model = ET.SubElement(sheet, "mxGraphModel", page="1", pageScale="1", grid="0",
                              pageWidth=str(page["width"]), pageHeight=str(page["height"]))
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")
        for key, node in page["nodes"].items():
            align = "align=left;spacingLeft=10;" if node["left"] else "align=center;"
            style = (f'rounded=0;html=0;strokeColor=none;fillColor={node["bg"]};fontColor={node["ink"]};'
                     f'fontSize={node["size"]};fontFamily={brand["font"]};fontStyle={int(node["bold"])};'+align)
            cell = ET.SubElement(root, "mxCell", parent="1", vertex="1", id=key, style=style,
                                 value="\n".join(node["lines"]))
            x, y, w, h = bounds(node).values()
            ET.SubElement(cell, "mxGeometry", x=x, y=y, width=w, height=h, attrib={"as": "geometry"})
        for key, edge in page["edges"].items():
            cell = ET.SubElement(root, "mxCell", parent="1", edge="1", id=key, source=edge["src"],
                                 target=edge["dst"], style="exitX=1;exitY=0.5;entryX=0;entryY=0.5;"
                                 "endArrow=block;endFill=1;strokeWidth=3;strokeColor="+brand["color"]+";")
            ET.SubElement(cell, "mxGeometry", relative="1", attrib={"as": "geometry"})
        if logo:
            cell = ET.SubElement(root, "mxCell", id="logo", vertex="1", parent="1",
                                 style="shape=image;image=data:image/png,"+b64encode(logo).decode()+";")
            ET.SubElement(cell, "mxGeometry", x="40", y="13", width="42", height="42", attrib={"as":"geometry"})
    return xml(doc)


def powerpoint(pages, brand, logo):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.util import Pt

    def rgb(color):
        return RGBColor.from_string(color[1:])

    def unit(px):
        return Pt(px*.75)

    deck = Presentation()
    deck.slide_width, deck.slide_height = unit(1280), unit(720)
    deck.part._element.sldSz.set("type", "screen16x9")
    for part in (deck.part.package, deck.part):
        for rid, rel in list(part._rels.items()):
            if rel.reltype.endswith(("/thumbnail", "/printerSettings")):
                part.drop_rel(rid)
    for name, page in pages.items():
        if page["height"] > page["width"]:
            continue  # PowerPoint has a single paper size per deck.
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.name = name
        shapes = {}
        for key, node in page["nodes"].items():
            rect = [unit(node[k]) for k in ("x", "y", "w", "h")]
            shape = shapes[key] = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *rect)
            shape.name = key
            # Remove the preset style's theme shadow even in non-Office readers.
            style = shape._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
            if style is not None:
                shape._element.remove(style)
            shape.fill.solid()
            shape.fill.fore_color.rgb = rgb(node["bg"])
            shape.line.fill.background()
            frame = shape.text_frame
            frame.margin_top = frame.margin_bottom = 0
            frame.margin_left = frame.margin_right = unit(12)
            frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            frame.word_wrap = False
            frame.auto_size = MSO_AUTO_SIZE.NONE
            for i, line in enumerate(node["lines"]):
                para = frame.add_paragraph() if i else frame.paragraphs[0]
                para.alignment = PP_ALIGN.LEFT if node["left"] else PP_ALIGN.CENTER
                para.space_before = para.space_after = 0
                para.line_spacing = unit(node["size"]*1.5)
                run = para.add_run()
                run.text = line
                font = run.font
                font.name, font.bold, font.size = brand["font"], node["bold"], unit(node["size"])
                font.color.rgb = rgb(node["ink"])
                east = OxmlElement("a:ea")
                east.set("typeface", brand["font"])
                run._r.get_or_add_rPr().append(east)
        for key, edge in page["edges"].items():
            line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *map(unit, endpoints(page, edge)))
            line.name = key
            line.begin_connect(shapes[edge["src"]], 3)
            line.end_connect(shapes[edge["dst"]], 1)
            line.line.color.rgb = rgb(brand["color"])
            line.line.width = unit(3)
            arrow = OxmlElement("a:tailEnd")
            arrow.set("type", "triangle")
            line._element.spPr.get_or_add_ln().append(arrow)
        if logo:
            slide.shapes.add_picture(BytesIO(logo), unit(40), unit(13), unit(42), unit(42)).name = "logo"
    raw, out = BytesIO(), BytesIO()
    deck.save(raw)
    with ZipFile(raw) as source, ZipFile(out, "w") as target:
        for path in sorted(source.namelist()):
            data = source.read(path)
            # Drop the template's author, timestamps and stale 4:3 / zero-slide metadata.
            if path == "docProps/core.xml":
                data = b'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"/>'
            elif path == "docProps/app.xml":
                data = (f'<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                        f'<Application>python-pptx</Application><PresentationFormat>16:9</PresentationFormat>'
                        f'<Slides>{len(deck.slides)}</Slides></Properties>').encode()
            target.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
    return out.getvalue()
