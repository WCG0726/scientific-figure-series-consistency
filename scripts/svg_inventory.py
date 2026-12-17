#!/usr/bin/env python3
"""Inventory SVG structure, readable text, numeric labels, fonts, colors and panels."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

NUMBER_RE = re.compile(
    r"[-−+]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?(?:\s*[×x]\s*10\^?[-−+]?\d+)?"
)
HEX_RE = re.compile(r"#[0-9A-Fa-f]{3,8}\b")
FONT_RE = re.compile(r"font-family\s*:\s*([^;}]+)", re.IGNORECASE)
STYLE_PROP_RE = re.compile(r"([A-Za-z-]+)\s*:\s*([^;]+)")


def local_name(name: str) -> str:
    return name.rsplit("}", 1)[-1]


def get_attr(element, name: str):
    for key, value in element.attrib.items():
        if local_name(key) == name:
            return value
    return None


def attr_subset(element, names):
    result = {}
    for name in names:
        value = get_attr(element, name)
        if value is not None:
            result[name] = value
    return result


def text_content(element) -> str:
    return "".join(element.itertext()).strip()


def style_properties(style_text):
    return {key.strip(): value.strip() for key, value in STYLE_PROP_RE.findall(style_text or "")}


def parent_map(root):
    return {child: parent for parent in root.iter() for child in parent}


def containing_panel(element, parents):
    current = element
    while current in parents:
        current = parents[current]
        panel = get_attr(current, "data-panel")
        if panel:
            return panel
    return None


def inventory_file(path: Path):
    tree = ET.parse(path)
    root = tree.getroot()
    parents = parent_map(root)
    counts = Counter(local_name(element.tag) for element in root.iter())
    all_text = []
    numeric_texts = []
    font_families = set()
    colors = set()
    fill_values = set()
    stroke_values = set()
    titles = []
    descriptions = []

    for element in root.iter():
        tag = local_name(element.tag)
        if tag in ("title", "desc"):
            value = text_content(element)
            if tag == "title":
                titles.append(value)
            else:
                descriptions.append(value)

        for attr_name in ("fill", "stroke"):
            value = get_attr(element, attr_name)
            if value and value != "none":
                if attr_name == "fill":
                    fill_values.add(value)
                else:
                    stroke_values.add(value)
                colors.update(HEX_RE.findall(value))

        style_text = get_attr(element, "style") or ""
        colors.update(HEX_RE.findall(style_text))
        props = style_properties(style_text)

        if tag == "style":
            css = text_content(element)
            colors.update(HEX_RE.findall(css))
            for family_group in FONT_RE.findall(css):
                for family in family_group.split(","):
                    cleaned = family.strip().strip('"').strip("'")
                    if cleaned:
                        font_families.add(cleaned)

        if tag != "text":
            continue

        text_value = text_content(element)
        attr_family = get_attr(element, "font-family") or props.get("font-family")
        if attr_family:
            for family in attr_family.split(","):
                cleaned = family.strip().strip('"').strip("'")
                if cleaned:
                    font_families.add(cleaned)
        font_size = get_attr(element, "font-size") or props.get("font-size")
        font_weight = get_attr(element, "font-weight") or props.get("font-weight")
        anchor = get_attr(element, "text-anchor") or props.get("text-anchor")
        fill = get_attr(element, "fill") or props.get("fill")
        if fill and fill != "none":
            fill_values.add(fill)
            colors.update(HEX_RE.findall(fill))

        item = {
            "text": text_value,
            "x": get_attr(element, "x"),
            "y": get_attr(element, "y"),
            "dx": get_attr(element, "dx"),
            "dy": get_attr(element, "dy"),
            "class": get_attr(element, "class"),
            "style": style_text or None,
            "fill": fill,
            "font_family": attr_family,
            "font_size": font_size,
            "font_weight": font_weight,
            "text_anchor": anchor,
            "transform": get_attr(element, "transform"),
            "panel": containing_panel(element, parents),
        }
        all_text.append(item)
        if NUMBER_RE.search(text_value):
            numeric_texts.append({
                "text": text_value,
                "x": item["x"],
                "y": item["y"],
                "panel": item["panel"],
                "class": item["class"],
            })

    symbols = []
    uses = []
    panels = []
    raster_images = []
    for element in root.iter():
        tag = local_name(element.tag)
        if tag == "symbol":
            symbols.append(attr_subset(element, ["id", "viewBox"]))
        elif tag == "use":
            use = attr_subset(element, ["x", "y", "width", "height", "data-asset-id", "class"])
            use["href"] = get_attr(element, "href")
            uses.append(use)
        elif tag == "g" and (get_attr(element, "data-role") == "panel" or get_attr(element, "data-panel")):
            panels.append(attr_subset(element, [
                "id", "data-role", "data-panel", "data-panel-index", "data-asset-id", "class"
            ]))
        elif tag == "image":
            image = attr_subset(element, ["x", "y", "width", "height", "href", "id"])
            raster_images.append(image)

    root_info = attr_subset(root, [
        "width", "height", "viewBox", "id", "role", "data-figure-id",
        "data-grid-rows", "data-grid-cols", "aria-labelledby"
    ])
    return {
        "file": str(path),
        "root": root_info,
        "titles": titles,
        "descriptions": descriptions,
        "element_counts": dict(sorted(counts.items())),
        "panel_count": len(panels),
        "panels": panels,
        "text_count": len(all_text),
        "texts": all_text,
        "numeric_text_count": len(numeric_texts),
        "numeric_texts": numeric_texts,
        "font_families": sorted(font_families),
        "colors": sorted(colors),
        "fills": sorted(fill_values),
        "strokes": sorted(stroke_values),
        "symbols": symbols,
        "uses": uses,
        "raster_image_count": len(raster_images),
        "raster_images": raster_images,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="SVG files to inventory")
    parser.add_argument("--out", help="write the JSON report to this path")
    args = parser.parse_args()

    reports = []
    errors = []
    for raw_path in args.files:
        path = Path(raw_path)
        try:
            reports.append(inventory_file(path))
        except (ET.ParseError, OSError) as exc:
            errors.append({"file": str(path), "error": str(exc)})

    payload = {
        "schema_version": "scientific-figure-svg-inventory/v1",
        "files": reports,
        "errors": errors,
        "summary": {
            "file_count": len(reports),
            "error_count": len(errors),
            "panel_count": sum(item["panel_count"] for item in reports),
            "text_count": sum(item["text_count"] for item in reports),
            "numeric_text_count": sum(item["numeric_text_count"] for item in reports),
            "raster_image_count": sum(item["raster_image_count"] for item in reports),
        },
    }
    output = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(output)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
