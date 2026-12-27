"""Offline preflight for static SVG diagrams and optional Chrome proofs."""
import argparse
import math
import re
from pathlib import Path
from xml.etree import ElementTree as ET

SVG = "{http://www.w3.org/2000/svg}"
STATIC = set("svg title desc g defs marker pattern path rect circle ellipse polygon polyline line text tspan image style linearGradient radialGradient stop clipPath mask use symbol".split())
LOCAL = re.compile(r"url\(\s*['\"]?#([\w.:-]+)['\"]?\s*\)", re.I)
PRIVATE = re.compile(r"file:/|/(?:Users|home|private/tmp)/|[A-Za-z]:\\Users\\|BEGIN\s+[A-Z ]*PRIVATE\s+KEY|github[_]pat_|sk-[\w-]{24}", re.I)


def contrast(a, b):
    def luminance(color):
        values = [int(color[i:i+2], 16)/255 for i in (1,3,5)]
        return .05 + sum(w*(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4)
                         for v,w in zip(values, (.2126,.7152,.0722)))
    x,y = luminance(a),luminance(b)
    return max(x/y,y/x)


def check_svg(data, *, editable=True):
    if re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet", data, re.I):
        raise ValueError("请使用无外部声明的静态 SVG")
    root = ET.fromstring(data)
    view = [float(x) for x in root.get("viewBox","").replace(","," ").split()]
    if (root.tag != SVG+"svg" or len(view)!=4 or not all(map(math.isfinite,view)) or min(view[2:])<=0):
        raise ValueError("需要有效 SVG 和 viewBox")
    ids, refs = set(), set()
    for n in root.iter():
        tag = n.tag.removeprefix(SVG)
        if n.tag != SVG+tag or tag not in STATIC:
            raise ValueError(f"只接受静态 SVG，请复核元素 {tag}")
        key = n.get("id")
        if key is not None:
            if not key.strip() or key in ids:
                raise ValueError(f"空白或重复 ID {key}")
            ids.add(key)
        values = [n.text or ""] if tag=="style" else []
        if PRIVATE.search((n.text or "")+(n.tail or "")):
            raise ValueError("可能包含私有路径或凭证，请脱敏")
        for attr,val in n.items():
            name = attr.split("}")[-1].lower()
            if name.startswith("on") or name in ("base", "src"):
                raise ValueError(f"不允许的 SVG 属性 {name}")
            if name == "href":
                if val.startswith("#"):
                    refs.add(val[1:])
                elif tag != "image" or not re.fullmatch(r"data:image/(?:png|jpeg|webp);base64,[a-zA-Z0-9+/=\s]+", val):
                    raise ValueError("禁止外部或非位图资源")
                continue
            values.append(val)
        for value in values:
            if PRIVATE.search(value):
                raise ValueError("可能包含私有路径或凭证，请脱敏")
            refs.update(LOCAL.findall(value))
            if re.search(r"@|/\*|\\|url\s*\(|javascript:|https?:|expression\s*\(|image-set\s*\(", LOCAL.sub("",value), re.I):
                raise ValueError("请移除外部引用或复杂样式")
        if tag=="text" and "data-bg" in n.attrib:
            colors = n.get("fill",""), n.get("data-bg")
            if not all(re.fullmatch("#[0-9a-fA-F]{6}", c) for c in colors) or contrast(*colors)<4.5:
                raise ValueError("文字对比度不足或色值无效")
    if refs-ids:
        raise ValueError(f"找不到 SVG 引用 {sorted(refs-ids)}")
    if editable and not any("".join(t.itertext()).strip() for t in root.iter(SVG+"text")):
        raise ValueError("缺少可编辑文字层")
    return root


# Use an isolated document and no network even for locally generated previews.
MEASURE = """() => {
 const root = document.querySelector("svg"), page = root.getBoundingClientRect();
 const boxes = [...root.querySelectorAll("text")].filter(t=>t.getClientRects().length).map(t => {
   const b = t.getBoundingClientRect();
   return {el:t, x:b.x, y:b.y, r:b.right, b:b.bottom, text:t.textContent,
           size:parseFloat(getComputedStyle(t).fontSize)*Math.hypot(t.getScreenCTM().c,t.getScreenCTM().d)};
 });
 const errors = [];
 if (!boxes.length || !page.width) throw Error("未找到可见文字或画布");
 // Sample only explicit connectors. Decorative paths, borders and hatching are not routes.
 for (const edge of root.querySelectorAll("[data-to] path,[marker-end],[marker-start]")) {
   if (!edge.getTotalLength || edge.closest("defs")) continue;
   const matrix = edge.getScreenCTM(), len = edge.getTotalLength();
   const count = Math.min(4096,Math.max(1,Math.ceil(len*Math.hypot(matrix.a,matrix.b)/3)));
   for(let k=0;k<=count;k++) {
     const pt = edge.getPointAtLength(len*k/count).matrixTransform(matrix);
     const hit = boxes.find(t=>pt.x>t.x && pt.x<t.r && pt.y>t.y+t.size*.15 && pt.y<t.b-t.size*.15);
     if (hit) { errors.push("连线穿过文字 " + hit.text); break; }
   }
 }
 for (const img of root.querySelectorAll("image")) {
   const r=img.getBoundingClientRect();
   const hit=boxes.find(t=>r.left<t.r && r.right>t.x && r.top<t.b && r.bottom>t.y &&
       (t.el.compareDocumentPosition(img)&Node.DOCUMENT_POSITION_FOLLOWING));
   if(hit) errors.push("后置素材可能遮挡文字 " + hit.text);
 }
 boxes.forEach((a,i) => {
   if (a.x < -.5 || a.y < -.5 || a.r > page.width+.5 || a.b > page.height+.5)
     errors.push("文字越界 " + a.text);
   for (const b of boxes.slice(0,i))
     if (Math.min(a.r,b.r)-Math.max(a.x,b.x)>1 &&
         Math.min(a.b,b.b)-Math.max(a.y,b.y)>Math.min(a.size,b.size)*.16)
       errors.push("文字框重叠 " + a.text + " / " + b.text);
 });
 return {errors, width:page.width, min:Math.min(...boxes.map(t=>t.size))};
}"""


def proof(files, display_width=None, export=True):
    from playwright.sync_api import sync_playwright, Error
    results = {}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(offline=True)
            for name, data in files.items():
                if not name.endswith(".svg"):
                    continue
                root = check_svg(data)
                w,h = map(float, root.get("viewBox").replace(","," ").split()[2:])
                width,height = [int(v) if v and v.isdigit() else round(fallback)
                                for v,fallback in zip([root.get("width"),root.get("height")],(w,h))]
                if min(width,height)<1 or max(width,height)>16000 or width*height>40000000:
                    raise ValueError(f"{name} 请分段渲染")
                page.set_viewport_size({"width":width, "height":height})
                # Parse as XML, not as markup inside the host HTML.
                page.set_content("""<!doctype html><meta charset="utf-8">
                    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
                    <style>body{margin:0}svg{display:block;width:100%;height:auto}</style><body></body>""")
                page.evaluate("""data => document.body.replaceChildren(document.importNode(
                    new DOMParser().parseFromString(data,"image/svg+xml").documentElement,true))""", data)
                page.evaluate("document.fonts.ready")
                page.evaluate("s => {document.title=s}", root.findtext(SVG+"title") or "Diagram")
                info = page.evaluate(MEASURE)
                if info["errors"]:
                    raise ValueError(name+" / "+"，".join(info["errors"][:3]))
                target = name.split("-")[0]
                screen = display_width or (390 if target in ("mobile","social","wechat") else width)
                minimum = info["min"]*screen/info["width"]
                if minimum < 12:
                    raise ValueError(f"{name} 在 {screen}px 宽下最小字号仅 {minimum:.1f}px")
                print(f"{name} · {screen}px 下最小 {minimum:.1f}px · 未检出文字越界或重叠")
                if export:
                    results[name[:-4]+".png"] = page.locator("svg").screenshot()
                    if target in ("A4","A3"):
                        page.add_style_tag(content=f"@page{{size:{target};margin:0}} @media print{{svg{{width:100%;height:99.8vh}}}}")
                        results[name[:-4]+".pdf"] = page.pdf(prefer_css_page_size=True,print_background=True)
            browser.close()
    except Error as error:
        raise RuntimeError("本机 Chrome 渲染失败，请检查浏览器和执行权限") from error
    return results


def check_export(path):
    if path.suffix.lower()==".png":
        from PIL import Image
        with Image.open(path, formats=("PNG",)) as image:
            image.load()
            if PRIVATE.search(str(image.info)) or image.getexif():
                raise ValueError("请检查图片元数据")
            print(path, image.size, "px", image.info.get("dpi", "未声明 dpi"))
    else:
        import fitz
        with fitz.open(path) as doc:
            if not doc.is_pdf or doc.needs_pass or not len(doc) or PRIVATE.search(str(doc.metadata)):
                raise ValueError("请检查 PDF 格式、权限或元数据")
            for page in doc:
                w,h = (round(x*25.4/72,1) for x in (page.rect.width,page.rect.height))
                if PRIVATE.search(page.get_text()):
                    raise ValueError("PDF 可能包含本机路径或凭证")
                page.get_pixmap(dpi=72)
                print(path, page.number+1, w, h, "mm · 可渲染")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--proof", action="store_true")
    parser.add_argument("--width", type=int, help="目标显示宽度，同时启用 Chrome 实测")
    args = parser.parse_args()
    failed = False
    for path in args.files:
        try:
            if path.suffix.lower() in (".png", ".pdf"):
                if args.proof or args.width is not None:
                    raise ValueError("版面实测仅适用于 SVG")
                check_export(path)
                continue
            if path.suffix.lower() != ".svg":
                raise ValueError("请指定 SVG、PNG 或 PDF")
            data = path.read_text(encoding="utf-8")
            root = check_svg(data)
            if args.proof or args.width is not None:
                if args.width is not None and args.width < 1:
                    raise ValueError("宽度必须为正整数")
                proof({path.name:data}, args.width, export=False)
            print(path, "静态检查通过", "· 未声明背景，需目测对比度" if root.find(".//"+SVG+"text[@data-bg]") is None else "")
        except (OSError, ValueError, ImportError, RuntimeError, ET.ParseError) as error:
            print(path, error)
            failed = True
    raise SystemExit(int(failed))


if __name__ == "__main__":
    main()
