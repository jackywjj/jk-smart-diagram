"""Offline stepped diagrams. Use only supplied, local data and screenshots."""
import argparse
import base64
import hashlib
import html
import io
import json
import re
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

from check_diagram import PRIVATE, check_svg, proof
from diagram import require, validate, wrap

INK, TEAL, LIGHT, WHITE = "#102C38", "#00675C", "#E6F4F0", "#FFFFFF"
MODES = {"flow": "流程推演", "software": "软件操作", "assembly": "分层装配"}
COLORS = [("#98D8D0", "#17766E", "#10514C"), ("#FFCF82", "#AF5913", "#874017"),
          ("#A4C8FF", "#3466AE", "#274573"), ("#DBBDF4", "#80539C", "#613979")]


def node(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def rect(parent, x, y, w, h, color, r=0, **kwargs):
    return node(parent, "rect", x=x, y=y, width=w, height=h, rx=r, fill=color, **kwargs)


def label(parent, x, y, value, size, color=INK, bold=False, bg=WHITE, anchor="start"):
    node(parent, "text", x=x, y=y, font_size=size, font_weight=700 if bold else 400,
         fill=color, data_bg=bg, text_anchor=anchor).text = value


def lines(parent, x, y, text, size, width, limit, color=INK, bg=WHITE):
    rows = wrap(text, width, size)
    require(len(rows) <= limit, f"请精简文案或拆步 · {text[:14]}")
    for i, row in enumerate(rows):
        label(parent, x, y+i*size*1.55, row, size, color, bg=bg)
    return len(rows)


def screen(step, folder):
    from PIL import Image
    name = step.get("screen")
    require(folder and isinstance(name, str) and re.fullmatch(r"[\w-]+\.png", name),
            "软件演示需 --screens 和目录内的 PNG 文件名")
    path = folder/name
    require(not path.is_symlink() and path.is_file(), "截图缺失或为软链接")
    raw = path.read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        w, h = im.size
        require(im.format == "PNG" and not im.is_animated and w*h <= 16000000,
                "仅接受不超过 1600 万像素的静态 PNG")
        bounds = step.get("box")
        require(isinstance(bounds, list) and len(bounds) == 4 and all(type(v) is int for v in bounds),
                "请提供截图像素框 [x,y,宽,高]")
        x, y, bw, bh = bounds
        require(min(x, y) >= 0 and min(bw, bh)>0 and x+bw<=w and y+bh<=h, "标注框超出截图")
        buf = io.BytesIO()
        pixels = im.convert("RGBA")
        pixels.info.clear()
        pixels.save(buf, "PNG")
    return w, h, base64.b64encode(buf.getvalue()).decode(), hashlib.sha256(raw).hexdigest()


def software(scene, step, image):
    w, h, data, _ = image
    scale = min(680/w, 416/h)
    dx, dy = 404-w*scale/2, 368-h*scale/2
    node(scene, "image", href="data:image/png;base64,"+data, x=dx, y=dy, width=w*scale, height=h*scale)
    x, y, bw, bh = [v*scale for v in step["box"]]
    rect(scene, dx+x-5, dy+y-5, bw+10, bh+10, "none", 9, id="focus", stroke="#AB3905", stroke_width=4)
    label(scene, 68, 624, "截图演练   /   请在原软件完成操作", 20, TEAL, True)


def flow(scene, steps, current):
    gap = 480//len(steps)
    for i, step in enumerate(steps):
        key = step["id"]
        y = 154+i*gap
        active = i == current
        bg, ink = (TEAL, WHITE) if active else (LIGHT, INK)
        group = node(scene, "g", id="node-"+key, data_source=" ".join(step["source"]))
        rect(group, 68, y, 666, gap-34, bg, 14)
        for x, value in [(94, f"{i+1:02}"), (164, step["title"]), (510, step["owner"])]:
            label(group, x, y+(gap-34)/2+8, value, 24, ink, True, bg)
        if i+1 < len(steps):
            route = step["routes"][0]
            link = node(scene, "g", id="edge-"+key, data_to=route["to"], data_source=" ".join(route["source"]))
            node(link, "path", d=f"M124 {y+gap-32}v22", stroke=TEAL, stroke_width=3)
            node(link, "path", d=f"M116 {y+gap-14}h16l-8 10Z", fill=TEAL)


def assembly(scene, steps, current):
    dims = [s["size"] for s in steps]
    extent = max(w+d for w, d, _ in dims)
    scale = min(432/(.9*extent), 216/(.25*extent+sum(t for _, _, t in dims)))
    gap = 212/(len(dims)-1)
    center = 610-extent*.125*scale
    node(scene, "path", d="M286 154V600", stroke="#69858A", stroke_width=2, stroke_dasharray="6 7")
    for i, (step, colors) in enumerate(zip(steps, COLORS)):
        w, d, t = [n*scale for n in dims[i]]
        offset = 0 if i <= current else -i*gap
        group = node(scene, "g", id="part-"+step["id"], data_source=" ".join(step["source"]),
                     transform=f"translate(0 {offset:.2f})", data_layer=i, data_gap=f"{i*gap:.2f}")
        center -= t
        top = [(286+(x-y)*.9, center+(x+y)*.25)
               for x, y in [(-w/2,-d/2), (w/2,-d/2), (w/2,d/2), (-w/2,d/2)]]
        for a, b, shade in [(2, 3, colors[1]), (1, 2, colors[2])]:
            u, v = top[a], top[b]
            points = [u, v, (v[0], v[1]+t), (u[0], u[1]+t)]
            node(group, "polygon", fill=shade, points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points))
        node(group, "polygon", fill=colors[0], points=" ".join(f"{x:.2f},{y:.2f}" for x, y in top))
        y = 534-i*(314//(len(steps)-1))
        rect(scene, 514, y-34, 224, 84, LIGHT if i == current else WHITE, 10)
        rect(scene, 529, y-14, 16, 16, colors[1], 4)
        label(scene, 556, y, step["id"]+"  "+step["owner"], 21, INK, True)
        label(scene, 529, y+32, " × ".join(map(str, dims[i]))+" mm", 17)
    label(scene, 68, 646, "教学示意   /   分离间距不代表尺寸", 18, TEAL, True)


def frame(spec, i, images):
    steps = spec["steps"]
    step = steps[i]
    mode = spec.get("kind", "flow")
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="1280", height="720",
                      viewBox="0 0 1280 720", attrib={"font-family":"Noto Sans CJK SC, sans-serif"})
    node(root, "title").text = spec["title"]+" · "+step["title"]
    rect(root, 0, 0, 1280, 720, "#F1F5F7")
    label(root, 44, 78, spec["title"], 36, INK, True)
    label(root, 1236, 73, f'{MODES[mode]}    /    {spec["document"]}   {spec["version"]}', 21, TEAL, True, anchor="end")
    rect(root, 38, 118, 728, 550, WHITE, 24)
    scene = node(root, "g", id="scene")
    if mode == "software":
        software(scene, step, images[i])
    elif mode == "assembly":
        assembly(scene, steps, i)
    else:
        flow(scene, steps, i)
    desc = node(root, "g", id="detail-"+step["id"], data_source=" ".join(step["source"]))
    label(desc, 810, 184, f'{i+1:02}   /   {len(steps):02}      {step["owner"]}', 23, TEAL, True)
    label(desc, 810, 249, step["title"], 32, INK, True)
    lines(desc, 810, 312, step["body"], 23, 432, 4)
    y = 478
    for j, route in enumerate(step["routes"]):
        index = next(k for k, s in enumerate(steps) if s["id"]==route["to"])
        target = node(desc, "g", id=f"route-{j}", data_to=route["to"], data_source=" ".join(route["source"]))
        y += lines(target, 810, y, f'{route["label"]} → {index+1:02}', 20, 424, 3, TEAL)*31+9
    require(y <= 645, "出口说明过长，请精简或拆步")
    if not step["routes"]:
        label(desc, 810, 478, "已到最后一步", 21, TEAL, True)
    label(desc, 810, 651, spec["review"], 18)
    rect(root, 0, 708, 1280*(i+1)/len(steps), 12, TEAL)
    ET.indent(root)
    result = ET.tostring(root, encoding="unicode")+"\n"
    check_svg(result)
    return result


def build(spec, folder=None):
    ids = validate(spec)
    kind = spec.get("kind", "flow")
    require(kind in MODES, "未知演示类型")
    require(not PRIVATE.search(json.dumps(spec, ensure_ascii=False)), "请先脱敏")
    steps = spec["steps"]
    require(len(spec["title"]) <= 20 and len(spec["review"]) <= 23
            and len(spec["document"]+spec["version"])<=14, "标题、版本或复核说明过长")
    require(2 <= len(steps) <= (4 if kind == "assembly" else 5), "请分段演示，流程或软件 2–5 步，装配 2–4 层")
    images = {}
    for i, step in enumerate(steps):
        require(len(step["title"])<=12 and len(step["owner"])<=8, "请精简步骤或角色名称")
        if kind == "software":
            images[i] = screen(step, folder)
        if kind == "assembly":
            size = step.get("size")
            require(isinstance(size, list) and len(size)==3 and
                    all(type(v) is int and 1<=v<=999 for v in size), "板件长宽厚须为正整数毫米")
            require(len(ids[i])<=5 and len(step["owner"])<=3 and len(step["routes"])<=1,
                    "请使用短编号、短名称和单向叠放顺序")
            if i:
                require(all(a<=b for a,b in zip(size[:2], steps[i-1]["size"][:2])),
                        "上层超出下层，当前仅支持居中逐层叠放")
    frames = [frame(spec, i, images) for i in range(len(steps))]
    files = {f"step-{i:02}.svg":text for i,text in enumerate(frames,1)}
    data = {key:spec[key] for key in ("title", "document", "version", "review", "steps", "sources")}
    data.update(kind=kind, frames=frames)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = Path(__file__).with_name("player.html").read_text(encoding="utf-8")
    files["play.html"] = template.replace("__DATA__",payload)
    notes = [f'# {spec["title"]} · {spec["document"]} {spec["version"]}', "", spec["review"], "",
             "交互播放在分支处暂停。动图和视频按每步第一个出口演示主线。", ""]
    for i, s in enumerate(steps):
        notes.extend([f'## step-{i+1:02} · {ids[i]} · {s["title"]}', "",
                      f'{s["owner"]} · {s["body"]} / '+", ".join(s["source"]), ""])
        if kind == "assembly":
            notes.append(f'- part-{ids[i]} · 长宽厚 {s["size"]} mm · 自下向上居中叠放，分离间距仅为示意。')
        if kind == "software":
            notes.append(f'- focus · {s["screen"]} · 原图像素框 {s["box"]} · SHA-256 {images[i][3]}')
        for j, r in enumerate(s["routes"]):
            notes.append(f'- route-{j} · {r["label"]} → {r["to"]} / '+", ".join(r["source"]))
        notes.append("")
    notes.extend(["## 依据", ""]+[f"- {key} · {text}" for key,text in spec["sources"].items()])
    files["sources.md"] = html.escape("\n".join(notes), quote=False).replace("[","&#91;")+"\n"
    return files


def render(files, media=False):
    """Measure the final frames, plus deterministic in-between poses for motion export."""
    frames = {k:v for k,v in files.items() if k.endswith(".svg")}
    samples = dict(frames)
    timeline = []
    for i, (key, svg) in enumerate(frames.items()):
        poses = []
        if media and i:
            for j in range(1, 7):
                t = j/7
                t = t*t*(3-2*t)
                if "data-layer=" in svg:
                    pattern = rf'transform="translate\(0 [^"]+\)" data-layer="{i}" data-gap="([0-9.]+)"'
                    def move(m):
                        return f'transform="translate(0 {-float(m[1])*(1-t):.2f})"'
                    tween, count = re.subn(pattern, move, svg)
                    require(count == 1, "缺少装配图层")
                elif 'id="focus"' in svg:
                    tween = svg.replace('id="focus"', f'id="focus" stroke-opacity="{.25+.75*t:.2f}"')
                else:
                    tween = svg.replace('<g id="scene"', f'<g opacity="{.45+.55*t:.2f}" id="scene"')
                name = f"motion-{i}-{j}.svg"
                samples[name] = tween
                poses.append(name)
        timeline.extend([(p, 1) for p in poses]+[(key, 40-len(poses))])
    png = proof(samples)
    result = {k.replace(".svg",".png"):png[k.replace(".svg",".png")] for k in frames}
    if media:
        from PIL import Image
        pictures, delays, stream = [], [], io.BytesIO()
        for name, ticks in timeline:
            data = png[name.replace(".svg",".png")]
            stream.write(data*ticks)
            with Image.open(io.BytesIO(data)) as im:
                pictures.append(im.convert("RGB").resize((800,450), Image.Resampling.LANCZOS))
            delays.append(ticks*100)
        buf = io.BytesIO()
        pictures[0].save(buf, "GIF", save_all=True, append_images=pictures[1:], loop=0,
                         duration=delays, disposal=1, optimize=True)
        result["preview.gif"] = buf.getvalue()
        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "image2pipe", "-framerate", "10",
                   "-vcodec", "png", "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "1",
                   "-bf", "0", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "frag_keyframe+empty_moov+default_base_moof",
                   "-map_metadata", "-1", "-f", "mp4", "pipe:1"]
        result["demo.mp4"] = subprocess.run(command, input=stream.getvalue(), stdout=subprocess.PIPE, check=True).stdout
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--screens", type=Path, help="明确授权的截图目录")
    parser.add_argument("--proof", action="store_true", help="实测排版并导出 PNG")
    parser.add_argument("--media", action="store_true", help="实测并导出 PNG、GIF 和无声 MP4")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--output", type=Path)
    target.add_argument("--check", type=Path)
    args = parser.parse_args()
    try:
        files = build(json.loads(args.spec.read_text(encoding="utf-8")), args.screens)
        if args.proof or args.media:
            files.update(render(files, args.media))
        if args.output:
            args.output.mkdir(parents=True, exist_ok=False)
        for name, value in files.items():
            data = value.encode() if isinstance(value,str) else value
            if args.check:
                require((args.check/name).read_bytes()==data, name+" 与规格或生成环境不一致")
            else:
                (args.output/name).write_bytes(data)
        print("已核对" if args.check else "已生成", len(files), "项")
    except (ValueError, TypeError, ImportError, RuntimeError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
