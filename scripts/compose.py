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


def read_image(data, formats=("PNG", "JPEG", "WEBP")):
    with Image.open(io.BytesIO(data), formats=formats) as source:
        if getattr(source, "is_animated", False):
            raise ValueError("请指定静态图片")
        image = ImageOps.exif_transpose(source).convert("RGBA")
        image.info.clear()
        return image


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
        x, y = item.get("x"), item.get("y")
        if any(type(v) is not int or v < 0 for v in (x, y)):
            raise ValueError(f"{name} 的 x 和 y 须为非负整数")

        data = (manifest.parent / filename).read_bytes()
        try:
            image = read_image(data, ("PNG",) if kind == "qr" else ("PNG", "JPEG", "WEBP"))
        except (OSError, ValueError) as error:
            raise ValueError(f"{name} 无法读取，请指定静态图片，二维码须为 PNG") from error
        width = item.get("width", image.width)
        if type(width) is not int or width <= 0:
            raise ValueError(f"{name} 的 width 须为正整数")
        if kind == "qr":
            if image.width != image.height or width != image.width:
                raise ValueError(f"{name} 需客户指定带留白的正方形二维码 PNG，按原尺寸放置")
            white = Image.new("RGBA", image.size, "white")
            white.alpha_composite(image)
            image = white
        elif width != image.width:
            height = max(1, round(image.height * width / image.width))
            if width * height > Image.MAX_IMAGE_PIXELS:
                raise ValueError(f"{name} 缩放后尺寸过大")
            image = image.resize((width, height), Image.Resampling.LANCZOS)
        layers[name] = (kind, x, y, image)
        print(f"{name}  ({x},{y})  {image.width}x{image.height}  sha256={hashlib.sha256(data).hexdigest()}")
    return layers


def compose(base, layers, output):
    svg = base.suffix.lower() == ".svg"
    if output.suffix.lower() != (".svg" if svg else ".png"):
        raise ValueError("SVG 底稿请输出 SVG，位图底稿请输出 PNG")
    if svg:
        ET.register_namespace("", SVG)
        ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
        root = ET.parse(base).getroot()
        if root.tag != f"{{{SVG}}}svg" or set(layers).intersection(e.get("id") for e in root.iter()):
            raise ValueError("需要有效的 SVG 底稿，且素材 id 不得与原稿重复")
        view = root.get("viewBox", "").replace(",", " ").split()
        if len(view) != 4 or view[:2] != ["0", "0"]:
            raise ValueError("请使用从 0 0 开始的 SVG viewBox")
        width, height = map(int, view[2:])
    else:
        canvas = read_image(base.read_bytes())
        width, height = canvas.size

    boxes = []
    for name, (kind, x, y, image) in layers.items():
        right, bottom = x + image.width, y + image.height
        if right > width or bottom > height:
            raise ValueError(f"{name} 超出画布，请调整位置或更换素材")
        for previous, left, top, r, b in boxes:
            if "qr" in (previous, kind) and x < r and y < b and right > left and bottom > top:
                raise ValueError(f"{name} 与其他素材的区域重叠，请为二维码留出独立位置")
        boxes.append((kind, x, y, right, bottom))
        if svg:
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            ET.SubElement(root, f"{{{SVG}}}image", id=name, x=str(x), y=str(y),
                          width=str(image.width), height=str(image.height),
                          href="data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode())
        else:
            canvas.alpha_composite(image, (x, y))

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as out:
        if svg:
            ET.ElementTree(root).write(out, encoding="utf-8")
        else:
            canvas.save(out, format="PNG")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true", help="只核验客户素材")
    args = parser.parse_args()
    if args.check and (args.base or args.output):
        parser.error("--check 只核验素材，不接受底图或输出路径")
    if not args.check and not (args.base and args.output):
        parser.error("合成需要 --base 和 --output")
    try:
        layers = load_assets(args.assets)
        if not args.check:
            compose(args.base, layers, args.output)
    except (OSError, ValueError, ET.ParseError, Image.DecompressionBombError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
