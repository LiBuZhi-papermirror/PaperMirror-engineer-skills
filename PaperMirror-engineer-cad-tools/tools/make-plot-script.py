"""Generate an AutoCAD script that plots layouts of one DWG to PDF, for accoreconsole -s."""
import argparse
import sys
from pathlib import Path

AREAS = {"E": "Extents", "W": "Window", "D": "Display", "L": "Layout", "V": "View"}


def parse_scale(text):
    if text.casefold() == "fit":
        return "F"
    parts = text.split(":")
    if len(parts) != 2 or not all(part.strip().isdigit() and int(part) > 0 for part in parts):
        raise argparse.ArgumentTypeError("scale expects 1:100, 10:1 or fit")
    return f"{parts[0].strip()}:{parts[1].strip()}"


def parse_window(text):
    parts = [float(item) for item in text.split(",")]
    if len(parts) != 4 or parts[0] >= parts[2] or parts[1] >= parts[3]:
        raise argparse.ArgumentTypeError("window expects xmin,ymin,xmax,ymax in drawing units")
    return parts


def simple_block(layout, output):
    return ["_.-PLOT", "N", layout, output.as_posix(), ""]


def detailed_block(args, layout, output):
    area = args.area.upper()
    lines = ["_.-PLOT", "Y", layout, args.device, args.paper, "M", args.orientation, "N", area]
    if area == "W":
        window = args.window
        lines += [f"{window[0]},{window[1]}", f"{window[2]},{window[3]}"]
    lines += [args.scale, "C", "Y", args.style_table or ".", "Y" if args.lineweights else "N",
              "A", output.as_posix(), "N", "Y"]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drawing", type=Path, help="DWG or DXF opened by accoreconsole -i")
    parser.add_argument("--layout", action="append", required=True,
                        help="Layout name; repeat for several layouts. Use Model for modelspace")
    parser.add_argument("--out-dir", type=Path, required=True, help="Existing directory for PDFs")
    parser.add_argument("--name", action="append", default=[],
                        help="PDF base name per layout, in the same order; defaults to the layout name")
    parser.add_argument("--mode", choices=("simple", "detailed"), default="simple",
                        help="simple uses the page setup saved in each layout")
    parser.add_argument("--device", default="DWG To PDF.pc3", help="detailed mode: printer config name")
    parser.add_argument("--paper", default="ISO full bleed A3 (420.00 x 297.00 MM)",
                        help="detailed mode: paper size exactly as listed in the .pc3")
    parser.add_argument("--orientation", choices=("L", "P"), default="L")
    parser.add_argument("--area", choices=tuple(AREAS), default="E",
                        help="detailed mode: plot area (Extents, Window, Display, Layout)")
    parser.add_argument("--window", type=parse_window, help="detailed mode: xmin,ymin,xmax,ymax with --area W")
    parser.add_argument("--scale", type=parse_scale, default="1:1",
                        help="detailed mode: 1:100, 10:1 or fit")
    parser.add_argument("--style-table", default="", help="detailed mode: plot style table, e.g. monochrome.ctb")
    parser.add_argument("--lineweights", action="store_true", help="detailed mode: plot with lineweights")
    parser.add_argument("--answers", type=Path, help="Own answer file, one answer per line, replacing detailed mode")
    parser.add_argument("--script", type=Path, required=True, help="New .scr path in an existing directory")
    args = parser.parse_args()

    if args.script.suffix.lower() != ".scr" or args.script.exists():
        parser.error("choose a new .scr script path")
    if not args.script.parent.is_dir() or not args.out_dir.is_dir():
        parser.error("the script and --out-dir directories must already exist")
    if args.name and len(args.name) != len(args.layout):
        parser.error("--name must be given once per --layout")
    if args.area == "W" and not args.window and not args.answers:
        parser.error("--area W needs --window")
    names = args.name or [layout.replace(" ", "_") for layout in args.layout]
    ascii_paths = all(str(path).isascii() for path in [args.out_dir, args.script])

    lines = []
    if args.answers:
        template = args.answers.read_text(encoding="utf-8").splitlines()
    outputs = []
    for layout, name in zip(args.layout, names):
        output = args.out_dir / f"{name}.pdf"
        outputs.append(output)
        if args.answers:
            lines += [line.replace("{layout}", layout).replace("{pdf}", output.as_posix()) for line in template]
        elif args.mode == "simple":
            lines += simple_block(layout, output)
        else:
            lines += detailed_block(args, layout, output)
    lines += ["_.QUIT", "Y"]
    script_text = "\n".join(lines) + "\n"
    ascii_content = script_text.isascii()
    args.script.write_text(script_text, encoding="utf-8")

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for output in outputs:
        print(f"PDF: {output}")
    print(f"script: {args.script}")
    print(f'run: accoreconsole.exe -i "{args.drawing}" -s "{args.script}" -l en-US')
    if not ascii_paths or not ascii_content:
        print("warning: script or paths contain non-ASCII characters; older AutoCAD versions may require ASCII-only paths and layout names")
    if args.mode == "simple" and not args.answers:
        print("note: simple mode relies on the page setup saved in each layout (device, paper, scale)")
    if args.mode == "detailed" and not args.answers:
        print("note: detailed prompts follow AutoCAD 2021; verify once on the target version, or use --answers")


if __name__ == "__main__":
    main()
