#!/usr/bin/env python3
"""Render a list of Excalidraw elements to SVG (and PNG), and write a .excalidraw file.

Input is the compact element format used by the Excalidraw MCP connector:
rectangle / ellipse / diamond / text / arrow / line, with optional `label`
on shapes and arrows. Pseudo-elements (cameraUpdate, delete,
restoreCheckpoint) are handled or ignored.

Usage:
    python3 render_excalidraw.py diagram.json --out out/diagram
    -> out/diagram.svg, out/diagram.png (if cairosvg is installed), out/diagram.excalidraw

Standard library only, except PNG export, which needs `pip install cairosvg`
(plus the cairo system library) or the `rsvg-convert` command.
"""

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

FONT = "Virgil, 'Excalifont', 'Segoe Print', 'Comic Sans MS', 'Chalkboard SE', cursive"
DEFAULTS = {
    "strokeColor": "#1e1e1e",
    "backgroundColor": "transparent",
    "fillStyle": "solid",
    "strokeWidth": 2,
    "strokeStyle": "solid",
    "roughness": 1,
    "opacity": 100,
}
PSEUDO = {"cameraUpdate", "restoreCheckpoint", "delete"}
PAD = 40


def load_elements(path):
    data = json.loads(Path(path).read_text())
    if isinstance(data, dict):  # a full .excalidraw file
        data = data.get("elements", [])
    deleted = set()
    for el in data:
        if el.get("type") == "delete":
            deleted.update(i.strip() for i in str(el.get("ids", "")).split(",") if i.strip())
    out = []
    for el in data:
        if el.get("type") in PSEUDO or el.get("id") in deleted or el.get("isDeleted"):
            continue
        if el.get("containerId") in deleted:
            continue
        out.append({**DEFAULTS, **el})
    return out


def text_size(text, font_size):
    lines = str(text).split("\n")
    width = max(len(line) for line in lines) * font_size * 0.55
    height = len(lines) * font_size * 1.25
    return width, height


def element_bounds(el):
    x, y = el.get("x", 0), el.get("y", 0)
    if el["type"] in ("arrow", "line"):
        pts = el.get("points") or [[0, 0], [el.get("width", 0), el.get("height", 0)]]
        xs = [x + p[0] for p in pts]
        ys = [y + p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)
    if el["type"] == "text" and not el.get("width"):
        w, h = text_size(el.get("text", ""), el.get("fontSize", 20))
        return x, y, x + w, y + h
    return x, y, x + el.get("width", 0), y + el.get("height", 0)


def jitter(rng, amount):
    return rng.uniform(-amount, amount)


def rough_path(points, rng, roughness, closed):
    """Hand-drawn style: perturb vertices and bow each edge slightly."""
    if roughness <= 0:
        d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in points)
        return d + (" Z" if closed else "")
    amt = 1.2 * roughness
    pts = [(px + jitter(rng, amt), py + jitter(rng, amt)) for px, py in points]
    if closed:
        pts.append(pts[0])
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        length = math.hypot(x2 - x1, y2 - y1) or 1
        bow = jitter(rng, min(3.0, length * 0.02) * roughness)
        nx, ny = -(y2 - y1) / length, (x2 - x1) / length
        d += f" Q {mx + nx * bow:.1f} {my + ny * bow:.1f} {x2:.1f} {y2:.1f}"
    return d


def rounded_rect_points(x, y, w, h, r, steps=4):
    r = max(0, min(r, w / 2, h / 2))
    if r == 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    pts = []
    corners = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]
    for cx, cy, start in corners:
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ellipse_points(x, y, w, h, n=24):
    cx, cy, rx, ry = x + w / 2, y + h / 2, w / 2, h / 2
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def style_attrs(el, fill=True):
    stroke = el["strokeColor"]
    attrs = [
        f'stroke="{escape(stroke)}"',
        f'stroke-width="{el["strokeWidth"]}"',
        'stroke-linecap="round"',
        'stroke-linejoin="round"',
    ]
    if el["strokeStyle"] == "dashed":
        attrs.append('stroke-dasharray="8 8"')
    elif el["strokeStyle"] == "dotted":
        attrs.append('stroke-dasharray="1.5 6"')
    bg = el["backgroundColor"]
    if fill and bg and bg != "transparent":
        attrs.append(f'fill="{escape(bg)}"')
    else:
        attrs.append('fill="none"')
    if el["opacity"] != 100:
        attrs.append(f'opacity="{el["opacity"] / 100:.2f}"')
    return " ".join(attrs)


def svg_text(text, cx, cy, font_size, color, anchor="middle", top=None, background=None):
    lines = str(text).split("\n")
    line_h = font_size * 1.25
    if top is None:
        top = cy - line_h * len(lines) / 2
    parts = []
    if background:
        w, h = text_size(text, font_size)
        left = cx - w / 2 if anchor == "middle" else cx
        parts.append(f'<rect x="{left - 4:.1f}" y="{top - 2:.1f}" width="{w + 8:.1f}" height="{h + 4:.1f}" fill="{background}"/>')
    for i, line in enumerate(lines):
        y = top + line_h * i + font_size * 0.95
        parts.append(
            f'<text x="{cx:.1f}" y="{y:.1f}" font-family="{escape(FONT)}" font-size="{font_size}" '
            f'fill="{escape(color)}" text-anchor="{anchor}">{escape(line)}</text>'
        )
    return "\n".join(parts)


def arrowhead(x1, y1, x2, y2, kind, el):
    if not kind:
        return ""
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 10 + el["strokeWidth"] * 2
    color = escape(el["strokeColor"])
    if kind == "dot":
        return f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{size / 3:.1f}" fill="{color}"/>'
    if kind == "bar":
        dx, dy = math.cos(ang + math.pi / 2) * size / 2, math.sin(ang + math.pi / 2) * size / 2
        return f'<line x1="{x2 - dx:.1f}" y1="{y2 - dy:.1f}" x2="{x2 + dx:.1f}" y2="{y2 + dy:.1f}" stroke="{color}" stroke-width="{el["strokeWidth"]}"/>'
    left = (x2 - size * math.cos(ang - 0.45), y2 - size * math.sin(ang - 0.45))
    right = (x2 - size * math.cos(ang + 0.45), y2 - size * math.sin(ang + 0.45))
    if kind == "triangle":
        return f'<path d="M {left[0]:.1f} {left[1]:.1f} L {x2:.1f} {y2:.1f} L {right[0]:.1f} {right[1]:.1f} Z" fill="{color}" stroke="{color}"/>'
    return (
        f'<path d="M {left[0]:.1f} {left[1]:.1f} L {x2:.1f} {y2:.1f} L {right[0]:.1f} {right[1]:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="{el["strokeWidth"]}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def render_element(el, bound_text):
    rng = random.Random(str(el.get("id", "")))
    t = el["type"]
    x, y = el.get("x", 0), el.get("y", 0)
    w, h = el.get("width", 0), el.get("height", 0)
    rough = el.get("roughness", 1)
    out = []

    if t in ("rectangle", "ellipse", "diamond"):
        if t == "rectangle":
            radius = min(w, h) * 0.25 if el.get("roundness") else 0
            pts = rounded_rect_points(x, y, w, h, radius)
        elif t == "ellipse":
            pts = ellipse_points(x, y, w, h)
        else:
            pts = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
        out.append(f'<path d="{rough_path(pts, rng, rough, True)}" {style_attrs(el)}/>')
        label = el.get("label") or bound_text.get(el.get("id"))
        if label:
            fs = label.get("fontSize", 20)
            color = label.get("strokeColor", "#1e1e1e")
            out.append(svg_text(label.get("text", ""), x + w / 2, y + h / 2, fs, color))

    elif t in ("arrow", "line"):
        pts = el.get("points") or [[0, 0], [w, h]]
        abs_pts = [(x + p[0], y + p[1]) for p in pts]
        out.append(f'<path d="{rough_path(abs_pts, rng, rough * 0.6, False)}" {style_attrs(el, fill=False)}/>')
        if t == "arrow" and len(abs_pts) >= 2:
            end = el.get("endArrowhead", "arrow")
            out.append(arrowhead(*abs_pts[-2], *abs_pts[-1], end, el))
            out.append(arrowhead(*abs_pts[1], *abs_pts[0], el.get("startArrowhead"), el))
        label = el.get("label") or bound_text.get(el.get("id"))
        if label:
            mid = len(abs_pts) // 2
            if len(abs_pts) % 2 == 0:
                (ax, ay), (bx, by) = abs_pts[mid - 1], abs_pts[mid]
                mx, my = (ax + bx) / 2, (ay + by) / 2
            else:
                mx, my = abs_pts[mid]
            fs = label.get("fontSize", 16)
            out.append(svg_text(label.get("text", ""), mx, my, fs, label.get("strokeColor", "#1e1e1e"), background="#ffffff"))

    elif t == "text":
        if el.get("containerId"):
            return ""  # drawn by its container
        fs = el.get("fontSize", 20)
        out.append(svg_text(el.get("text", ""), x, y, fs, el["strokeColor"], anchor="start", top=y))

    elif t == "freedraw":
        pts = [(x + p[0], y + p[1]) for p in el.get("points", [])]
        if len(pts) > 1:
            d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
            out.append(f'<path d="{d}" {style_attrs(el, fill=False)}/>')

    return "\n".join(out)


def to_svg(elements):
    bound_text = {
        el["containerId"]: {"text": el.get("text", ""), "fontSize": el.get("fontSize", 20), "strokeColor": el["strokeColor"]}
        for el in elements
        if el["type"] == "text" and el.get("containerId")
    }
    boxes = [element_bounds(el) for el in elements]
    if not boxes:
        raise SystemExit("no drawable elements in input")
    min_x = min(b[0] for b in boxes) - PAD
    min_y = min(b[1] for b in boxes) - PAD
    width = max(b[2] for b in boxes) - min_x + PAD
    height = max(b[3] for b in boxes) - min_y + PAD
    body = "\n".join(render_element(el, bound_text) for el in elements)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="{min_x:.1f} {min_y:.1f} {width:.1f} {height:.1f}">\n'
        f'<rect x="{min_x:.1f}" y="{min_y:.1f}" width="{width:.1f}" height="{height:.1f}" fill="#ffffff"/>\n'
        f"{body}\n</svg>\n"
    )


def to_excalidraw_file(elements):
    """Expand `label` shorthand into bound text so excalidraw.com can open the file."""
    out = []
    for i, el in enumerate(elements):
        el = {k: v for k, v in el.items() if k != "label"}
        el.setdefault("id", f"el{i}")
        el.setdefault("angle", 0)
        el.setdefault("seed", random.Random(el["id"]).randint(1, 2**31))
        el.setdefault("version", 1)
        el.setdefault("isDeleted", False)
        label = elements[i].get("label")
        if label:
            text_id = f'{el["id"]}_label'
            fs = label.get("fontSize", 20)
            tw, th = text_size(label.get("text", ""), fs)
            bx, by, bx2, by2 = element_bounds(elements[i])
            el.setdefault("boundElements", []).append({"type": "text", "id": text_id})
            out.append(el)
            out.append({
                **DEFAULTS,
                "type": "text", "id": text_id,
                "x": (bx + bx2) / 2 - tw / 2, "y": (by + by2) / 2 - th / 2,
                "width": tw, "height": th,
                "text": label.get("text", ""), "originalText": label.get("text", ""),
                "fontSize": fs, "fontFamily": 1,
                "textAlign": "center", "verticalAlign": "middle",
                "containerId": el["id"], "angle": 0, "version": 1, "isDeleted": False,
            })
            continue
        if el["type"] == "text":
            el.setdefault("fontFamily", 1)
            el.setdefault("originalText", el.get("text", ""))
            if not el.get("width"):
                el["width"], el["height"] = text_size(el.get("text", ""), el.get("fontSize", 20))
        out.append(el)
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "whiteboard-to-notion",
        "elements": out,
        "appState": {"viewBackgroundColor": "#ffffff"},
        "files": {},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="JSON file: an array of Excalidraw elements or a .excalidraw file")
    ap.add_argument("--out", required=True, help="output path without extension")
    ap.add_argument("--scale", type=float, default=2.0, help="PNG scale factor (default 2)")
    args = ap.parse_args()

    elements = load_elements(args.input)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    svg = to_svg(elements)
    out.with_suffix(".svg").write_text(svg)
    out.with_suffix(".excalidraw").write_text(json.dumps(to_excalidraw_file(elements), indent=1))
    print(f"wrote {out.with_suffix('.svg')}")
    print(f"wrote {out.with_suffix('.excalidraw')}")

    png = out.with_suffix(".png")
    try:
        import cairosvg  # needs the system cairo library, not only the pip package

        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(png), scale=args.scale)
    except Exception as err:  # ImportError, or OSError when libcairo is missing
        if shutil.which("rsvg-convert"):
            subprocess.run(
                ["rsvg-convert", "-z", str(args.scale), "-o", str(png), str(out.with_suffix(".svg"))],
                check=True,
            )
        else:
            print(f"PNG skipped ({type(err).__name__}): install cairosvg or rsvg-convert, or upload the SVG", file=sys.stderr)
            return
    print(f"wrote {png}")


if __name__ == "__main__":
    main()
