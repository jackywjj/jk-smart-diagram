"""Build self-contained, editable process sheets from one versioned JSON spec."""
import argparse
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from check_diagram import SVG, check_svg, proof

# name, paper, card, ink, accent, exception
STYLES = {
    "DG-01": ("极简商务", "#EDF4F3", "#FFFFFF", "#132F39", "#00675C", "#993F1A"),
    "DG-02": ("咨询报告", "#F8F6F0", "#FFFFFF", "#182D47", "#234D84", "#893820"),
    "DG-03": ("科技蓝图", "#E7F2FF", "#FFFFFF", "#102F58", "#104EAC", "#953820"),
    "DG-04": ("工程制图", "#F4F5F5", "#FFFFFF", "#222E36", "#2D5360", "#922F12"),
    "DG-05": ("黑白技术手册", "#FFFFFF", "#FFFFFF", "#111111", "#181818", "#111111"),
    "DG-06": ("彩色模块化", "#F2EEFF", "#FFFFFF", "#25254E", "#5334AF", "#9A2851"),
    "DG-07": ("手绘白板", "#FFFBED", "#FFFFFF", "#29333A", "#1457A0", "#A23030"),
    "DG-08": ("等距三维", "#DEF3F0", "#FFFFFF", "#103442", "#07546A", "#943A23"),
    "DG-09": ("杂志信息图", "#FBEDE4", "#FFFBF6", "#34201C", "#9E2918", "#703146"),
    "DG-10": ("深色科技", "#0A1527", "#13253E", "#F2F7FF", "#66E6E0", "#FFBB87"),
    "DG-11": ("日式说明书", "#F9F6ED", "#FFFFFF", "#292923", "#365842", "#983D23"),
    "DG-12": ("像素图解", "#F2F2FF", "#FFFFFF", "#222345", "#4834A5", "#9C3050"),
}
# viewBox width, height (0 = content), body size
TARGETS = {"mobile": (1080, 1920, 44), "social": (1080, 1440, 44),
           "wechat": (1080, 0, 46), "A4": (1260, 1782, 41), "A3": (1782, 2520, 58),
           "slide": (1920, 1080, 32), "web": (1440, 0, 24),
           "2k": (1920, 1080, 32), "4k": (1920, 1080, 32)}
WIDE = {"web", "slide", "2k", "4k"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def fields(obj, names):
    require(isinstance(obj, dict), "需要 JSON 对象")
    for key in names.split():
        val = obj.get(key)
        require(isinstance(val, str) and val.strip() and val.isprintable(), f"缺失或非法字段 {key}")


def validate_header(spec):
    fields(spec, "title audience document version review styleId")
    require(type(spec.get("schema")) is int and spec["schema"] == 1, "需要 schema 1")
    if "paletteId" in spec:
        fields(spec, "paletteId")
    require(spec["styleId"] in STYLES and spec.get("paletteId", spec["styleId"]) in STYLES, "未知 DG 编号")
    targets = spec.get("targets")
    require(isinstance(targets, list) and targets and all(isinstance(t, str) and t in TARGETS for t in targets)
            and len(targets) == len(set(targets)), "目标缺失、重复或不支持")
    sources = spec.get("sources")
    require(isinstance(sources, dict) and sources, "缺少来源表")
    for name, loc in sources.items():
        require(re.fullmatch(r"[A-Za-z][\w.-]*", name) and isinstance(loc, str)
                and loc.strip() and loc.isprintable(), "无效的来源 ID 或位置")


def validate(spec):
    validate_header(spec)
    sources = spec["sources"]
    steps = spec.get("steps")
    require(isinstance(steps, list) and 1 <= len(steps) <= 99, "请提供 1–99 个步骤")
    ids = []
    for step in steps:
        fields(step, "id title body owner")
        key = step["id"]
        require(re.fullmatch(r"[A-Za-z][\w.-]*", key) and not key.startswith("edge-") and key not in ids, f"步骤 ID 重复或非法 {key}")
        ids.append(key)
    for i, step in enumerate(steps):
        routes = step.get("routes")
        key = ids[i]
        require(isinstance(routes, list) and bool(routes) == (i+1 < len(ids)), f"{key} 出口缺失或终点未关闭")
        labels = set()
        for route in routes:
            fields(route, "to label")
            require(route["to"] in ids and route["to"] != key and route["label"] not in labels,
                    f"{key} 分支悬空、自环或条件重名")
            labels.add(route["label"])
        if routes:
            require(routes[0]["to"] == ids[i+1], f"{key} 主路径断开，请按主流程排序")
        for obj in [step, *routes]:
            refs = obj.get("source")
            require(isinstance(refs, list) and refs and all(isinstance(s, str) and s in sources for s in refs),
                    f"{key} 来源缺失或无效")
    return ids


def wrap(text, width, size):
    # Reserve one em per glyph. Balance short tails and keep the route arrow with its number.
    limit = max(1, int(width/size))
    lines = []
    while len(text) > limit:
        count = (len(text)+limit-1)//limit
        split = (len(text)+count-1)//count
        for k in range(split, max(0,split-4), -1):
            if text[k-1] in "，。、；" and len(text)-k <= (count-1)*limit:
                split = k
                break
        while split < limit and text[split] in "，。！？、；：）」】,.!?":
            split += 1
        if text[split] in "，。！？、；：）」】,.!?" and split>1:
            split -= 1
        arrow = text.rfind(" → ")
        if 0 < arrow < split:
            split = arrow
        lines.append(text[:split].rstrip())
        text = text[split:].lstrip()
    return lines + [text]


def paginate(spec, target):
    w, h, fs = TARGETS[target]
    wide = target in WIDE
    pad = round(w * .056)
    gap = round(fs*1.45 if wide else fs*.65)
    head = round(fs*(7.5 if wide else 5.4))
    foot = round(fs*(3.5 if wide else 2.7))
    if target in ("A3","A4"):
        head += 60
        foot += 42
    cols = min(len(spec["steps"]), 4) if wide else 1
    cw = (w-2*pad-(cols-1)*gap)//cols
    ids = [s["id"] for s in spec["steps"]]
    pages, page, used = [], [], 0
    for i, s in enumerate(spec["steps"]):
        left = round(fs*(.72 if wide else 2.6))
        tw = cw-left-round(.65*fs)
        rows = []
        def paragraph(value, size, color, route=None):
            for line in wrap(value, tw, size):
                rows.append((line, size, color, route))
        if wide:
            paragraph(s["owner"], fs, "accent")
            paragraph(s["title"], round(fs*1.35), "ink")
        else:
            paragraph(s["title"]+" · "+s["owner"], round(fs*1.09), "accent")
        paragraph(s["body"], fs, "ink")
        for j, r in enumerate(s["routes"]):
            paragraph(f'{r["label"]} → {ids.index(r["to"])+1:02}', fs, "exception" if j else "accent", j)
        height = round(fs*(4.1 if wide else 1.1) + sum(size*1.38 for _, size, *_ in rows))
        if h:
            require(height <= h-head-foot, f'{s["id"]} 单步过长，请拆分或用长图')
        if (wide and len(page) == cols) or (not wide and h and used+height > h-head-foot):
            pages.append(page)
            page, used = [], 0
        page.append((i, rows, height, left))
        used += height+gap
    pages.append(page)
    # Avoid leaving a lone closing step on its own page when both pages can fit two.
    if len(pages)>1 and len(pages[-1])==1 and len(pages[-2])>2:
        if wide or sum(item[2] for item in (pages[-1][0], pages[-2][-1]))+gap <= h-head-foot:
            pages[-1].insert(0, pages[-2].pop())
    return pages, (w, h, fs, pad, gap, head, foot, cw)


def sheet(spec, target, page, dims, number, total):
    w, h, fs, pad, gap, head, foot, cw = dims
    wide = target in WIDE
    used = max(item[2] for item in page) if wide else sum(item[2] for item in page)+gap*(len(page)-1)
    h = h or head+used+foot
    spare = h-head-foot-used
    scale = {"2k": 4/3, "4k": 2}.get(target, 1)
    style = spec["styleId"]
    palette = spec.get("paletteId", style)
    _, bg, card, ink, accent, exc = STYLES[palette]
    colors = dict(ink=ink, accent=accent, exception=exc)
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(round(w*scale)),
                      height=str(round(h*scale)), viewBox=f"0 0 {w} {h}", role="img")
    ET.SubElement(root, "title").text = spec["title"]
    ET.SubElement(root, "desc").text = spec["audience"]+" · "+spec["review"]
    def rect(g, x, y, width, height, fill, radius=0, stroke="none", line=0):
        return ET.SubElement(g, "rect", {"x":str(round(x)), "y":str(round(y)), "width":str(round(width)),
            "height":str(round(height)), "fill":fill, "rx":str(round(radius)), "stroke":stroke,
            "stroke-width":str(line)})
    def text(g, x, y, value, size, color, back=bg, bold=True, anchor="start"):
        font = {"DG-07":"Kaiti SC, KaiTi", "DG-09":"Songti SC, SimSun", "DG-12":"Menlo, monospace"}.get(style, "Arial")
        ET.SubElement(g, "text", {"x":str(round(x)), "y":str(round(y)), "fill":color,
            "font-size":str(round(size)), "font-weight":"700" if bold else "400", "text-anchor":anchor,
            "font-family":font+", Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif",
            "data-bg":back}).text = value
    rect(root, 0, 0, w, h, bg)
    if style in ("DG-03", "DG-04", "DG-10"):
        grid = ET.SubElement(root, "g", stroke=accent, opacity=".09")
        for x in range(0, w, fs):
            ET.SubElement(grid, "path", d=f"M{x} 0v{h}")
        for y in range(0, h, fs):
            ET.SubElement(grid, "path", d=f"M0 {y}h{w}")
    if style in ("DG-02", "DG-09", "DG-11"):
        rect(root, pad, head-fs*.6, w-2*pad, fs*.09, ink)
    title_size = round(fs*(2.15 if wide else 1.46))
    meta = spec["document"]+" / v"+spec["version"]
    for value, size, limit in [(meta, fs*.9, w-2*pad-5*fs), (spec["title"], title_size, w-2*pad),
                               (spec["review"], fs*.85, w-2*pad-5*fs)]:
        require(len(wrap(value, limit, size)) == 1, f"{target} 页眉或页脚太长，请精简 {value}")
    top = head*.26 if target not in ("A3","A4") else 65+fs*.85
    rect(root, pad, top-fs*.71, fs*.25, fs*.8, accent)
    text(root, pad+fs*.6, top, meta, fs*.9, accent)
    text(root, w-pad, top, f"{number:02} / {total:02}", fs*.85, ink, anchor="end")
    text(root, pad, head*.76, spec["title"], title_size, ink)
    bottom = h-foot*.40 if target not in ("A3","A4") else h-78
    text(root, pad, bottom, spec["review"], fs*.85, ink)
    text(root, w-pad, bottom, style, fs*.8, accent, anchor="end")
    # A small flow motif in the unused part of a wide title band.
    if wide and len(spec["title"])*title_size < w-2*pad-10*fs and len(spec["steps"]) == 4:
        for k in range(4):
            mx = w-pad-(7.1-2*k)*fs
            my = head*.65
            rect(root, mx, my, fs, fs, accent if k<3 else exc, fs*(.5 if style in ("DG-01","DG-06","DG-07","DG-11") else 0))
            if k<3:
                rect(root, mx+fs, my+.44*fs, fs, fs*.12, accent)
    y = head
    for col, (i, rows, height, left) in enumerate(page):
        s = spec["steps"][i]
        x = pad+col*(cw+gap) if wide else pad
        extra = 0 if wide else min(spare//len(page), 4*fs)
        height = h-head-foot if wide else height+extra
        group = ET.SubElement(root, "g", id=s["id"], attrib={"data-source":" ".join(s["source"])})
        radius = fs*{"DG-01":.45, "DG-06":.86, "DG-07":.55, "DG-10":.35, "DG-11":.32}.get(style, 0)
        if style in ("DG-08", "DG-12"):
            shift = round(.24*fs)
            rect(group, x+shift, y+shift, cw, height, accent)
            if style == "DG-08":
                ET.SubElement(group, "path", d=f"M{x+cw} {y}l{shift} {shift}v{height}H{x+shift}l-{shift} -{shift}Z", fill=accent)
        line = 3 if style in ("DG-05", "DG-07", "DG-11", "DG-12") else 1
        border = ink if line == 3 else accent
        frame = rect(group, x, y, cw, height, card, radius, border, line)
        if style == "DG-07":
            frame.set("transform", f"rotate({.32 if i%2 else -.32} {x+cw/2} {y+height/2})")
        if style in ("DG-02", "DG-03", "DG-06", "DG-09", "DG-10"):
            rect(group, x+radius, y, cw-2*radius, fs*(.21 if style=="DG-02" else .11), accent)
        if style == "DG-04":
            rect(group, x+6, y+6, cw-12, height-12, "none", 0, accent, 1)
        mark = exc if style == "DG-06" and i%2 else accent
        nx, ny = x+.48*fs, y+.50*fs+extra*.48
        if style in ("DG-02", "DG-09"):
            text(group, nx, ny+fs*1.3, f"{i+1:02}", fs*1.34, accent, card)
        else:
            rect(group, nx, ny, fs*1.7, fs*1.58, mark, fs*(.8 if radius else 0))
            text(group, nx+.85*fs, ny+fs*1.14, f"{i+1:02}", fs, card, mark, anchor="middle")
        if wide and style in ("DG-03", "DG-10", "DG-12"):
            for k in range(3):
                rect(group, x+cw-(.65+.34*k)*fs, y+.55*fs, .22*fs, .22*fs, accent)
        baseline = y+extra*.48+fs*(2.65 if wide else .4)
        edges = {}
        for value, size, color, j in rows:
            parent = group
            if j is not None:
                route = s["routes"][j]
                if j not in edges:
                    edges[j] = ET.SubElement(group, "g", {"id":f'edge-{s["id"]}-{j}',
                        "data-to":route["to"], "data-source":" ".join(route["source"])})
                parent = edges[j]
            baseline += size*1.38
            text(parent, x+left, baseline-.26*size, value, size, colors[color], card, color != "ink" or size > fs)
        if col+1 < len(page):
            # Leave the return route on the card, with its explicit destination.
            ax, ay = (x+cw+gap/2, y+height/2) if wide else (x+fs*1.3, y+height+gap/2)
            length = gap*.30
            ET.SubElement(edges[0], "path", d=f"M{-length} 0H{length} M0 {-length*.76}L{length} 0L0 {length*.76}",
                          transform=f"translate({ax} {ay}) rotate({0 if wide else 90})",
                          stroke=accent, fill="none", attrib={"stroke-width":str(round(fs*.09))})
        y += 0 if wide else height+gap
    ET.indent(root)
    return ET.tostring(root, encoding="unicode")+"\n"


def build(spec, data=None):
    if isinstance(spec, dict) and "kind" in spec:
        from topics import render
        validate_header(spec)
        fields(spec, "kind subtitle")
        palette = spec.get("paletteId", spec["styleId"])
        files = render(spec, STYLES[palette][1:], data)
        for name, svg in files.items():
            if name.endswith(".svg"):
                check_svg(svg)
        return files
    require(data is None, "只有商业数据图接受 --data")
    ids = validate(spec)
    files = {}
    palette = spec.get("paletteId", spec["styleId"])
    notes = [f'# {spec["title"]} · {spec["document"]} v{spec["version"]}', "",
             spec["audience"]+" · "+spec["review"], "",
             f'画风 {spec["styleId"]} / 配色 {palette} · '+ " ".join(STYLES[palette][1:]), "",
             "## 来源", ""]
    notes.extend(f"- {k} · {v}" for k,v in spec["sources"].items())
    for target in spec["targets"]:
        pages, dims = paginate(spec, target)
        for n, page in enumerate(pages, 1):
            name = f"{target}-{n:02}.svg"
            svg = sheet(spec, target, page, dims, n, len(pages))
            check_svg(svg)
            files[name] = svg
            notes.extend(["", "## "+name, ""])
            for i, *_ in page:
                s = spec["steps"][i]
                notes.append(f'- {i+1:02} `{ids[i]}` {s["owner"]} · {s["title"]} / '+", ".join(s["source"]))
                for j,r in enumerate(s["routes"]):
                    notes.append(f'- `edge-{ids[i]}-{j}` {r["label"]} → {r["to"]} / '+", ".join(r["source"]))
    files["sources.md"] = "\n".join(notes)+"\n"
    return files


def verify(files, directory):
    """Allow geometric edits while checking all visible statements, IDs and routes."""
    def content(data):
        root = check_svg(data)
        return [(n.tag, n.get("id"), n.get("data-source"), n.get("data-to"),
                 "".join(n.itertext()) if n.tag == SVG+"text" else "")
                for n in root.iter() if n.tag == SVG+"text" or n.get("id")]
    for name, expected in files.items():
        actual = (directory/name).read_text(encoding="utf-8")
        if name.endswith(".svg"):
            require(content(actual)==content(expected), f"{name} 文字、节点、来源或分支与规格不一致")
        else:
            require(actual==expected, f"{name} 来源索引与规格不一致")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    dest = parser.add_mutually_exclusive_group(required=True)
    dest.add_argument("--output", type=Path)
    dest.add_argument("--check", type=Path, help="对照规格检查已生成目录中的 SVG 和来源索引")
    parser.add_argument("--data", type=Path, help="商业数据图使用的本地 CSV、Markdown 表格或 XLSX")
    parser.add_argument("--proof", action="store_true", help="用本机 Chrome 检查并导出 PNG 与纸张 PDF")
    args = parser.parse_args()
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        files = build(spec, args.data)
        if args.check:
            if "kind" in spec:
                # Bar lengths, line positions and arrow directions encode facts too.
                for name, expected in files.items():
                    require((args.check/name).read_text(encoding="utf-8") == expected,
                            f"{name} 与专题规格或数据不一致，请复核")
            else:
                verify(files, args.check)
            if args.proof:
                proof({k:(args.check/k).read_text(encoding="utf-8") for k in files}, export=False)
            print("已核对规格、文字、节点、分支和来源索引。")
            return
        if args.proof:
            files.update(proof(files))
        args.output.mkdir(parents=True, exist_ok=False)
        for name, data in files.items():
            with (args.output/name).open("xb") as f:
                f.write(data.encode() if isinstance(data, str) else data)
        print(f"已导出 {len(files)} 个文件。请按来源逐项复核，实物与业务验收另行完成。")
    except (ValueError, OSError, RuntimeError, ImportError, ET.ParseError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
