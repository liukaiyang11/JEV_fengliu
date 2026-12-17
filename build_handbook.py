#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble all 5 refactored JEV chapters into a single offline All-in-One HTML handbook:
JEV-Handbook.html (and synced root index.html), preserving 100% of content, 137 SVGs,
MathML formulas, 30 interactive labs, 30-scene library, 23-repo registry, and 68 quiz items.
"""

import json
import re
from html import escape as E
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
SHELL_PATH = ROOT / ".agents" / "skills" / "fengliu-knowledge-viz" / "resources" / "article_shell.html"
PROFILE = json.loads((ROOT / "viz-profile.json").read_text(encoding="utf-8"))

CHAPTERS = [
    {"num": "01", "short": "认知 · 技术定位", "label": "认知", "dir": "jev-chapter01", "file": "jev-chapter01.html", "quiz_total": 10},
    {"num": "02", "short": "原理 · 架构训练", "label": "原理", "dir": "jev-chapter02", "file": "jev-chapter02.html", "quiz_total": 12},
    {"num": "03", "short": "性能 · 评测选型", "label": "性能", "dir": "jev-chapter03", "file": "jev-chapter03.html", "quiz_total": 14},
    {"num": "04", "short": "业务 · 商业价值", "label": "业务", "dir": "jev-chapter04", "file": "jev-chapter04.html", "quiz_total": 15},
    {"num": "05", "short": "生态 · 开源拆解", "label": "生态", "dir": "jev-chapter05", "file": "jev-chapter05.html", "quiz_total": 17},
    {"num": "06", "short": "工程 · 工程实践", "label": "工程", "dir": "jev-chapter06", "file": "jev-chapter06.html", "quiz_total": 15},
]


def extract_chapter(ch):
    """Extract article HTML, nav HTML, quick links, extra CSS, and custom JS from a built chapter HTML."""
    html_text = (ROOT / ch["dir"] / ch["file"]).read_text(encoding="utf-8")
    soup = BeautifulSoup(html_text, "html.parser")
    num = ch["num"]
    prefix = f"c{num}-"

    # Extract article inner contents
    article = soup.find("article")
    # Pull out inline <style> inside article (EXTRA_CSS)
    extra_css_parts = []
    for st in list(article.find_all("style")):
        extra_css_parts.append(st.get_text())
        st.decompose()

    # Prefix all IDs, for=, aria-controls=, internal href="#...", and radio name= inside article
    for el in article.find_all(True):
        if el.has_attr("id"):
            el["id"] = prefix + el["id"]
        if el.has_attr("for"):
            fv = el["for"]
            el["for"] = [prefix + x for x in fv] if isinstance(fv, list) else (prefix + fv)
        if el.has_attr("href") and el["href"].startswith("#") and len(el["href"]) > 1:
            el["href"] = "#" + prefix + el["href"][1:]
        if el.name == "input" and el.get("type") == "radio" and el.has_attr("name"):
            el["name"] = prefix + el["name"]

    # Remove chapter-bar inside each chapter pane (since global top tab bar replaces it cleanly)
    for cb in list(article.select(".chapter-bar")):
        cb.decompose()

    # Extract nav links & quick links from <nav>, prefixing href and data-parent
    nav = soup.find("nav")
    nav_links = []
    search_items = []
    for a in nav.find_all("a", recursive=False):
        href = a.get("href", "")
        if href.startswith("#") and len(href) > 1:
            a["href"] = "#" + prefix + href[1:]
        if a.has_attr("data-parent"):
            a["data-parent"] = prefix + a["data-parent"]
        nav_links.append(str(a))
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        search_items.append({
            "ch": num,
            "chLabel": f"{num} {ch['label']}",
            "title": txt,
            "href": a["href"],
            "isSub": "sub" in (a.get("class") or []),
        })

    quick_div = nav.find("div", class_="quick")
    quick_links = []
    if quick_div:
        for a in quick_div.find_all("a"):
            href = a.get("href", "")
            if href.startswith("#") and len(href) > 1:
                a["href"] = "#" + prefix + href[1:]
            quick_links.append(str(a))

    # Extract CUSTOM_JS from the final <script> tag (everything after `track();`)
    scripts = soup.find_all("script")
    main_js = scripts[-1].get_text()
    marker = "track();"
    idx = main_js.rfind(marker)
    custom_js = main_js[idx + len(marker):].strip() if idx != -1 else ""

    # Scope custom_js cleanly inside a sandboxed function bound to #pane-NN
    # Rewrite radio name selectors & document.getElementById / document.querySelectorAll
    if num == "01":
        custom_js = custom_js.replace("input[name=risk]", f"input[name={prefix}risk]")
        custom_js = custom_js.replace("input[name=task-input]", f"input[name={prefix}task-input]")

    # Replace direct `document.getElementById(` / `document.querySelector` / `document.querySelectorAll` inside chapter JS
    # AND default root params `r=document` / `el=document` -> `pane`, plus `#quiz` / `#scene-` / `#chapter-data` selectors.
    scoped_js = (
        custom_js
        .replace("r=document", "r=pane")
        .replace("el=document", "el=pane")
        .replace("document.getElementById(", "doc.getElementById(")
        .replace("document.querySelectorAll(", "doc.querySelectorAll(")
        .replace("document.querySelector(", "doc.querySelector(")
        .replace("'#quiz", f"'#{prefix}quiz")
        .replace("'#chapter-data'", f"'#{prefix}chapter-data'")
        .replace("'#scene-", f"'#{prefix}scene-")
    )

    # Wrap chapter JS with local `$`, `all`, `put`, `doc` scoped to #pane-NN
    wrapped_js = f"""
// === Chapter {num} scoped module ===
(()=>{{
  const pane = document.getElementById('pane-{num}');
  const P = '{prefix}';
  const $ = id => pane.querySelector('#' + CSS.escape(P + id)) || pane.querySelector('#' + CSS.escape(id));
  const all = s => [...pane.querySelectorAll(s)];
  const put = (id, v) => {{ const el = $(id); if (el) el.textContent = v; }};
  const doc = {{
    getElementById: id => $(id),
    querySelector: s => {{
      if (s.startsWith('#') && !s.includes(' ')) return $(s.slice(1));
      return pane.querySelector(s);
    }},
    querySelectorAll: s => pane.querySelectorAll(s),
  }};
  // Ensure chapter-internal quiz updates trigger global handbook progress bar
  pane.addEventListener('change', e => {{
    if (e.target.matches('.quiz-check, [data-q]')) setTimeout(window.__updateGlobalQuiz, 0);
  }});
  pane.addEventListener('click', e => {{
    if (e.target.matches('[id*="reset"]')) setTimeout(window.__updateGlobalQuiz, 0);
  }});
  {scoped_js}
}})();
"""

    # Scope EXTRA_CSS rules under #pane-NN so chapters never conflict
    scoped_css_lines = []
    raw_css = "\n".join(extra_css_parts)
    # Strip @media blocks cleanly or keep global-safe rules
    for block in re.split(r"(\n@media[^{]+\{[\s\S]*?\}\s*\})", raw_css):
        block = block.strip()
        if not block:
            continue
        if block.startswith("@media"):
            # Scope selectors inside @media
            m = re.match(r"(@media[^{]+\{)([\s\S]*)\}$", block)
            if m:
                inner = re.sub(r"(^|\})\s*([^{}@]+)\{", lambda x: f"{x.group(1)} #pane-{num} " + f", #pane-{num} ".join(s.strip() for s in x.group(2).split(",")) + "{", m.group(2))
                scoped_css_lines.append(f"{m.group(1)}{inner}}}")
        else:
            for rule in re.findall(r"([^{}]+)\{([^{}]+)\}", block):
                sels, body = rule[0].strip(), rule[1].strip()
                if sels.startswith("nav "):
                    continue
                prefixed = ", ".join(f"#pane-{num} {s.strip()}" for s in sels.split(","))
                scoped_css_lines.append(f"{prefixed}{{{body}}}")

    return {
        "num": num,
        "article_html": article.decode_contents(),
        "nav_html": "\n".join(nav_links),
        "quick_html": "\n".join(quick_links),
        "css": "\n".join(scoped_css_lines),
        "js": wrapped_js,
        "search_items": search_items,
    }


def build():
    extracted = [extract_chapter(ch) for ch in CHAPTERS]

    # Build top chapter tabs bar (all 6 chapters active!)
    tab_btns = []
    for i, ch in enumerate(CHAPTERS):
        active = " active" if i == 0 else ""
        tab_btns.append(
            f'<button type="button" class="ch-tab{active}" data-switch="{ch["num"]}" aria-selected="{"true" if i == 0 else "false"}">'
            f'<b>{ch["num"]}</b><span>{E(ch["short"])}</span></button>'
        )

    # Build chapter panes with prev/next footer navigation
    panes_html = []
    nav_groups_html = []
    quick_groups_html = []
    all_search = []

    for i, (ch, data) in enumerate(zip(CHAPTERS, extracted)):
        num = ch["num"]
        active = " active" if i == 0 else ""
        prev_btn = (
            f'<button type="button" class="pager-btn" data-switch="{CHAPTERS[i-1]["num"]}">← 上一章：{CHAPTERS[i-1]["num"]} {E(CHAPTERS[i-1]["label"])}</button>'
            if i > 0 else '<span></span>'
        )
        next_btn = (
            f'<button type="button" class="pager-btn primary" data-switch="{CHAPTERS[i+1]["num"]}">下一章：{CHAPTERS[i+1]["num"]} {E(CHAPTERS[i+1]["label"])} →</button>'
            if i < len(CHAPTERS) - 1 else '<span class="hint">🎉 全书六章（01–06）已全部完结</span>'
        )
        panes_html.append(
            f'<section class="ch-pane{active}" id="pane-{num}" data-ch="{num}">'
            f'{data["article_html"]}'
            f'<div class="chapter-pager">{prev_btn}{next_btn}</div>'
            f'</section>'
        )
        nav_groups_html.append(f'<div class="nav-group{active}" data-nav="{num}">{data["nav_html"]}</div>')
        quick_groups_html.append(f'<div class="quick quick-group{active}" data-quick="{num}">{data["quick_html"]}</div>')
        all_search.extend(data["search_items"])

    # Extract base CSS from article_shell.html
    shell_txt = SHELL_PATH.read_text(encoding="utf-8")
    base_css_m = re.search(r"<style>([\s\S]*?)</style>", shell_txt)
    base_css = base_css_m.group(1)

    handbook_css = """
/* === All-in-One Handbook Extensions === */
header{position:sticky;top:0;z-index:10;background:var(--p);border-bottom:1px solid var(--line)}
.header-top{width:min(1240px,94%);margin:auto;height:62px;display:flex;align-items:center;justify-content:space-between;gap:14px}
.header-actions{display:flex;align-items:center;gap:10px}
.search-trigger{display:inline-flex;align-items:center;gap:8px;padding:6px 12px;border:1px solid var(--line);background:var(--wash);border-radius:3px;font-size:13.5px;color:var(--g);min-height:36px}
.search-trigger:hover{border-color:var(--o);color:var(--n)}
.search-trigger kbd{font:600 11.5px Arial;padding:1px 5px;border:1px solid var(--line);border-radius:2px;background:var(--p);color:var(--n)}
.theme-toggle{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border:1px solid var(--line);background:var(--wash);border-radius:3px;font-size:13.5px;font-weight:600;color:var(--n);min-height:36px;white-space:nowrap}
.theme-toggle:hover{border-color:var(--o);color:var(--o);background:var(--o-wash)}
.theme-toggle .t-ico{font-size:15px;line-height:1}
html[data-theme="dark"] .ch-tabs-wrap{background:#141B24}
html[data-theme="dark"] .ch-tab.active{background:var(--p);color:var(--n)}
html[data-theme="dark"] .search-trigger,html[data-theme="dark"] .theme-toggle{background:#161E28;border-color:rgba(232,230,223,.18)}
html[data-theme="dark"] .search-trigger kbd{background:#0F141B;border-color:rgba(232,230,223,.22)}
html[data-theme="dark"] .global-prog{background:#141B24}
html[data-theme="dark"] .pager-btn{background:#161E28;border-color:rgba(232,230,223,.18);color:var(--n)}
html[data-theme="dark"] .pager-btn:hover{border-color:var(--o);color:var(--o)}
html[data-theme="dark"] .pager-btn.primary{background:#223042;color:#F2F0E9;border-color:rgba(232,230,223,.22)}
html[data-theme="dark"] .pager-btn.primary:hover{background:var(--o);border-color:var(--o);color:#0F141B}
html[data-theme="dark"] dialog#search-dlg{border-color:rgba(232,230,223,.24);box-shadow:0 20px 56px rgba(0,0,0,.68)}
html[data-theme="dark"] .search-head{background:#1A2330}
html[data-theme="dark"] .search-head button{background:#223042;color:#F2F0E9}
html[data-theme="dark"] .search-head button:hover{background:var(--o);color:#0F141B}
.ch-tabs-wrap{background:var(--wash);border-top:1px solid var(--line);overflow-x:auto;scrollbar-width:none}
.ch-tabs-wrap::-webkit-scrollbar{display:none}
.ch-tabs{width:min(1240px,94%);margin:auto;display:flex;align-items:stretch;gap:2px;min-width:max-content}
.ch-tab{display:inline-flex;align-items:center;gap:6px;padding:9px 15px;font-size:13.5px;font-weight:600;color:var(--g);border-bottom:3px solid transparent;white-space:nowrap;transition:color .15s,border-color .15s}
.ch-tab b{font:700 12px Arial}
.ch-tab:hover{color:var(--n)}
.ch-tab.active{color:var(--n);background:var(--p);border-bottom-color:var(--o);font-weight:700}
.ch-tab.active b{color:var(--o)}
.ch-tab.disabled{opacity:.42;cursor:default}
.ch-global-stat{margin-left:auto;display:inline-flex;align-items:center;gap:6px;font-size:13px;color:var(--g);padding:0 6px;white-space:nowrap}
.ch-global-stat b{color:var(--o);font-family:Arial,sans-serif}
.layout{width:min(1240px,94%);grid-template-columns:256px minmax(0,860px);gap:4.5%}
nav{top:116px;max-height:calc(100dvh - 134px)}
nav a span{width:36px}
.nav-group,.quick-group,.ch-pane{display:none}
.nav-group.active{display:block}
.quick-group.active{display:grid}
.ch-pane.active{display:block}
.global-prog{margin-top:18px;padding:12px 13px;background:var(--wash);border:1px solid var(--line);font-size:12.5px;color:var(--g)}
.global-prog strong{color:var(--n);display:flex;justify-content:space-between;font-size:13px}
.global-prog .g-bar{height:7px;background:var(--line);border-radius:2px;overflow:hidden;margin:7px 0 5px}
.global-prog .g-bar i{display:block;height:100%;width:0;background:var(--o);transition:width .25s}
.chapter-pager{display:flex;justify-content:space-between;align-items:center;gap:14px;margin:46px 0 18px;padding-top:22px;border-top:2px solid var(--n);flex-wrap:wrap}
.pager-btn{background:var(--wash);border:1px solid var(--line);color:var(--n);padding:10px 18px;font-size:15px;font-weight:650;border-radius:3px}
.pager-btn:hover{border-color:var(--o);color:var(--o)}
.pager-btn.primary{background:var(--n);color:var(--p);border-color:var(--n)}
.pager-btn.primary:hover{background:var(--o);border-color:var(--o);color:var(--p)}
/* Search Dialog */
dialog#search-dlg{width:min(680px,94vw);max-height:80dvh;border:1px solid var(--n);box-shadow:0 16px 48px #172b3a44}
.search-head{display:flex;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid var(--line);background:var(--wash)}
.search-head input{flex:1;border:0;background:transparent;font-size:16px;outline:none;color:var(--n)}
.search-head button{background:var(--n);color:var(--p);padding:5px 11px;border-radius:3px;font-size:13px}
.search-list{max-height:58dvh;overflow:auto;padding:8px 0}
.search-item{display:flex;align-items:baseline;gap:10px;width:100%;text-align:left;padding:9px 16px;border-bottom:1px solid var(--line);font-size:14.5px}
.search-item:hover{background:var(--o-wash)}
.search-item b{font:700 12px Arial,"PingFang SC";color:var(--o);white-space:nowrap;min-width:52px}
.search-item.sub{padding-left:28px;font-size:13.5px;color:var(--g)}
.search-empty{padding:24px;text-align:center;color:var(--g);font-size:14.5px}
:root{scroll-padding-top:124px}
@media(max-width:1020px){
  .header-top{width:92%}
  .ch-tabs{width:92%}
  .search-trigger span,.search-trigger kbd,.ch-global-stat,.theme-toggle .t-lbl{display:none}
  aside{top:105px}
}
@media(max-width:640px){
  .header-top{height:54px}
  .ch-tab{padding:8px 11px;font-size:12.5px}
  .ch-tab span{display:none}
  .ch-tab.active span{display:inline}
  aside{top:96px}
}
"""

    chapter_css = "\n".join(d["css"] for d in extracted)
    chapter_js = "\n".join(d["js"] for d in extracted)
    search_json = json.dumps(all_search, ensure_ascii=False).replace("</", "<\\/")

    core_js = r"""
const $=id=>document.getElementById(id), all=s=>[...document.querySelectorAll(s)];
const put=(id,v)=>{const el=$(id);if(el)el.textContent=v};
let currentCh='01';

// Global Quiz Progress Aggregator (83 total questions across Ch01-06)
window.__updateGlobalQuiz = function(){
  const total = 83;
  const checked = all('.ch-pane .quiz-check:checked, .ch-pane [data-q]:checked').length;
  put('global-quiz-top', checked + ' / ' + total);
  put('global-quiz-side', checked + ' / ' + total);
  const bar = $('global-quiz-bar');
  if(bar) bar.style.width = (checked / total * 100).toFixed(1) + '%';
};

// Switch Active Chapter (0-refresh SPA)
function switchChapter(ch, targetId=null, pushHash=true){
  if(!document.getElementById('pane-' + ch)) return;
  currentCh = ch;
  all('.ch-pane').forEach(p => p.classList.toggle('active', p.dataset.ch === ch));
  all('.nav-group').forEach(n => n.classList.toggle('active', n.dataset.nav === ch));
  all('.quick-group').forEach(q => q.classList.toggle('active', q.dataset.quick === ch));
  all('.ch-tab[data-switch]').forEach(b => {
    const on = b.dataset.switch === ch;
    b.classList.toggle('active', on);
    b.setAttribute('aria-selected', String(on));
  });
  const activeTab = document.querySelector(`.ch-tab[data-switch="${ch}"]`);
  if(activeTab) put('nav-ch-label', `章节目录（${ch}）`);
  menu(false);
  if(pushHash) history.replaceState(null, '', targetId ? ('#' + targetId) : ('#ch' + ch));
  if(targetId){
    const el = document.getElementById(targetId);
    if(el) el.scrollIntoView({behavior:'auto', block:'start'});
  } else {
    window.scrollTo(0, 0);
  }
  track();
}

all('[data-switch]').forEach(btn => btn.addEventListener('click', () => switchChapter(btn.dataset.switch)));

// Cross-chapter link interception
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]');
  if(!a) return;
  const id = decodeURIComponent(a.getAttribute('href').slice(1));
  const m = id.match(/^c(0[1-6])-/);
  if(m && m[1] !== currentCh){
    e.preventDefault();
    switchChapter(m[1], id);
  }
});

// Lightbox across all 137 SVGs
const canvas=document.querySelector('.canvas'), light=$('light');
function fit(full){canvas.classList.toggle('full',full);canvas.scrollTo(0,0)}
all('figure button').forEach(b=>b.onclick=()=>{
  canvas.replaceChildren(b.closest('figure').querySelector('img').cloneNode());
  light.showModal();
  fit(innerWidth<820);
});
$('fit').onclick=()=>fit(false);
$('actual').onclick=()=>fit(true);
$('close').onclick=()=>light.close();
light.addEventListener('click',e=>{if(e.target===light)light.close()});

// Dark Code Block Copy Buttons
all('.code-dark .copy-btn').forEach(btn=>btn.onclick=async()=>{
  const code=btn.closest('.code-dark').querySelector('pre').textContent;
  try{await navigator.clipboard.writeText(code);btn.textContent='已复制';setTimeout(()=>btn.textContent='复制',1500)}
  catch{
    const ta=document.createElement('textarea');ta.value=code;ta.style.position='fixed';ta.style.opacity='0';document.body.append(ta);ta.select();
    let ok=false;try{ok=document.execCommand('copy')}catch{}ta.remove();
    btn.textContent=ok?'已复制':'请手动复制';setTimeout(()=>btn.textContent='复制',1800);
  }
});

// Mobile TOC Drawer
function menu(open){
  document.querySelector('aside').classList.toggle('on',open);
  $('toc').setAttribute('aria-expanded',String(open));
  put('toc',open?'关闭　×':'目录　☰');
}
$('toc').onclick=()=>menu($('toc').getAttribute('aria-expanded')==='false');
all('nav a, .header-top a').forEach(a=>a.onclick=()=>menu(false));

// Active Chapter Scroll & 2-Level Collapsible TOC Tracking
function track(){
  const max=document.documentElement.scrollHeight-innerHeight;
  $('reading').style.width=(max>0?Math.min(100,scrollY/max*100):0)+'%';
  const pane=document.getElementById('pane-' + currentCh);
  const navG=document.querySelector(`.nav-group[data-nav="${currentCh}"]`);
  if(!pane||!navG) return;
  const headings=[...pane.querySelectorAll('h2[id], h3[id]')];
  const navLinks=[...navG.querySelectorAll('a[href^="#"]')];
  const cur=headings.filter(h=>h.getBoundingClientRect().top<=150).pop() || headings[0];
  if(!cur) return;
  let activeParent=null;
  navLinks.forEach(a=>{
    const hit=decodeURIComponent(a.getAttribute('href').slice(1))===cur.id;
    a.classList.toggle('active',hit);
    if(hit) activeParent=a.dataset.parent||cur.id;
  });
  if(activeParent){
    navG.querySelectorAll('a.sub').forEach(s=>s.classList.toggle('expanded',s.dataset.parent===activeParent));
  }
}
addEventListener('scroll',track,{passive:true});
addEventListener('resize',track);

// Global Cross-Chapter Search Modal (Cmd+K / Ctrl+K)
const searchData = JSON.parse($('handbook-search-data').textContent);
const searchDlg = $('search-dlg'), searchInp = $('search-input'), searchList = $('search-list');
function renderSearch(q){
  const kw = q.trim().toLowerCase();
  const hits = kw ? searchData.filter(x => (x.chLabel + ' ' + x.title).toLowerCase().includes(kw)).slice(0, 40) : searchData.filter(x => !x.isSub).slice(0, 30);
  if(!hits.length){ searchList.innerHTML='<div class="search-empty">未找到匹配章节或小节</div>'; return; }
  searchList.innerHTML = hits.map(x => `<button type="button" class="search-item${x.isSub?' sub':''}" data-go-ch="${x.ch}" data-go-id="${x.href.slice(1)}"><b>${x.chLabel}</b><span>${x.title}</span></button>`).join('');
}
function openSearch(){ renderSearch(searchInp.value); searchDlg.showModal(); searchInp.focus(); }
$('open-search').onclick = openSearch;
$('close-search').onclick = () => searchDlg.close();
searchDlg.addEventListener('click', e => { if(e.target === searchDlg) searchDlg.close(); });
searchInp.addEventListener('input', () => renderSearch(searchInp.value));
searchList.addEventListener('click', e => {
  const btn = e.target.closest('.search-item');
  if(!btn) return;
  searchDlg.close();
  switchChapter(btn.dataset.goCh, btn.dataset.goId);
});
document.addEventListener('keydown', e => {
  if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'){ e.preventDefault(); openSearch(); }
  if(e.key === 'Escape'){ menu(false); }
});

// Theme Switcher (Light / Dark with localStorage persistence)
const themeBtn = $('theme-toggle');
function applyTheme(mode, save=true){
  const isDark = mode === 'dark';
  document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
  if(themeBtn){
    themeBtn.setAttribute('aria-pressed', String(isDark));
    themeBtn.setAttribute('title', isDark ? '切换为亮色阅读风格' : '切换为暗色护眼风格');
    themeBtn.innerHTML = isDark
      ? '<span class="t-ico" aria-hidden="true">☀️</span><span class="t-lbl">亮色</span>'
      : '<span class="t-ico" aria-hidden="true">🌙</span><span class="t-lbl">暗色</span>';
  }
  if(save){ try{ localStorage.setItem('jev-theme', isDark ? 'dark' : 'light'); }catch{} }
}
if(themeBtn){
  const initTheme = document.documentElement.getAttribute('data-theme') || 'light';
  applyTheme(initTheme, false);
  themeBtn.addEventListener('click', () => {
    const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    applyTheme(cur === 'dark' ? 'light' : 'dark', true);
  });
}

// Restore initial chapter from URL hash (#ch02 or #c03-lab-4)
function initFromHash(){
  const h = decodeURIComponent(location.hash.slice(1));
  if(/^ch0[1-6]$/.test(h)){ switchChapter(h.slice(2), null, false); }
  else if(/^c(0[1-6])-/.test(h)){ switchChapter(h.slice(1,3), h, false); }
  else { track(); }
}
"""

    full_html = f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI 决策模型深度研究（第 01–06 章完整合订本） · 风柳骑士</title>
<script>
try{{const t=localStorage.getItem('jev-theme');if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t);}}catch{{}}
</script>
<style>
{base_css}
{handbook_css}
{chapter_css}
</style>
</head>
<body id="top">
<header>
  <div class="header-top">
    <a href="#top" class="logo">
      <svg viewBox="0 0 40 40" width="32" height="32" aria-hidden="true"><path fill="currentColor" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="var(--o)" d="M17 28H32L24 38Z"/></svg>
      风柳骑士 <span>AI 决策模型深度研究 · 全书合订本</span>
    </a>
    <div class="header-actions">
      <button type="button" id="theme-toggle" class="theme-toggle" aria-label="切换亮色或暗色风格" aria-pressed="false"><span class="t-ico" aria-hidden="true">🌙</span><span class="t-lbl">暗色</span></button>
      <button type="button" id="open-search" class="search-trigger" aria-label="全书检索">🔍 <span>全书六章检索</span> <kbd>⌘K</kbd></button>
      <button id="toc" aria-expanded="false">目录　☰</button>
    </div>
  </div>
  <div class="ch-tabs-wrap">
    <div class="ch-tabs" role="tablist" aria-label="章节切换">
      {"".join(tab_btns)}
      <div class="ch-global-stat">全书自测 <b id="global-quiz-top">0 / 83</b></div>
    </div>
  </div>
  <i id="reading"></i>
</header>

<div class="layout">
  <aside>
    <nav>
      <div class="navtitle" id="nav-ch-label">章节目录（01）</div>
      {"".join(nav_groups_html)}
      <div class="navtitle">本章实验与工具</div>
      {"".join(quick_groups_html)}
      <div class="global-prog">
        <strong><span>全书学习总进度</span><span id="global-quiz-side">0 / 83</span></strong>
        <div class="g-bar"><i id="global-quiz-bar"></i></div>
        <div>6 章 · 158 图 · 33 实验 · 83 题自测</div>
      </div>
    </nav>
  </aside>
  <main>
    <article>
      {"".join(panes_html)}
    </article>
    <footer>
      <span>风柳骑士 · Knowledge Visualization（知识可视化） · AI 决策模型深度研究（第 01–06 章完整单文件合订本）</span>
      <a href="#top">返回顶部 ↑</a>
    </footer>
  </main>
</div>

<dialog id="light" aria-label="图片放大查看">
  <div class="bar">
    <button id="fit" type="button">适应窗口</button>
    <button id="actual" type="button">原始尺寸</button>
    <button id="close" type="button">关闭 ×</button>
  </div>
  <div class="canvas"></div>
</dialog>

<dialog id="search-dlg" aria-label="全书目录检索">
  <div class="search-head">
    <span>🔍</span>
    <input id="search-input" type="search" placeholder="输入关键词检索六章目录（如 Calibration / LoRA / TCO / GEO / Strands / Harness）…">
    <button type="button" id="close-search">关闭</button>
  </div>
  <div class="search-list" id="search-list"></div>
</dialog>

<script id="handbook-search-data" type="application/json">{search_json}</script>
<script>
{core_js}
{chapter_js}
window.__updateGlobalQuiz();
initFromHash();
</script>
</body>
</html>"""

    out_main = ROOT / "JEV-Handbook.html"
    out_idx = ROOT / "index.html"
    out_main.write_text(full_html, encoding="utf-8")
    out_idx.write_text(full_html, encoding="utf-8")
    print(f"Built JEV-Handbook.html & index.html ({len(full_html):,} chars, {len(full_html)/1024/1024:.2f} MB, {len(all_search)} searchable headings)")


if __name__ == "__main__":
    build()
