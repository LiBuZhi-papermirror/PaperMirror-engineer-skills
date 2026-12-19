"""Write confirmed 2D drawing geometry and isolate model-space edits by Agent role."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import tempfile

import ezdxf
from ezdxf.lldxf.validator import is_valid_layer_name

APPID = "ENGINEER"
UNITS = {"mm": 4, "cm": 5, "m": 6}
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}")
FONT_FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\.(?:ttf|otf|shx)", re.IGNORECASE)
LINETYPE_PATTERNS = {
    "CENTER": [2.0, 1.25, -0.25, 0.25, -0.25],
    "DASHED": [0.6, 0.2, -0.4],
    "HIDDEN": [0.3, 0.2, -0.1],
}
TEXT_ALIGNS = {"left": 0, "center": 1, "right": 2}


def ensure_linetype(doc, name):
    if name == "CONTINUOUS" or name in doc.linetypes:
        return name
    pattern = LINETYPE_PATTERNS.get(name)
    if pattern is None:
        raise ValueError(f"Linetype {name} is not loaded and has no built-in pattern")
    doc.linetypes.add(name, pattern=pattern)
    return name


def color_value(value):
    if type(value) is not int or not 1 <= value <= 255:
        raise ValueError(f"color must be an ACI index between 1 and 255, got {value!r}")
    return value


def read_json(path):
    with path.open(encoding="utf-8-sig") as reader:
        return json.load(reader)


def identifier(value, field):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f"{field} must be a stable ASCII identifier")
    return value


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"Expected a finite number, got {value!r}")
    return value


def positive(value):
    if number(value) <= 0:
        raise ValueError("Size must be positive")
    return value


def point(value):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("A point must contain exactly two coordinates")
    return tuple(number(component) for component in value)


def simple_text(value, field):
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 for c in value):
        raise ValueError(f"{field} must be nonempty single-line text")
    return value


def stored_entities(doc):
    result = {}
    for entity in doc.modelspace():
        if not entity.has_xdata(APPID):
            continue
        tags = entity.get_xdata(APPID)
        if len(tags) != 3 or any(tag.code != 1000 for tag in tags):
            raise ValueError("Invalid ENGINEER entity metadata")
        name, role, source = (tag.value for tag in tags)
        identifier(name, "entity id")
        if name in result:
            raise ValueError(f"Duplicate entity id: {name}")
        result[name] = (entity, role, source)
    return result


def text_style(doc, font, previous):
    if font is None:
        if previous is not None and previous.dxftype() == "TEXT":
            return previous.dxf.style
        return "Standard"
    if not isinstance(font, str) or not FONT_FILENAME.fullmatch(font):
        raise ValueError("font must be a project font filename ending in .ttf, .otf or .shx")
    name = f"ENGINEER_{font}"
    if name not in doc.styles:
        doc.styles.new(name, dxfattribs={"font": font})
    elif doc.styles.get(name).dxf.font.casefold() != font.casefold():
        raise ValueError(f"The existing style {name} uses a different font")
    return name


def draw_entity(doc, spec, previous):
    if spec.get("layer") is None:
        raise ValueError(f"{spec['id']}: layer is missing and the role has no default layer")
    layer = simple_text(spec["layer"], "layer")
    if not is_valid_layer_name(layer):
        raise ValueError(f"Invalid layer name: {layer}")
    if layer not in doc.layers:
        layer_attribs = {"color": spec["color"]} if spec.get("color") is not None else {}
        doc.layers.new(layer, dxfattribs=layer_attribs)
    attributes = {"layer": layer}
    if spec.get("linetype"):
        attributes["linetype"] = ensure_linetype(doc, simple_text(spec["linetype"], "linetype"))
    if spec.get("color") is not None:
        attributes["color"] = color_value(spec["color"])
    target = doc.modelspace()
    kind = spec["kind"]

    if kind == "line":
        start, end = point(spec["start"]), point(spec["end"])
        if start == end:
            raise ValueError("Line start and end coincide")
        return target.add_line(start, end, dxfattribs=attributes)
    if kind == "polyline":
        vertices = [point(item) for item in spec["points"]]
        closed = spec.get("closed", False)
        if type(closed) is not bool or len(set(vertices)) < (3 if closed else 2):
            raise ValueError("Polyline has too few distinct vertices or invalid closure")
        if any(a == b for a, b in zip(vertices, vertices[1:])) or (closed and vertices[0] == vertices[-1]):
            raise ValueError("Remove repeated adjacent or closing polyline vertices")
        return target.add_lwpolyline(vertices, close=closed, dxfattribs=attributes)
    if kind == "circle":
        return target.add_circle(point(spec["center"]), positive(spec["radius"]), dxfattribs=attributes)
    if kind == "arc":
        start, end = number(spec["start_angle"]), number(spec["end_angle"])
        if (end - start) % 360 == 0:
            raise ValueError("Arc sweep is zero or full circle")
        return target.add_arc(point(spec["center"]), positive(spec["radius"]), start, end, dxfattribs=attributes)
    if kind == "text":
        align = spec.get("align", "left")
        if align not in TEXT_ALIGNS:
            raise ValueError(f"align must be one of {sorted(TEXT_ALIGNS)}")
        insert = point(spec["at"])
        return target.add_text(
            simple_text(spec["text"], "text"),
            height=positive(spec["height"]),
            rotation=number(spec.get("rotation", 0)),
            dxfattribs={
                **attributes,
                "insert": insert,
                "align_point": insert,
                "halign": TEXT_ALIGNS[align],
                "style": text_style(doc, spec.get("font"), previous),
            },
        )
    if kind == "dimension":
        if "Standard" not in doc.dimstyles:
            doc.dimstyles.new("Standard")
        start, end = point(spec["start"]), point(spec["end"])
        angle = number(spec.get("angle", 0))
        radians = math.radians(angle)
        projected = (end[0] - start[0]) * math.cos(radians) + (end[1] - start[1]) * math.sin(radians)
        if math.isclose(projected, 0, abs_tol=1e-9):
            raise ValueError("Dimension has zero length along the requested axis")
        dim = target.add_linear_dim(
            base=point(spec["base"]), p1=start, p2=end, angle=angle, dimstyle="Standard",
            override={"dimtxt": positive(spec["height"]), "dimasz": positive(spec["height"])},
            dxfattribs=attributes,
        )
        dim.render()
        return dim.dimension
    raise ValueError(f"Unsupported entity kind: {kind}")


def validate_specs(specs, roles, owner):
    if not isinstance(specs, list):
        raise ValueError("entities must be an array")
    result = {}
    for spec in specs:
        name = identifier(spec["id"], "entity id")
        role = spec["role"]
        if name in result:
            raise ValueError(f"Duplicate entity id: {name}")
        if role not in roles or (owner and role != owner):
            raise ValueError(f"{name}: role {role!r} is outside the requested scope")
        source = simple_text(spec["source"], "source")
        if len(source.encode("utf-8")) > 240:
            raise ValueError(f"{name}: shorten source reference to 240 UTF-8 bytes")
        result[name] = spec
    return result


def make_drawing(profiles, plan, base, owner):
    profile_id = identifier(plan["profile"], "profile")
    sheet = identifier(plan["sheet"], "sheet")
    version = identifier(plan["version"], "version")
    units = UNITS[plan["units"]]
    matching = [row for row in profiles if row["id"] == profile_id]
    if len(matching) != 1:
        raise ValueError("The profile id must identify one classification rule")
    role_defaults = {row["id"]: row for row in matching[0]["roles"]}
    specs = validate_specs(plan["entities"], set(role_defaults), owner)
    for spec in specs.values():
        default = role_defaults[spec["role"]]
        for field in ("layer", "linetype", "color"):
            spec.setdefault(field, default.get(field))
    removals = plan.get("remove", [])
    if not isinstance(removals, list) or len(set(removals)) != len(removals):
        raise ValueError("remove must be an array of unique ids")
    remove_ids = {identifier(name, "removed entity id") for name in removals}
    if remove_ids & specs.keys() or not (specs or remove_ids):
        raise ValueError("Provide changes without overlap between upserts and removals")

    doc = ezdxf.readfile(base) if base else ezdxf.new("R2013")
    meta = doc.ezdxf_metadata()
    identity = {"ENGINEER_PROFILE": profile_id, "ENGINEER_SHEET": sheet}
    old = stored_entities(doc)
    if base:
        base_version = identifier(plan["base_version"], "base version")
        if base_version == version or not old or APPID not in doc.appids:
            raise ValueError("Use a managed baseline and a distinct output version")
        if any(meta.get(key) != value for key, value in identity.items()):
            raise ValueError("Baseline profile or sheet does not match")
        if meta.get("ENGINEER_VERSION") != base_version or doc.units != units:
            raise ValueError("Baseline version or units do not match")
        if any(name not in old for name in remove_ids):
            raise ValueError("Every removed id must exist in the baseline")
        for name in (specs.keys() | remove_ids) & old.keys():
            if old[name][1] != owner:
                raise ValueError(f"Refusing to revise another role's entity: {name}")
    else:
        if remove_ids or "base_version" in plan:
            raise ValueError("Removals and base_version require --base and --role")
        doc.units = units
        doc.header["$MEASUREMENT"] = 1
        doc.header["$LTSCALE"] = positive(plan["ltscale"]) if "ltscale" in plan else 1.0
        doc.appids.new(APPID)

    for name, spec in specs.items():
        previous = old[name][0] if name in old else None
        entity = draw_entity(doc, spec, previous)
        entity.set_xdata(APPID, [(1000, value) for value in (name, spec["role"], spec["source"])])
    for name in (specs.keys() | remove_ids) & old.keys():
        doc.modelspace().delete_entity(old[name][0])

    for key, value in identity.items():
        meta[key] = value
    meta["ENGINEER_VERSION"] = version
    expected = set(old).difference(remove_ids).union(specs)
    return doc, expected


def publish(doc, expected, output):
    if output.suffix.lower() != ".dxf" or output.exists():
        raise ValueError("Choose a new .dxf output path")
    temp = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".dxf", dir=output.parent, delete=False) as file:
            temp = Path(file.name)
        doc.saveas(temp)
        reopened = ezdxf.readfile(temp)
        audit = reopened.audit()
        if audit.errors or audit.fixes or set(stored_entities(reopened)) != expected:
            raise ValueError("The exported drawing failed DXF audit or entity-id round trip")
        try:
            os.link(temp, output)
        except OSError:
            if output.exists():
                raise ValueError("Choose a new .dxf output path")
            os.replace(temp, output)
    finally:
        if temp:
            temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", type=Path, help="The Skill's references/drawing-types.json")
    parser.add_argument("plan", type=Path, help="JSON containing confirmed drawing entities")
    parser.add_argument("output", type=Path, help="New .dxf path, in an existing directory")
    parser.add_argument("--base", type=Path, help="Managed DXF from which to make a revision")
    parser.add_argument("--role", help="Limit changes to this Agent role (required with --base)")
    args = parser.parse_args()
    if bool(args.base) != bool(args.role):
        parser.error("--base and --role must be used together")

    try:
        doc, expected = make_drawing(read_json(args.profiles), read_json(args.plan), args.base, args.role)
        publish(doc, expected, args.output)
    except (OSError, KeyError, TypeError, ValueError, AttributeError, ezdxf.DXFError) as error:
        parser.exit(1, f"DXF export failed: {error}\n")
    print(f"{args.output}: {len(expected)} tracked model-space entities")


if __name__ == "__main__":
    main()
