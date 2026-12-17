#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run headless Chrome QA (desktop 1440px + mobile 390px), verify Markdown links,
and optionally package & verify a ZIP archive for a 风柳骑士 deliverable folder.
"""

import argparse
import os
import re
import subprocess
import sys

NODE_QA_SCRIPT = r"""
const { spawn } = require('child_process');
const htmlUrl = 'file://' + process.argv[1];
const port = 9240 + Math.floor(Math.random() * 50);
const chromePath = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

async function waitForCDP() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/list`);
      const list = await r.json();
      const page = list.find(t => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 150));
  }
  throw new Error('CDP timeout');
}

(async () => {
  const proc = spawn(chromePath, [
    '--headless=new', '--disable-gpu', `--remote-debugging-port=${port}`,
    '--no-first-run', '--no-default-browser-check', htmlUrl
  ], { stdio: 'ignore' });
  let failed = false;
  try {
    const wsUrl = await waitForCDP();
    const ws = new WebSocket(wsUrl);
    await new Promise(res => ws.addEventListener('open', res));
    let mid = 1;
    const errors = [];
    const pending = new Map();
    ws.addEventListener('message', ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
      else if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.text);
    });
    const send = (method, params = {}) => new Promise(res => {
      const id = mid++; pending.set(id, res);
      ws.send(JSON.stringify({ id, method, params }));
    });
    const evalJS = async expr => (await send('Runtime.evaluate', { expression: expr, returnByValue: true })).result.result.value;

    await send('Runtime.enable');
    await send('Page.enable');
    await new Promise(r => setTimeout(r, 500));

    for (const [w, h] of [[1440, 900], [390, 844]]) {
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 500 });
      await new Promise(r => setTimeout(r, 200));
      const rep = await evalJS(`(() => {
        const imgs = [...document.querySelectorAll('figure img')];
        const broken = imgs.filter(i => !i.complete || i.naturalWidth === 0).length;
        const overflow = document.documentElement.scrollWidth > window.innerWidth;
        const badLinks = [...document.querySelectorAll('a[href^="#"]')]
          .map(a => decodeURIComponent(a.getAttribute('href').slice(1)))
          .filter(id => id && !document.getElementById(id));
        return { w: window.innerWidth, scrollW: document.documentElement.scrollWidth, overflow, imgCount: imgs.length, broken, badLinks };
      })()`);
      console.log(`Viewport ${w}px:`, JSON.stringify(rep));
      if (rep.overflow || rep.broken > 0 || rep.badLinks.length > 0) failed = true;
    }
    console.log('JS Runtime Errors:', JSON.stringify(errors));
    if (errors.length > 0) failed = true;
    ws.close();
  } finally {
    proc.kill();
  }
  process.exit(failed ? 1 : 0);
})();
"""


def check_markdown(article_dir, md_path):
    with open(md_path, "r", encoding="utf-8") as f:
        txt = f.read()
    refs = re.findall(r"!\[[^\]]*\]\((svg/[^)]+)\)", txt)
    missing = [r for r in refs if not os.path.exists(os.path.join(article_dir, r))]
    print(f"Markdown SVG refs: {len(refs)} | Missing: {len(missing)}")
    if missing:
        print("  MISSING:", missing)
        return False
    return True


def package_zip(article_dir, name):
    parent = os.path.dirname(os.path.abspath(article_dir))
    folder = os.path.basename(os.path.abspath(article_dir))
    zip_rel = os.path.join(folder, f"{name}.zip")
    zip_abs = os.path.join(parent, zip_rel)
    if os.path.exists(zip_abs):
        os.remove(zip_abs)
    # Collect standard files inside folder
    entries = []
    for item in sorted(os.listdir(article_dir)):
        if item.endswith(".zip") or item == ".DS_Store":
            continue
        entries.append(os.path.join(folder, item))
    subprocess.run(["zip", "-rq", zip_rel] + entries, cwd=parent, check=True)
    res = subprocess.run(["unzip", "-t", zip_rel], cwd=parent, capture_output=True, text=True, check=True)
    last = res.stdout.strip().splitlines()[-1]
    print(f"Packaged {zip_abs} ({os.path.getsize(zip_abs) / 1024 / 1024:.2f} MB) -> {last}")


def main():
    ap = argparse.ArgumentParser(description="QA and package a 风柳骑士 deliverable folder.")
    ap.add_argument("--dir", required=True, help="Article directory (e.g. FDE-04)")
    ap.add_argument("--name", required=True, help="Base filename (e.g. FDE-04)")
    ap.add_argument("--zip", action="store_true", help="Create and test ZIP archive")
    args = ap.parse_args()

    article_dir = os.path.abspath(args.dir)
    html_path = os.path.join(article_dir, f"{args.name}.html")
    md_path = os.path.join(article_dir, f"{args.name}.md")

    if not os.path.exists(html_path):
        print("ERROR: HTML not found:", html_path)
        sys.exit(1)

    r = subprocess.run(["node", "-e", NODE_QA_SCRIPT, html_path])
    if r.returncode != 0:
        sys.exit(r.returncode)

    if os.path.exists(md_path):
        if not check_markdown(article_dir, md_path):
            sys.exit(1)

    if args.zip:
        package_zip(article_dir, args.name)


if __name__ == "__main__":
    main()
