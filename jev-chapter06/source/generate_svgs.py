#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all 21 brand-compliant SVGs for JEV Chapter 06 using fengliu-knowledge-viz svg_core."""

import json
import math
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
SKILL_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "fengliu-knowledge-viz" / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

from svg_core import Canvas, GRAY, NAVY, ORANGE, PAPER, load_profile

PROFILE = load_profile(str(REPO_ROOT))
BRAND = PROFILE.get("brand_footer", "风柳骑士  /  AI 决策模型深度研究")
SVG_DIR = ROOT / "svg"
DATA = json.loads((ROOT / "source" / "diagram-data.json").read_text(encoding="utf-8"))


def wrap(text, max_units):
    lines, cur, width = [], "", 0
    i, s = 0, str(text)
    while i < len(s):
        ch = s[i]
        if ch == "\n":
            lines.append(cur); cur, width = "", 0; i += 1; continue
        if ch.isascii() and (ch.isalnum() or ch in "[-_./:"):
            j = i
            while j < len(s) and s[j].isascii() and (s[j].isalnum() or s[j] in "[-_./:]"):
                j += 1
            tok = s[i:j]
            if width + len(tok) > max_units and cur:
                lines.append(cur.rstrip()); cur, width = "", 0
            cur += tok; width += len(tok); i = j; continue
        u = 2 if unicodedata.east_asian_width(ch) in ("W", "F", "A") else 1
        if width + u > max_units and cur:
            lines.append(cur.rstrip()); cur, width = "", 0
        cur += ch; width += u; i += 1
    if cur:
        lines.append(cur.rstrip())
    return lines


def tag_for(kind):
    return {"flow": "工程架构图", "matrix": "结构矩阵图", "compare": "双列对比图", "compare3": "三级对比图", "donut": "实验分布图", "cycle": "闭环飞轮图"}.get(kind, "架构图")


def short_takeaway(cap, title):
    s = (cap or title).strip()
    if len(s) > 46:
        for sep in ("。", "；"):
            if sep in s[:46]:
                return s.split(sep, 1)[0] + sep
        return s[:44] + "…"
    return s


def build_one(idx, d):
    code = f"6–{idx:02d}"
    fn = f"6-{idx:02d}.svg"
    title = d["title"]
    kind = d.get("kind", "flow")
    tag = tag_for(kind)
    takeaway = short_takeaway(d.get("caption", ""), title)
    w = 1040

    if kind == "flow":
        rows = d["rows"]
        acc_set = set(d.get("accent", []))
        dark_set = set(d.get("dark", []))
        # Calculate heights
        row_h = []
        for row in rows:
            if len(row) == 1:
                row_h.append(56)
            else:
                n = len(row) - 1
                cols = 1 if n == 1 else 2 if n in (2, 4) else 3 if n in (3, 6) else 2
                nr = math.ceil(n / cols)
                row_h.append(48 + nr * 48 + max(0, nr - 1) * 10 + 16)
        gap = 24
        h = 104 + sum(row_h) + gap * (len(rows) - 1) + 84
        c = Canvas(code, title, tag, takeaway, width=w, height=int(h), brand=BRAND)
        y = 104
        for i, (row, rh) in enumerate(zip(rows, row_h)):
            if i > 0:
                prev_acc = (i - 1) in acc_set
                c.line(w / 2, y - gap, w / 2, y - 3, stroke=ORANGE if prev_acc else NAVY, sw=2, arrow="O" if prev_acc else "N")
            is_acc = i in acc_set
            is_dark = i in dark_set
            theme = "orange" if is_acc else ("dark" if is_dark else "light")
            bx, bw = 64, w - 128
            if len(row) == 1:
                c.box(bx, y, bw, rh, row[0], theme=theme, rx=6, title_size=16.5)
            else:
                if is_acc:
                    c.rect(bx, y, bw, rh, fill=ORANGE, stroke=ORANGE, sw=1.5, rx=6)
                    hc = PAPER
                elif is_dark:
                    c.rect(bx, y, bw, rh, fill=NAVY, stroke=NAVY, sw=1.5, rx=6)
                    hc = PAPER
                else:
                    c.rect(bx, y, bw, rh, fill=NAVY, fo=0.04, stroke=GRAY, sw=1.3, so=0.55, rx=6)
                    hc = NAVY
                c.text(w / 2, y + 30, row[0], size=17, fill=hc, weight=700, anchor="middle")
                n = len(row) - 1
                cols = 1 if n == 1 else 2 if n in (2, 4) else 3 if n in (3, 6) else 2
                inner_w = bw - 36
                cg = 12
                cw = (inner_w - (cols - 1) * cg) / cols
                for j, sub in enumerate(row[1:]):
                    sx = bx + 18 + (j % cols) * (cw + cg)
                    sy = y + 44 + (j // cols) * 58
                    lines = wrap(sub, max(10, int((cw - 16) / (13.5 * 0.56))))
                    c.rect(sx, sy, cw, 48, fill=PAPER, stroke=GRAY if not (is_acc or is_dark) else "none", sw=1, so=0.4, rx=5)
                    c.mtext(sx + cw / 2, sy + 27, lines, size=13.5, fill=NAVY, weight=600, anchor="middle", lh=18)
            y += rh + gap
        c.save(str(SVG_DIR), fn)

    elif kind == "matrix":
        cards = d["cards"]
        nrows = math.ceil(len(cards) / 2)
        rh, gap = 110, 22
        h = 104 + nrows * rh + (nrows - 1) * gap + 84
        c = Canvas(code, title, tag, takeaway, width=w, height=int(h), brand=BRAND)
        cw = (w - 92 - 24) / 2
        for i, (a, b, desc) in enumerate(cards):
            x = 46 + (i % 2) * (cw + 24)
            y = 104 + (i // 2) * (rh + gap)
            c.rect(x, y, cw, rh, fill=PAPER, stroke=GRAY, sw=1.3, so=0.55, rx=6)
            c.rect(x, y, 6, rh, fill=ORANGE if i % 2 == 0 else NAVY, stroke="none", rx=2)
            c.text(x + 22, y + 32, a, size=17.5, fill=ORANGE if i % 2 == 0 else NAVY, weight=700)
            c.text(x + 22, y + 62, b, size=15.5, fill=NAVY, weight=650)
            c.text(x + 22, y + 88, desc, size=13.5, fill=GRAY, weight=500)
        c.save(str(SVG_DIR), fn)

    elif kind in ("compare", "compare3"):
        columns = d.get("columns") or [d["left"], d["right"]]
        n = len(columns)
        mx, cg = 46, 20
        bw = (w - 2 * mx - (n - 1) * cg) / n
        max_y = 0
        # Compute column heights
        col_heights = []
        for col in columns:
            cy = 104
            for row in col:
                rh = 66 if len(row) <= 2 else 34 + len(row) * 24
                cy += rh + 24
            col_heights.append(cy)
        max_y = max(col_heights)
        has_footer = bool(d.get("footer"))
        h = max_y + (76 if has_footer else 0) + 74
        c = Canvas(code, title, tag, takeaway, width=w, height=int(h), brand=BRAND)
        for i, col in enumerate(columns):
            x = mx + i * (bw + cg)
            y = 104
            for j, row in enumerate(col):
                rh = 66 if len(row) <= 2 else 34 + len(row) * 24
                if j > 0:
                    c.line(x + bw / 2, y - 24, x + bw / 2, y - 3, stroke=NAVY, sw=2, arrow="N")
                is_o = (j == 2 and n == 3) or (j == 1 and i == 1)
                is_n = (j == 1 and i == 0)
                theme = "orange" if is_o else ("dark" if is_n else "light")
                c.box(x, y, bw, rh, row[0], row[1:] if len(row) > 1 else None, theme=theme, rx=6, title_size=16, sub_size=13.5)
                y += rh + 24
        if has_footer:
            c.box(mx, max_y + 2, w - 2 * mx, 54, d["footer"], theme="orange", rx=6, title_size=16.5)
        c.save(str(SVG_DIR), fn)

    elif kind == "donut":
        c = Canvas(code, title, tag, takeaway, width=w, height=430, brand=BRAND)
        cx, cy, r = 270, 232, 98
        circ = 2 * math.pi * r
        c.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRAY}" stroke-opacity="0.22" stroke-width="34"/>')
        c.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ORANGE}" stroke-width="34" stroke-dasharray="{circ*0.625:.2f} {circ*0.375:.2f}" transform="rotate(-90 {cx} {cy})"/>')
        c.text(cx, cy + 4, "62.5%", size=34, fill=ORANGE, weight=700, anchor="middle")
        c.text(cx, cy + 32, "样本准确率", size=15, fill=GRAY, weight=600, anchor="middle")
        c.text(470, 164, "正确判断：5 / 8", size=22, fill=NAVY, weight=700)
        c.text(470, 208, "错误判断：3 / 8", size=22, fill=ORANGE, weight=700)
        c.text(470, 260, "假阳性（FP · 误拦截）：2", size=17, fill=GRAY, weight=600)
        c.text(470, 294, "假阴性（FN · 漏检）：1", size=17, fill=GRAY, weight=600)
        c.save(str(SVG_DIR), fn)

    elif kind == "cycle":
        c = Canvas(code, title, tag, takeaway, width=w, height=620, brand=BRAND)
        cx, cy, r = 520, 326, 188
        coords = [(cx + r * math.cos(math.radians(-90 + i * 60)), cy + r * math.sin(math.radians(-90 + i * 60))) for i in range(6)]
        for i in range(6):
            a1 = math.radians(-90 + i * 60 + 23)
            a2 = math.radians(-90 + (i + 1) * 60 - 23)
            c.path(f"M{cx + r * math.cos(a1):.1f} {cy + r * math.sin(a1):.1f} A{r} {r} 0 0 1 {cx + r * math.cos(a2):.1f} {cy + r * math.sin(a2):.1f}", stroke=ORANGE if i in (2, 3) else NAVY, sw=2.6, arrow="O" if i in (2, 3) else "N")
        for i, (x, y) in enumerate(coords):
            c.box(x - 94, y - 34, 188, 68, d["nodes"][i], f"STEP 0{i+1}", theme="orange" if i in (2, 3) else "dark", rx=6, title_size=17.5, sub_size=12)
        c.circle(cx, cy, 88, fill=ORANGE, fo=0.10, stroke=ORANGE, sw=2)
        c.text(cx, cy - 4, "Decision", size=22, fill=NAVY, weight=700, anchor="middle")
        c.text(cx, cy + 24, "Harness", size=22, fill=ORANGE, weight=700, anchor="middle")
        c.save(str(SVG_DIR), fn)

    return {"file": fn, "code": code, "fig_num": f"图 6-{idx}", "title": title, "caption": d.get("caption", "按原章图示重建。"), "tag": tag}


def build_all():
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for i, d in enumerate(DATA, 1):
        manifest[f"FIG{i:02d}"] = build_one(i, d)
    (ROOT / "source" / "manifest_fengliu.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} brand-compliant SVGs in {SVG_DIR}")


if __name__ == "__main__":
    build_all()
