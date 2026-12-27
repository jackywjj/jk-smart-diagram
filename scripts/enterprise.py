"""Build an SOP kit and compare two normalized revisions, offline."""
import argparse
import json
import re
from pathlib import Path

from diagram import validate, fields, require, wrap
from check_diagram import PRIVATE, check_svg, proof
from editable import svg, drawio, powerpoint, read_logo

WHITE, INK, PAPER = "#FFFFFF", "#162E40", "#EEF3F6"


def pages_for(spec, brand):
    ids = validate(spec)
    fields(brand, "name color font footer")
    require(re.fullmatch("#[0-9A-Fa-f]{6}", brand["color"]) and
            re.fullmatch(r"[\w -]{1,60}", brand["font"]), "品牌色需要六位十六进制值，字体只填单个名称")
    steps = spec["steps"]
    roles = list(dict.fromkeys(s["owner"] for s in steps))
    require(2 <= len(ids) <= 6 and len(roles) <= 4, "请按交接点拆分为每组 2–6 步、最多 4 个岗位")
    require(not PRIVATE.search(json.dumps([spec, brand], ensure_ascii=False)), "请先脱敏")
    accent = brand["color"]
    pages = {}
    positions = {key: i for i, key in enumerate(ids)}

    def box(key, x, y, w, h, text="", size=22, bg=WHITE, ink=INK, bold=False,
            refs=(), left=False):
        lines = []
        for part in text.split("\n"):
            action, arrow, target = part.partition(" → ")
            if arrow and len(part)*size > w-24 and max(len(action), len(target)+2)*size <= w-24:
                lines.extend([action, "→ "+target])
            else:
                lines.extend(wrap(part, w-24, size))
        require((key not in ("brand", "document") or len(lines) == 1) and len(lines)*size*1.5 <= h and all(len(s)*size <= w-20 for s in lines),
                f"{key} 文案过长，请核对原意后精简或拆分")
        require(key not in page["nodes"] and x >= 0 and x+w <= page["width"] and
                y >= 0 and y+h <= page["height"], f"{key} 位置或编号错误")
        page["nodes"][key] = dict(x=x, y=y, w=w, h=h, lines=lines, size=size, bg=bg,
                                  ink=ink, bold=bold, left=left, refs=list(refs))

    def start(name, title, mobile=False):
        nonlocal page
        w, h = (720, 1280) if mobile else (1280, 720)
        page = pages[name] = dict(title=title, width=w, height=h, nodes={}, edges={})
        box("band", 0, 0, w, 68, bg=accent)
        box("brand", 82, 0, 270, 68, brand["name"], 24, accent, WHITE, True, left=True)
        box("document", w-364, 0, 340, 68, f'{spec["document"]} / V{spec["version"]}', 24, accent, WHITE, True)
        box("heading", 32, 80, w-64, 72, title, 34, WHITE, INK, True, left=True)
        if mobile:
            box("review", 32, h-72, w-64, 56, spec["review"]+" · "+brand["footer"], 24, PAPER)
        else:
            box("policy", 32, 652, 570, 48, spec["title"], 18, PAPER, left=True)
            box("review", 602, 652, 646, 48, spec["review"]+" · "+brand["footer"], 18, PAPER)

    def edge(src, dst, route):
        key = f"link-{src}-{dst}"
        require(key not in page["edges"], "连线编号重复，请简化步骤 ID")
        page["edges"][key] = dict(src=src, dst=dst, refs=route["source"], label=route["label"])

    def label(s):
        return f'{positions[s["id"]]+1:02}   {s["title"]}'

    def destination(r):
        t = steps[positions[r["to"]]]
        return f'{r["label"]} → {label(t)}（{t["owner"]}）'

    def handoff(s):
        return "\n".join(map(destination, s["routes"]))

    def refs(s):
        return sorted(set(s["source"]).union(*(r["source"] for r in s["routes"])))

    page = None
    start("overview", "流程总览   /   "+spec["title"])
    n = len(steps)
    gap = 46
    width = (1192-(n-1)*gap)//n
    for i, s in enumerate(steps):
        x = 44+i*(width+gap)
        key = s["id"]
        box("role-"+key, x, 192, width, 64, s["owner"], 20, PAPER, accent, True, s["source"])
        box("step-"+key, x, 256, width, 132, label(s), 23, accent, WHITE, True, s["source"])
        if i:
            edge("step-"+ids[i-1], "step-"+key, steps[i-1]["routes"][0])
        if s["routes"]:
            r = s["routes"][0]
            box("when-"+key, x, 388, width, 100, r["label"], 19, PAPER, INK, False, r["source"])
    branches = [(s, r) for s in steps for r in s["routes"][1:]]
    if branches:
        box("exceptions", 44, 532, 1192, 80, f"另有 {len(branches)} 条分支，处理前请核对异常判断页。", 22,
            PAPER, accent, True, sorted({ref for _, r in branches for ref in r["source"]}), True)

    start("lanes", "跨岗泳道   /   按编号读主线，分支见异常判断页" if branches else "跨岗泳道   /   按编号读主线")
    height = 448//len(roles)
    width = 1040//n
    for j, role in enumerate(roles):
        y = 174+j*height
        box(f"lane-{j}", 44, y, 152, height-6, role, 20, accent, WHITE, True,
            sorted({ref for s in steps if s["owner"] == role for ref in s["source"]}))
        box(f"track-{j}", 196, y, 1040, height-6, bg=PAPER)
    for i, s in enumerate(steps):
        y = 174+roles.index(s["owner"])*height
        box("step-"+s["id"], 210+i*width, y+height//2-46, width-32, 86, label(s), 19,
            WHITE, INK, True, s["source"])
        if i:
            edge("step-"+ids[i-1], "step-"+s["id"], steps[i-1]["routes"][0])

    for j, role in enumerate(roles):
        own = [s for s in steps if s["owner"] == role]
        for k in range(0, len(own), 2):
            start(f"role-{j+1}-{1+k//2}", "岗位操作卡   /   "+role)
            for i, s in enumerate(own[k:k+2]):
                y = 176+236*i
                box("step-"+s["id"], 44, y, 264, 208, label(s), 24, accent, WHITE, True, s["source"])
                box("action-"+s["id"], 308, y, 928, 94 if s["routes"] else 208, s["body"], 22, PAPER, INK, False, s["source"], True)
                if s["routes"]:
                    box("out-"+s["id"], 308, y+94, 928, 114, handoff(s), 19, PAPER, accent, True, refs(s), True)

    for j, (s, r) in enumerate(branches, 1):
        start(f"branch-{j}", f'异常判断   /   {s["owner"]} · {s["title"]}')
        box("origin", 44, 284, 310, 200, label(s)+"\n"+s["body"], 20, accent, WHITE, True, s["source"])
        for i, route in enumerate((s["routes"][0], r)):
            y = 176+232*i
            t = steps[positions[route["to"]]]
            box(f"condition-{i}", 478, y, 454, 182, route["label"], 23, PAPER, INK, True, route["source"])
            box("step-"+str(i), 986, y, 250, 182, t["owner"]+"\n"+label(t), 21, accent, WHITE, True, t["source"])
            edge("origin", f"condition-{i}", route)
            edge(f"condition-{i}", "step-"+str(i), route)

    start("matrix", "责任矩阵   /   执行与接收")
    col = 904//len(roles)
    height = 378//n
    for j, title in enumerate(["步骤", *roles]):
        box(f"column-{j}", 44 if not j else 332+(j-1)*col, 176, 284 if not j else col-4,
            60, title, 20, accent, WHITE, True)
    for i, s in enumerate(steps):
        y = 240+i*height
        box("step-"+s["id"], 44, y, 284, height-4, label(s), 19, PAPER, INK, True, s["source"])
        for j, role in enumerate(roles):
            actions = ["执行"] if role == s["owner"] else []
            for a, r in enumerate(s["routes"]):
                if steps[positions[r["to"]]]["owner"] == role and role != s["owner"]:
                    actions.append("分支接收" if a else "主线接收")
            box(f'cell-{s["id"]}-{j}', 332+j*col, y, col-4, height-4,
                " · ".join(dict.fromkeys(actions)) or "—", 18, PAPER, accent, True, refs(s))

    chunk = 2 if n == 4 else 3
    for k in range(0, n, chunk):
        start(f"training-{k//chunk+1}", "岗前培训   /   谁来做，做完交给谁？")
        for i, s in enumerate(steps[k:k+chunk]):
            y = 168+(468//chunk)*i
            box("step-"+s["id"], 44, y, 340, 468//chunk-18, label(s), 23, accent, WHITE, True, s["source"])
            box("answer-"+s["id"], 384, y, 852, 468//chunk-18, s["owner"]+"\n"+(handoff(s) or s["body"]),
                20, PAPER, INK, False, refs(s), True)

    start("checklist", "执行检查单   /   按步骤核对")
    height = 462//n
    for i, s in enumerate(steps):
        y = 166+i*height
        box("step-"+s["id"], 44, y, 236, height-8, f'□   {i+1:02}   {s["owner"]}', 21, accent, WHITE, True, s["source"])
        box("action-"+s["id"], 280, y, 956, height-8, s["body"], 19, PAPER, INK, False, s["source"], True)

    for k in range(0, n, 4):
        start(f"mobile-{k//4+1}", spec["title"], True)
        for i, s in enumerate(steps[k:k+4]):
            y = 164+i*258
            box("step-"+s["id"], 32, y, 656, 60, label(s)+"   /   "+s["owner"], 26, accent, WHITE, True, s["source"], True)
            box("action-"+s["id"], 32, y+60, 656, 184, s["body"]+("\n"+handoff(s) if s["routes"] else ""),
                24, PAPER, INK, False, refs(s), True)
    return pages


def elements(page):
    return {**page.get("nodes", {}), **page.get("edges", {})}


def revision(old, new, before, after):
    lines = [f'# {new["document"]} · V{old["version"]} → V{new["version"]}', "",
             "两版按同一品牌重新排版。以下为复核清单，审批状态以制度负责人确认为准。", "", "## 条款原文", ""]
    changed = set()
    for key in sorted(old["sources"].keys() | new["sources"].keys()):
        a, b = (s["sources"].get(key) for s in (old, new))
        if a != b:
            changed.add(key)
            lines.extend([f'- {key} · '+("新增" if not a else "删除" if not b else "修改"),
                          "  - 旧稿 "+(a or "无"), "  - 新稿 "+(b or "无")])
    if not changed:
        lines.append("条款文字未变，请核对步骤和出口是否仅调整表述。")
    lines.extend(["", "## 步骤和出口", ""])
    steps = [{s["id"]: s for s in ver["steps"]} for ver in (old, new)]
    for key in dict.fromkeys([*steps[1], *steps[0]]):
        a, b = (table.get(key) for table in steps)
        if a == b:
            continue
        lines.append("- "+key)
        for tag, step in (("旧稿", a), ("新稿", b)):
            detail = "无"
            if step:
                exits = [f'{r["label"]} → {r["to"]}' for r in step["routes"]]
                detail = " · ".join([step["owner"], step["title"], step["body"], *exits])
            lines.append(f"  - {tag} {detail}")
    if lines[-1] == "":
        lines.append("步骤和出口未变。")
    lines.extend(["", "## 逐图影响", ""])
    for name in dict.fromkeys([*after, *before]):
        a, b = elements(before.get(name, {})), elements(after.get(name, {}))
        modified, review = [], []
        for key in sorted(a.keys() | b.keys()):
            if key in ("document", "review"):
                continue
            x, y = a.get(key, {}), b.get(key, {})
            if x != y:
                modified.append(key)
            elif changed.intersection(y["refs"]):
                review.append(key)
        status = ("新增页" if not a else "撤下旧页" if not b else
                  "内容或布局变动，需复核" if modified else "仅关联条款需复核" if review else "正文与布局沿用")
        lines.append(f'- {name} · {status}')
        if modified:
            lines.append("  - 变化元素 "+", ".join(modified))
        if review:
            lines.append("  - 引用条款变化，图中文字未变 "+", ".join(review))
    lines.extend(["", "全套核对版号与审核栏。请在原文、岗位交接和例外出口核准后另行审批，保留旧稿。"])
    return "\n".join(lines)+"\n"


def build_kit(spec, brand, previous=None, logo=None, pptx=False):
    pages = pages_for(spec, brand)
    files = {}
    notes = [f'# {spec["document"]} · V{spec["version"]} · {spec["title"]}', "",
             spec["audience"]+" · "+spec["review"], "", "## 条款", ""]
    notes.extend(f'- {key} · {text}' for key, text in spec["sources"].items())
    notes.extend(["", "## 步骤与出口", ""])
    for s in spec["steps"]:
        notes.append(f'- {s["id"]} · {s["owner"]} · {s["title"]} · {s["body"]} / '+", ".join(s["source"]))
        for route in s["routes"]:
            notes.append(f'  - {route["label"]} → {route["to"]} / '+", ".join(route["source"]))
    for i, (name, page) in enumerate(pages.items(), 1):
        data = svg(page, brand, logo)
        check_svg(data)
        files[name+".svg"] = data
        notes.extend(["", f'## {i:02} · {name} · {page["title"]}', ""])
        for key, obj in elements(page).items():
            if obj["refs"]:
                desc = " · "+obj["label"] if "label" in obj else ""
                notes.append(f'- `{key}`{desc} / '+", ".join(obj["refs"]))
    files["sources.md"] = "\n".join(notes)+"\n"
    if previous is not None:
        before = pages_for(previous, brand)
        require(previous["document"] == spec["document"] and previous["version"] != spec["version"],
                "换版需要同一文件编号、两个不同版号")
        files["changes.md"] = revision(previous, spec, before, pages)
    files["kit.drawio"] = drawio(pages, brand, logo)
    if pptx:
        files["kit.pptx"] = powerpoint(pages, brand, logo)
    # Keep untrusted clause text inert in Markdown viewers.
    for key in ("sources.md", "changes.md"):
        if key in files:
            files[key] = files[key].replace("&", "&amp;").replace("<", "&lt;").replace("[", "&#91;")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--brand", type=Path, required=True)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--logo", type=Path, help="已授权的本地 PNG")
    parser.add_argument("--pptx", action="store_true")
    parser.add_argument("--proof", action="store_true")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()

    def load(path):
        return json.loads(path.read_text(encoding="utf-8")) if path else None

    try:
        files = build_kit(load(args.spec), load(args.brand), load(args.previous),
                          read_logo(args.logo) if args.logo else None, args.pptx)
        if args.proof:
            files.update(proof(files))
        if args.output:
            args.output.mkdir(parents=True, exist_ok=False)
        for name, value in files.items():
            data = value.encode() if isinstance(value, str) else value
            if args.check:
                require((args.check/name).read_bytes() == data, name+" 与本次生成结果不同")
            else:
                (args.output/name).write_bytes(data)
        print("已核对" if args.check else "已生成", len(files), "项")
    except (ValueError, OSError, ImportError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
