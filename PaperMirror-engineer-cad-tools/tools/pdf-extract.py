"""Extract vector lines and text from a PDF, render scanned pages, and check sheet sizes."""
import argparse
import json
import re
import sys
from pathlib import Path

PT_PER_INCH = 72
MM_PER_INCH = 25.4
SHEETS = {"A0": (1189, 841), "A1": (841, 594), "A2": (594, 420), "A3": (420, 297),
          "A4": (297, 210), "A5": (210, 148), "B0": (1414, 1000), "B1": (1000, 707),
          "B2": (707, 500), "B3": (500, 353), "B4": (353, 250)}


def parse_pages(text):
    pages = set()
    for item in text.split(","):
        item = item.strip()
        if not item:
            continue
        if "-" in item:
            start, end = (int(part) for part in item.split("-", 1))
            if start < 1 or end < start:
                raise ValueError(f"Invalid page range: {item}")
            pages.update(range(start, end + 1))
        else:
            page_num = int(item)
            if page_num < 1:
                raise ValueError(f"Invalid page number: {item}")
            pages.add(page_num)
    return sorted(pages)


def bezier(p0, p1, p2, p3, segments=8):
    points = [p0]
    for step in range(1, segments + 1):
        t = step / segments
        u = 1 - t
        points.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                       u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return list(zip(points, points[1:]))


def rect_lines(rect):
    corners = [(rect.x0, rect.y0), (rect.x1, rect.y0), (rect.x1, rect.y1), (rect.x0, rect.y1)]
    return list(zip(corners, corners[1:] + corners[:1]))


def quad_lines(quad):
    corners = [(quad.ul.x, quad.ul.y), (quad.ur.x, quad.ur.y), (quad.lr.x, quad.lr.y), (quad.ll.x, quad.ll.y)]
    return list(zip(corners, corners[1:] + corners[:1]))


def drawing_lines(page, transform):
    lines, curves = [], 0
    for path in page.get_drawings():
        width = path.get("width") or 0
        color = path.get("color")
        style = {"width_pt": round(width, 3), "color": color, "dashed": path.get("dashes") not in (None, "[] 0")}
        for item in path["items"]:
            segments = []
            if item[0] == "l":
                segments = [((item[1].x, item[1].y), (item[2].x, item[2].y))]
            elif item[0] == "c":
                segments = bezier((item[1].x, item[1].y), (item[2].x, item[2].y),
                                  (item[3].x, item[3].y), (item[4].x, item[4].y))
                curves += 1
            elif item[0] == "re":
                segments = rect_lines(item[1])
            elif item[0] == "qu":
                segments = quad_lines(item[1])
            for start, end in segments:
                start, end = transform(*start), transform(*end)
                length = ((start[0] - end[0]) ** 2 + (start[1] - end[1]) ** 2) ** 0.5
                if length > 0:
                    lines.append({"start": [round(start[0], 3), round(start[1], 3)],
                                  "end": [round(end[0], 3), round(end[1], 3)],
                                  "length": round(length, 3), **style})
    return lines, curves


def page_texts(page, transform, pattern):
    texts = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                text = span.get("text", "").strip()
                if not text or (pattern and not pattern.search(text)):
                    continue
                x0, y0, x1, y1 = span["bbox"]
                p0, p1 = transform(x0, y0), transform(x1, y1)
                texts.append({"text": text, "size_pt": round(span.get("size", 0), 2),
                              "font": span.get("font"), "color": span.get("color"),
                              "bbox": [round(min(p0[0], p1[0]), 3), round(min(p0[1], p1[1]), 3),
                                       round(max(p0[0], p1[0]), 3), round(max(p0[1], p1[1]), 3)],
                              "origin": [round(v, 3) for v in transform(*span.get("origin", (x0, y0)))]})
    return texts


def sheet_label(width_mm, height_mm, tolerance=3):
    long_side, short_side = max(width_mm, height_mm), min(width_mm, height_mm)
    for name, (w, h) in SHEETS.items():
        if abs(w - long_side) <= tolerance and abs(h - short_side) <= tolerance:
            orientation = "landscape" if width_mm >= height_mm else "portrait"
            return f"{name} {orientation}"
    return None


def rounded(value):
    return round(value, 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Existing PDF; never modified")
    parser.add_argument("--pages", default="", help="Page numbers like 1,3-5; default all")
    parser.add_argument("--min-length", type=float, default=0.5, help="Drop segments shorter than this (pt or mm)")
    parser.add_argument("--limit", type=int, default=20000, help="Max line records per page")
    parser.add_argument("--text", help="Regex; only matching text spans")
    parser.add_argument("--mm-per-pt", type=float, help="Convert coordinates to drawing mm at this ratio")
    parser.add_argument("--png", type=Path, help="Existing directory; render pages to PNG")
    parser.add_argument("--dpi", type=int, default=150, help="PNG resolution")
    parser.add_argument("--out", type=Path, help="Write JSON here instead of stdout")
    args = parser.parse_args()
    if args.out and args.out.exists():
        parser.error("choose a new --out path")
    if args.png and not args.png.is_dir():
        parser.error("--png needs an existing directory")
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
    except ImportError:
        parser.exit(1, "PDF reading needs PyMuPDF: pip install pymupdf\n")

    try:
        pattern = re.compile(args.text) if args.text else None
    except re.error as error:
        parser.error(f"invalid --text regex: {error}")
    try:
        wanted = parse_pages(args.pages)
    except ValueError as error:
        parser.error(str(error))
    factor = args.mm_per_pt
    pages, image_files = [], []
    try:
        document = fitz.open(args.input)
        for number, page in enumerate(document, start=1):
            if wanted and number not in wanted:
                continue
            width_pt, height_pt = page.rect.width, page.rect.height
            if factor:
                def transform(x, y, h=height_pt, f=factor):
                    return (x * f, (h - y) * f)
                unit = "mm"
            else:
                def transform(x, y):
                    return (x, y)
                unit = "pt"
            lines, curves = drawing_lines(page, transform)
            lines = [line for line in lines if line["length"] >= max(args.min_length, 0)]
            truncated = False
            if len(lines) > args.limit:
                lines, truncated = lines[:args.limit], True
            texts = page_texts(page, transform, pattern)
            width_mm, height_mm = width_pt / PT_PER_INCH * MM_PER_INCH, height_pt / PT_PER_INCH * MM_PER_INCH
            entry = {"page": number, "size_pt": [rounded(width_pt), rounded(height_pt)],
                     "size_mm": [rounded(width_mm), rounded(height_mm)],
                     "sheet": sheet_label(width_mm, height_mm), "rotation": page.rotation,
                     "unit": unit, "lines": len(lines), "curves_flattened": curves,
                     "lines_truncated": truncated, "vector_lines": lines, "texts": texts}
            xs = [c for line in lines for c in (line["start"][0], line["end"][0])]
            ys = [c for line in lines for c in (line["start"][1], line["end"][1])]
            if xs:
                entry["content_bbox"] = [rounded(min(xs)), rounded(min(ys)), rounded(max(xs)), rounded(max(ys))]
            if args.png:
                target = args.png / f"{args.input.stem}-p{number}.png"
                if target.exists():
                    parser.exit(1, f"choose a new --png directory; {target} exists\n")
                page.get_pixmap(dpi=args.dpi).save(target)
                entry["png"] = str(target)
                entry["png_px_per_unit"] = rounded(args.dpi / PT_PER_INCH / (factor or 1))
                image_files.append(target)
            pages.append(entry)
        document.close()
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"PDF reading failed: {error}\n")

    report = {"file": str(args.input), "pages": len(pages), "unit": "mm" if factor else "pt",
              "mm_per_pt": factor, "pages_detail": pages}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    payload = json.dumps(report, ensure_ascii=False, indent=1)
    if args.out:
        args.out.write_text(payload, encoding="utf-8")
        summary = "; ".join(f"p{p['page']} {p['sheet'] or 'custom'}: {p['lines']} lines, {len(p['texts'])} texts"
                            for p in pages)
        print(f"{args.out}: {summary}")
        if image_files:
            print(f"PNG: {len(image_files)} pages rendered")
    else:
        print(payload)


if __name__ == "__main__":
    main()
