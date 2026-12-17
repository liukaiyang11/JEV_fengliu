# -*- coding: utf-8 -*-
"""Universal programmatic SVG primitives for 风柳骑士 · Knowledge Visualization.

Supports project-level viz-profile.json so series brand footers stay parameterized
across FDE, JEV, and future tutorial series while locking the 4-color palette.
"""

import json
import os
from xml.sax.saxutils import escape

NAVY = "#172B3A"
PAPER = "#F5F4EF"
ORANGE = "#D96C37"
GRAY = "#56616C"
ALLOWED_COLORS = {NAVY, PAPER, ORANGE, GRAY, "none"}
FONT = "Arial, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif"


def load_profile(start_dir=None):
    """Walk upward from start_dir (or CWD) to find viz-profile.json."""
    cur = os.path.abspath(start_dir or os.getcwd())
    while True:
        cand = os.path.join(cur, "viz-profile.json")
        if os.path.exists(cand):
            with open(cand, "r", encoding="utf-8") as f:
                return json.load(f)
        parent = os.path.dirname(cur)
        if parent == cur:
            return {}
        cur = parent


def esc(text):
    return escape(str(text))


class Canvas:
    def __init__(self, code, title, tag, takeaway, width=1000, height=560, brand=None):
        if brand is None:
            prof = load_profile()
            brand = prof.get("brand_footer", "风柳骑士  /  Knowledge Visualization")
        self.code = code
        self.title = title
        self.tag = tag
        self.takeaway = takeaway
        self.brand = brand
        self.w = width
        self.h = height
        self.elems = []
        self.mid = code.replace("–", "").replace("-", "").replace(" ", "")

    def add(self, s):
        self.elems.append(s)

    def rect(self, x, y, w, h, fill=PAPER, stroke="none", sw=1.5, rx=5, fo=1, so=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        so_a = f' stroke-opacity="{so}"' if stroke != "none" and so != 1 else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{fill}" fill-opacity="{fo}" stroke="{stroke}" stroke-width="{sw}"{so_a} rx="{rx}"{d}/>'
        )

    def circle(self, cx, cy, r, fill=NAVY, stroke="none", sw=1.5, fo=1):
        self.add(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
            f'fill-opacity="{fo}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def path(self, d, fill="none", stroke=GRAY, sw=2, op=1, dash=None, arrow=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        ar = f' marker-end="url(#m{self.mid}{arrow})"' if arrow else ""
        self.add(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'opacity="{op}"{da}{ar}/>'
        )

    def line(self, x1, y1, x2, y2, stroke=GRAY, sw=2, op=1, dash=None, arrow=None):
        self.path(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}", "none", stroke, sw, op, dash, arrow)

    def polygon(self, pts, fill=NAVY, stroke="none", sw=1.5, fo=1):
        pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(
            f'<polygon points="{pstr}" fill="{fill}" fill-opacity="{fo}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def text(self, x, y, txt, size=16, fill=NAVY, weight=500, anchor="start", op=1):
        op_a = f' opacity="{op}"' if op != 1 else ""
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{op_a}>{esc(txt)}</text>'
        )

    def mtext(self, x, y, lines, size=15, fill=NAVY, weight=500, anchor="middle", lh=None):
        if lh is None:
            lh = size * 1.42
        start_y = y - (len(lines) - 1) * lh / 2.0
        for i, line in enumerate(lines):
            self.text(x, start_y + i * lh, line, size=size, fill=fill, weight=weight, anchor=anchor)

    def box(self, x, y, w, h, title, sub=None, theme="light", rx=6, title_size=18, sub_size=14, badge=None):
        """Draw a styled box. Themes: light, dark, orange, orange-tint, navy-tint, dashed."""
        if theme == "dark":
            self.rect(x, y, w, h, fill=NAVY, stroke=NAVY, sw=1.5, rx=rx)
            tc, sc = PAPER, PAPER
        elif theme == "orange":
            self.rect(x, y, w, h, fill=ORANGE, stroke=ORANGE, sw=1.5, rx=rx)
            tc, sc = PAPER, PAPER
        elif theme == "orange-tint":
            self.rect(x, y, w, h, fill=ORANGE, fo=0.10, stroke=ORANGE, sw=1.8, rx=rx)
            tc, sc = NAVY, GRAY
        elif theme == "navy-tint":
            self.rect(x, y, w, h, fill=NAVY, fo=0.06, stroke=NAVY, sw=1.5, rx=rx)
            tc, sc = NAVY, GRAY
        elif theme == "dashed":
            self.rect(x, y, w, h, fill=PAPER, stroke=GRAY, sw=1.5, rx=rx, dash="5 4")
            tc, sc = NAVY, GRAY
        else:
            self.rect(x, y, w, h, fill=PAPER, stroke=GRAY, sw=1.5, rx=rx)
            tc, sc = NAVY, GRAY

        cx = x + w / 2.0
        if badge:
            bw = len(badge) * 11 + 16
            self.rect(x + 10, y - 11, bw, 22, fill=ORANGE if theme != "orange" else NAVY, stroke="none", rx=3)
            self.text(x + 10 + bw / 2.0, y + 4.5, badge, size=12, fill=PAPER, weight=700, anchor="middle")

        if sub:
            sub_lines = sub if isinstance(sub, list) else [sub]
            t_lines = title if isinstance(title, list) else [title]
            total_h = len(t_lines) * (title_size * 1.32) + len(sub_lines) * (sub_size * 1.4) + 6
            top_y = y + (h - total_h) / 2.0 + title_size * 0.85
            for i, tl in enumerate(t_lines):
                self.text(cx, top_y + i * title_size * 1.32, tl, size=title_size, fill=tc, weight=650, anchor="middle")
            sub_top = top_y + len(t_lines) * title_size * 1.32 + 4
            for i, sl in enumerate(sub_lines):
                self.text(cx, sub_top + i * sub_size * 1.4, sl, size=sub_size, fill=sc, weight=500, anchor="middle", op=0.92 if theme in ("dark", "orange") else 1)
        else:
            t_lines = title if isinstance(title, list) else [title]
            self.mtext(cx, y + h / 2.0 + title_size * 0.34, t_lines, size=title_size, fill=tc, weight=650, anchor="middle")

    def diamond(self, cx, cy, hw, hh, lines, fill=PAPER, stroke=NAVY, tc=NAVY, size=14):
        pts = [(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)]
        self.polygon(pts, fill=fill, stroke=stroke, sw=1.8)
        self.mtext(cx, cy + size * 0.35, lines if isinstance(lines, list) else [lines], size=size, fill=tc, weight=650, anchor="middle", lh=size * 1.3)

    def render(self):
        m = self.mid
        defs = (
            f'<defs>'
            f'<marker id="m{m}O" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto" markerUnits="userSpaceOnUse">'
            f'<path d="M0 1L11 6L0 11Z" fill="{ORANGE}"/></marker>'
            f'<marker id="m{m}N" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto" markerUnits="userSpaceOnUse">'
            f'<path d="M0 1L11 6L0 11Z" fill="{NAVY}"/></marker>'
            f'<marker id="m{m}G" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto" markerUnits="userSpaceOnUse">'
            f'<path d="M0 1L11 6L0 11Z" fill="{GRAY}"/></marker>'
            f'</defs>'
        )
        header = [
            f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="{PAPER}"/>',
            f'<rect x="40" y="28" width="7" height="31" fill="{ORANGE}"/>',
            f'<text x="60" y="52" font-size="23" fill="{NAVY}" font-weight="700" text-anchor="start">{esc(self.code)}</text>',
            f'<text x="142" y="53" font-size="25" fill="{NAVY}" font-weight="650" text-anchor="start">{esc(self.title)}</text>',
            f'<text x="{self.w - 40}" y="50" font-size="16" fill="{GRAY}" font-weight="500" text-anchor="end">{esc(self.tag)}</text>',
            f'<path d="M40 80 L{self.w - 40} 80" fill="none" stroke="{NAVY}" stroke-width="1.5" opacity="0.42"/>',
        ]
        fy = self.h - 60
        footer = [
            f'<path d="M40 {fy} L{self.w - 40} {fy}" fill="none" stroke="{NAVY}" stroke-width="1" opacity="0.30"/>',
            f'<text x="40" y="{fy + 36}" font-size="15.5" fill="{GRAY}" font-weight="500" text-anchor="start">{esc(self.takeaway)}</text>',
            f'<text x="{self.w - 40}" y="{fy + 36}" font-size="15.5" fill="{NAVY}" font-weight="600" text-anchor="end">{esc(self.brand)}</text>',
        ]
        body = "\n".join(header + self.elems + footer)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.title)}" '
            f'font-family="{FONT}"><title>{esc(self.title)}</title>\n{defs}\n{body}\n</svg>'
        )

    def save(self, out_dir, filename):
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.render())
        return path
