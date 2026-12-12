"""Pack finished PNG/JPEG diagrams into a print-sized PDF, one image per page."""

import argparse
import io
from pathlib import Path

from PIL import Image, ImageOps
from reportlab.lib.pagesizes import A3, A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas


def export(images, paper, orientation, margin, output):
    if output.suffix.lower() != ".pdf" or output.exists():
        raise ValueError("请指定新的 .pdf 文件，不覆盖已有文件")
    if not 0 <= margin < min(paper) / (2 * mm):
        raise ValueError("边距须为非负数，并小于纸张短边的一半")

    buffer = io.BytesIO()
    pdf = Canvas(buffer, pagesize=paper, invariant=True)
    pdf.setTitle("Printable diagrams")
    for number, path in enumerate(images, 1):
        with Image.open(path, formats=("PNG", "JPEG")) as source:
            if getattr(source, "is_animated", False):
                raise ValueError(f"第 {number} 页需要静态图")
            image = ImageOps.exif_transpose(source).convert("RGBA")
        horizontal = orientation == "landscape" or (
            orientation == "auto" and image.width > image.height
        )
        width, height = landscape(paper) if horizontal else paper
        scale = min((width - 2 * margin * mm) / image.width,
                    (height - 2 * margin * mm) / image.height)
        w, h = image.width * scale, image.height * scale
        page = Image.new("RGB", image.size, "white")
        page.paste(image, mask=image.getchannel("A"))
        pdf.setPageSize((width, height))
        pdf.drawImage(ImageReader(page), (width - w) / 2, (height - h) / 2, w, h)
        pdf.showPage()
        dpi = round(72 / scale)
        note = "，低于 300 dpi，请复核清晰度" if dpi < 300 else ""
        print(f"第 {number} 页 {width/mm:.0f} × {height/mm:.0f} mm，约 {dpi} dpi{note}")
    pdf.save()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(buffer.getbuffer())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("--paper", choices=("A3", "A4"), default="A4")
    parser.add_argument("--orientation", choices=("auto", "portrait", "landscape"), default="auto")
    parser.add_argument("--margin-mm", type=float, default=10)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        export(args.images, A3 if args.paper == "A3" else A4,
               args.orientation, args.margin_mm, args.output)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
