#!/usr/bin/env python3
"""Build the two self-authored demonstration SVGs from shared style tokens."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_json(name: str):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def css_classes(style):
    fonts = style["fonts"]
    ink = style["palette"]["ink"]
    muted = style["palette"]["muted"]
    rules = []
    for name, token in style["typography_units"].items():
        fill = muted if name == "subtitle" else ink
        rules.append(
            f'.{name} {{ font-family: {fonts[token["family"]]["stack"]}; '
            f'font-size: {token["size"]}px; font-weight: {token["weight"]}; '
            f'fill: {fill}; text-anchor: {token["anchor"]}; }}'
        )
    rules.append("text { text-rendering: geometricPrecision; }");
    rules.append("path, line, rect, circle, ellipse, polyline, polygon { vector-effect: non-scaling-stroke; }");
    rules.append("shape-rendering: geometricPrecision;");
    return "\n".join(rules)


def symbol_sample_tube(style):
    p = style["palette"]["objects"]["sample_tube"]
    s = style["strokes_units"]
    return f'''<symbol id="icon-sample-tube" viewBox="0 0 220 300">
      <path d="M58 72 L58 205 C58 243 82 264 110 264 C138 264 162 243 162 205 L162 72 Z" fill="{p['tint']}"/>
      <path d="M58 188 L58 205 C58 243 82 264 110 264 C138 264 162 243 162 205 L162 188 Z" fill="{p['tint2']}"/>
      <path d="M58 72 L58 205 C58 243 82 264 110 264 C138 264 162 243 162 205 L162 72 Z" fill="none" stroke="{p['base']}" stroke-width="{s['object']}" stroke-linejoin="round"/>
      <rect x="48" y="38" width="124" height="36" rx="10" fill="{p['base']}" stroke="{p['dark']}" stroke-width="{s['detail']}"/>
      <line x1="58" y1="92" x2="162" y2="92" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <line x1="132" y1="132" x2="150" y2="132" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <line x1="132" y1="156" x2="150" y2="156" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <line x1="132" y1="180" x2="150" y2="180" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <line x1="132" y1="204" x2="150" y2="204" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
    </symbol>'''


def symbol_incubator(style):
    p = style["palette"]["objects"]["incubator"]
    s = style["strokes_units"]
    return f'''<symbol id="icon-incubator" viewBox="0 0 260 280">
      <rect x="18" y="58" width="224" height="196" rx="18" fill="{p['tint']}" stroke="{p['base']}" stroke-width="{s['object']}"/>
      <rect x="38" y="84" width="130" height="142" rx="10" fill="#FFFFFF" stroke="{p['base']}" stroke-width="{s['detail']}"/>
      <line x1="50" y1="120" x2="156" y2="120" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <line x1="50" y1="156" x2="156" y2="156" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <line x1="50" y1="192" x2="156" y2="192" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <line x1="154" y1="136" x2="154" y2="176" stroke="{p['base']}" stroke-width="{s['object']}" stroke-linecap="round"/>
      <rect x="180" y="84" width="44" height="88" rx="10" fill="#FFFFFF" stroke="{p['base']}" stroke-width="{s['detail']}"/>
      <rect x="190" y="96" width="24" height="18" rx="4" fill="{p['tint2']}" stroke="{p['base']}" stroke-width="{s['detail']}"/>
      <circle cx="202" cy="130" r="5" fill="{p['base']}"/>
      <circle cx="202" cy="148" r="5" fill="{p['base']}"/>
      <rect x="194" y="160" width="16" height="4" rx="2" fill="{p['base']}"/>
      <rect x="48" y="254" width="26" height="16" rx="4" fill="{p['base']}"/>
      <rect x="186" y="254" width="26" height="16" rx="4" fill="{p['base']}"/>
    </symbol>'''


def symbol_plate_reader(style):
    p = style["palette"]["objects"]["plate_reader"]
    s = style["strokes_units"]
    wells = []
    for row in range(8):
        for col in range(12):
            cx = 42 + col * 12.5
            cy = 46 + row * 7.2
            wells.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.8" fill="{p["base"]}"/>')
    wells_svg = "\n      ".join(wells)
    return f'''<symbol id="icon-plate-reader" viewBox="0 0 260 270">
      <rect x="18" y="98" width="224" height="132" rx="18" fill="{p['tint']}" stroke="{p['base']}" stroke-width="{s['object']}"/>
      <rect x="30" y="34" width="168" height="78" rx="10" fill="#FFFFFF" stroke="{p['base']}" stroke-width="{s['object']}"/>
      <g>
      {wells_svg}
      </g>
      <line x1="34" y1="127" x2="172" y2="127" stroke="{p['base']}" stroke-width="{s['detail']}" stroke-linecap="round"/>
      <rect x="188" y="118" width="38" height="72" rx="8" fill="#FFFFFF" stroke="{p['base']}" stroke-width="{s['detail']}"/>
      <rect x="196" y="130" width="22" height="16" rx="3" fill="{p['tint2']}" stroke="{p['base']}" stroke-width="{s['detail']}"/>
      <circle cx="207" cy="160" r="5" fill="{p['base']}"/>
      <circle cx="207" cy="176" r="5" fill="{p['base']}"/>
      <rect x="44" y="230" width="26" height="16" rx="4" fill="{p['base']}"/>
      <rect x="190" y="230" width="26" height="16" rx="4" fill="{p['base']}"/>
    </symbol>'''


def common_defs(style):
    arrow = style["palette"]["connector"]
    return f'''<defs>
  <style><![CDATA[{css_classes(style)}]]></style>
  {symbol_sample_tube(style)}
  {symbol_incubator(style)}
  {symbol_plate_reader(style)}
  <marker id="arrowhead" viewBox="0 0 20 20" markerWidth="24" markerHeight="24" refX="18" refY="10" orient="auto" markerUnits="userSpaceOnUse">
    <path d="M0 0 L20 10 L0 20 Z" fill="{arrow}"/>
  </marker>
</defs>'''


def figure_1(style):
    p = style["palette"]
    objects = p["objects"]
    s = style["strokes_units"]
    cards = [
        ("a", "sample_tube", "Sample tube", "Reaction setup · 10 µL", 305, "#icon-sample-tube", 205, 374, 200, 273),
        ("b", "incubator", "Incubator", "37 °C · 20 min", 900, "#icon-incubator", 775, 376, 250, 269),
        ("c", "plate_reader", "Plate reader", "OD600 readout", 1495, "#icon-plate-reader", 1365, 375, 260, 270),
    ]
    parts = []
    for letter, key, label, condition, cx, href, ix, iy, iw, ih in cards:
        color = objects[key]
        panel = f'''  <g data-role="panel" data-panel="{letter}" data-asset-id="{key}">
    <circle cx="{cx}" cy="510" r="225" fill="{color['tint']}"/>
    <text class="panel_label" x="{cx - 225}" y="258">{letter}</text>
    <use href="{href}" x="{ix}" y="{iy}" width="{iw}" height="{ih}" data-asset-id="{key}"/>
    <text class="object_label" x="{cx}" y="810">{esc(label)}</text>
    <text class="condition" x="{cx}" y="856">{esc(condition)}</text>
  </g>'''
        parts.append(panel)
    arrows = f'''  <line x1="552" y1="510" x2="650" y2="510" stroke="{p['connector']}" stroke-width="{s['connector']}" stroke-linecap="round" marker-end="url(#arrowhead)"/>
  <line x1="1147" y1="510" x2="1245" y2="510" stroke="{p['connector']}" stroke-width="{s['connector']}" stroke-linecap="round" marker-end="url(#arrowhead)"/>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="120mm" viewBox="0 0 1800 1200" role="img" aria-labelledby="fig1-title fig1-desc" data-figure-id="figure_1">
  <title id="fig1-title">Sample preparation to plate readout</title>
  <desc id="fig1-desc">Synthetic series demonstration. Three stages use shared vector icons, typography, spacing and colour roles.</desc>
  {common_defs(style)}
  <rect x="0" y="0" width="1800" height="1200" fill="{p['surface']}"/>
  <text class="figure_title" x="60" y="94">Sample preparation to plate readout</text>
  <text class="subtitle" x="60" y="133">Unified series style · synthetic demonstration</text>
{chr(10).join(parts)}
{arrows}
  <line x1="60" y1="970" x2="1740" y2="970" stroke="{p['border']}" stroke-width="{s['rule']}"/>
  <text class="caption" x="60" y="1058">Fig. 1 | A unified sample-to-readout workflow with shared icons, labels and colour roles.</text>
</svg>'''


def figure_2(style):
    p = style["palette"]
    objects = p["objects"]
    s = style["strokes_units"]
    margin = 60
    gap = 40
    cell = (1800 - 2 * margin - 2 * gap) / 3
    row_specs = [
        ("sample_tube", "Sample tube", ["10 µL", "15 µL", "20 µL"], "#icon-sample-tube", 150, 205),
        ("incubator", "Incubator", ["25 °C", "37 °C", "42 °C"], "#icon-incubator", 204, 220),
        ("plate_reader", "Plate reader", ["450 nm", "520 nm", "600 nm"], "#icon-plate-reader", 210, 218),
    ]
    panels = []
    index = 0
    for r, (key, label, conditions, href, iw, ih) in enumerate(row_specs):
        color = objects[key]
        for c, condition in enumerate(conditions):
            letter = chr(ord("a") + index)
            x0 = margin + c * (cell + gap)
            y0 = margin + r * (cell + gap)
            cx = x0 + cell / 2
            cy = y0 + 236
            ix = cx - iw / 2
            iy = cy - ih / 2
            panels.append(f'''  <g data-role="panel" data-panel="{letter}" data-panel-index="{index + 1}" data-asset-id="{key}">
    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="136" fill="{color['tint']}"/>
    <text class="panel_label" x="{x0 + 30:.2f}" y="{y0 + 54:.2f}">{letter}</text>
    <use href="{href}" x="{ix:.2f}" y="{iy:.2f}" width="{iw}" height="{ih}" data-asset-id="{key}"/>
    <text class="object_label" x="{cx:.2f}" y="{y0 + 420:.2f}">{esc(label)}</text>
    <text class="condition" x="{cx:.2f}" y="{y0 + 463:.2f}">{esc(condition)}</text>
  </g>''')
            index += 1
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="180mm" viewBox="0 0 1800 1800" role="img" aria-labelledby="fig2-title fig2-desc" data-figure-id="figure_2" data-grid-rows="3" data-grid-cols="3">
  <title id="fig2-title">3 x 3 object-condition series</title>
  <desc id="fig2-desc">Synthetic 3 by 3 grid. Each row repeats one logical object with the same vector symbol and colour role.</desc>
  {common_defs(style)}
  <rect x="0" y="0" width="1800" height="1800" fill="{p['surface']}"/>
{chr(10).join(panels)}
</svg>'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(HERE), help="directory for generated SVG files")
    args = parser.parse_args()
    style = load_json("style.json")
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    (out / "figure_1.svg").write_text(figure_1(style) + "\n", encoding="utf-8")
    (out / "figure_2.svg").write_text(figure_2(style) + "\n", encoding="utf-8")
    print(out / "figure_1.svg")
    print(out / "figure_2.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

