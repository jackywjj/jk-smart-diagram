"""Place explicitly supplied customer images on a local SVG or bitmap."""

import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageOps

SVG = "http://www.w3.org/2000/svg"


def read_image(data, formats=("PNG", "JPEG", "WEBP"), *, keep_dpi=False):
    with Image.open(io.BytesIO(data), formats=formats) as source:
        if getattr(source, "is_animated", False):
            raise ValueError("请指定静态图片")
        image = ImageOps.exif_transpose(source).convert("RGBA")
        dpi = image.info.get("dpi")
        image.info.clear()
        if keep_dpi and dpi:
            image.info["dpi"] = dpi
        return image


# Factors specify alignment within the canvas, or the part kept when cropping.
POSITIONS = {
    "top-left": (0, 0), "top": (.5, 0), "top-right": (1, 0),
    "left": (0, .5), "center": (.5, .5), "right": (1, .5),
    "bottom-left": (0, 1), "bottom": (.5, 1), "bottom-right": (1, 1),
}


def length(item, key, extent=None, *, margin=False):
    value = item[key]
    minimum = 0 if margin else 1
    if type(value) is int and minimum <= value <= Image.MAX_IMAGE_PIXELS:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]{1,3}(?:[.][0-9]+)?%", value):
        percent = float(value[:-1])
        if (percent > 0 or margin) and percent <= 100:
            if extent is None:
                return None  # A file-only check cannot resolve percentages.
            return max(minimum, round(extent * percent / 100))
    raise ValueError(f"{item['id']} 的 {key} 需要有效的整数或画布百分比")


def validate_layout(item, image):
    name = item["id"]
    if "position" in item:
        pos = item["position"]
        if not isinstance(pos, str) or pos not in POSITIONS or "x" in item or "y" in item:
            raise ValueError(f"{name} 需指定九宫格方位，不能同时指定 x、y")
        for key, factor in zip(("marginX", "marginY"), POSITIONS[pos]):
            if key in item:
                length(item, key, margin=True)
                if factor == .5 and item[key] != 0:
                    raise ValueError(f"{name} 居中轴不使用 {key}")
    elif ("marginX" in item or "marginY" in item or
          any(type(item.get(k)) is not int or item[k] < 0 for k in ("x", "y"))):
        raise ValueError(f"{name} 请指定 position 或非负整数 x、y")
    for key in ("width", "height"):
        if key in item:
            length(item, key)
    fit = item.get("fit", "contain")
    if fit == "cover":
        if item["type"] != "custom" or not {"width", "height"} <= item.keys():
            raise ValueError(f"{name} 仅允许指定宽高的 custom 素材裁切铺满")
        focus = item.get("focus", "center")
        if not isinstance(focus, str) or focus not in POSITIONS:
            raise ValueError(f"{name} 请指定有效的裁切焦点")
    elif fit != "contain" or "focus" in item:
        raise ValueError(f"{name} 请使用 contain 或 cover，只有 cover 可设 focus")
    if item["type"] == "qr" and (image.width != image.height or
            item.get("width", image.width) != image.width or item.get("height", image.height) != image.height):
        raise ValueError(f"{name} 需客户指定带留白的正方形二维码 PNG，按原尺寸放置")


def placement(item, image, canvas):
    cw, ch = canvas
    w = length(item, "width", cw) if "width" in item else None
    h = length(item, "height", ch) if "height" in item else None
    if item.get("fit") != "cover":
        scales = [size / source for size, source in zip((w, h), image.size) if size]
        scale = min(scales, default=1)
        w, h = (max(1, round(side * scale)) for side in image.size)
    if w * h > Image.MAX_IMAGE_PIXELS:
        raise ValueError(f"{item['id']} 缩放后尺寸过大")
    if "position" not in item:
        return item["x"], item["y"], w, h
    coords = []
    for edge, side, factor, key in zip(canvas, (w, h), POSITIONS[item["position"]], ("marginX", "marginY")):
        margin = length(item, key, edge, margin=True) if key in item else 0
        free = edge - side
        coords.append(round(free / 2) if factor == .5 else (free - margin if factor else margin))
    return coords[0], coords[1], w, h


def load_assets(manifest):
    items = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        raise ValueError("请客户逐项指定本地素材文件")
    layers = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("每项素材应为 JSON 对象")
        name, kind, filename = (item.get(k) for k in ("id", "type", "file"))
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][\w.-]*", name) or name in layers:
            raise ValueError("素材 id 须以英文字母开头且不重复")
        if kind not in ("logo", "qr", "custom"):
            raise ValueError(f"{name} 的 type 应为 logo、qr 或 custom")
        if not isinstance(filename, str) or not filename.strip() or not (manifest.parent / filename).is_file():
            raise ValueError(f"{name} 缺少客户指定的本地文件，请补充后再合成")
        data = (manifest.parent / filename).read_bytes()
        try:
            image = read_image(data, ("PNG",) if kind == "qr" else ("PNG", "JPEG", "WEBP"))
        except (OSError, ValueError) as error:
            raise ValueError(f"{name} 无法读取，请指定静态图片，二维码须为 PNG") from error
        validate_layout(item, image)
        if kind == "qr":
            white = Image.new("RGBA", image.size, "white")
            white.alpha_composite(image)
            image = white
        layers[name] = (item, image)
        print(f"{name}  原图 {image.width}x{image.height}  sha256={hashlib.sha256(data).hexdigest()}")
    return layers


def compose(base, layers, output=None):
    svg = base.suffix.lower() == ".svg"
    if output and output.suffix.lower() != (".svg" if svg else ".png"):
        raise ValueError("SVG 底稿请输出 SVG，位图底稿请输出 PNG")
    if svg:
        ET.register_namespace("", SVG)
        ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
        from check_diagram import check_svg
        root = check_svg(base.read_text(encoding="utf-8"), editable=False)
        if root.tag != f"{{{SVG}}}svg" or set(layers).intersection(e.get("id") for e in root.iter()):
            raise ValueError("需要有效的 SVG 底稿，且素材 id 不得与原稿重复")
        view = root.get("viewBox", "").replace(",", " ").split()
        if len(view) != 4 or view[:2] != ["0", "0"]:
            raise ValueError("请使用从 0 0 开始的 SVG viewBox")
        width, height = map(int, view[2:])
    else:
        canvas = read_image(base.read_bytes(), keep_dpi=True)
        width, height = canvas.size

    if width <= 0 or height <= 0:
        raise ValueError("画布尺寸须为正整数")
    boxes = []
    for name, (item, image) in layers.items():
        kind = item["type"]
        x, y, w, h = placement(item, image, (width, height))
        right, bottom = x + w, y + h
        if min(x, y) < 0 or right > width or bottom > height:
            raise ValueError(f"{name} 超出画布，请调整位置或更换素材")
        for previous, left, top, r, b in boxes:
            if "qr" in (previous, kind) and x < r and y < b and right > left and bottom > top:
                raise ValueError(f"{name} 与其他素材的区域重叠，请为二维码留出独立位置")
        boxes.append((kind, x, y, right, bottom))
        print(f"{name}  ({x},{y})  {w}x{h}  {item.get('fit', 'contain')}")
        if output is None:
            continue
        if item.get("fit") == "cover":
            image = ImageOps.fit(image, (w, h), method=Image.Resampling.LANCZOS,
                                 centering=POSITIONS[item.get("focus", "center")])
        elif not svg and (w, h) != image.size:
            image = image.resize((w, h), Image.Resampling.LANCZOS)
        if svg:
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            ET.SubElement(root, f"{{{SVG}}}image", id=name, x=str(x), y=str(y),
                          width=str(w), height=str(h),
                          href="data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode())
        else:
            canvas.alpha_composite(image, (x, y))

    if output is None:
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as out:
        if svg:
            ET.ElementTree(root).write(out, encoding="utf-8")
        else:
            canvas.save(out, format="PNG", **canvas.info)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true", help="核验客户素材，提供 --base 时同时检查排版，不写文件")
    args = parser.parse_args()
    if args.check and args.output:
        parser.error("--check 不接受输出路径")
    if not args.check and not (args.base and args.output):
        parser.error("合成需要 --base 和 --output")
    try:
        layers = load_assets(args.assets)
        if args.base:
            compose(args.base, layers, args.output)
    except (OSError, ValueError, ET.ParseError, Image.DecompressionBombError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
