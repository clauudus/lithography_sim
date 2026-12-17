# -*- coding: utf-8 -*-
"""
Command line interface.

Examples
--------
    python -m litho_sim                                  # asks you what to print
    python -m litho_sim --pattern circle --size 20
    python -m litho_sim --pattern square --size 30 --save square.png --no-show
    python -m litho_sim --dxf my_design.dxf
"""

import argparse
import sys

import matplotlib.pyplot as plt

from .patterns import DEFAULT_WAFER_SIZE, PATTERNS, make_pattern

SIZE_LABELS = {
    "circle": "radius",
    "square": "side length",
    "triangle": "height",
}


def plot_wafer(wafer, title):
    """Draw the wafer and return the matplotlib figure."""
    fig, ax = plt.subplots()
    ax.imshow(wafer, cmap="gray", origin="lower")
    ax.set_title(title)
    ax.set_xlabel("x (pixels)")
    ax.set_ylabel("y (pixels)")
    return fig


def build_parser():
    parser = argparse.ArgumentParser(
        prog="litho_sim",
        description="Print a simple pattern on a simulated wafer.",
    )
    parser.add_argument("--pattern", choices=sorted(PATTERNS),
                        help="shape to print (asked interactively if missing)")
    parser.add_argument("--size", type=int,
                        help="radius (circle), side length (square) or height (triangle)")
    parser.add_argument("--wafer-size", type=int, default=DEFAULT_WAFER_SIZE,
                        help=f"wafer width/height in pixels (default {DEFAULT_WAFER_SIZE})")
    parser.add_argument("--dxf", help="print a pattern from a .dxf file instead")
    parser.add_argument("--save", metavar="FILE", help="save the picture to FILE")
    parser.add_argument("--no-show", action="store_true",
                        help="do not open a plot window")
    return parser


def _ask_pattern_and_size(args):
    if args.pattern is None:
        args.pattern = input(f"Choose a pattern ({', '.join(PATTERNS)}): ").strip().lower()
    if args.pattern not in PATTERNS:
        raise ValueError(
            f"Unknown pattern {args.pattern!r}. Choose one of: {', '.join(PATTERNS)}."
        )
    if args.size is None:
        label = SIZE_LABELS[args.pattern]
        args.size = int(input(f"Introduce the desired {label} for the {args.pattern}: "))


def main(argv=None):
    args = build_parser().parse_args(argv)

    try:
        if args.dxf:
            from .cad import dxf_to_wafer
            wafer = dxf_to_wafer(args.dxf, args.wafer_size)
            title = f"Lithography pattern simulation on wafer (from {args.dxf})"
        else:
            _ask_pattern_and_size(args)
            wafer = make_pattern(args.pattern, args.size, args.wafer_size)
            title = f"Lithography pattern simulation on wafer (pattern={args.pattern})"
    except (ValueError, ImportError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    fig = plot_wafer(wafer, title)
    if args.save:
        fig.savefig(args.save, dpi=150, bbox_inches="tight")
        print(f"Saved {args.save}")
    if not args.no_show:
        plt.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())
