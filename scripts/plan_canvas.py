#!/usr/bin/env python3
"""Plan a publication canvas for a regular scientific figure panel grid."""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction


def parse_aspect(value: str) -> float:
    text = value.strip()
    try:
        if ":" in text:
            left, right = text.split(":", 1)
            width, height = float(left), float(right)
        else:
            width, height = float(text), 1.0
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "cell aspect must be a number such as 1.0 or a ratio such as 4:3"
        ) from exc
    if width <= 0 or height <= 0:
        raise argparse.ArgumentTypeError("cell aspect values must be positive")
    return width / height


def compact(value: float):
    rounded = round(value, 3)
    if math.isclose(rounded, round(rounded), abs_tol=1e-9):
        return int(round(rounded))
    return rounded


def ratio_label(width: float, height: float) -> str:
    ratio = Fraction(width / height).limit_denominator(100)
    return f"{ratio.numerator}:{ratio.denominator}"


def compute_plan(
    rows: int,
    cols: int,
    width_mm: float,
    cell_aspect: float,
    margin_mm: float,
    gutter_mm: float,
    label_band_mm: float,
    extra_height_mm: float,
    max_height_mm: float,
    dpi: int,
    units_per_mm: int,
    min_cell_width_mm: float,
):
    if rows < 1 or cols < 1:
        raise ValueError("rows and cols must be at least 1")
    if min(width_mm, margin_mm, gutter_mm, label_band_mm, extra_height_mm, max_height_mm, min_cell_width_mm) < 0:
        raise ValueError("dimensions must not be negative")
    if dpi < 1 or units_per_mm < 1:
        raise ValueError("dpi and units-per-mm must be positive")

    cell_width = (width_mm - 2 * margin_mm - (cols - 1) * gutter_mm) / cols
    if cell_width <= 0:
        raise ValueError("canvas width leaves no positive space for panel columns")
    cell_height = cell_width / cell_aspect
    content_height = (
        2 * margin_mm
        + rows * cell_height
        + (rows - 1) * gutter_mm
        + rows * label_band_mm
        + extra_height_mm
    )

    warnings = []
    if cell_width < min_cell_width_mm:
        warnings.append(
            f"cell width {cell_width:.2f} mm is below the {min_cell_width_mm:.2f} mm planning threshold"
        )
    if content_height > max_height_mm:
        warnings.append(
            f"canvas height {content_height:.2f} mm exceeds the {max_height_mm:.2f} mm planning limit"
        )

    width_px = int(round(width_mm / 25.4 * dpi))
    height_px = int(round(content_height / 25.4 * dpi))
    view_width = compact(width_mm * units_per_mm)
    view_height = compact(content_height * units_per_mm)

    return {
        "schema_version": "scientific-figure-canvas-plan/v1",
        "status": "ok" if not warnings else "warning",
        "warnings": warnings,
        "canvas": {
            "width_mm": compact(width_mm),
            "height_mm": compact(content_height),
            "aspect_ratio": ratio_label(width_mm, content_height),
            "width_px": width_px,
            "height_px": height_px,
            "dpi": dpi,
            "fits_recommended_limits": not warnings,
        },
        "grid": {
            "rows": rows,
            "cols": cols,
            "panel_count": rows * cols,
            "cell_width_mm": compact(cell_width),
            "cell_height_mm": compact(cell_height),
            "cell_aspect_ratio": ratio_label(cell_width, cell_height),
        },
        "layout": {
            "margin_mm": compact(margin_mm),
            "gutter_mm": compact(gutter_mm),
            "label_band_mm": compact(label_band_mm),
            "extra_height_mm": compact(extra_height_mm),
        },
        "limits": {
            "min_cell_width_mm": compact(min_cell_width_mm),
            "max_canvas_height_mm": compact(max_height_mm),
        },
        "svg": {
            "width": f"{compact(width_mm)}mm",
            "height": f"{compact(content_height)}mm",
            "viewBox": f"0 0 {view_width} {view_height}",
            "units_per_mm": units_per_mm,
        },
        "rule": "Preserve the detected rows, columns and panel count. A panel count does not determine canvas aspect by itself.",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calculate publication canvas dimensions for a rows x cols panel grid."
    )
    parser.add_argument("--rows", type=int, required=True, help="number of panel rows")
    parser.add_argument("--cols", type=int, required=True, help="number of panel columns")
    parser.add_argument("--width-mm", type=float, default=180.0, help="final printed width in mm")
    parser.add_argument(
        "--cell-aspect",
        type=parse_aspect,
        default=1.0,
        help="panel width/height, e.g. 1.0 or 4:3",
    )
    parser.add_argument("--margin-mm", type=float, default=6.0, help="inner safe margin in mm")
    parser.add_argument("--gutter-mm", type=float, default=4.0, help="gap between panels in mm")
    parser.add_argument(
        "--label-band-mm",
        type=float,
        default=0.0,
        help="external label band below each row in mm",
    )
    parser.add_argument(
        "--extra-height-mm",
        type=float,
        default=0.0,
        help="extra canvas height for title or caption bands",
    )
    parser.add_argument("--max-height-mm", type=float, default=240.0, help="planning height limit")
    parser.add_argument("--dpi", type=int, default=300, help="PNG export dpi")
    parser.add_argument("--units-per-mm", type=int, default=10, help="SVG user units per mm")
    parser.add_argument(
        "--min-cell-width-mm",
        type=float,
        default=30.0,
        help="planning lower bound for a cell width",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        plan = compute_plan(
            rows=args.rows,
            cols=args.cols,
            width_mm=args.width_mm,
            cell_aspect=args.cell_aspect,
            margin_mm=args.margin_mm,
            gutter_mm=args.gutter_mm,
            label_band_mm=args.label_band_mm,
            extra_height_mm=args.extra_height_mm,
            max_height_mm=args.max_height_mm,
            dpi=args.dpi,
            units_per_mm=args.units_per_mm,
            min_cell_width_mm=args.min_cell_width_mm,
        )
    except ValueError as exc:
        parser.error(str(exc))
    json.dump(plan, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

