"""Inspect an existing DXF and report layers, text, dimensions and geometry as JSON. Read-only."""
import argparse
import fnmatch
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import ezdxf
from ezdxf import bbox, recover

APPID = "ENGINEER"
UNITS = {0: "unitless", 1: "inch", 2: "foot", 3: "mile", 4: "mm", 5: "cm", 6: "m",
         7: "km", 8: "microinch", 9: "mil", 10: "yard", 11: "angstrom", 12: "nanometer",
         13: "micron", 14: "decimeter", 15: "decameter", 16: "hectometer", 17: "gigameter",
         18: "astronomical", 19: "light-year", 20: "parseck", 21: "us-survey-foot"}
DIM_TYPES = {0: "linear", 1: "aligned", 2: "angular", 3: "diameter", 4: "radius",
             5: "angular-3point", 6: "ordinate"}
TEXT_TYPES = {"TEXT", "MTEXT", "ATTRIB", "DIMENSION", "MULTILEADER"}
META_KEYS = ("ENGINEER_PROFILE", "ENGINEER_SHEET", "ENGINEER_VERSION")


def load(path):
    doc, auditor = recover.readfile(path)
    return doc, auditor


def rounded(value, digits=4):
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return round(value, digits)
    return value


def vec(point):
    if point is None:
        return None
    try:
        return [rounded(point[0]), rounded(point[1])]
    except (TypeError, IndexError):
        return None


def clean(data):
    if isinstance(data, dict):
        return {key: clean(value) for key, value in data.items() if value is not None}
    if isinstance(data, (list, tuple)):
        return [clean(value) for value in data]
    return rounded(data)


def entity_text(entity):
    kind = entity.dxftype()
    if kind == "TEXT":
        return entity.dxf.text
    if kind == "MTEXT":
        return entity.plain_text()
    if kind == "ATTRIB":
        return entity.dxf.text
    if kind == "DIMENSION":
        return rendered_dimension_text(entity)
    if kind == "MULTILEADER":
        try:
            return entity.context.mtext.default_content
        except (AttributeError, ezdxf.DXFError):
            return None
    return None


def rendered_dimension_text(dim):
    try:
        block = dim.get_geometry_block()
    except (AttributeError, ezdxf.DXFError, ValueError):
        return None
    if block is None:
        return None
    parts = []
    for entity in block:
        if entity.dxftype() == "MTEXT":
            parts.append(entity.plain_text())
        elif entity.dxftype() == "TEXT":
            parts.append(entity.dxf.text)
    return "".join(parts) or None


def geometry(entity, cache):
    kind = entity.dxftype()
    dxf = entity.dxf
    try:
        if kind == "LINE":
            start, end = vec(dxf.start), vec(dxf.end)
            dx, dy = dxf.end.x - dxf.start.x, dxf.end.y - dxf.start.y
            return {"start": start, "end": end,
                    "length": rounded(math.dist(dxf.start, dxf.end)),
                    "angle": rounded(math.degrees(math.atan2(dy, dx)), 3)}
        if kind == "LWPOLYLINE":
            points = [(point[0], point[1]) for point in entity.get_points("xy")]
            return {"points": [vec(p) for p in points], "closed": entity.closed,
                    "has_curves": any(point[0] for point in entity.get_points("b"))}
        if kind == "POLYLINE":
            return {"points": [vec(p) for p in entity.points()], "closed": entity.is_closed}
        if kind == "CIRCLE":
            return {"center": vec(dxf.center), "radius": dxf.radius}
        if kind == "ARC":
            return {"center": vec(dxf.center), "radius": dxf.radius,
                    "start_angle": dxf.start_angle, "end_angle": dxf.end_angle}
        if kind == "ELLIPSE":
            return {"center": vec(dxf.center), "major_axis": vec(dxf.major_axis), "ratio": dxf.ratio}
        if kind == "SPLINE":
            return {"degree": dxf.degree, "control_points": len(entity.control_points),
                    "fit_points": len(entity.fit_points)}
        if kind == "POINT":
            return {"location": vec(dxf.location)}
        if kind == "INSERT":
            attribs = {att.dxf.tag: att.dxf.text for att in entity.attribs}
            return {"block": dxf.name, "insert": vec(dxf.insert), "rotation": dxf.rotation,
                    "scale": [dxf.xscale, dxf.yscale], "attribs": attribs or None}
        if kind == "TEXT":
            return {"insert": vec(dxf.insert), "height": dxf.height, "rotation": dxf.rotation,
                    "style": dxf.style, "align_point": vec(dxf.align_point)}
        if kind == "MTEXT":
            return {"insert": vec(dxf.insert), "height": dxf.char_height,
                    "rotation": dxf.rotation, "style": dxf.style, "width": dxf.get("width")}
        if kind == "DIMENSION":
            base_type = dxf.dimtype & 7
            return {"dim_type": DIM_TYPES.get(base_type, str(base_type)),
                    "measurement": rounded(entity.get_measurement(), 3),
                    "override_text": dxf.text, "rendered_text": rendered_dimension_text(entity),
                    "style": dxf.dimstyle, "defpoints": [vec(dxf.defpoint), vec(dxf.get("defpoint2")),
                                                         vec(dxf.get("defpoint3"))]}
        if kind == "HATCH":
            return {"pattern": entity.dxf.pattern_name, "solid": entity.dxf.solid_fill,
                    "boundary_paths": len(entity.paths)}
        if kind == "LEADER":
            return {"vertices": [vec(p) for p in entity.vertices]}
    except (ezdxf.DXFError, ValueError, TypeError, IndexError, ZeroDivisionError) as error:
        return {"error": str(error)}
    return None


def bounds_of(entity, cache):
    try:
        box = bbox.extents([entity], cache=cache)
    except (ezdxf.DXFError, ValueError, TypeError, AttributeError):
        return None
    if not box.has_data:
        return None
    return [box.extmin.x, box.extmin.y, box.extmax.x, box.extmax.y]


def intersects(a, b):
    return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])


def matches_any(name, patterns):
    return any(fnmatch.fnmatchcase(name.casefold(), pattern.casefold()) for pattern in patterns)


def color_of(entity, layer_colors):
    color = entity.dxf.get("color", 256)
    if color == 256:
        aci = layer_colors.get(entity.dxf.layer, 7)
        return f"BYLAYER({aci})"
    if color == 0:
        return "BYBLOCK"
    if color < 0:
        return "BYBLOCK"
    return color


def audit_report(auditor):
    errors = [item.message for item in auditor.errors]
    fixes = [item.message for item in auditor.fixes]
    return {"errors": len(errors), "fixes": len(fixes),
            "error_messages": errors[:30], "fix_messages": fixes[:30]}


def describe_layouts(doc):
    result = []
    for name in doc.layouts.names():
        layout = doc.layouts.get(name)
        result.append({"name": name, "modelspace": not layout.is_any_paperspace,
                       "entities": sum(1 for _ in layout),
                       "paper_mm": [rounded(layout.dxf.paper_width, 1), rounded(layout.dxf.paper_height, 1)],
                       "plot_scale": [layout.dxf.scale_numerator, layout.dxf.scale_denominator],
                       "plot_paper": layout.dxf.get("paper_width", 0) > 0})
    return result


def summarize(doc, auditor, layer_counts, type_counts, block_inserts, tracked, text_sample):
    layer_colors = {layer.dxf.name: layer.dxf.color for layer in doc.layers}
    meta = doc.ezdxf_metadata()
    layers = []
    for layer in doc.layers:
        layers.append({"name": layer.dxf.name, "color": layer.dxf.color,
                       "linetype": layer.dxf.linetype, "lineweight": layer.dxf.lineweight,
                       "on": layer.is_on(), "frozen": layer.is_frozen(), "locked": layer.is_locked(),
                       "plot": layer.dxf.plot, "entities": layer_counts.get(layer.dxf.name, 0)})
    blocks = []
    for block in doc.blocks:
        name = block.name
        if name.startswith("*"):
            continue
        blocks.append({"name": name, "inserts": block_inserts.get(name, 0),
                       "entities": sum(1 for _ in block)})
    return {
        "dxf_version": doc.dxfversion,
        "units": doc.units, "units_name": UNITS.get(doc.units, "unknown"),
        "measurement": "metric" if doc.header.get("$MEASUREMENT", 0) == 1 else "imperial",
        "engineer_metadata": {key: meta.get(key) for key in META_KEYS},
        "layouts": describe_layouts(doc),
        "layers": layers,
        "linetypes": [lt.dxf.name for lt in doc.linetypes],
        "text_styles": [{"name": st.dxf.name, "font": st.dxf.font, "bigfont": st.dxf.bigfont}
                        for st in doc.styles],
        "dimstyles": [ds.dxf.name for ds in doc.dimstyles],
        "blocks": blocks,
        "entity_count": sum(type_counts.values()),
        "by_type": dict(sorted(type_counts.items())),
        "tracked_count": len(tracked),
        "audit": audit_report(auditor),
        "text_sample": text_sample,
    }


def parse_pages(text):
    return [item for item in text.split(",") if item]


def parse_box(text):
    parts = [float(item) for item in text.split(",")]
    if len(parts) != 4 or parts[0] >= parts[2] or parts[1] >= parts[3]:
        raise argparse.ArgumentTypeError("bbox expects xmin,ymin,xmax,ymax")
    return parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Existing .dxf file; never modified")
    parser.add_argument("--layout", help="Layout name; defaults to modelspace")
    parser.add_argument("--entities", action="store_true", help="Include per-entity records (filtered)")
    parser.add_argument("--layer", action="append", default=[], help="Layer wildcard, repeatable")
    parser.add_argument("--type", action="append", default=[], help="DXF type or comma list, repeatable")
    parser.add_argument("--bbox", type=parse_box, help="Only entities intersecting xmin,ymin,xmax,ymax")
    parser.add_argument("--near", help="x,y with --radius, only entities near this point")
    parser.add_argument("--radius", type=float)
    parser.add_argument("--text", help="Regex; only text-bearing entities whose text matches")
    parser.add_argument("--limit", type=int, default=3000, help="Max entity and tracked records")
    parser.add_argument("--text-sample", type=int, default=40, help="Text lines listed in the summary")
    parser.add_argument("--out", type=Path, help="Write JSON here instead of stdout")
    args = parser.parse_args()
    if args.out and args.out.exists():
        parser.error("choose a new --out path")

    types = {item.upper() for entry in args.type for item in parse_pages(entry.upper())}
    layers = args.layer
    try:
        text_pattern = re.compile(args.text) if args.text else None
    except re.error as error:
        parser.error(f"invalid --text regex: {error}")
    needs_bounds = bool(args.bbox or (args.near and args.radius))
    near_box = None
    if args.near:
        if not args.radius:
            parser.error("--near requires --radius")
        x, y = (float(item) for item in args.near.split(","))
        near_box = [x - args.radius, y - args.radius, x + args.radius, y + args.radius]

    try:
        doc, auditor = load(args.input)
        layout = doc.layouts.get(args.layout) if args.layout else doc.modelspace()
    except (OSError, KeyError, ezdxf.DXFError) as error:
        parser.exit(1, f"DXF inspection failed: {error}\n")

    layer_colors = {layer.dxf.name: layer.dxf.color for layer in doc.layers}
    has_appid = APPID in doc.appids
    cache = bbox.Cache()
    type_counts, layer_counts, block_inserts = Counter(), Counter(), Counter()
    tracked, records, texts = [], [], []

    def within_filters(entity, kind):
        if types and kind not in types:
            return False
        if layers and not matches_any(entity.dxf.layer, layers):
            return False
        if text_pattern and (kind not in TEXT_TYPES or not text_pattern.search(entity_text(entity) or "")):
            return False
        box = None
        if needs_bounds:
            box = bounds_of(entity, cache)
            if box is None:
                return False
            if args.bbox and not intersects(box, args.bbox):
                return False
            if near_box and not intersects(box, near_box):
                return False
        return True

    for entity in layout:
        kind = entity.dxftype()
        type_counts[kind] += 1
        layer_counts[entity.dxf.layer] += 1
        if kind == "INSERT":
            block_inserts[entity.dxf.name] += 1
        if has_appid and entity.has_xdata(APPID):
            tags = entity.get_xdata(APPID)
            values = [tag.value for tag in tags if tag.code == 1000]
            if len(values) == 3 and len(tracked) < args.limit:
                tracked.append({"id": values[0], "role": values[1], "source": values[2],
                                "handle": entity.dxf.handle, "type": kind, "layer": entity.dxf.layer})
        if kind in TEXT_TYPES and len(texts) < args.text_sample:
            text = entity_text(entity)
            if text:
                texts.append({"text": text, "layer": entity.dxf.layer, "type": kind,
                              "handle": entity.dxf.handle})
        if args.entities and len(records) < args.limit and within_filters(entity, kind):
            record = {"handle": entity.dxf.handle, "type": kind, "layer": entity.dxf.layer,
                      "color": color_of(entity, layer_colors),
                      "linetype": entity.dxf.get("linetype", "BYLAYER"),
                      "geometry": geometry(entity, cache)}
            if args.bbox or near_box:
                record["bbox"] = bounds_of(entity, cache)
            records.append(record)

    report = summarize(doc, auditor, layer_counts, type_counts, block_inserts, tracked, texts)
    report["file"] = str(args.input)
    report["inspected_layout"] = layout.name
    if args.entities:
        report["entities"] = records
        report["entities_truncated"] = len(records) >= args.limit
    report["tracked_truncated"] = len(tracked) >= args.limit
    report["tracked"] = tracked
    payload = json.dumps(clean(report), ensure_ascii=False, indent=1)

    if args.out:
        args.out.write_text(payload, encoding="utf-8")
        print(f"{args.out}: {report['entity_count']} entities in {layout.name}, "
              f"{len(records)} records, {len(tracked)} tracked")
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(payload)


if __name__ == "__main__":
    main()
