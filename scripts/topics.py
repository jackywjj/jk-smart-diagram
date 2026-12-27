"""Source-linked topic diagrams. Tables are read only from an explicit CLI path."""
import csv
import hashlib
import io
import re
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

KINDS = {"agent": "AI 工作流", "architecture": "系统架构", "sequence": "调用时序",
         "tree": "知识树", "timeline": "时间轴", "funnel": "转化漏斗",
         "bar": "分类对比", "trend": "月度趋势"}
CHARTS = {"funnel", "bar", "trend"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def string(value, limit=80):
    check(isinstance(value, str) and value.strip() and value.isprintable()
          and len(value) <= limit, f"需要 1–{limit} 个可打印字符，请检查空值或拆分长句")
    return value.strip()


def items(value, low, high):
    check(isinstance(value, list) and low <= len(value) <= high, f"需要 {low}–{high} 项")
    return value


def read_table(path, spec):
    check(path is not None and path.is_file(), "请用 --data 指定原表")
    check(path.stat().st_size <= 5_000_000, "请先提取小于 5 MB 的汇总表")
    data = path.read_bytes()
    ext = path.suffix.lower()
    if ext == ".xlsx":
        from openpyxl import load_workbook
        try:
            with ZipFile(io.BytesIO(data)) as archive:
                check(sum(m.file_size for m in archive.infolist()) <= 25_000_000,
                      "解压内容过大，请另存两列汇总值")
            book = load_workbook(io.BytesIO(data), read_only=True, data_only=False, keep_links=False)
            try:
                sheet = string(spec.get("sheet"), 31)
                check(sheet in book.sheetnames, "请核对工作表名称")
                tab = book[sheet]
                check(tab.max_column == 2 and 3 <= (tab.max_row or 0) <= 13, "请提供独立的两列表格")
                rows = []
                for row in tab.iter_rows():
                    check(all(c.data_type not in ("f", "e") for c in row), "公式或错误单元格需先核对并导出值")
                    rows.append([str(c.value).strip() if c.value is not None else "" for c in row])
            finally:
                book.close()
        except (BadZipFile, KeyError, ET.ParseError) as err:
            raise ValueError("请检查 XLSX 文件") from err
    elif ext == ".csv":
        try:
            rows = [[v.strip() for v in r] for r in csv.reader(io.StringIO(data.decode("utf-8-sig")), strict=True)]
        except csv.Error as err:
            raise ValueError("CSV 格式无效") from err
    elif ext == ".md":
        rows = [[v.strip() for v in line.strip().strip("|").split("|")]
                for line in data.decode("utf-8-sig").strip().splitlines()]
        check(len(rows) >= 4 and len(rows[1]) == 2 and
              all(re.fullmatch(":?-{3,}:?", c) for c in rows[1]), "需要单个 Markdown 两列表格")
        rows.pop(1)
    else:
        raise ValueError("仅支持 .csv、.md 或 .xlsx")
    cols = items(spec.get("columns"), 2, 2)
    check(rows and cols == rows[0] and cols[0] != cols[1] and all(cols), "原表列名或次序与规格不一致")
    kind = spec["kind"]
    points = []
    for i, row in enumerate(items(rows[1:], 2, 6 if kind == "trend" else 12), 2):
        check(len(row) == 2 and re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,2})?", row[1]),
              f"数据行 {i} 需两列、非负数且最多两位小数，缺数不能当零")
        label, value = string(row[0], 7), Decimal(row[1])
        check(label not in {p[0] for p in points}, "分类或期间重复")
        if kind == "funnel":
            check(value == int(value) and (not points or points[-1][1] >= value),
                  "同批漏斗人数须为递减或持平的整数")
        if kind == "trend":
            check(re.fullmatch("[0-9]{4}-[0-9]{2}", label), "月份需 YYYY-MM")
            month = date.fromisoformat(label+"-01")
            serial = month.year*12+month.month
            check(not points or serial == previous+1, "请按连续自然月排列，不跨缺失月份连线")
            previous = serial
        points.append((label, value, i + (ext == ".md")))
    check(max(p[1] for p in points)>0, "全零数据请改用明细表")
    return points, hashlib.sha256(data).hexdigest()


class Canvas:
    def __init__(self, spec, palette, mobile):
        self.spec = spec
        self.mobile = mobile
        self.bg, self.paper, self.ink, self.accent, self.warn = palette
        self.w, self.pad, self.fs = (840, 44, 32) if mobile else (1440, 68, 26)
        self.mid = self.w//2
        self.width = self.w-2*self.pad
        self.root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", role="img", width=str(self.w))
        ET.SubElement(self.root, "title").text = spec["title"]
        ET.SubElement(self.root, "desc").text = spec["audience"]+" · "+spec["subtitle"]
        self.notes = []
        self.back = self.rect(self.root, 0, 0, self.w, 0, self.bg, 0)
        self.rect(self.root, self.pad, 41, 12, 31, self.accent, 2)
        self.text(self.root, self.pad+30, 68, KINDS[spec["kind"]], self.accent, bold=True)
        ident = spec["document"]+" / v"+spec["version"]
        self.text(self.root, self.w-self.pad, 68, string(ident, 15), self.ink, "end")
        self.text(self.root, self.pad, 154, string(spec["title"], 15 if mobile else 21),
                  self.ink, size=48 if mobile else 58, bold=True)
        self.text(self.root, self.pad, 214, string(spec["subtitle"], 23 if mobile else 46), self.accent)
        self.y = 266

    def text(self, g, x, y, value, color, anchor="start", size=None, bold=False, bg=None):
        ET.SubElement(g, "text", {"x":str(round(x)), "y":str(round(y)), "text-anchor":anchor,
            "font-size":str(size or self.fs), "font-weight":"700" if bold else "500",
            "font-family":"Arial, Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif",
            "fill":color, "data-bg":bg or self.bg}).text = value

    def rect(self, g, x, y, w, h, fill, radius=18):
        return ET.SubElement(g, "rect", x=str(x), y=str(y), width=str(w), height=str(h),
                             rx=str(radius), fill=fill)

    def path(self, g, d, color, dashed=False, width=4):
        return ET.SubElement(g, "path", d=d, fill="none", stroke=color, attrib={
            "stroke-width":str(width), "stroke-dasharray":"11 10" if dashed else "none",
            "stroke-linejoin":"round"})

    def group(self, key, item, meaning):
        check(isinstance(item, dict), "元素必须为对象")
        ref = string(item.get("source"))
        check(ref in self.spec["sources"], f"{key} 无来源 {ref}")
        self.notes.append(f"- `{key}` {meaning} / {ref}")
        return ET.SubElement(self.root, "g", id=key, attrib={"data-source":ref})

    def finish(self, bottom):
        h = bottom+118
        self.path(self.root, f"M{self.pad} {bottom+35}H{self.w-self.pad}", self.accent, width=2)
        self.text(self.root, self.pad, bottom+87, string(self.spec["review"], 15), self.ink)
        self.text(self.root, self.w-self.pad, bottom+87, self.spec.get("paletteId", self.spec["styleId"]),
                  self.accent, "end", bold=True)
        self.root.set("height", str(h))
        self.root.set("viewBox", f"0 0 {self.w} {h}")
        self.back.set("height", str(h))
        ET.indent(self.root)
        return ET.tostring(self.root, encoding="unicode")+"\n"


def branches(c):
    """A fan-out with explicit calls, an optional AI join, or a non-directional hierarchy."""
    s = c.spec
    agent, tree = s["kind"]=="agent", s["kind"]=="tree"
    nodes = items(s.get("branches"), 2, 4)
    root = s.get("root")
    check(isinstance(root, dict), "缺少中心节点")
    label = string(root.get("name"), 13)
    g = c.group("root", root, label)
    top = c.y
    mid = c.mid
    c.rect(g, mid-320, top, 640, 110, c.accent, 55 if tree else 16)
    c.text(g, mid, top+68, label, c.paper, "middle", 38, True, c.accent)
    start = top+110
    vertical = c.mobile
    bottom = start + (len(nodes)*204+60 if vertical else 378)
    col = (c.width+24)//len(nodes)
    seen = {label}
    # Draw shared trunks once. Only the individual optional leg is dashed.
    first = c.pad + (col-24)//2
    last = first + (len(nodes)-1)*col
    if vertical:
        c.path(g, f"M{mid} {start}v24H{c.pad+12}V{bottom-126}", c.accent)
    else:
        c.path(g, f"M{mid} {start}v34 M{first} {start+34}H{last}", c.accent)
    for i, node in enumerate(nodes):
        check(isinstance(node, dict), "缺少分支说明")
        name = string(node.get("name"), 7)
        check(name not in seen, "分支名称重复")
        seen.add(name)
        desc = string(node.get("detail"), 18 if vertical else 16)
        role = string(node.get("role"), 7)
        optional = node.get("optional", False)
        check(type(optional) is bool and not (tree and optional), "请核对可选调用")
        check(not optional or len(role)<=6, "请精简可选分支的角色名")
        color = c.warn if optional else c.accent
        key = f"branch-{i+1}"
        g = c.group(key, node, f"{name} · {role} · {desc}")
        edge = c.group("edge-"+key, node, f"{label} → {name} · {role}" + ("（可选）" if optional else ""))
        edge.set("data-to", key)
        if vertical:
            x, y, w, h = c.pad+62, start+50+i*204, c.width-124, 178
            d = f"M{c.pad+12} {y+88}H{x}"
            tip = f"M{x-14} {y+77}l14 11-14 11"
        else:
            x, y, w, h = c.pad+i*col, start+78, col-24, 232
            d = f"M{x+w//2} {start+34}V{y}"
            tip = f"M{x+w//2-11} {y-14}l11 14 11-14"
        c.path(edge, d, color, optional)
        if not tree:
            c.path(edge, tip, color)
        card = c.rect(g, x, y, w, h, c.paper)
        card.set("stroke", color)
        if optional:
            card.set("stroke-dasharray","10 7")
        center = x+w//2
        c.text(g, center, y+43, ("可选 · " if optional else "")+role, color, "middle",
               bold=True, bg=c.paper)
        c.text(g, center, y+99, name, c.ink, "middle", 38, True, c.paper)
        n = 18 if vertical else 9
        for j in range(0, len(desc), n):
            c.text(g, center, y+152+(j//n)*39, desc[j:j+n], c.ink, "middle", bg=c.paper)
        if agent:
            join = c.group("join-"+key, node, f"{name} → 汇总"+("（启用时）" if optional else ""))
            join.set("data-to","merge")
            if vertical:
                d = f"M{x+w} {y+88}h48"
            else:
                d = f"M{center} {y+h}V{bottom}"
            c.path(join, d, color, optional)
    if not agent:
        return bottom-20
    for key, caption, color in [("merge","汇总",c.accent), ("human","人工复核",c.warn)]:
        item = s.get(key)
        check(isinstance(item, dict), f"缺少{caption}节点")
        detail = string(item.get("detail"), 15)
        g = c.group(key,item,caption+" · "+detail)
        if key == "merge":
            trunk = (f"M{c.w-c.pad-14} {start+138}V{bottom}H{mid}" if vertical
                     else f"M{first} {bottom}H{last}")
            c.path(g, trunk, color)
        c.path(g,f"M{mid} {bottom}v46m-12 -16l12 16 12-16", color)
        c.rect(g, c.pad, bottom+46, c.width, 108, c.paper).set("stroke",color)
        c.text(g, c.mid, bottom+112, caption+" · "+detail, color, "middle", bold=True, bg=c.paper)
        bottom += 154
    return bottom


def sequence(c):
    s = c.spec
    actors = items(s.get("actors"), 2, 4)
    names = [string(a.get("name") if isinstance(a,dict) else None, 5) for a in actors]
    check(len(set(names)) == len(names), "参与方重名")
    messages = items(s.get("messages"), 1, 12)
    x = {name:round(c.pad+c.width*(i+.5)/len(names)) for i,name in enumerate(names)}
    bottom = c.y+115+len(messages)*122
    for i, name in enumerate(names):
        g = c.group(f"actor-{i+1}",actors[i],name)
        width = c.width//len(names)-12
        c.rect(g,x[name]-width//2,c.y,width,90,c.accent)
        c.text(g,x[name],c.y+57,name,c.paper,"middle",bold=True,bg=c.accent)
        c.path(g,f"M{x[name]} {c.y+90}V{bottom}",c.accent,True,2)
    used = set()
    for i,m in enumerate(messages):
        check(isinstance(m,dict), "消息需为对象")
        a,b = string(m.get("from")),string(m.get("to"))
        check(a in x and b in x and a!=b, "消息端点未声明或为自调用")
        mode = m.get("type")
        check(mode in ("call","reply","optional"), "请区分调用、返回和可选")
        used.update((a,b))
        label = {"call":"", "reply":"返回 · ", "optional":"可选 · "}[mode]+string(m.get("label"), 11)
        g = c.group(f"message-{i+1}",m,f"{a} → {b} · {label}")
        g.set("data-to",f"actor-{names.index(b)+1}")
        y = c.y+188+122*i
        color = c.warn if mode=="optional" else c.accent
        direction = 1 if x[b]>x[a] else -1
        c.path(g, f"M{x[a]} {y}H{x[b]}",color,mode!="call")
        c.path(g, f"M{x[b]-16*direction} {y-11}L{x[b]} {y}l{-16*direction} 11",color)
        position = (x[a]+x[b])//2
        label_width = (len(label)+1)*c.fs
        position = max(c.pad+label_width//2,min(position,c.w-c.pad-label_width//2))
        c.rect(g,position-label_width//2,y-66,label_width,52,c.bg,0)
        c.text(g,position,y-29,label,color,"middle",bold=True)
    check(used == set(names),"存在没有消息的参与方")
    return bottom


def timeline(c):
    events = items(c.spec.get("events"),2,12)
    previous = None
    y = c.y
    axis = c.pad+24 if c.mobile else c.pad+234
    c.path(c.root,f"M{axis} {y+48}v{(len(events)-1)*(178 if c.mobile else 134)}",c.accent)
    for i,event in enumerate(events):
        check(isinstance(event,dict), "时间轴条目需为对象")
        day = string(event.get("date"),10)
        check(re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}", day), "日期需 YYYY-MM-DD")
        current = date.fromisoformat(day)
        check(not previous or current>previous, "日期应递增，合并同日事件")
        previous = current
        title = string(event.get("name"),8)
        detail = string(event.get("detail"),19 if c.mobile else 31)
        g = c.group(f"event-{i+1}",event,f"{day} · {title} · {detail}")
        ET.SubElement(g,"circle",cx=str(axis),cy=str(y+48),r="16",fill=c.accent)
        x = axis+56
        c.rect(g,x-20,y,c.w-c.pad-x+20,149 if c.mobile else 114,c.paper)
        c.text(g,x if c.mobile else c.pad,y+58,day,c.accent,bold=True,bg=c.paper if c.mobile else c.bg)
        c.text(g,x+245 if c.mobile else x,y+58,title,c.ink,size=36,bold=True,bg=c.paper)
        c.text(g,x if c.mobile else x+322,y+(116 if c.mobile else 58),detail,c.ink,bg=c.paper)
        y += 178 if c.mobile else 134
    return y-18


def rate(a, b):
    if not b:
        return "无基数"
    return str((100*a/b).quantize(Decimal(".1"), rounding=ROUND_HALF_UP))+"%"


def chart(c, points):
    s = c.spec
    kind = s["kind"]
    unit = string(s.get("unit"), 3)
    ref = string(s.get("source"))
    check(ref in s["sources"], "缺少数据表来源")
    peak = max(v for _,v,_ in points)
    first, last = points[0][1], points[-1][1]
    if kind == "funnel":
        metric = "全程转化率"
        number = rate(last, first)
        caption = "各阶段按上一阶段计算"
    elif kind == "trend":
        metric = "末月环比"
        base = points[-2][1]
        number = rate(last-base,base)
        caption = f"{base} → {last}"
    else:
        metric = "最高值"
        number = f"{peak:,}"
        caption = "条形从零起算"
    g = c.group("metric", s, f"{metric} {number} · "+{
        "funnel":f"{last} ÷ {first}", "bar":"max(原值)",
        "trend":f"({last} − {points[-2][1]}) ÷ {points[-2][1]}"}[kind])
    c.rect(g,c.pad,c.y,c.width,150,c.accent)
    c.text(g,c.pad+28,c.y+59,metric,c.paper,bold=True,bg=c.accent)
    c.text(g,c.pad+28,c.y+115,number,c.paper,size=42,bold=True,bg=c.accent)
    right = c.w-c.pad-28
    c.text(g,right,c.y+59,"单位 · "+unit,c.paper,"end",bg=c.accent)
    c.text(g,right,c.y+114,caption,c.paper,"end",bg=c.accent)
    y = c.y+210
    if kind == "trend":
        # Months are consecutive. Both axes have an explicit origin or interval.
        plot = 470 if c.mobile else 380
        left = c.pad+48
        stride = (c.width-96)/(len(points)-1)
        for j in range(5):
            c.path(c.root,f"M{c.pad} {y+plot*j/4}h{c.width}",c.accent,
                   dashed=j!=4,width=2).set("opacity",".35")
        c.text(c.root,c.pad,y+plot+40,"0",c.ink)
        prev = None
        for i,(label,value,row) in enumerate(points):
            x = round(left+stride*i)
            py = y+plot-round(plot*value/peak)
            g = c.group(f"row-{i+1}",s,f"第 {row} 行 · {label} · {value} {unit}")
            if prev:
                c.path(g,f"M{prev[0]} {prev[1]}L{x} {py}",c.accent,width=6)
            prev = x,py
        for i,(label,value,_) in enumerate(points):
            g = c.root.find(f"./g[@id='row-{i+1}']")
            x = round(left+stride*i)
            py = y+plot-round(plot*value/peak)
            ET.SubElement(g,"circle",cx=str(x),cy=str(py),r="12",fill=c.accent,stroke=c.paper,
                          attrib={"stroke-width":"4"})
            check(len(str(value)) <= (6 if c.mobile else 10), "请换算成更大的统一单位再绘制趋势")
            c.text(g,x,py-26,str(value),c.ink,"middle",bold=True)
            c.text(g,x,y+plot+80,label[5:]+"月" if c.mobile else label,c.ink,"middle")
            if c.mobile:
                c.text(g,x,y+plot+125,label[:4],c.accent,"middle")
        return y+plot+(145 if c.mobile else 105)
    funnel = kind=="funnel"
    step = 136 if c.mobile else 112
    for i,(label,value,row) in enumerate(points):
        share = rate(value,points[i-1][1]) if i else "起点"
        info = f"第 {row} 行 · {label} · {value} {unit}"
        if funnel:
            info += " · "+share+(f"（{value} ÷ {points[i-1][1]}）" if i else "")
        g = c.group(f"row-{i+1}",s,info)
        c.text(g,c.pad,y,label,c.ink,bold=True)
        c.text(g,c.w-c.pad,y,f"{value:,}",c.accent,"end",bold=True)
        if funnel:
            c.text(g,c.mid,y,share,c.warn,"middle",bold=True)
        width = float(c.width*value/peak)
        x = (c.w-width)/2 if funnel else c.pad
        c.rect(g,c.pad,y+24,c.width,44,c.paper,4)
        c.rect(g,x,y+24,width,44,c.accent,4).set("data-value",str(value))
        y += step
    return y-step+82


def render(spec, palette, data):
    kind = spec["kind"]
    check(kind in KINDS, "未知专题类型")
    check(set(spec["targets"]) <= {"web","mobile"}, "专题图使用 web 或 mobile")
    check("steps" not in spec, "专题图和主线流程请分开制图")
    palette_id = spec.get("paletteId",spec["styleId"])
    notes = [f'# {spec["title"]} · {spec["document"]} v{spec["version"]}', "",
             spec["audience"]+" · "+spec["review"], spec["subtitle"],
             f"{KINDS[kind]} · 配色 {palette_id} · "+" ".join(palette), "", "## 原始依据", ""]
    notes.extend(f"- {key} · {value}" for key,value in spec["sources"].items())
    if kind in CHARTS:
        points, digest = read_table(data,spec)
        notes.extend(["", "原表 SHA-256 `"+digest+"`", "列名 "+" / ".join(spec["columns"])])
        if data.suffix.lower()==".xlsx":
            notes.append("工作表 "+spec["sheet"])
    else:
        check(data is None, "关系图不使用表格参数")
    files = {}
    for target in spec["targets"]:
        canvas = Canvas(spec,palette,target=="mobile")
        if kind in CHARTS:
            bottom = chart(canvas,points)
        elif kind=="timeline":
            bottom = timeline(canvas)
        elif kind=="sequence":
            bottom = sequence(canvas)
        else:
            bottom = branches(canvas)
        name = target+"-01.svg"
        files[name] = canvas.finish(bottom)
        notes.extend(["", "## "+name, "", *canvas.notes])
    # Keep source labels literal when opened in a Markdown viewer.
    files["sources.md"] = re.sub(r"([<>\[\]])", r"\\\1", "\n".join(notes))+"\n"
    return files
