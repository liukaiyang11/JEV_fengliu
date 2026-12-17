#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate SVG XML & 4-color discipline, render 3000px PNGs via Chrome Headless,
and optionally generate 4x4 visual QA contact sheets.
"""

import argparse
import concurrent.futures
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from PIL import Image

ALLOWED_COLORS = {"#172B3A", "#F5F4EF", "#D96C37", "#56616C", "none"}
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]


def find_chrome():
    for p in CHROME_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Chrome/Edge/Chromium not found for headless SVG rendering.")


def validate_svgs(svg_dir):
    svgs = sorted(f for f in os.listdir(svg_dir) if f.endswith(".svg"))
    bad_colors = []
    for fn in svgs:
        tree = ET.parse(os.path.join(svg_dir, fn))
        for el in tree.getroot().iter():
            for attr in ("fill", "stroke"):
                val = el.attrib.get(attr)
                if val and val not in ALLOWED_COLORS:
                    bad_colors.append((fn, attr, val))
    return svgs, bad_colors


def render_all(svg_dir, png_dir, svgs, target_w=3000, workers=6):
    chrome = find_chrome()
    os.makedirs(png_dir, exist_ok=True)

    def render_one(fname):
        spath = os.path.join(svg_dir, fname)
        ppath = os.path.join(png_dir, fname[:-4] + ".png")
        with open(spath, "r", encoding="utf-8") as f:
            txt = f.read()
        m = re.search(r'width="(\d+)"\s+height="(\d+)"', txt)
        if not m:
            raise ValueError(f"Missing numeric width/height in {fname}")
        w, h = int(m.group(1)), int(m.group(2))
        scale = target_w / w
        target_h = int(round(h * scale))
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--window-size={w},{h}",
                f"--force-device-scale-factor={scale:.6f}",
                f"--screenshot={ppath}",
                f"file://{os.path.abspath(spath)}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        im = Image.open(ppath)
        if im.size != (target_w, target_h):
            im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
            im.save(ppath, optimize=True)
        return fname, im.size

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(render_one, svgs))


def make_sheets(png_dir, sheet_out, per_sheet=16):
    os.makedirs(sheet_out, exist_ok=True)
    pngs = sorted(f for f in os.listdir(png_dir) if f.endswith(".png"))
    cols, tw, th = 4, 520, 320
    paths = []
    for idx in range(0, len(pngs), per_sheet):
        chunk = pngs[idx : idx + per_sheet]
        rows = math.ceil(len(chunk) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * th), (230, 228, 220))
        for i, fn in enumerate(chunk):
            im = Image.open(os.path.join(png_dir, fn)).convert("RGB")
            im.thumbnail((tw - 12, th - 12), Image.Resampling.LANCZOS)
            r, c = divmod(i, cols)
            sheet.paste(im, (c * tw + (tw - im.width) // 2, r * th + (th - im.height) // 2))
        out = os.path.join(sheet_out, f"sheet_{(idx // per_sheet) + 1}.jpg")
        sheet.save(out, quality=92)
        paths.append(out)
    return paths


def main():
    ap = argparse.ArgumentParser(description="Validate SVGs and render 3000px PNGs.")
    ap.add_argument("--dir", required=True, help="Article root directory containing svg/ and png/")
    ap.add_argument("--width", type=int, default=3000, help="Target PNG width (default 3000)")
    ap.add_argument("--only", nargs="*", help="Optional subset of SVG filenames to render")
    ap.add_argument("--check-only", action="store_true", help="Only validate SVGs without rendering PNGs")
    ap.add_argument("--sheet-out", help="Directory to output 4x4 visual QA contact sheets")
    args = ap.parse_args()

    svg_dir = os.path.join(args.dir, "svg")
    png_dir = os.path.join(args.dir, "png")

    svgs, bad_colors = validate_svgs(svg_dir)
    print(f"SVG count: {len(svgs)} | Off-brand colors: {len(bad_colors)}")
    if bad_colors:
        for item in bad_colors[:10]:
            print("  OFF-BRAND:", item)
        sys.exit(1)

    if args.check_only:
        return

    targets = args.only if args.only else svgs
    res = render_all(svg_dir, png_dir, targets, target_w=args.width)
    print(f"Rendered {len(res)} PNGs at {args.width}px width.")
    if args.sheet_out:
        sheets = make_sheets(png_dir, args.sheet_out)
        print("Saved contact sheets:", sheets)


if __name__ == "__main__":
    main()
