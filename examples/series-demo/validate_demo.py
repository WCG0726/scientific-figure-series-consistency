#!/usr/bin/env python3
"""Validate the self-authored demo series against its style and asset map."""

from __future__ import annotations

import json
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SVG = "{http://www.w3.org/2000/svg}"


def tags(root, name):
    return root.findall(f".//{SVG}{name}")


def load_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def main() -> int:
    style = load_json("style.json")
    assets = load_json("assets_map.json")
    stage_ids = {item["id"] for item in assets["stages"]}
    type_classes = set(style["typography_units"].keys())
    errors = []

    for fig_name in ("figure_1.svg", "figure_2.svg"):
        path = HERE / fig_name
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            errors.append(f"{fig_name}: invalid XML: {exc}")
            continue

        fig_id = root.attrib.get("data-figure-id")
        expected = style["canvas"].get(fig_id, {})
        if root.attrib.get("width") != f"{expected.get('width_mm')}mm":
            errors.append(f"{fig_name}: width mismatch")
        if root.attrib.get("height") != f"{expected.get('height_mm')}mm":
            errors.append(f"{fig_name}: height mismatch")
        if root.attrib.get("viewBox") != expected.get("viewBox"):
            errors.append(f"{fig_name}: viewBox mismatch")

        panel_groups = [
            g for g in tags(root, "g") if g.attrib.get("data-role") == "panel"
        ]
        expected_panels = 3 if fig_id == "figure_1" else 9
        if len(panel_groups) != expected_panels:
            errors.append(f"{fig_name}: expected {expected_panels} panels, found {len(panel_groups)}")

        if fig_id == "figure_2":
            if root.attrib.get("data-grid-rows") != "3" or root.attrib.get("data-grid-cols") != "3":
                errors.append(f"{fig_name}: expected a 3x3 grid declaration")

        symbols = {
            node.attrib["id"]
            for node in tags(root, "symbol")
            if "id" in node.attrib
        }
        for use in tags(root, "use"):
            href = use.attrib.get("href", "")
            if not href.startswith("#") or href[1:] not in symbols:
                errors.append(f"{fig_name}: unresolved symbol reference {href!r}")

        counts = {}
        for node in panel_groups:
            asset_id = node.attrib.get("data-asset-id")
            if asset_id:
                counts[asset_id] = counts.get(asset_id, 0) + 1
        if set(counts) != stage_ids:
            errors.append(f"{fig_name}: asset IDs differ from assets_map.json: {sorted(counts)}")
        expected_per_asset = 1 if fig_id == "figure_1" else 3
        for asset_id in stage_ids:
            if counts.get(asset_id) != expected_per_asset:
                errors.append(
                    f"{fig_name}: expected {expected_per_asset} instances of {asset_id}, found {counts.get(asset_id)}"
                )

        for text in tags(root, "text"):
            cls = text.attrib.get("class", "")
            if cls not in type_classes:
                errors.append(f"{fig_name}: unregistered text class {cls!r}")

        if tags(root, "image"):
            errors.append(f"{fig_name}: raster image element found; all demo content should stay vector")

        print(f"{fig_name}: {len(panel_groups)} panels, {len(tags(root, 'use'))} symbol usages")

    if errors:
        for item in errors:
            print("ERROR:", item)
        return 1
    print("PASS: canvas, grid counts, symbol references and typography roles are consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
