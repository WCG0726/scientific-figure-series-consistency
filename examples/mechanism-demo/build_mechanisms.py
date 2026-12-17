#!/usr/bin/env python3
"""Generate four self-authored mechanism diagram previews from one style file."""

from __future__ import annotations

import html
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
STYLE = json.loads((HERE / "style.json").read_text(encoding="utf-8"))
P = STYLE["palette"]
F = STYLE["fonts"]


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def css() -> str:
    ink = P["ink"]
    muted = P["muted"]
    return f'''
.serif {{ font-family: {F['serif']['stack']}; }}
.sans {{ font-family: {F['sans']['stack']}; }}
.title {{ font-family: {F['serif']['stack']}; font-size: 42px; font-weight: 700; fill: {ink}; }}
.subtitle {{ font-family: {F['sans']['stack']}; font-size: 21px; fill: {muted}; }}
.caption {{ font-family: {F['serif']['stack']}; font-size: 24px; fill: {ink}; }}
.panel {{ font-family: {F['sans']['stack']}; font-size: 28px; font-weight: 700; fill: {ink}; }}
.panel-title {{ font-family: {F['sans']['stack']}; font-size: 27px; font-weight: 700; fill: {ink}; }}
.label {{ font-family: {F['sans']['stack']}; font-size: 23px; fill: {ink}; }}
.label-bold {{ font-family: {F['sans']['stack']}; font-size: 25px; font-weight: 700; fill: {ink}; }}
.label-mid {{ font-family: {F['sans']['stack']}; font-size: 23px; fill: {ink}; text-anchor: middle; }}
.label-bold-mid {{ font-family: {F['sans']['stack']}; font-size: 25px; font-weight: 700; fill: {ink}; text-anchor: middle; }}
.small {{ font-family: {F['sans']['stack']}; font-size: 21px; fill: {muted}; }}
.tiny {{ font-family: {F['sans']['stack']}; font-size: 19px; fill: {muted}; }}
.tiny-mid {{ font-family: {F['sans']['stack']}; font-size: 19px; fill: {muted}; text-anchor: middle; }}
.mol {{ font-family: {F['sans']['stack']}; font-size: 36px; font-weight: 700; fill: {ink}; text-anchor: middle; }}
.mol-small {{ font-family: {F['sans']['stack']}; font-size: 28px; font-weight: 700; fill: {ink}; text-anchor: middle; }}
.sentence {{ font-family: {F['serif']['stack']}; font-size: 27px; fill: {ink}; }}
.section {{ font-family: {F['sans']['stack']}; font-size: 18px; font-weight: 700; fill: {P['material']['base']}; }}
text {{ text-rendering: geometricPrecision; }}
path, line, rect, circle, ellipse, polygon, polyline {{ vector-effect: non-scaling-stroke; }}
shape-rendering: geometricPrecision;
'''


def hex_points(cx, cy, r, rotation=-90):
    return [(
        cx + r * math.cos(math.radians(rotation + 60 * index)),
        cy + r * math.sin(math.radians(rotation + 60 * index)),
    ) for index in range(6)]


def points_attr(points):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in points)


def benzene(cx, cy, r, color, fill=None, stroke_width=5, double_width=3.8, inset=0.14):
    pts = hex_points(cx, cy, r)
    fill = fill or color["tint"]
    parts = [f'<polygon points="{points_attr(pts)}" fill="{fill}" stroke="{color["base"]}" stroke-width="{stroke_width}" stroke-linejoin="round"/>']
    for i, j in ((0, 1), (2, 3), (4, 5)):
        p = (pts[i][0] + (cx - pts[i][0]) * inset, pts[i][1] + (cy - pts[i][1]) * inset)
        q = (pts[j][0] + (cx - pts[j][0]) * inset, pts[j][1] + (cy - pts[j][1]) * inset)
        parts.append(f'<line x1="{p[0]:.2f}" y1="{p[1]:.2f}" x2="{q[0]:.2f}" y2="{q[1]:.2f}" stroke="{color["base"]}" stroke-width="{double_width}" stroke-linecap="round"/>')
    return "\n".join(parts)


def virus_symbol() -> str:
    v = P["virus"]
    spikes = []
    for index in range(12):
        angle = math.radians(index * 30)
        x1 = 150 + 101 * math.cos(angle)
        y1 = 150 + 101 * math.sin(angle)
        x2 = 150 + 128 * math.cos(angle)
        y2 = 150 + 128 * math.sin(angle)
        spikes.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{v["base"]}" stroke-width="4.5" stroke-linecap="round"/>')
        spikes.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="7.5" fill="{v["base"]}"/>')
    capsid = points_attr(hex_points(150, 150, 58))
    return f'''<symbol id="virus" viewBox="0 0 300 300">
      {"".join(spikes)}
      <circle cx="150" cy="150" r="101" fill="{v['tint']}" stroke="{v['base']}" stroke-width="6"/>
      <polygon points="{capsid}" fill="#FFFFFF" stroke="{v['dark']}" stroke-width="4.5" stroke-linejoin="round"/>
      <path d="M122 146 C134 130 145 162 157 146 S178 130 184 146" fill="none" stroke="{P['molecule']['base']}" stroke-width="5.5" stroke-linecap="round"/>
    </symbol>'''


def marker(marker_id: str, color: str) -> str:
    return f'''<marker id="{marker_id}" viewBox="0 0 20 20" markerWidth="24" markerHeight="24" refX="17" refY="10" orient="auto" markerUnits="userSpaceOnUse">
      <path d="M0 0 L20 10 L0 20 Z" fill="{color}"/>
    </marker>'''


def defs() -> str:
    return "\n".join([
        f'<style><![CDATA[{css()}]]></style>',
        marker("arrow", P["connector"]),
        marker("arrow-purple", P["molecule"]["base"]),
        marker("arrow-outcome", P["outcome"]["base"]),
        '<marker id="dim-arrow" viewBox="0 0 20 20" markerWidth="24" markerHeight="24" refX="17" refY="10" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0 0 L20 10 L0 20 Z" fill="#334155"/></marker>',
        virus_symbol(),
    ])


def doc(figure_id: str, title: str, desc: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="120mm" viewBox="0 0 1800 1200" role="img" aria-labelledby="{figure_id}-title {figure_id}-desc" data-figure-id="{figure_id}">
  <title id="{figure_id}-title">{esc(title)}</title>
  <desc id="{figure_id}-desc">{esc(desc)}</desc>
  <defs>
    {defs()}
  </defs>
  <rect x="0" y="0" width="1800" height="1200" fill="{P['background']}"/>
  {body}
</svg>'''


def header(title: str, subtitle: str) -> str:
    return f'''<text class="title" x="60" y="92">{esc(title)}</text>
  <text class="subtitle" x="60" y="130">{esc(subtitle)}</text>'''


def caption(text: str) -> str:
    return f'''<line x1="60" y1="1035" x2="1740" y2="1035" stroke="{P['border']}" stroke-width="2"/>
  <text class="caption" x="60" y="1092">{esc(text)}</text>'''


def line(x1, y1, x2, y2, color, width=2, marker_end=None, dash=None, cap="round"):
    extra = f' marker-end="url(#{marker_end})"' if marker_end else ""
    extra += f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="{cap}"{extra}/>'


def figure_material() -> str:
    m = P["material"]
    cell = P["cell"]
    ion = P["ion"]
    parts = []
    parts.append(header("Layered material — stacked sheets and surface groups", "Synthetic schematic · generic layered nanomaterial"))
    parts.append('<text class="panel" x="70" y="212">a</text>')
    parts.append('<text class="panel-title" x="110" y="212">Side view</text>')
    parts.append('<text class="panel" x="1100" y="212">b</text>')
    parts.append('<text class="panel-title" x="1140" y="212">Top-view lattice</text>')
    for x, y in ((200, 340), (220, 520), (240, 700)):
        parts.append(f'<rect x="{x}" y="{y}" width="620" height="58" rx="16" fill="{m["tint"]}" stroke="{m["base"]}" stroke-width="4"/>')
    for x in (260, 350, 440, 530, 620, 710, 800):
        parts.append(line(x, 340, x, 302, cell["base"], 4))
        parts.append(f'<circle cx="{x}" cy="293" r="10" fill="{cell["base"]}" stroke="{cell["dark"]}" stroke-width="2"/>')
    parts.append(f'<text class="label" x="220" y="263">surface groups</text>')
    for x in (330, 430, 530, 630, 730):
        parts.append(f'<circle cx="{x}" cy="459" r="15" fill="{ion["base"]}" stroke="{ion["dark"]}" stroke-width="3"/>')
    for x in (350, 450, 550, 650, 750):
        parts.append(f'<circle cx="{x}" cy="639" r="15" fill="{ion["base"]}" stroke="{ion["dark"]}" stroke-width="3"/>')
    parts.append(line(850, 366, 822, 366, P["connector"], 2))
    parts.append('<text class="label" x="862" y="374">layer</text>')
    parts.append(line(850, 462, 746, 460, P["connector"], 2))
    parts.append('<text class="label" x="862" y="471">interlayer ion</text>')
    parts.append(line(850, 636, 768, 639, P["connector"], 2))
    parts.append('<text class="label" x="862" y="646">interlayer spacing</text>')
    # top-view honeycomb lattice
    radius = 68
    w = math.sqrt(3) * radius
    vstep = 1.5 * radius
    centers = []
    for row in (-1, 0, 1):
        for col in (-1, 0, 1):
            cx = 1435 + col * w + (w / 2 if row % 2 else 0)
            cy = 490 + row * vstep
            centers.append((cx, cy))
    for cx, cy in centers:
        parts.append(f'<polygon points="{points_attr(hex_points(cx, cy, radius))}" fill="none" stroke="{m["base"]}" stroke-width="3.4" stroke-linejoin="round"/>')
    for cx, cy in ((1611.7, 524), (1376.1, 558), (1493.9, 558)):
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="{cell["base"]}" stroke="{cell["dark"]}" stroke-width="2"/>')
    parts.append(f'<circle cx="1305" cy="735" r="9" fill="{cell["base"]}"/>')
    parts.append('<text class="small" x="1325" y="742">surface site</text>')
    parts.append(caption("Fig. 1 | Generic layered material: stacked sheets, interlayer ions, surface groups and a top-view lattice."))
    return doc("mechanism_material", "Layered material structure", "Generic layered material with interlayer ions and surface groups.", "\n  ".join(parts))


def figure_molecule() -> str:
    mol = P["molecule"]
    mat = P["material"]
    parts = []
    parts.append(header("Generic aromatic anchor — molecular ring and surface coupling", "Synthetic schematic · R and X are generic placeholders"))
    parts.append('<text class="panel" x="70" y="211">a</text>')
    parts.append('<text class="panel-title" x="110" y="211">Generic aromatic scaffold</text>')
    parts.append('<text class="panel" x="930" y="211">b</text>')
    parts.append('<text class="panel-title" x="970" y="211">Surface anchoring</text>')
    # panel a molecule
    cx, cy, r = 420, 590, 140
    parts.append(benzene(cx, cy, r, mol, stroke_width=5.2, double_width=3.9))
    parts.append(line(cx, cy - r, cx, 404, mol["base"], 4.2))
    parts.append(f'<text class="mol" x="{cx}" y="384">R</text>')
    parts.append(line(cx, cy + r, cx, 776, mol["base"], 4.2))
    parts.append(f'<text class="mol" x="{cx}" y="814">X</text>')
    parts.append('<text class="small" x="70" y="968">R = generic organic group      X = surface-anchor handle</text>')
    # panel b surface ribbon
    parts.append(f'<path d="M1010 862 C1240 826 1510 826 1740 862 L1740 888 C1510 852 1240 852 1010 888 Z" fill="{mat["tint"]}" stroke="{mat["base"]}" stroke-width="3.5"/>')
    for acx, surface_y in ((1240, 830), (1560, 826)):
        acy, ar = 620, 76
        parts.append(benzene(acx, acy, ar, mol, stroke_width=4.6, double_width=3.4, inset=0.16))
        parts.append(line(acx, acy - ar, acx, 506, mol["base"], 3.8))
        parts.append(f'<text class="mol-small" x="{acx}" y="486">R</text>')
        parts.append(line(acx, acy + ar, acx, 733, mol["base"], 3.8))
        parts.append(f'<text class="mol-small" x="{acx}" y="768">X</text>')
        parts.append(line(acx, 783, acx, surface_y, mol["base"], 3.8))
        parts.append(f'<circle cx="{acx}" cy="{surface_y}" r="8" fill="{mat["base"]}"/>')
    parts.append('<text class="label-mid" x="1375" y="926">surface</text>')
    parts.append('<text class="small" x="1000" y="968">X binds to the surface; R points outward</text>')
    parts.append(caption("Fig. 2 | Conceptual aromatic anchor: R and X are generic placeholders; X binds to a surface while R points outward."))
    return doc("mechanism_molecule", "Generic aromatic anchor", "Conceptual aromatic ring with generic R and X substituents and surface anchoring.", "\n  ".join(parts))


def figure_virus() -> str:
    cell = P["cell"]
    mol = P["molecule"]
    parts = []
    parts.append(header("Generic enveloped virus — binding and entry", "Synthetic schematic · not a specific virus or cell type"))
    parts.append('<text class="panel" x="60" y="212">a</text>')
    parts.append('<text class="panel-title" x="100" y="212">Receptor binding</text>')
    parts.append('<text class="panel" x="620" y="212">b</text>')
    parts.append('<text class="panel-title" x="660" y="212">Membrane invagination</text>')
    parts.append('<text class="panel" x="1210" y="212">c</text>')
    parts.append('<text class="panel-title" x="1250" y="212">Genome release</text>')
    # panel a
    parts.append(f'<use href="#virus" x="140" y="500" width="300" height="300" data-asset-id="virus"/>')
    parts.append(f'<path d="M40 868 Q300 838 560 868 L560 894 Q300 864 40 894 Z" fill="{cell["tint"]}" stroke="{cell["base"]}" stroke-width="3.5"/>')
    for rx in (300, 420):
        parts.append(line(rx, 861, rx, 816, cell["base"], 6.5))
        parts.append(line(rx, 816, rx - 20, 779, cell["base"], 6.5))
        parts.append(line(rx, 816, rx + 20, 779, cell["base"], 6.5))
    parts.append('<text class="label" x="60" y="458">enveloped virus</text>')
    parts.append('<text class="label" x="466" y="799">receptor</text>')
    parts.append('<text class="label" x="60" y="952">cell membrane</text>')
    # panel b
    parts.append(f'<path d="M600 852 C700 852 720 966 900 966 C1080 966 1100 852 1200 852 L1200 878 C1100 878 1080 992 900 992 C720 992 700 878 600 878 Z" fill="{cell["tint"]}" stroke="{cell["base"]}" stroke-width="3.5"/>')
    parts.append('<use href="#virus" x="760" y="645" width="280" height="280" data-asset-id="virus"/>')
    # panel c
    ex, ey, er = 1470, 610, 230
    parts.append(f'<circle cx="{ex}" cy="{ey}" r="{er}" fill="{cell["tint"]}" stroke="{cell["base"]}" stroke-width="5"/>')
    parts.append('<use href="#virus" x="1355" y="495" width="230" height="230" data-asset-id="virus"/>')
    parts.append(f'<path d="M1515 650 C1550 690 1585 610 1620 660 S1670 720 1710 690" fill="none" stroke="{mol["base"]}" stroke-width="6" stroke-linecap="round" marker-end="url(#arrow-purple)"/>')
    parts.append('<text class="label" x="1260" y="352">endosome</text>')
    parts.append('<text class="label" x="1540" y="815">viral genome</text>')
    parts.append(caption("Fig. 3 | Generic enveloped-virus entry: receptor binding, membrane invagination and genome release."))
    return doc("mechanism_virus", "Generic enveloped virus entry", "Generic enveloped virus binding a receptor, invaginating the membrane and releasing its genome.", "\n  ".join(parts))


def figure_workflow() -> str:
    mat, mol, cell, out = P["material"], P["molecule"], P["cell"], P["outcome"]
    centers = [290, 700, 1110, 1520]
    titles = ["Material", "Interface", "Cell / virus", "Function"]
    subs = ["structure · composition", "binding · contact", "entry · response", "phenotype · readout"]
    colors = [mat, mol, cell, out]
    parts = []
    parts.append(header("Mechanism workflow — a reusable four-stage layout", "Synthetic template · replace each placeholder with case-specific objects and evidence"))
    for x, title, sub, color in zip(centers, titles, subs, colors):
        parts.append(f'<text class="panel-title" x="{x}" y="292" text-anchor="middle">{title}</text>')
        parts.append(f'<circle cx="{x}" cy="520" r="138" fill="{color["tint"]}" stroke="{color["base"]}" stroke-width="2.5"/>')
        parts.append(f'<text class="small" x="{x}" y="738" text-anchor="middle">{sub}</text>')
    for start in (430, 840, 1250):
        parts.append(line(start, 520, start + 125, 520, P["connector"], 4, marker_end="arrow"))
    # stage 1: layered material
    for y in (462, 497, 532):
        parts.append(f'<rect x="200" y="{y}" width="180" height="22" rx="8" fill="#FFFFFF" stroke="{mat["base"]}" stroke-width="4"/>')
    # stage 2: surface + ring
    parts.append(f'<path d="M610 602 Q700 574 790 602" fill="none" stroke="{mat["base"]}" stroke-width="5" stroke-linecap="round"/>')
    parts.append(benzene(700, 498, 38, mol, fill="#FFFFFF", stroke_width=4.2, double_width=3.0, inset=0.17))
    parts.append(line(700, 536, 700, 585, mol["base"], 3.8))
    parts.append(line(700, 460, 700, 437, mol["base"], 3.4))
    parts.append('<text class="tiny" x="700" y="430" text-anchor="middle">R</text>')
    # stage 3: virus above membrane
    parts.append(f'<path d="M1020 606 Q1110 578 1200 606" fill="none" stroke="{cell["base"]}" stroke-width="5" stroke-linecap="round"/>')
    parts.append('<use href="#virus" x="1057" y="435" width="106" height="106" data-asset-id="virus"/>')
    # stage 4: target
    for rr in (76, 52, 28):
        parts.append(f'<circle cx="1520" cy="512" r="{rr}" fill="none" stroke="{out["base"]}" stroke-width="5"/>')
    parts.append(f'<circle cx="1520" cy="512" r="9" fill="{out["base"]}"/>')
    parts.append(line(1445, 588, 1506, 533, out["base"], 5, marker_end="arrow-outcome"))
    # sentence template
    parts.append(f'<rect x="60" y="800" width="1680" height="160" rx="20" fill="#F8FAFC" stroke="{P["border"]}" stroke-width="2"/>')
    parts.append(f'<text class="section" x="84" y="832">MECHANISM SENTENCE</text>')
    parts.append('<text class="sentence" x="84" y="891">Material  →  Interface interaction  →  Cell / virus process  →  Functional outcome</text>')
    parts.append('<text class="tiny" x="84" y="934">Keep object identity, arrow direction, conditions and evidence labels fixed across panels.</text>')
    parts.append(caption("Fig. 4 | Reusable mechanism layout: material → interface → cell/virus process → outcome; replace placeholders per case."))
    return doc("mechanism_workflow", "Mechanism workflow template", "Four-stage mechanism layout from material to interface to cell or virus process to functional outcome.", "\n  ".join(parts))



def sphere(cx, cy, radius, color):
    return f'''<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{radius}" fill="{color['base']}" stroke="{color['dark']}" stroke-width="2.5"/>
    <circle cx="{cx - radius * 0.32:.2f}" cy="{cy - radius * 0.32:.2f}" r="{radius * 0.23:.2f}" fill="#FFFFFF" opacity="0.55"/>'''


def project_cube(dx, dy, dz, length, cx, cy):
    return (cx + (dx - dy) * 0.8660254 * length, cy + (-dx - dy) * 0.5 * length + dz * length)


def figure_perovskite() -> str:
    a_color = P["cell"]
    b_color = P["material"]
    x_color = P["virus"]
    parts = []
    parts.append(header("Perovskite ABX₃ — unit cell, coordination and site count", "Ideal cubic archetype · synthetic schematic, not to scale"))
    parts.append('<text class="panel" x="70" y="212">a</text>')
    parts.append('<text class="panel-title" x="110" y="212">Unit cell</text>')
    parts.append('<text class="panel" x="650" y="212">b</text>')
    parts.append('<text class="panel-title" x="690" y="212">BX₆ octahedron</text>')
    parts.append('<text class="panel" x="1205" y="212">c</text>')
    parts.append('<text class="panel-title" x="1245" y="212">Site count</text>')
    # panel a: cubic unit cell
    cube_x, cube_y, L = 330, 590, 145
    corners = [(sx, sy, sz) for sx in (-0.5, 0.5) for sy in (-0.5, 0.5) for sz in (-0.5, 0.5)]
    for index, p in enumerate(corners):
        for q in corners[index + 1:]:
            if sum(1 for k in range(3) if p[k] != q[k]) == 1:
                p1 = project_cube(*p, L, cube_x, cube_y)
                p2 = project_cube(*q, L, cube_x, cube_y)
                parts.append(line(f"{p1[0]:.2f}", f"{p1[1]:.2f}", f"{p2[0]:.2f}", f"{p2[1]:.2f}", "#9AA7B6", 2.4))
    face_centers = [(0.5, 0, 0), (-0.5, 0, 0), (0, 0.5, 0), (0, -0.5, 0), (0, 0, 0.5), (0, 0, -0.5)]
    center = (cube_x, cube_y)
    for point in face_centers:
        px, py = project_cube(*point, L, cube_x, cube_y)
        parts.append(line(f"{center[0]:.2f}", f"{center[1]:.2f}", f"{px:.2f}", f"{py:.2f}", "#64748B", 7.5))
    for point in corners:
        px, py = project_cube(*point, L, cube_x, cube_y)
        parts.append(sphere(px, py, 27, a_color))
    for point in face_centers:
        px, py = project_cube(*point, L, cube_x, cube_y)
        parts.append(sphere(px, py, 20, x_color))
    parts.append(sphere(center[0], center[1], 16, b_color))
    # lattice parameter a on an outer vertical edge
    d1 = project_cube(0.5, -0.5, -0.5, L, cube_x, cube_y)
    d2 = project_cube(0.5, -0.5, 0.5, L, cube_x, cube_y)
    d1 = (d1[0] + 38, d1[1])
    d2 = (d2[0] + 38, d2[1])
    parts.append(f'<line x1="{d1[0]:.2f}" y1="{d1[1]:.2f}" x2="{d2[0]:.2f}" y2="{d2[1]:.2f}" stroke="{P["connector"]}" stroke-width="2.5" marker-start="url(#dim-arrow)" marker-end="url(#dim-arrow)"/>')
    parts.append(f'<text class="label-bold" x="{d1[0] + 22:.2f}" y="{(d1[1] + d2[1]) / 2 + 10:.2f}">a</text>')
    # panel b: BX6 octahedron
    oct_x, oct_y, L2 = 900, 600, 138
    verts = []
    for dx, dy, dz in [(0.5, 0, 0), (-0.5, 0, 0), (0, 0.5, 0), (0, -0.5, 0), (0, 0, 0.5), (0, 0, -0.5)]:
        verts.append(project_cube(dx, dy, dz, L2, oct_x, oct_y))
    opposite = {(0, 1), (2, 3), (4, 5)}
    for i in range(6):
        for j in range(i + 1, 6):
            if (i, j) in opposite:
                continue
            parts.append(line(f"{verts[i][0]:.2f}", f"{verts[i][1]:.2f}", f"{verts[j][0]:.2f}", f"{verts[j][1]:.2f}", "#64748B", 4.2))
    for vx, vy in verts:
        parts.append(line(str(oct_x), str(oct_y), f"{vx:.2f}", f"{vy:.2f}", "#94A3B8", 3.3))
    for vx, vy in verts:
        parts.append(sphere(vx, vy, 21, x_color))
    parts.append(sphere(oct_x, oct_y, 17, b_color))
    parts.append('<text class="small" x="900" y="797" text-anchor="middle">6 X vertices · 1 B center · coordination number 6</text>')
    # panel c: site count table
    parts.append(f'<rect x="1210" y="300" width="520" height="500" rx="18" fill="#F8FAFC" stroke="{P["border"]}" stroke-width="2"/>')
    parts.append('<text class="tiny" x="1238" y="341">Atoms per unit cell</text>')
    parts.append(sphere(1255, 401, 11, a_color))
    parts.append('<text class="label-bold" x="1280" y="410">A — corners</text>')
    parts.append('<text class="label" x="1698" y="410" text-anchor="end">8 × 1/8 = 1</text>')
    parts.append(sphere(1255, 480, 11, b_color))
    parts.append('<text class="label-bold" x="1280" y="489">B — body center</text>')
    parts.append('<text class="label" x="1698" y="489" text-anchor="end">1 × 1 = 1</text>')
    parts.append(sphere(1255, 559, 11, x_color))
    parts.append('<text class="label-bold" x="1280" y="568">X — face centers</text>')
    parts.append('<text class="label" x="1698" y="568" text-anchor="end">6 × 1/2 = 3</text>')
    parts.append(f'<line x1="1238" y1="620" x2="1702" y2="620" stroke="{P["border"]}" stroke-width="2"/>')
    parts.append('<text class="label-bold-mid" x="1470" y="676">1 A + 1 B + 3 X = ABX₃</text>')
    parts.append('<text class="small" x="1240" y="735">B site: 6-coordinate octahedron</text>')
    parts.append('<text class="small" x="1240" y="773">A site: 12-coordinate cavity</text>')
    parts.append(caption("Fig. 5 | Ideal cubic ABX₃ perovskite: unit cell, BX₆ coordination and per-cell site count. Schematic; real structures may distort."))
    return doc("mechanism_perovskite", "Perovskite ABX₃ structure", "Ideal cubic ABX3 perovskite unit cell, BX6 octahedron and site count.", "\n  ".join(parts))


def main() -> int:
    figures = {
        "mechanism_material.svg": figure_material(),
        "mechanism_molecule.svg": figure_molecule(),
        "mechanism_virus.svg": figure_virus(),
        "mechanism_workflow.svg": figure_workflow(),
        "mechanism_perovskite.svg": figure_perovskite(),
    }
    for name, content in figures.items():
        (HERE / name).write_text(content + "\n", encoding="utf-8")
        print(HERE / name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
