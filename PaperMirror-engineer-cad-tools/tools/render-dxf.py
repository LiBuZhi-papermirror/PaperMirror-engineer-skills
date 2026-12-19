"""Render a DXF modelspace or layout to PNG, PDF or SVG for visual review. Read-only."""
import argparse
import fnmatch
import sys
from pathlib import Path

import ezdxf
from ezdxf import recover

FORMATS = (".png", ".pdf", ".svg")


def matches_any(name, patterns):
    return any(fnmatch.fnmatchcase(name.casefold(), pattern.casefold()) for pattern in patterns)


def parse_patterns(text):
    return [item.strip() for item in text.split(",") if item.strip()]


def parse_box(text):
    parts = [float(item) for item in text.split(",")]
    if len(parts) != 4 or parts[0] >= parts[2] or parts[1] >= parts[3]:
        raise argparse.ArgumentTypeError("bbox expects xmin,ymin,xmax,ymax")
    return parts


def select_layout(doc, name):
    if not name or name.casefold() == "model":
        return doc.modelspace()
    if name not in doc.layouts.names():
        raise ValueError(f"Layout not found: {name}")
    return doc.layouts.get(name)


def filter_layers(layout, keep, hide):
    """Remove entities on hidden layers from the in-memory copy only."""
    if not keep and not hide:
        return 0
    remove = []
    for entity in layout:
        name = entity.dxf.layer
        if (keep and not matches_any(name, keep)) or (hide and matches_any(name, hide)):
            remove.append(entity)
    for entity in remove:
        layout.delete_entity(entity)
    return len(remove)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Existing .dxf file; never modified")
    parser.add_argument("output", type=Path, help="New .png, .pdf or .svg file in an existing directory")
    parser.add_argument("--layout", help="Layout name; defaults to modelspace")
    parser.add_argument("--layers", help="Comma-separated layer wildcards to keep")
    parser.add_argument("--hide", help="Comma-separated layer wildcards to hide")
    parser.add_argument("--bbox", type=parse_box, help="Crop to xmin,ymin,xmax,ymax in drawing units")
    parser.add_argument("--size", default="16x10", help="Figure size in inches, WxH")
    parser.add_argument("--dpi", type=int, default=200)
    parser.add_argument("--dark", action="store_true", help="Light lines on a dark background")
    args = parser.parse_args()
    if args.output.suffix.lower() not in FORMATS or args.output.exists():
        parser.error("choose a new .png, .pdf or .svg output path")
    if not args.output.parent.is_dir():
        parser.error("the output directory must already exist")
    try:
        width, height = (float(item) for item in args.size.lower().split("x"))
    except ValueError:
        parser.error("--size expects WxH such as 16x10")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from ezdxf.addons.drawing import Frontend, RenderContext
        from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    except ImportError as error:
        parser.exit(1, f"Rendering needs matplotlib and a current ezdxf: {error}\n")

    try:
        doc, _ = recover.readfile(args.input)
        layout = select_layout(doc, args.layout)
        removed = filter_layers(layout, parse_patterns(args.layers or ""), parse_patterns(args.hide or ""))
    except (OSError, ValueError, KeyError, ezdxf.DXFError) as error:
        parser.exit(1, f"DXF rendering failed: {error}\n")

    plt.rcParams["font.sans-serif"] = [
        "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "SimHei",
        "Noto Sans CJK SC", "WenQuanYi Micro Hei", "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    try:
        config = None
        try:
            from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
            if args.dark:
                config = Configuration(background_policy=BackgroundPolicy.BLACK,
                                       color_policy=ColorPolicy.COLOR_SWAP_BW)
            else:
                config = Configuration(background_policy=BackgroundPolicy.WHITE)
        except ImportError:
            config = None
        ctx = RenderContext(doc)
        backend = MatplotlibBackend(ax)
        frontend = Frontend(ctx, backend, config=config) if config else Frontend(ctx, backend)
        frontend.draw_layout(layout, finalize=not args.bbox)
    except (ezdxf.DXFError, ValueError, TypeError, AttributeError) as error:
        parser.exit(1, f"DXF rendering failed: {error}\n")

    if args.bbox:
        ax.set_xlim(args.bbox[0], args.bbox[2])
        ax.set_ylim(args.bbox[1], args.bbox[3])
        ax.set_aspect("equal", adjustable="box")
    facecolor = "#000000" if args.dark else "#FFFFFF"
    try:
        fig.savefig(args.output, dpi=args.dpi, facecolor=facecolor)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not write {args.output}: {error}\n")

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"{args.output}: {layout.name}, {sum(1 for _ in layout)} entities, "
          f"{removed} hidden by layer filter")


if __name__ == "__main__":
    main()
