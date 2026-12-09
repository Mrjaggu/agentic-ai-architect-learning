#!/usr/bin/env python3
"""
Diagram generator for the course visuals.

Every diagram is described as data in reader/diagram_specs.py (boxes, groups,
arrows, notes) and rendered here to assets/diagrams/<name>.svg in one shared
visual language. Edit the spec, re-run, and every diagram stays consistent —
which is what lets the course be updated quickly as the field moves.

    python3 reader/diagrams.py          # (also run automatically by build_reader_v2.py)

Colors use the reader's CSS variables when the SVG is inlined in the reader
(so light/dark themes work) and fall back to fixed colors when the .svg file
is viewed directly on GitHub.
"""
import html
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(REPO_ROOT, "assets", "diagrams")

# kind -> (stroke, fill rgba)  — semi-transparent fills read well on dark and light
KINDS = {
    "neutral": ("#94a3b8", "rgba(148,163,184,0.10)"),
    "accent": ("#6366f1", "rgba(99,102,241,0.14)"),
    "teal": ("#14b8a6", "rgba(20,184,166,0.14)"),
    "green": ("#22c55e", "rgba(34,197,94,0.14)"),
    "amber": ("#f59e0b", "rgba(245,158,11,0.16)"),
    "red": ("#ef4444", "rgba(239,68,68,0.14)"),
    "sky": ("#0ea5e9", "rgba(14,165,233,0.14)"),
    "purple": ("#a855f7", "rgba(168,85,247,0.14)"),
}

STYLE = """<style>
.dg-t{font:600 14px 'IBM Plex Sans',Segoe UI,Arial,sans-serif;fill:var(--ink,#334155)}
.dg-s{font:400 12px 'IBM Plex Sans',Segoe UI,Arial,sans-serif;fill:var(--muted,#64748b)}
.dg-g{font:600 12px 'IBM Plex Sans',Segoe UI,Arial,sans-serif;fill:var(--muted,#64748b);letter-spacing:.04em}
.dg-title{font:700 16px 'IBM Plex Sans',Segoe UI,Arial,sans-serif;fill:var(--ink,#334155)}
.dg-e{stroke:var(--muted,#64748b);stroke-width:1.4;fill:none}
.dg-el{font:500 11.5px 'IBM Plex Sans',Segoe UI,Arial,sans-serif;fill:var(--muted,#64748b)}
</style>"""


def esc(t):
    return html.escape(str(t), quote=True)


def text_lines(x, y, lines, cls, anchor="middle", lh=16):
    out = []
    n = len(lines)
    start = y - (n - 1) * lh / 2
    for k, line in enumerate(lines):
        out.append(f'<text class="{cls}" x="{x:.1f}" y="{start + k * lh:.1f}" '
                   f'text-anchor="{anchor}" dominant-baseline="central">{esc(line)}</text>')
    return out


def node_svg(n):
    stroke, fill = KINDS[n.get("kind", "neutral")]
    x, y, w, h = n["x"], n["y"], n["w"], n["h"]
    dash = ' stroke-dasharray="5 4"' if n.get("dashed") else ""
    rx = n.get("rx", 8)
    out = []
    if n.get("solid", True):  # opaque underlay so boxes inside groups / over lines stay crisp
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" style="fill:var(--card-bg,#ffffff)"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
               f'style="fill:{fill};stroke:{stroke}" stroke-width="1.2"{dash}/>')
    label = n.get("label", "").split("\n") if n.get("label") else []
    sub = n.get("sub", "").split("\n") if n.get("sub") else []
    cx = x + w / 2
    if label and sub:
        total = len(label) * 17 + len(sub) * 15 + 4
        top = y + h / 2 - total / 2
        out += text_lines(cx, top + len(label) * 17 / 2, label, "dg-t", lh=17)
        out += text_lines(cx, top + len(label) * 17 + 4 + len(sub) * 15 / 2, sub, "dg-s", lh=15)
    elif label:
        out += text_lines(cx, y + h / 2, label, "dg-t", lh=17)
    elif sub:
        out += text_lines(cx, y + h / 2, sub, "dg-s", lh=15)
    return out


def group_svg(g):
    stroke, fill = KINDS[g.get("kind", "neutral")]
    out = [f'<rect x="{g["x"]}" y="{g["y"]}" width="{g["w"]}" height="{g["h"]}" rx="14" '
           f'style="fill:{fill};stroke:{stroke}" stroke-width="1" stroke-dasharray="6 5" opacity="0.9"/>']
    if g.get("label"):
        out.append(f'<text class="dg-g" x="{g["x"] + 14}" y="{g["y"] + 18}">{esc(g["label"].upper())}</text>')
    return out


def anchor(n, side):
    x, y, w, h = n["x"], n["y"], n["w"], n["h"]
    return {
        "r": (x + w, y + h / 2), "l": (x, y + h / 2),
        "t": (x + w / 2, y), "b": (x + w / 2, y + h),
    }[side]


def auto_sides(a, b):
    ax, ay, aw, ah = a["x"], a["y"], a["w"], a["h"]
    bx, by, bw, bh = b["x"], b["y"], b["w"], b["h"]
    if bx >= ax + aw - 2:
        return "r", "l"
    if bx + bw <= ax + 2:
        return "l", "r"
    if by >= ay + ah:
        return "b", "t"
    return "t", "b"


def edge_svg(e, nodes):
    a, b = nodes[e["from"]], nodes[e["to"]]
    sa, sb = e.get("sides", auto_sides(a, b))
    p1, p2 = tuple(e.get("start") or anchor(a, sa)), tuple(e.get("end") or anchor(b, sb))
    pts = [p1] + [tuple(v) for v in e.get("via", [])] + [p2]
    if not e.get("via") and e.get("elbow"):
        if sa in ("r", "l"):
            midx = (p1[0] + p2[0]) / 2
            pts = [p1, (midx, p1[1]), (midx, p2[1]), p2]
        else:
            midy = (p1[1] + p2[1]) / 2
            pts = [p1, (p1[0], midy), (p2[0], midy), p2]
    d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    color = KINDS[e["kind"]][0] if e.get("kind") else None
    style = f' style="stroke:{color}"' if color else ""
    dash = ' stroke-dasharray="5 4"' if e.get("dashed") else ""
    marker = "" if e.get("noarrow") else (' marker-end="url(#ah-c)"' if color else ' marker-end="url(#ah)"')
    out = [f'<path class="dg-e" d="{d}"{style}{dash}{marker}/>']
    if e.get("label"):
        lx, ly = e.get("label_at") or ((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2 - 8)
        out.append(f'<text class="dg-el" x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle">{esc(e["label"])}</text>')
    return out


def note_svg(nt):
    cls = nt.get("cls", "dg-s")
    return text_lines(nt["x"], nt["y"], nt["text"].split("\n"), cls,
                      anchor=nt.get("anchor", "middle"), lh=nt.get("lh", 16))


def render(spec):
    w, h = spec["w"], spec["h"]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
           f'aria-labelledby="t d">',
           f'<title id="t">{esc(spec["title"])}</title>',
           f'<desc id="d">{esc(spec.get("desc", spec["title"]))}</desc>',
           STYLE,
           '<defs>'
           '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M1 1 L9 5 L1 9" fill="none" stroke="#64748b" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker>'
           '<marker id="ah-c" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M1 1 L9 5 L1 9" fill="none" stroke="context-stroke" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker>'
           '</defs>']
    if spec.get("heading"):
        out.append(f'<text class="dg-title" x="{w / 2}" y="26" text-anchor="middle">{esc(spec["heading"])}</text>')
    for g in spec.get("groups", []):
        out += group_svg(g)
    out += spec.get("raw", [])
    nodes = {n["id"]: n for n in spec.get("nodes", [])}
    for e in spec.get("edges", []):
        out += edge_svg(e, nodes)
    for n in spec.get("nodes", []):
        out += node_svg(n)
    for nt in spec.get("notes", []):
        out += note_svg(nt)
    for lg in spec.get("legend", []):
        stroke, fill = KINDS[lg["kind"]]
        out.append(f'<rect x="{lg["x"]}" y="{lg["y"]}" width="14" height="14" rx="3" style="fill:{fill};stroke:{stroke}"/>')
        out.append(f'<text class="dg-s" x="{lg["x"] + 20}" y="{lg["y"] + 7}" dominant-baseline="central">{esc(lg["text"])}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def build_all():
    from diagram_specs import SPECS  # noqa: E402  (sibling module)
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, spec in SPECS.items():
        with open(os.path.join(OUT_DIR, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render(spec))
    return len(SPECS)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, SCRIPT_DIR)
    print("Rendered", build_all(), "diagrams to", OUT_DIR)
