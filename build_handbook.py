#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble all 5 refactored JEV chapters into a single offline All-in-One HTML handbook:
JEV-Handbook.html (and synced root index.html), preserving 100% of content, 137 SVGs,
MathML formulas, 30 interactive labs, 30-scene library, 23-repo registry, and 68 quiz items.
"""

import argparse
import base64
import hashlib
import json
import re
import shutil
from datetime import date
from html import escape as E
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
SHELL_PATH = ROOT / "templates" / "article_shell.html"
PROFILE = json.loads((ROOT / "viz-profile.json").read_text(encoding="utf-8"))
SITE_URL = "https://liukaiyang11.github.io/JEV_fengliu"
REPO_URL = "https://github.com/liukaiyang11/JEV_fengliu"
GITHUB_PROFILE_URL = "https://github.com/liukaiyang11"
ZHIHU_URL = "https://www.zhihu.com/people/pi-pi-kai-9-84"
AUTHOR_SCHEMA = {
    "@type": "Person",
    "name": "风柳骑士",
    "url": ZHIHU_URL,
    "sameAs": [GITHUB_PROFILE_URL, ZHIHU_URL, REPO_URL],
}
FAVICON_DATA_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E"
    "%3Crect width='40' height='40' rx='8' fill='%23172B3A'/%3E"
    "%3Cpath fill='%23F5F4EF' d='M5 7H35L30 14H11ZM11 17H28L23 24H17Z'/%3E"
    "%3Cpath fill='%23D96C37' d='M17 27H30L23 35Z'/%3E%3C/svg%3E"
)

CHAPTERS = [
    {
        "num": "01",
        "short": "认知 · 技术定位",
        "label": "认知",
        "title": "第一章：决策模型的诞生、发展与技术定位",
        "desc": "系统解析 JEV / GEV 等类型化决策模型的诞生背景、发展脉络、Choice/Score/Noul 协议，以及与传统机器学习、深度学习和 LLM 的本质区别与 System 1/2 协同定位。",
        "keywords": "JEV, GEV, TypeSafe Jev, 决策模型, Choice Score Noul, System 1 System 2, AI Agent",
        "dir": "jev-chapter01",
        "file": "jev-chapter01.html",
        "md": "jev-chapter01.md",
        "quiz_total": 10,
        "tldr": {
            "def": "JEV / GEV 等类型化决策模型不是独立于深度学习之外的新算法，而是面向高频语义判断、单次前向计算与结构化概率输出的专用模型路线。",
            "points": [
                "决策与生成分离：通过 Choice / Score / Noul 类型化接口直接输出校准概率，避免 LLM 逐 Token 自回归的高延迟与格式漂移。",
                "System 1 + System 2 协同：决策模型承担 80%+ 高频快速筛选与路由（System 1），仅把低置信度或复杂推理升级给 LLM（System 2）。",
                "并非万能替代：确定性规则仍用代码/规则引擎，高维表格预测仍用 GBDT/XGBoost，语义判断与动态候选项评估才是 JEV 的主战场。",
            ],
        },
    },
    {
        "num": "02",
        "short": "原理 · 架构训练",
        "label": "原理",
        "title": "第二章：JEV 底层架构与训练机制",
        "desc": "深入拆解 JEV 决策模型的 Transformer 共享底座、Decision Template 输入序列化、Decision Head 决策头、KL 与 RPS 损失函数、概率校准、知识蒸馏与从零实现代码。",
        "keywords": "Decision Head, Decision Template, Transformer, LoRA, KL 散度, RPS 损失, 概率校准, 知识蒸馏",
        "dir": "jev-chapter02",
        "file": "jev-chapter02.html",
        "md": "jev-chapter02.md",
        "quiz_total": 12,
        "tldr": {
            "def": "开放权重 JEV 决策模型通常复用预训练 Transformer 主干，仅通过 Decision Template 序列化、轻量级 Decision Head（或受限词元投影）与校准训练实现低延迟决策。",
            "points": [
                "单次前向传播：把状态、判断标准与动态候选项编码进序列，在指定读取位抽取隐藏状态并映射到有限槽位（如 24 槽位），省去多步解码。",
                "复合优化目标：离散选择用交叉熵 / KL 散度蒸馏教师分布，有序打分（Score）结合 RPS 损失，并以温度缩放降低 ECE 校准误差。",
                "工程低门槛复用：通过共享主干 + LoRA 决策适配器或 vLLM 受限词元预测，可在同一服务中兼容普通生成与类型化决策双模式。",
            ],
        },
    },
    {
        "num": "03",
        "short": "性能 · 评测选型",
        "label": "性能",
        "title": "第三章：决策模型的参数规模、性能评测与工程选型",
        "desc": "全面对比主流决策模型参数规模、激活计算量、Benchmark 准确率与 ECE 校准、量化部署显存、P95 延迟吞吐、企业 TCO 成本测算与 XGBoost/BERT/JEV/LLM 对照选型。",
        "keywords": "决策模型评测, Benchmark, ECE 校准, 量化部署, P95 延迟, TCO 成本, 模型选型, GEV-26B",
        "dir": "jev-chapter03",
        "file": "jev-chapter03.html",
        "md": "jev-chapter03.md",
        "quiz_total": 14,
        "tldr": {
            "def": "决策模型选型不能只看标称参数量或单一准确率，必须综合激活参数计算量、显存带宽瓶颈、P95 延迟、ECE 概率校准与规模化 TCO 成本。",
            "points": [
                "MoE 显存陷阱：如 GEV-26B-A4B 虽仅激活 4B 参数，但部署仍需承载完整 26B 专家权重与运行时内存开销。",
                "校准决定治理上限：高准确率不等于概率可信，未经校准的置信度无法安全驱动自动放行、拒答与人工复核阈值。",
                "快慢分流收益公式：当 System 1 拦截率与延迟比满足 r < 1 - T1/T2 时，分层架构可在不牺牲质量的前提下显著压低单次决策成本。",
            ],
        },
    },
    {
        "num": "04",
        "short": "业务 · 商业价值",
        "label": "业务",
        "title": "第四章：决策模型的行业应用与商业价值",
        "desc": "拆解 30 个企业高频决策节点与 Agent Harness 价值边界，覆盖智能客服、金融风控、内容审核、GEO 质检等行业落地架构、ROI 商业测算与产品化机会。",
        "keywords": "决策模型行业应用, AI 商业价值, ROI 测算, Agent Harness, 业务决策节点, GEO 质检",
        "dir": "jev-chapter04",
        "file": "jev-chapter04.html",
        "md": "jev-chapter04.md",
        "quiz_total": 15,
        "tldr": {
            "def": "决策模型的商业落地对象不是笼统的“行业”，而是企业流程中高频、语义密集、可审计且对成本与延迟敏感的具体业务决策节点。",
            "points": [
                "四类高 ROI 场景：智能客服路由与质检、金融合规与风控初筛、内容安全与 GEO 质量审核、Agent 工具调用前的动作守卫（Guardrail）。",
                "价值衡量框架：围绕单次调用成本降幅、人工复核率下降、误判损失控制与回本周期（Payback Period）量化 ROI。",
                "从单点模型到决策单元：单独售卖模型 API 难以形成壁垒，必须沉淀为带策略阈值、证据留痕与反馈闭环的业务决策单元。",
            ],
        },
    },
    {
        "num": "05",
        "short": "生态 · 开源拆解",
        "label": "生态",
        "title": "第五章：开源生态与真实项目深度拆解",
        "desc": "全景梳理全球决策模型开源生态，拆解 TypeSafe Jev、AutoTrust JEV/GEV、Perplexity Decider、AWS Strands Decider、Cloudflare Clef、Julia 1 与 DeepSeek Harness 扩展机制。",
        "keywords": "开源决策模型, Strands Decider, AutoTrust JEV, Perplexity Decider, DeepSeek Harness, 开源生态",
        "dir": "jev-chapter05",
        "file": "jev-chapter05.html",
        "md": "jev-chapter05.md",
        "quiz_total": 17,
        "tldr": {
            "def": "全球决策模型生态已形成协议层、开放权重模型层、推理框架层与 Agent Harness 扩展层四层分工，工程落地应优先复用成熟开源资产而非从零造轮子。",
            "points": [
                "开放权重 ≠ 完全开源：选型前必须核验许可证、固定模型 revision，区分商业闭源 API（如 TypeSafe Jev）与开放权重实现（AutoTrust / Strands / Julia 1）。",
                "本地验证优选轻量路线：个人 Mac 或单卡环境优先用 Julia 1 或 AWS Strands Decider 跑通统一协议与评测闭环。",
                "插件化接入 Harness：以 DeepSeek Harness（Cordis）为例，通过 Tool / Service / Hook 三层扩展接入决策网关，避免侵入核心框架。",
            ],
        },
        "fallback_faq": [
            ("开源生态中哪些决策模型适合在个人 Mac 本地运行验证？", "轻量级模型如 Julia 1 与 AWS Strands Decider（含基于 Gemma 4 的 E2B 路线）适合在本地低显存或 Apple Silicon 环境下完成协议与接口验证。"),
            ("开源权重模型和完整开源项目有什么区别？", "开放权重（Open-Weights）通常仅公开推理权重与部分推理代码，不等同于公开完整训练数据、训练脚本与宽松商用许可证；工程选型前需核验具体 License 与 revision。"),
            ("DeepSeek Harness（DSH）如何集成外部决策子系统？", "可通过 Tool、Service（基于 Cordis 依赖注入）与 Hook 逐级接入，将决策网关封装为可复用的插件与 Skill，而不是硬编码修改核心框架。"),
        ],
    },
    {
        "num": "06",
        "short": "工程 · 工程实践",
        "label": "工程",
        "title": "第六章：从零构建 Decision Harness",
        "desc": "以工程优先方式从零构建可运行的 Decision Harness：Unified Decision Schema、Decision Gateway、Model Adapter/Registry、Policy 策略治理、DSH 插件装配、GEO 质检 MVP 与 Trace 评测闭环。",
        "keywords": "Decision Harness, Unified Decision Schema, Decision Gateway, Model Registry, GEO MVP, 决策工程",
        "dir": "jev-chapter06",
        "file": "jev-chapter06.html",
        "md": "jev-chapter06.md",
        "quiz_total": 15,
        "tldr": {
            "def": "Decision Harness 是把模型、统一协议、路由策略、权限治理、评测基准与 Trace 闭环组装为可运行软件系统的决策子系统工程。",
            "points": [
                "最小可运行闭环优先（V0.1）：先跑通 Unified Decision Schema → Decision Gateway → Model Adapter/Registry → Policy → 自动化测试，再逐步替换真实本地模型。",
                "概率不能绕过权限：任何模型置信度都必须经过确定性 Policy 策略层校验，高风险动作强制走复核或阻断。",
                "垂直业务 MVP 驱动演进：以 GEO 内容质检工作台作为首个端到端业务验证场景，用 Trace 与 Bad Case 持续驱动迭代。",
            ],
        },
    },
]


def render_tldr_html(ch, seo_attr=""):
    """Render a GEO-friendly Key Takeaways (TL;DR) summary card right below each chapter hero."""
    tldr = ch.get("tldr")
    if not tldr:
        return ""
    lis = "".join(f"<li>{E(pt)}</li>" for pt in tldr["points"])
    attr = f' {seo_attr}' if seo_attr else ""
    return (
        f'<section class="tldr-box"{attr} aria-label="本章核心结论">'
        f'<div class="tldr-kicker">TL;DR · 本章核心结论（第 {ch["num"]} 章 · {E(ch["short"])}）</div>'
        f'<p class="tldr-def">{E(tldr["def"])}</p>'
        f'<ul>{lis}</ul>'
        f'</section>'
    )


def build_svg_hash_map(ch_dir: Path):
    """Map SHA256 digest of each SVG file in jev-chapterXX/svg/ to its filename."""
    out = {}
    svg_dir = ch_dir / "svg"
    if svg_dir.exists():
        for sp in svg_dir.glob("*.svg"):
            out[hashlib.sha256(sp.read_bytes()).hexdigest()] = sp.name
    return out


def externalize_svgs_in_soup(soup, svg_map: dict, rel_prefix: str):
    """Replace inline base64 SVG data URIs with external static SVG paths + lazy loading (exact SHA256 match)."""
    replaced = 0
    for im in soup.select("figure img"):
        src = im.get("src", "")
        if src.startswith("data:image/svg+xml;base64,"):
            try:
                raw = base64.b64decode(src.split("base64,", 1)[1])
                fname = svg_map.get(hashlib.sha256(raw).hexdigest())
                if fname:
                    im["src"] = f"{rel_prefix}{fname}"
                    im["loading"] = "lazy"
                    im["decoding"] = "async"
                    replaced += 1
            except Exception:
                pass
    return replaced


def extract_chapter(ch):
    """Extract article HTML, nav HTML, quick links, extra CSS, and custom JS from a built chapter HTML."""
    html_text = (ROOT / ch["dir"] / ch["file"]).read_text(encoding="utf-8")
    soup = BeautifulSoup(html_text, "html.parser")
    num = ch["num"]
    prefix = f"c{num}-"

    # Extract article inner contents
    article = soup.find("article")
    # Clean any previously injected SEO/GEO nodes inside article (for idempotency)
    for old in article.select('[data-seo-geo="1"]'):
        old.decompose()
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

    # Inject TL;DR Key Takeaways card right after .hero
    hero_el = article.select_one(".hero")
    tldr_html = render_tldr_html(ch)
    if hero_el and tldr_html:
        hero_el.insert_after(BeautifulSoup(tldr_html, "html.parser"))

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
            "type": "heading",
            "title": txt,
            "text": "",
            "href": a["href"],
            "isSub": "sub" in (a.get("class") or []),
        })

    # Index Labs / Interactive Tools
    for idx_l, el in enumerate(article.select(".lab, .tool, .experiment")):
        if not el.get("id"):
            el["id"] = f"{prefix}lab-idx-{idx_l}"
        h = el.find(["h3", "h4", "h5"])
        title = re.sub(r"\s+", " ", h.get_text(" ", strip=True)) if h else f"第 {num} 章交互实验 {idx_l + 1}"
        desc = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
        if desc.startswith(title):
            desc = desc[len(title):].strip()
        search_items.append({
            "ch": num,
            "chLabel": f"{num} {ch['label']}",
            "type": "lab",
            "title": title,
            "text": desc[:200],
            "href": "#" + el["id"],
        })

    # Index Figures (158 SVGs)
    for idx_f, fig in enumerate(article.find_all("figure")):
        fc = fig.find("figcaption")
        if not fc:
            continue
        if not fig.get("id"):
            fig["id"] = f"{prefix}fig-idx-{idx_f}"
        raw_fc = re.sub(r"\s+", " ", fc.get_text(" ", strip=True)).replace("放大查看 ↗", "").strip()
        if not raw_fc:
            continue
        search_items.append({
            "ch": num,
            "chLabel": f"{num} {ch['label']}",
            "type": "figure",
            "title": raw_fc[:90],
            "text": raw_fc[90:240] if len(raw_fc) > 90 else "",
            "href": "#" + fig["id"],
        })

    # Index Quiz Items
    for idx_q, row in enumerate(article.select(".quiz-row")):
        lbl = row.find("label")
        ans = row.select_one("details p")
        if not lbl:
            continue
        if not row.get("id"):
            row["id"] = f"{prefix}quiz-idx-{idx_q}"
        q_txt = re.sub(r"\s+", " ", lbl.get_text(" ", strip=True))
        a_txt = re.sub(r"\s+", " ", ans.get_text(" ", strip=True)) if ans else ""
        search_items.append({
            "ch": num,
            "chLabel": f"{num} {ch['label']}",
            "type": "quiz",
            "title": q_txt,
            "text": a_txt[:220],
            "href": "#" + row["id"],
        })

    # Index Body Paragraphs & Blockquotes (for full-text search)
    cur_sec_title = ch["title"]
    body_idx = 0
    for el in article.find_all(["h2", "h3", "p", "blockquote"]):
        if el.name in ("h2", "h3"):
            cur_sec_title = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
            continue
        if el.find_parent(class_=["quiz-row", "lab", "tool", "experiment"]):
            continue
        if el.name == "p" and el.find_parent("blockquote"):
            continue
        txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
        if len(txt) < 26:
            continue
        if not el.get("id"):
            el["id"] = f"{prefix}b{body_idx}"
            body_idx += 1
        search_items.append({
            "ch": num,
            "chLabel": f"{num} {ch['label']}",
            "type": "body",
            "title": cur_sec_title,
            "text": txt[:240],
            "href": "#" + el["id"],
        })

    quick_div = nav.find("div", class_="quick")
    quick_links = []
    if quick_div:
        for a in quick_div.find_all("a"):
            href = a.get("href", "")
            if href.startswith("#") and len(href) > 1:
                a["href"] = "#" + prefix + href[1:]
            quick_links.append(str(a))

    # Extract CUSTOM_JS from the chapter's main <script> tag (ignoring injected SEO/GEO scripts)
    scripts = [
        s for s in soup.find_all("script")
        if not s.get("data-seo-geo") and s.get("type") != "application/ld+json"
    ]
    main_js = scripts[-1].get_text() if scripts else ""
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

    # Create both offline (base64 inline) and online (externalized SVG) article HTML
    article_html_offline = article.decode_contents()
    svg_map = build_svg_hash_map(ROOT / ch["dir"])
    ext_cnt = externalize_svgs_in_soup(article, svg_map, f'{ch["dir"]}/svg/')
    article_html_online = article.decode_contents()

    return {
        "num": num,
        "article_html": article_html_offline,
        "article_html_online": article_html_online,
        "svg_ext_cnt": ext_cnt,
        "nav_html": "\n".join(nav_links),
        "quick_html": "\n".join(quick_links),
        "css": "\n".join(scoped_css_lines),
        "js": wrapped_js,
        "search_items": search_items,
    }


def build():
    extracted = [extract_chapter(ch) for ch in CHAPTERS]

    # Build top centered 6-chapter pill tabs (real semantic <a href> links for GEO/SEO, progressive SPA in JS)
    tab_btns = []
    for i, ch in enumerate(CHAPTERS):
        active = " active" if i == 0 else ""
        tab_btns.append(
            f'<a class="ch-pill{active}" href="{ch["dir"]}/" data-switch="{ch["num"]}" '
            f'aria-current="{"page" if i == 0 else "false"}" title="{ch["num"]} {E(ch["short"])}">'
            f'<b>{ch["num"]}</b><span>{E(ch["label"])}</span></a>'
        )

    # Build chapter panes (offline base64 + online externalized SVG) with end-of-chapter open-source CTA & prev/next navigation
    panes_html_offline = []
    panes_html_online = []
    nav_groups_html = []
    quick_groups_html = []
    all_search = []

    oss_cta_html = (
        '<div class="oss-cta">'
        '<div class="oss-cta-text">'
        '<h3>觉得这本完全开放的手册有帮助？</h3>'
        '<p>本项目 6 章正文、158 张矢量图、33 个实验与工程代码全部开放。欢迎去 GitHub 点个 Star，或到知乎交流讨论。</p>'
        '</div>'
        '<div class="oss-cta-btns">'
        f'<a class="cta-btn primary" href="{REPO_URL}" target="_blank" rel="noopener">⭐ 去 GitHub 点赞</a>'
        f'<a class="cta-btn" href="{REPO_URL}/issues" target="_blank" rel="noopener">💬 提 Issue / 勘误</a>'
        f'<a class="cta-btn" href="{ZHIHU_URL}" target="_blank" rel="noopener">知乎主页 ↗</a>'
        '</div>'
        '</div>'
    )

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
        panes_html_offline.append(
            f'<section class="ch-pane{active}" id="pane-{num}" data-ch="{num}">'
            f'{data["article_html"]}'
            f'{oss_cta_html}'
            f'<div class="chapter-pager">{prev_btn}{next_btn}</div>'
            f'</section>'
        )
        panes_html_online.append(
            f'<section class="ch-pane{active}" id="pane-{num}" data-ch="{num}">'
            f'{data["article_html_online"]}'
            f'{oss_cta_html}'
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
/* === All-in-One Handbook Extensions (Single-Row Centered Header + Full Search + Editorial Footer) === */
:root{--surface:#FFFFFF;--pill-bg:#EAE8E0;scroll-padding-top:78px}
html[data-theme="dark"]{--surface:#161E28;--pill-bg:#161E28}
header{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--p) 92%,transparent);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
header>div{height:auto;width:auto}
.header-inner{width:min(1260px,95%);margin:auto;height:58px;display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:16px}
.logo{display:inline-flex;align-items:center;gap:9px;font-weight:700;font-size:18px;white-space:nowrap}
.logo .badge{font:700 11px/1 Arial,"PingFang SC",sans-serif;letter-spacing:.6px;padding:4px 7px;border-radius:4px;background:var(--o-wash);color:var(--o-text);border:1px solid color-mix(in srgb,var(--o) 30%,transparent)}
.ch-center{display:flex;justify-content:center;min-width:0;overflow-x:auto;scrollbar-width:none}
.ch-center::-webkit-scrollbar{display:none}
.ch-pills{display:inline-flex;align-items:center;gap:2px;padding:3px;background:var(--pill-bg);border:1px solid var(--line);border-radius:8px}
.ch-pill{display:inline-flex;align-items:center;gap:5px;padding:5px 11px;border-radius:6px;font-size:13px;font-weight:600;color:var(--g);white-space:nowrap;transition:all .16s ease}
.ch-pill b{font:700 11.5px Arial,sans-serif;opacity:.85}
.ch-pill:hover{color:var(--n);background:var(--wash)}
.ch-pill.active{background:var(--surface);color:var(--n);box-shadow:0 1px 3px rgba(23,43,58,.12);font-weight:700}
html[data-theme="dark"] .ch-pill.active{background:#222D3C;box-shadow:0 1px 4px rgba(0,0,0,.45)}
.ch-pill.active b{color:var(--o-text);opacity:1}
.header-actions{display:inline-flex;align-items:center;gap:8px}
.h-btn{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 10px;border:1px solid var(--line);background:var(--wash);border-radius:6px;font-size:13px;font-weight:600;color:var(--n);white-space:nowrap;transition:all .16s ease}
.h-btn:hover{border-color:var(--o);color:var(--o);background:var(--o-wash)}
.h-btn kbd{font:600 11px Arial;padding:1px 5px;border:1px solid var(--line);border-radius:3px;background:var(--p);color:var(--g)}
.h-btn.icon-only{width:34px;padding:0;justify-content:center;font-size:15px}
.h-btn.gh-star{background:var(--n);color:var(--p);border-color:var(--n);padding:0 11px}
.h-btn.gh-star:hover{background:var(--o);border-color:var(--o);color:#fff}
.star-cnt{font:700 11.5px Arial;padding:1px 6px;border-radius:99px;background:rgba(255,255,255,.16)}
html[data-theme="dark"] .h-btn{background:#161E28;border-color:rgba(232,230,223,.18)}
html[data-theme="dark"] .h-btn kbd{background:#0F141B;border-color:rgba(232,230,223,.22)}
html[data-theme="dark"] .h-btn.gh-star{background:#223042;color:#F2F0E9;border-color:rgba(232,230,223,.22)}
html[data-theme="dark"] .h-btn.gh-star:hover{background:var(--o);border-color:var(--o);color:#0F141B}
.layout{width:min(1240px,94%);grid-template-columns:256px minmax(0,860px);gap:4.5%}
nav{top:78px;max-height:calc(100dvh - 96px)}
nav a span{width:36px}
.nav-group,.quick-group,.ch-pane{display:none}
.nav-group.active{display:block}
.quick-group.active{display:grid}
.ch-pane.active{display:block}
.global-prog{margin-top:18px;padding:12px 13px;background:var(--wash);border:1px solid var(--line);border-radius:6px;font-size:12.5px;color:var(--g)}
.global-prog strong{color:var(--n);display:flex;justify-content:space-between;font-size:13px}
.global-prog .g-bar{height:7px;background:var(--line);border-radius:99px;overflow:hidden;margin:7px 0 5px}
.global-prog .g-bar i{display:block;height:100%;width:0;background:var(--o);transition:width .25s}
html[data-theme="dark"] .global-prog{background:#141B24}
.flash-hit{outline:2.5px solid var(--o);outline-offset:4px;border-radius:4px;animation:pulseHit 1.6s ease}
@keyframes pulseHit{0%{background:var(--o-wash)}100%{background:transparent}}
/* GEO TL;DR Key Takeaways Card */
.tldr-box{margin:0 0 32px;padding:18px 22px;border:1px solid var(--line);border-left:5px solid var(--o);border-radius:6px;background:var(--wash)}
.tldr-kicker{font-size:12.5px;font-weight:700;letter-spacing:.8px;color:var(--o-text);text-transform:uppercase;margin-bottom:8px}
.tldr-def{margin:0 0 10px!important;font-size:16px;font-weight:650;line-height:1.72;color:var(--n)}
.tldr-box ul{margin:0!important;padding-left:1.3em;font-size:15px;line-height:1.75;color:var(--g)}
.tldr-box li{margin:.3em 0}
html[data-theme="dark"] .tldr-box{background:#141B24}
/* End-of-chapter Open-Source Star Banner */
.oss-cta{margin:46px 0 22px;padding:20px 24px;border:1px solid var(--line);border-radius:8px;background:var(--wash);display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap}
.oss-cta-text h3{margin:0 0 4px;font-size:17px;color:var(--n)}
.oss-cta-text p{margin:0;font-size:14px;color:var(--g);line-height:1.6}
.oss-cta-btns{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.cta-btn{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:6px;font-size:13.5px;font-weight:650;border:1px solid var(--line);background:var(--surface);color:var(--n)!important;border-bottom:1px solid var(--line)!important;transition:all .16s ease}
.cta-btn:hover{border-color:var(--o)!important;color:var(--o)!important}
.cta-btn.primary{background:var(--o);border-color:var(--o)!important;color:#fff!important}
.cta-btn.primary:hover{filter:brightness(1.08);color:#fff!important}
html[data-theme="dark"] .oss-cta{background:#141B24}
html[data-theme="dark"] .cta-btn{background:#1B2431;border-color:rgba(232,230,223,.18)!important}
html[data-theme="dark"] .cta-btn.primary{background:var(--o);color:#0F141B!important}
.chapter-pager{display:flex;justify-content:space-between;align-items:center;gap:14px;margin:20px 0 18px;padding-top:20px;border-top:2px solid var(--n);flex-wrap:wrap}
.pager-btn{background:var(--wash);border:1px solid var(--line);color:var(--n);padding:10px 18px;font-size:15px;font-weight:650;border-radius:6px}
.pager-btn:hover{border-color:var(--o);color:var(--o)}
.pager-btn.primary{background:var(--n);color:var(--p);border-color:var(--n)}
.pager-btn.primary:hover{background:var(--o);border-color:var(--o);color:#fff}
html[data-theme="dark"] .pager-btn{background:#161E28;border-color:rgba(232,230,223,.18);color:var(--n)}
html[data-theme="dark"] .pager-btn.primary{background:#223042;color:#F2F0E9;border-color:rgba(232,230,223,.22)}
html[data-theme="dark"] .pager-btn.primary:hover{background:var(--o);border-color:var(--o);color:#0F141B}
/* 3-Column Editorial Footer */
.site-footer{margin:54px 0 0;padding:0;border-top:2px solid var(--n);background:var(--wash)}
.footer-grid{width:min(1240px,94%);margin:auto;padding:40px 0 28px;display:grid;grid-template-columns:1.45fr 1fr 1fr;gap:36px}
.f-brand-top{display:flex;align-items:center;gap:10px;font-weight:700;font-size:18px;color:var(--n);margin-bottom:10px}
.f-desc{font-size:14px;color:var(--g);line-height:1.75;margin:0 0 16px;max-width:420px}
.f-social{display:flex;gap:10px;flex-wrap:wrap}
.f-social a{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;padding:6px 12px;border-radius:5px;border:1px solid var(--line);background:var(--p);color:var(--n);float:none}
.f-social a:hover{border-color:var(--o);color:var(--o)}
.f-col-title{margin:0 0 12px;font-size:13.5px;font-weight:700;letter-spacing:1.2px;color:var(--n)}
.f-links{list-style:none;margin:0;padding:0;display:grid;gap:7px;font-size:14px;color:var(--g)}
.f-links a{float:none;font-weight:500;border:0}
.f-links a:hover{color:var(--o)}
.footer-bottom{border-top:1px solid var(--line);width:min(1240px,94%);margin:auto;padding:15px 0 22px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;font-size:13px;color:var(--g)}
.footer-bottom a{float:none;font-weight:600;color:var(--n);border:0}
.footer-bottom a:hover{color:var(--o)}
html[data-theme="dark"] .site-footer{background:#121821}
html[data-theme="dark"] .f-social a{background:#1A2330;border-color:rgba(232,230,223,.18)}
/* Upgraded Full-Text Search Dialog */
dialog#search-dlg{width:min(740px,94vw);max-height:82dvh;padding:0;border:1px solid var(--line);border-radius:10px;background:var(--p);color:var(--n);box-shadow:0 24px 64px rgba(15,20,27,.32);overflow:hidden}
.search-head{display:flex;align-items:center;gap:10px;padding:13px 16px;border-bottom:1px solid var(--line);background:var(--surface)}
.search-head input{flex:1;border:0;background:transparent;font-size:16px;outline:none;color:var(--n)}
.search-head .esc-btn{font-size:12px;padding:4px 9px;border-radius:4px;border:1px solid var(--line);background:var(--wash);color:var(--g)}
.search-head .esc-btn:hover{border-color:var(--o);color:var(--o)}
.search-filters{display:flex;align-items:center;gap:6px;padding:9px 16px;border-bottom:1px solid var(--line);background:var(--wash);overflow-x:auto}
.sf-tab{font-size:12.5px;font-weight:600;padding:4px 10px;border-radius:99px;color:var(--g);border:1px solid transparent;white-space:nowrap}
.sf-tab:hover{color:var(--n);background:var(--p)}
.sf-tab.active{background:var(--n);color:var(--p)}
html[data-theme="dark"] .sf-tab.active{background:var(--o);color:#0F141B}
.sf-count{margin-left:auto;font-size:12px;color:var(--g);white-space:nowrap}
.search-list{max-height:52dvh;overflow:auto;padding:4px 0}
.search-item{display:block;width:100%;text-align:left;padding:11px 16px;border-bottom:1px solid var(--line);transition:background .12s}
.search-item:hover,.search-item.kb-active{background:var(--o-wash)}
.si-top{display:flex;align-items:center;gap:8px;margin-bottom:3px}
.si-ch{font:700 11.5px Arial,"PingFang SC";color:var(--o-text)}
.si-type{font-size:11px;font-weight:650;padding:1px 6px;border-radius:3px;background:var(--wash);border:1px solid var(--line);color:var(--g)}
.si-title{font-size:14.5px;font-weight:650;color:var(--n);line-height:1.45}
.si-snippet{font-size:13px;color:var(--g);line-height:1.55;margin-top:2px}
.search-item mark{background:color-mix(in srgb,var(--o) 26%,transparent);color:var(--n);font-weight:700;padding:0 2px;border-radius:2px}
.search-empty{padding:28px;text-align:center;color:var(--g);font-size:14px}
.search-foot{display:flex;justify-content:space-between;align-items:center;padding:8px 16px;border-top:1px solid var(--line);background:var(--wash);font-size:12px;color:var(--g);flex-wrap:wrap;gap:6px}
.search-foot kbd{font:600 11px Arial;padding:1px 5px;border:1px solid var(--line);border-radius:3px;background:var(--p);color:var(--n);margin:0 2px}
html[data-theme="dark"] dialog#search-dlg{border-color:rgba(232,230,223,.24);box-shadow:0 24px 64px rgba(0,0,0,.72)}
html[data-theme="dark"] .search-head{background:#18202C}
@media(max-width:1080px){
  .header-inner{gap:10px}
  .h-btn .lbl,.h-btn kbd,.logo .badge{display:none}
  .footer-grid{grid-template-columns:1fr 1fr}
  aside{top:60px}
}
@media(max-width:720px){
  .header-inner{height:auto;padding:8px 0;grid-template-columns:1fr auto;row-gap:8px}
  .ch-center{grid-column:1/-1;justify-content:flex-start}
  .footer-grid{grid-template-columns:1fr}
  aside{top:98px}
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
  all('.ch-pill[data-switch]').forEach(b => {
    const on = b.dataset.switch === ch;
    b.classList.toggle('active', on);
    b.setAttribute('aria-current', on ? 'page' : 'false');
  });
  put('nav-ch-label', `章节目录（${ch}）`);
  menu(false);
  if(pushHash) history.replaceState(null, '', targetId ? ('#' + targetId) : ('#ch' + ch));
  if(targetId){
    const el = document.getElementById(targetId);
    if(el){
      el.scrollIntoView({behavior:'auto', block:'center'});
      el.classList.remove('flash-hit');
      void el.offsetWidth;
      el.classList.add('flash-hit');
    }
  } else {
    window.scrollTo(0, 0);
  }
  track();
}

all('[data-switch]').forEach(btn => btn.addEventListener('click', e => {
  if(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button === 1) return;
  e.preventDefault();
  switchChapter(btn.dataset.switch);
}));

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
all('nav a, .header-inner a').forEach(a=>a.onclick=()=>menu(false));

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

// Global Full-Text + Categorized Search Modal (Cmd+K / Ctrl+K)
const searchData = JSON.parse($('handbook-search-data').textContent);
const searchDlg = $('search-dlg'), searchInp = $('search-input'), searchList = $('search-list');
const TYPE_LABELS = {heading:'标题', body:'正文', lab:'实验', figure:'图表', quiz:'自测'};
let activeSearchType = 'all', kbIdx = 0, curHits = [];

function escHtml(s){ return String(s||'').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function hiText(text, kw){
  const safe = escHtml(text);
  if(!kw) return safe;
  const rx = new RegExp('(' + kw.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
  return safe.replace(rx, '<mark>$1</mark>');
}
function makeSnippet(text, kw){
  if(!text) return '';
  if(!kw) return text.slice(0, 120) + (text.length > 120 ? '…' : '');
  const pos = text.toLowerCase().indexOf(kw.toLowerCase());
  if(pos === -1) return text.slice(0, 120) + (text.length > 120 ? '…' : '');
  const start = Math.max(0, pos - 36);
  const end = Math.min(text.length, pos + kw.length + 72);
  return (start > 0 ? '…' : '') + text.slice(start, end) + (end < text.length ? '…' : '');
}
function renderSearch(){
  const rawKw = searchInp.value.trim();
  const kw = rawKw.toLowerCase();
  const matched = searchData.filter(x => {
    if(activeSearchType !== 'all' && x.type !== activeSearchType) return false;
    if(!kw) return x.type === 'heading' ? !x.isSub : true;
    return (x.chLabel + ' ' + x.title + ' ' + (x.text || '')).toLowerCase().includes(kw);
  });
  // Prioritize headings, labs, figures, quiz, then body when searching
  if(kw){
    const rank = {heading:0, lab:1, figure:2, quiz:3, body:4};
    matched.sort((a, b) => (rank[a.type] ?? 9) - (rank[b.type] ?? 9));
  }
  curHits = matched.slice(0, 50);
  kbIdx = 0;
  put('sf-count', `命中 ${matched.length} 条${matched.length > 50 ? '（显示前 50）' : ''}`);
  if(!curHits.length){
    searchList.innerHTML = '<div class="search-empty">未找到匹配内容，试试搜索 vLLM / ECE / GEO / Strands / LoRA</div>';
    return;
  }
  searchList.innerHTML = curHits.map((x, i) => {
    const snip = makeSnippet(x.text, rawKw);
    return `<button type="button" class="search-item${i===0?' kb-active':''}" data-idx="${i}">
      <div class="si-top"><span class="si-ch">${escHtml(x.chLabel)}</span><span class="si-type">${TYPE_LABELS[x.type]||x.type}</span></div>
      <div class="si-title">${hiText(x.title, rawKw)}</div>
      ${snip ? `<div class="si-snippet">${hiText(snip, rawKw)}</div>` : ''}
    </button>`;
  }).join('');
}
function goSearchHit(i){
  const hit = curHits[i];
  if(!hit) return;
  searchDlg.close();
  switchChapter(hit.ch, hit.href.slice(1));
}
function updateKbHighlight(){
  all('#search-list .search-item').forEach((el, i) => {
    el.classList.toggle('kb-active', i === kbIdx);
    if(i === kbIdx) el.scrollIntoView({block:'nearest'});
  });
}
function openSearch(){ renderSearch(); searchDlg.showModal(); searchInp.focus(); trackEvent('search_open', { page: 'handbook', ch: currentCh }); }
$('open-search').onclick = openSearch;
$('close-search').onclick = () => searchDlg.close();
searchDlg.addEventListener('click', e => { if(e.target === searchDlg) searchDlg.close(); });
searchInp.addEventListener('input', renderSearch);
all('#sf-tabs .sf-tab').forEach(b => b.addEventListener('click', () => {
  activeSearchType = b.dataset.type;
  all('#sf-tabs .sf-tab').forEach(x => x.classList.toggle('active', x === b));
  renderSearch();
}));
searchList.addEventListener('click', e => {
  const btn = e.target.closest('.search-item');
  if(btn) goSearchHit(+btn.dataset.idx);
});
document.addEventListener('keydown', e => {
  if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'){ e.preventDefault(); openSearch(); return; }
  if(e.key === 'Escape'){ menu(false); }
  if(!searchDlg.open) return;
  if(e.key === 'ArrowDown'){ e.preventDefault(); if(curHits.length){ kbIdx = Math.min(curHits.length - 1, kbIdx + 1); updateKbHighlight(); } }
  else if(e.key === 'ArrowUp'){ e.preventDefault(); if(curHits.length){ kbIdx = Math.max(0, kbIdx - 1); updateKbHighlight(); } }
  else if(e.key === 'Enter'){ e.preventDefault(); goSearchHit(kbIdx); }
});

// Live GitHub Star Count (graceful fallback)
fetch('https://api.github.com/repos/liukaiyang11/JEV_fengliu')
  .then(r => r.ok ? r.json() : null)
  .then(d => { if(d && typeof d.stargazers_count === 'number') put('gh-star-cnt', '★ ' + d.stargazers_count); })
  .catch(() => {});

// Theme Switcher (Light / Dark with localStorage persistence)
const themeBtn = $('theme-toggle');
function applyTheme(mode, save=true){
  const isDark = mode === 'dark';
  document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
  if(themeBtn){
    themeBtn.setAttribute('aria-pressed', String(isDark));
    themeBtn.setAttribute('title', isDark ? '切换为亮色阅读风格' : '切换为暗色护眼风格');
    themeBtn.textContent = isDark ? '☀️' : '🌙';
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

// Umami Custom Event Telemetry (silent no-op when offline or blocked)
function trackEvent(name, data){
  try{
    if(window.umami && typeof window.umami.track === 'function'){
      window.umami.track(name, data || {});
    }
  }catch{}
}
const _trackedTools = new WeakSet();
document.addEventListener('input', e => {
  const box = e.target.closest && e.target.closest('.tool, .lab, .quiz, .experiment');
  if(box && !_trackedTools.has(box)){
    _trackedTools.add(box);
    trackEvent('interactive_tool_use', { page: 'handbook', ch: currentCh, tool: box.id || box.className });
  }
}, {passive:true});
document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href^="http"]');
  if(a){
    try{
      const host = new URL(a.href).host;
      if(host !== location.host) trackEvent('outbound_click', { host, page: 'handbook', ch: currentCh });
    }catch{}
  }
});

// Restore initial chapter from URL hash (#ch02 or #c03-lab-4)
function initFromHash(){
  const h = decodeURIComponent(location.hash.slice(1));
  if(/^ch0[1-6]$/.test(h)){ switchChapter(h.slice(2), null, false); }
  else if(/^c(0[1-6])-/.test(h)){ switchChapter(h.slice(1,3), h, false); }
  else { track(); }
}
"""

    today = date.today().isoformat()
    site_title = "AI 决策模型深度研究（第 01–06 章完整合订本） · 风柳骑士"
    site_desc = (
        "完全开放的 AI 决策模型（JEV / GEV）深度研究交互式技术手册："
        "覆盖技术定位、底层架构训练、性能评测选型、行业商业价值、开源生态拆解与 Decision Harness 工程实践，"
        "全书 6 章 · 158 张矢量图 · 33 个交互实验 · 83 道自测题。"
    )
    site_keywords = "JEV, GEV, AI 决策模型, TypeSafe Jev, Decision Head, Decision Harness, System 1 System 2, Strands Decider, Agent Harness, 知识可视化, 风柳骑士"

    book_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "url": f"{SITE_URL}/",
                "name": "AI 决策模型深度研究 · 风柳骑士",
                "description": site_desc,
                "inLanguage": "zh-CN",
            },
            {
                "@type": "Book",
                "@id": f"{SITE_URL}/#book",
                "name": "AI 决策模型深度研究（JEV / GEV Handbook）",
                "alternateName": "AI 决策模型深度研究：从 JEV 技术原理、行业应用到 Agent Harness 工程实践",
                "description": site_desc,
                "url": f"{SITE_URL}/",
                "inLanguage": "zh-CN",
                "isAccessibleForFree": True,
                "dateModified": today,
                "author": AUTHOR_SCHEMA,
                "publisher": {"@type": "Organization", "name": "风柳骑士 · Knowledge Visualization", "url": f"{SITE_URL}/"},
                "image": f"{SITE_URL}/og-cover.svg",
                "keywords": site_keywords,
                "hasPart": [
                    {
                        "@type": "Chapter",
                        "position": int(ch["num"]),
                        "name": ch["title"],
                        "description": ch["desc"],
                        "url": f"{SITE_URL}/{ch['dir']}/",
                    }
                    for ch in CHAPTERS
                ],
            },
        ],
    }
    book_ld_json = json.dumps(book_ld, ensure_ascii=False).replace("</", "<\\/")

    analytics_cfg = PROFILE.get("analytics") or {}
    analytics_scripts = []
    if analytics_cfg.get("vercount", True):
        analytics_scripts.append('<script async src="https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js"></script>')
    if analytics_cfg.get("goatcounter_code"):
        gc = E(analytics_cfg["goatcounter_code"].strip())
        analytics_scripts.append(f'<script data-goatcounter="https://{gc}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>')
    if analytics_cfg.get("umami_website_id"):
        um = E(analytics_cfg["umami_website_id"].strip())
        analytics_scripts.append(f'<script defer src="https://cloud.umami.is/script.js" data-website-id="{um}"></script>')
    if analytics_cfg.get("cloudflare_beacon_token"):
        cf = E(analytics_cfg["cloudflare_beacon_token"].strip())
        analytics_scripts.append(f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token": "{cf}"}}\'></script>')
    analytics_head_html = "\n".join(analytics_scripts)

    footer_ch_lis = "\n".join(
        f'        <li><a href="{ch["dir"]}/">{ch["num"]} {E(ch["short"])}</a></li>' for ch in CHAPTERS
    )

    full_html = f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{site_title}</title>
<meta name="description" content="{E(site_desc)}">
<meta name="keywords" content="{E(site_keywords)}">
<meta name="author" content="风柳骑士">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="canonical" href="{SITE_URL}/">
<link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">
<link rel="alternate" type="text/markdown" title="LLMs Index (llms.txt)" href="{SITE_URL}/llms.txt">
<link rel="alternate" type="text/markdown" title="Full Markdown Corpus (llms-full.txt)" href="{SITE_URL}/llms-full.txt">
<meta property="og:type" content="website">
<meta property="og:locale" content="zh_CN">
<meta property="og:site_name" content="风柳骑士 · Knowledge Visualization">
<meta property="og:title" content="{E(site_title)}">
<meta property="og:description" content="{E(site_desc)}">
<meta property="og:url" content="{SITE_URL}/">
<meta property="og:image" content="{SITE_URL}/og-cover.svg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(site_title)}">
<meta name="twitter:description" content="{E(site_desc)}">
<meta name="twitter:image" content="{SITE_URL}/og-cover.svg">
<script type="application/ld+json">{book_ld_json}</script>
{analytics_head_html}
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
  <div class="header-inner">
    <a href="#top" class="logo" title="AI 决策模型深度研究 · 全书合订本">
      <svg viewBox="0 0 40 40" width="28" height="28" aria-hidden="true"><path fill="currentColor" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="var(--o)" d="M17 28H32L24 38Z"/></svg>
      <span>风柳骑士</span>
      <span class="badge">JEV 手册</span>
    </a>
    <div class="ch-center">
      <nav class="ch-pills" aria-label="六章切换">
        {"".join(tab_btns)}
      </nav>
    </div>
    <div class="header-actions">
      <button type="button" id="open-search" class="h-btn" aria-label="全书全文检索"><span aria-hidden="true">🔍</span><span class="lbl">全书检索</span><kbd>⌘K</kbd></button>
      <button type="button" id="theme-toggle" class="h-btn icon-only" aria-label="切换亮色或暗色风格" aria-pressed="false" title="切换暗色护眼风格">🌙</button>
      <a class="h-btn gh-star" href="{REPO_URL}" target="_blank" rel="noopener" title="在 GitHub 上给本项目点个 Star">
        <svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>
        <span class="lbl">Star</span>
        <span class="star-cnt" id="gh-star-cnt">★</span>
      </a>
      <button id="toc" class="h-btn" aria-expanded="false">目录 ☰</button>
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
      __PANES_PLACEHOLDER__
    </article>
  </main>
</div>

<footer class="site-footer">
  <div class="footer-grid">
    <div>
      <div class="f-brand-top">
        <svg viewBox="0 0 40 40" width="26" height="26" aria-hidden="true"><path fill="currentColor" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="var(--o)" d="M17 28H32L24 38Z"/></svg>
        风柳骑士 · Knowledge Visualization
      </div>
      <p class="f-desc">
        <strong>AI 决策模型深度研究（JEV / GEV Handbook）</strong>是一个完全开放的交互式技术手册项目，欢迎自由阅读、下载离线版、Fork 复用与 PR 共建。
      </p>
      <div class="f-social">
        <a href="{REPO_URL}" target="_blank" rel="noopener">⭐ GitHub 开源仓库</a>
        <a href="{ZHIHU_URL}" target="_blank" rel="noopener">📘 知乎主页（风柳骑士）</a>
      </div>
    </div>
    <div class="f-col">
      <div class="f-col-title">全书独立章节</div>
      <ul class="f-links">
{footer_ch_lis}
      </ul>
    </div>
    <div class="f-col">
      <div class="f-col-title">开源社区与 AI 索引</div>
      <ul class="f-links">
        <li><a href="{REPO_URL}" target="_blank" rel="noopener">⭐ 给项目点个 Star</a></li>
        <li><a href="{REPO_URL}/issues" target="_blank" rel="noopener">🐛 提交勘误与建议（Issues）</a></li>
        <li><a href="glossary/">📖 核心术语词典（Glossary）</a></li>
        <li><a href="JEV-Handbook.html">📥 离线单文件合订本 HTML</a></li>
        <li><a href="llms.txt">🤖 llms.txt（AI 站点索引）</a></li>
        <li><a href="llms-full.txt">📄 llms-full.txt（全书纯文本）</a></li>
        <li><a href="sitemap.xml">🗺️ Sitemap 站点地图</a></li>
      </ul>
    </div>
  </div>
  <div class="footer-bottom">
    <span>© 2026 风柳骑士 · Knowledge Visualization · 完全开放知识可视化项目</span>
    <span><span id="busuanzi_container_site_uv" style="display:none">全站访客 <b id="busuanzi_value_site_uv">-</b> · 累计阅读 <b id="busuanzi_value_site_pv">-</b> · </span>最近更新：{today} · <a href="#top">返回顶部 ↑</a></span>
  </div>
</footer>

<dialog id="light" aria-label="图片放大查看">
  <div class="bar">
    <button id="fit" type="button">适应窗口</button>
    <button id="actual" type="button">原始尺寸</button>
    <button id="close" type="button">关闭 ×</button>
  </div>
  <div class="canvas"></div>
</dialog>

<dialog id="search-dlg" aria-label="全书全文检索">
  <div class="search-head">
    <span aria-hidden="true">🔍</span>
    <input id="search-input" type="search" placeholder="搜索全书标题、正文、实验、图表或自测（如 vLLM / ECE / GEO / Strands / LoRA）…">
    <button type="button" class="esc-btn" id="close-search">ESC</button>
  </div>
  <div class="search-filters" id="sf-tabs">
    <button type="button" class="sf-tab active" data-type="all">全部</button>
    <button type="button" class="sf-tab" data-type="heading">标题</button>
    <button type="button" class="sf-tab" data-type="body">正文</button>
    <button type="button" class="sf-tab" data-type="lab">实验</button>
    <button type="button" class="sf-tab" data-type="figure">图表</button>
    <button type="button" class="sf-tab" data-type="quiz">自测</button>
    <span class="sf-count" id="sf-count"></span>
  </div>
  <div class="search-list" id="search-list"></div>
  <div class="search-foot">
    <span><kbd>↑</kbd><kbd>↓</kbd> 选择 · <kbd>Enter</kbd> 跳转 · <kbd>Esc</kbd> 关闭</span>
    <span>全书全文索引：标题 + 正文 + 158 图 + 33 实验 + 83 自测</span>
  </div>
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
    full_html_offline = full_html.replace("__PANES_PLACEHOLDER__", "".join(panes_html_offline))
    full_html_online = full_html.replace("__PANES_PLACEHOLDER__", "".join(panes_html_online))
    out_main.write_text(full_html_offline, encoding="utf-8")
    out_idx.write_text(full_html_online, encoding="utf-8")
    ext_total = sum(d["svg_ext_cnt"] for d in extracted)
    print(
        f"Built JEV-Handbook.html ({len(full_html_offline)/1024/1024:.2f} MB offline) "
        f"& index.html ({len(full_html_online)/1024:.1f} KB online, {ext_total} externalized SVGs, {len(all_search)} search entries)"
    )

    # === SEO & GEO Artifacts + Glossary + Standalone Chapter Enhancements ===
    generate_seo_geo_artifacts(today, site_desc)
    generate_glossary_page(today, base_css, analytics_head_html)
    enhance_standalone_chapters(today, base_css, analytics_scripts)


def generate_seo_geo_artifacts(today: str, site_desc: str):
    """Generate og-cover.svg, robots.txt, sitemap.xml, llms.txt, and llms-full.txt."""
    # 1. og-cover.svg (1200x630 editorial social preview card)
    pills = []
    for idx, ch in enumerate(CHAPTERS):
        x = 84 + idx * 174
        pills.append(
            f'<rect x="{x}" y="446" width="160" height="44" rx="4" fill="#172B3A" fill-opacity="0.07" stroke="#172B3A" stroke-opacity="0.22"/>'
            f'<text x="{x+16}" y="473" font-family="Arial,sans-serif" font-size="16" font-weight="700" fill="#D96C37">{ch["num"]}</text>'
            f'<text x="{x+46}" y="473" font-family="PingFang SC,Microsoft YaHei,sans-serif" font-size="16" font-weight="600" fill="#172B3A">{E(ch["short"])}</text>'
        )
    og_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="#F5F4EF"/>
  <rect x="0" y="0" width="1200" height="10" fill="#D96C37"/>
  <rect x="44" y="44" width="1112" height="542" fill="none" stroke="#172B3A" stroke-opacity="0.16" stroke-width="1.5"/>
  <g transform="translate(84,86)">
    <path fill="#172B3A" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/>
    <path fill="#D96C37" d="M17 28H32L24 38Z"/>
    <text x="52" y="29" font-family="PingFang SC,Microsoft YaHei,sans-serif" font-size="24" font-weight="700" fill="#172B3A">风柳骑士</text>
    <text x="166" y="29" font-family="Arial,sans-serif" font-size="18" fill="#56616C">|  Knowledge Visualization · Open Handbook</text>
  </g>
  <rect x="84" y="160" width="54" height="5" fill="#D96C37"/>
  <text x="84" y="232" font-family="Songti SC,STSong,PingFang SC,serif" font-size="56" font-weight="900" fill="#172B3A">AI 决策模型深度研究</text>
  <text x="84" y="290" font-family="PingFang SC,Microsoft YaHei,sans-serif" font-size="28" font-weight="600" fill="#D96C37">JEV / GEV 原理、性能评测、商业价值与 Decision Harness 工程实践</text>
  <text x="84" y="352" font-family="PingFang SC,Microsoft YaHei,sans-serif" font-size="22" fill="#56616C">全书 6 章  ·  158 张原创矢量图  ·  33 个交互式实验  ·  83 道自测题  ·  完全开放</text>
  <line x1="84" y1="406" x2="1116" y2="406" stroke="#172B3A" stroke-opacity="0.18" stroke-width="1"/>
  {"".join(pills)}
  <text x="84" y="548" font-family="Arial,sans-serif" font-size="18" fill="#56616C">{SITE_URL}/</text>
  <text x="1116" y="548" text-anchor="end" font-family="Arial,sans-serif" font-size="16" fill="#56616C">Updated {today}</text>
</svg>
"""
    (ROOT / "og-cover.svg").write_text(og_svg, encoding="utf-8")

    # 2. robots.txt
    robots_txt = f"""# Robots & AI Crawler Policy for {SITE_URL}/
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""
    (ROOT / "robots.txt").write_text(robots_txt, encoding="utf-8")

    # 3. sitemap.xml
    urls = [
        (f"{SITE_URL}/", "weekly", "1.0"),
        (f"{SITE_URL}/glossary/", "weekly", "0.85"),
        (f"{SITE_URL}/llms.txt", "weekly", "0.8"),
        (f"{SITE_URL}/llms-full.txt", "weekly", "0.8"),
    ]
    for ch in CHAPTERS:
        urls.append((f"{SITE_URL}/{ch['dir']}/", "weekly", "0.9"))
        urls.append((f"{SITE_URL}/{ch['dir']}/{ch['md']}", "weekly", "0.7"))

    url_entries = "\n".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        for loc, freq, prio in urls
    )
    sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{url_entries}
</urlset>
"""
    (ROOT / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    # 4. llms.txt (llmstxt.org compliant AI discovery index)
    ch_lines = []
    for ch in CHAPTERS:
        ch_lines.append(
            f"- [{ch['title']}]({SITE_URL}/{ch['dir']}/{ch['md']}) "
            f"([交互网页版]({SITE_URL}/{ch['dir']}/)): {ch['desc']}"
        )
    llms_txt = f"""# AI 决策模型深度研究（JEV / GEV Handbook）

> {site_desc}

- Website: {SITE_URL}/
- Repository: {REPO_URL}
- Author / Brand: 风柳骑士 · Knowledge Visualization
- License / Access: Completely open-access technical handbook & engineering code
- Updated: {today}

## Core Topics
- Typed Decision Models (JEV / GEV / TypeSafe Jev / AutoTrust JEV & GEV / Perplexity Decider / AWS Strands Decider / Cloudflare Clef)
- Decision Protocols (Choice, Score, Noul), Decision Template, Decision Head, Calibration (ECE), KL & RPS Loss, Knowledge Distillation
- System 1 (fast typed decision) vs. System 2 (LLM reasoning) routing, Benchmark evaluation, TCO & ROI analysis
- Agent Harness & Decision Harness engineering (Unified Decision Schema, Decision Gateway, Model Registry, Policy Governance, GEO MVP)

## Chapters (Clean Markdown & Interactive HTML)
{chr(10).join(ch_lines)}

## Glossary & Full Corpus
- [核心术语定义词典（Glossary）]({SITE_URL}/glossary/): Structured definitions of JEV, GEV, Decision Head, Choice/Score/Noul, Calibration (ECE), System 1/2, Decision Harness, and 100+ terms across all 6 chapters (`DefinedTermSet` schema).
- [全书六章完整纯文本合集（llms-full.txt）]({SITE_URL}/llms-full.txt): Complete clean Markdown of all 6 chapters (~171 KB, zero base64 SVG bloat), ideal for LLM ingestion and citation.
"""
    (ROOT / "llms.txt").write_text(llms_txt, encoding="utf-8")

    # 5. llms-full.txt (clean concatenated Markdown of all 6 chapters)
    full_parts = [
        f"# AI 决策模型深度研究（JEV / GEV Handbook）— 全书六章完整纯文本合集\n\n"
        f"> 来源：{SITE_URL}/\n"
        f"> 开源仓库：{REPO_URL}\n"
        f"> 作者与品牌：风柳骑士 · Knowledge Visualization\n"
        f"> 更新日期：{today}\n"
    ]
    for ch in CHAPTERS:
        md_path = ROOT / ch["dir"] / ch["md"]
        if md_path.exists():
            md_txt = md_path.read_text(encoding="utf-8").strip()
            full_parts.append(f"\n\n---\n\n<!-- Chapter {ch['num']}: {SITE_URL}/{ch['dir']}/ -->\n\n{md_txt}\n")
    llms_full = "".join(full_parts)
    (ROOT / "llms-full.txt").write_text(llms_full, encoding="utf-8")
    print(f"Generated SEO & GEO files: og-cover.svg, robots.txt, sitemap.xml ({len(urls)} URLs), llms.txt, llms-full.txt ({len(llms_full)/1024:.1f} KB)")


def generate_glossary_page(today: str, base_css: str, analytics_head_html: str):
    """Extract glossary terms from all chapters and generate /glossary/index.html with DefinedTermSet JSON-LD."""
    terms = []
    seen = set()
    for ch in CHAPTERS:
        md_path = ROOT / ch["dir"] / ch["md"]
        if not md_path.exists():
            continue
        txt = md_path.read_text(encoding="utf-8")
        m = re.search(r"##\s+(?:[A-Z]\.|附录\s*A|C\s+)[^\n]*术语[^\n]*\n([\s\S]*?)(?:\n###?\s+|\Z)", txt)
        if not m:
            continue
        rows = [
            l.strip()
            for l in m.group(1).splitlines()
            if l.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", l.strip())
        ]
        for row in rows[1:]:
            cols = [c.strip() for c in row.strip("|").split("|")]
            if len(cols) < 2:
                continue
            raw_term = re.sub(r"\*\*|`", "", cols[0]).strip()
            if not raw_term or raw_term.lower() in ("术语", "英文", "term", "缩写"):
                continue
            if re.match(r"^R\d+-", raw_term) or "http://" in row or "https://" in row:
                continue
            if len(cols) >= 3 and cols[2]:
                cn_name = re.sub(r"\*\*|`", "", cols[1]).strip()
                defn = re.sub(r"\*\*|`", "", cols[2]).strip()
                display = f"{raw_term}（{cn_name}）" if cn_name and cn_name != raw_term else raw_term
            else:
                defn = re.sub(r"\*\*|`", "", cols[1]).strip()
                display = raw_term
            key = raw_term.lower()
            if key in seen or not defn:
                continue
            seen.add(key)
            slug = re.sub(r"[^a-z0-9]+", "-", key).strip("-") or f"term-{len(terms)+1}"
            terms.append({
                "id": slug,
                "name": display,
                "raw": raw_term,
                "desc": defn,
                "ch": ch["num"],
                "ch_label": f'{ch["num"]} {ch["label"]}',
                "ch_dir": ch["dir"],
            })

    glossary_url = f"{SITE_URL}/glossary/"
    page_title = "核心术语词典（Glossary） · AI 决策模型深度研究 · 风柳骑士"
    page_desc = (
        f"AI 决策模型深度研究（JEV / GEV Handbook）全书 {len(terms)} 个核心术语标准定义词典："
        "涵盖 Decision Model、Decision Head、Choice/Score/Noul、ECE 概率校准、System 1/2、Strands Decider 与 Decision Harness。"
    )
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "AI 决策模型深度研究（合订本）", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "核心术语词典", "item": glossary_url},
                ],
            },
            {
                "@type": "DefinedTermSet",
                "@id": f"{glossary_url}#termset",
                "name": "AI 决策模型深度研究核心术语词典（JEV / GEV Glossary）",
                "description": page_desc,
                "url": glossary_url,
                "inLanguage": "zh-CN",
                "dateModified": today,
                "author": AUTHOR_SCHEMA,
                "hasDefinedTerm": [
                    {
                        "@type": "DefinedTerm",
                        "name": t["name"],
                        "description": t["desc"],
                        "url": f"{glossary_url}#{t['id']}",
                        "inDefinedTermSet": f"{glossary_url}#termset",
                    }
                    for t in terms
                ],
            },
        ],
    }
    ld_json = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")

    cards_html = "\n".join(
        f'<article class="g-card" id="{E(t["id"])}" data-kw="{E((t["name"] + " " + t["desc"] + " " + t["ch_label"]).lower())}">'
        f'<div class="g-head"><h2>{E(t["name"])}</h2>'
        f'<a class="g-ch" href="../{t["ch_dir"]}/">第 {t["ch"]} 章 · {E(t["ch_label"].split()[-1])} ↗</a></div>'
        f'<p>{E(t["desc"])}</p>'
        f'</article>'
        for t in terms
    )

    ch_nav_links = "".join(
        f'<a class="ch-pill" href="../{ch["dir"]}/" title="{ch["num"]} {E(ch["short"])}"><b>{ch["num"]}</b><span>{E(ch["label"])}</span></a>'
        for ch in CHAPTERS
    )

    glossary_html = f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{page_title}</title>
<meta name="description" content="{E(page_desc)}">
<meta name="author" content="风柳骑士">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="canonical" href="{glossary_url}">
<link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(page_title)}">
<meta property="og:description" content="{E(page_desc)}">
<meta property="og:url" content="{glossary_url}">
<meta property="og:image" content="{SITE_URL}/og-cover.svg">
<script type="application/ld+json">{ld_json}</script>
{analytics_head_html}
<script>
try{{const t=localStorage.getItem('jev-theme');if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t);}}catch{{}}
</script>
<style>
{base_css}
:root{{--surface:#FFFFFF;--pill-bg:#EAE8E0}}
html[data-theme="dark"]{{--surface:#161E28;--pill-bg:#161E28}}
header{{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--p) 92%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}}
header>div{{height:auto;width:auto}}
.header-inner{{width:min(1160px,94%);margin:auto;height:58px;display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:14px}}
.logo{{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:18px;white-space:nowrap}}
.ch-center{{display:flex;justify-content:center;min-width:0;overflow-x:auto;scrollbar-width:none}}
.ch-pills{{display:inline-flex;align-items:center;gap:2px;padding:3px;background:var(--pill-bg);border:1px solid var(--line);border-radius:8px}}
.ch-pill{{display:inline-flex;align-items:center;gap:4px;padding:5px 10px;border-radius:6px;font-size:13px;font-weight:600;color:var(--g);white-space:nowrap}}
.ch-pill:hover{{color:var(--n);background:var(--wash)}}
.ch-pill b{{font:700 11.5px Arial}}
.h-btn{{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 11px;border:1px solid var(--line);background:var(--wash);border-radius:6px;font-size:13px;font-weight:600;color:var(--n);white-space:nowrap}}
.h-btn:hover{{border-color:var(--o);color:var(--o)}}
.wrap{{width:min(1040px,92%);margin:36px auto 64px}}
.g-hero{{padding-bottom:22px;border-bottom:2px solid var(--n);margin-bottom:24px}}
.g-hero h1{{margin:10px 0 10px;font-size:clamp(28px,3.2vw,40px)}}
.g-filter{{display:flex;align-items:center;gap:12px;margin:20px 0 24px;flex-wrap:wrap}}
.g-filter input{{flex:1;min-width:200px;padding:11px 14px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--n);font-size:15px}}
.g-filter span{{font-size:13.5px;color:var(--g);white-space:nowrap}}
.g-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:14px}}
.g-card{{min-width:0;overflow-wrap:anywhere;padding:16px 18px;border:1px solid var(--line);border-top:3px solid var(--n);border-radius:6px;background:var(--surface)}}
.g-card:hover{{border-top-color:var(--o)}}
.g-head{{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:8px;flex-wrap:wrap}}
.g-card h2{{margin:0;padding:0;border:0;font-size:16.5px;line-height:1.4;color:var(--n);min-width:0;overflow-wrap:anywhere}}
.g-card h2:before{{display:none}}
.g-ch{{font-size:11.5px;font-weight:650;padding:2px 7px;border-radius:4px;background:var(--o-wash);color:var(--o-text);white-space:nowrap;border:0}}
.g-card p{{margin:0;font-size:14.5px;line-height:1.7;color:var(--g)}}
html[data-theme="dark"] .g-card{{background:#141B24}}
@media(max-width:760px){{.header-inner{{height:auto;padding:8px 0;grid-template-columns:1fr auto;row-gap:8px}}.ch-center{{grid-column:1/-1;justify-content:flex-start;max-width:100%}}.g-grid{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <a href="../" class="logo">
      <svg viewBox="0 0 40 40" width="26" height="26" aria-hidden="true"><path fill="currentColor" d="M1 4H38L32 12H9ZM9 16H30L24 24H17Z"/><path fill="var(--o)" d="M17 28H32L24 38Z"/></svg>
      <span>风柳骑士</span>
    </a>
    <div class="ch-center"><nav class="ch-pills" aria-label="六章切换">{ch_nav_links}</nav></div>
    <div style="display:inline-flex;gap:8px">
      <a class="h-btn" href="../">← 合订本</a>
      <button type="button" id="g-theme" class="h-btn" aria-label="切换主题">🌙</button>
    </div>
  </div>
</header>
<main class="wrap">
  <div class="g-hero">
    <div class="series">AI 决策模型深度研究 · GLOSSARY</div>
    <h1>核心术语定义词典（{len(terms)} 条）</h1>
    <p class="sub">汇总《AI 决策模型深度研究（JEV / GEV Handbook）》全书六章核心概念与工程术语，支持关键词筛选与章节直达。</p>
  </div>
  <div class="g-filter">
    <input id="g-q" type="search" placeholder="筛选术语（如 JEV / Decision Head / ECE / LoRA / Strands / Harness）…">
    <span id="g-cnt">共 {len(terms)} 条术语</span>
  </div>
  <div class="g-grid" id="g-grid">
{cards_html}
  </div>
</main>
<script>
const tBtn=document.getElementById('g-theme');
function setT(m,s){{const d=m==='dark';document.documentElement.setAttribute('data-theme',d?'dark':'light');tBtn.textContent=d?'☀️':'🌙';if(s)try{{localStorage.setItem('jev-theme',d?'dark':'light')}}catch{{}}}}
setT(document.documentElement.getAttribute('data-theme')||'light',false);
tBtn.onclick=()=>setT(document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark',true);
const q=document.getElementById('g-q'), cards=[...document.querySelectorAll('.g-card')], cnt=document.getElementById('g-cnt');
q.oninput=()=>{{
  const kw=q.value.trim().toLowerCase();
  let n=0;
  cards.forEach(c=>{{const ok=!kw||c.dataset.kw.includes(kw);c.style.display=ok?'':'none';if(ok)n++;}});
  cnt.textContent=`显示 ${{n}} / ${{cards.length}} 条术语`;
}};
</script>
</body>
</html>"""
    g_dir = ROOT / "glossary"
    g_dir.mkdir(exist_ok=True)
    (g_dir / "index.html").write_text(glossary_html, encoding="utf-8")
    print(f"Generated glossary/index.html ({len(terms)} DefinedTerm items, {len(glossary_html)/1024:.1f} KB)")


def enhance_standalone_chapters(today: str, base_css: str, analytics_scripts=None):
    """Idempotently inject SEO/GEO head tags, JSON-LD (TechArticle + citation + FAQPage), TL;DR card, dark theme, analytics, and home link into standalone chapter HTMLs, and write SVG-externalized index.html."""
    # Extract dark theme rules from base_css
    dark_css_lines = [line for line in base_css.splitlines() if line.startswith('html[data-theme="dark"]') or line.startswith('body,header,aside')]
    dark_css = "\n".join(dark_css_lines) + """
math{font-family:"STIX Two Math","Cambria Math","Latin Modern Math","Apple Symbols",math,serif}
math annotation{display:none!important}
math[display="block"]{display:block math!important;font-size:1.15em}
math[display="inline"]{display:inline math!important}
.tldr-box{margin:0 0 32px;padding:18px 22px;border:1px solid var(--line);border-left:5px solid var(--o);border-radius:6px;background:var(--wash)}
.tldr-kicker{font-size:12.5px;font-weight:700;letter-spacing:.8px;color:var(--o-text);text-transform:uppercase;margin-bottom:8px}
.tldr-def{margin:0 0 10px!important;font-size:16px;font-weight:650;line-height:1.72;color:var(--n)}
.tldr-box ul{margin:0!important;padding-left:1.3em;font-size:15px;line-height:1.75;color:var(--g)}
.tldr-box li{margin:.3em 0}
html[data-theme="dark"] .tldr-box{background:#141B24}
.ch-util-bar{display:inline-flex;align-items:center;gap:8px}
.ch-home-link,.ch-theme-btn{display:inline-flex;align-items:center;gap:5px;padding:5px 11px;border:1px solid var(--line);background:var(--wash);border-radius:3px;font-size:13px;font-weight:600;color:var(--n);min-height:34px;white-space:nowrap}
.ch-home-link:hover,.ch-theme-btn:hover{border-color:var(--o);color:var(--o);background:var(--o-wash)}
html[data-theme="dark"] .ch-home-link,html[data-theme="dark"] .ch-theme-btn{background:#161E28;border-color:rgba(232,230,223,.18);color:var(--n)}
@media(max-width:640px){.ch-home-link span,.ch-theme-btn .t-lbl{display:none}}
"""

    theme_init_js = "try{const t=localStorage.getItem('jev-theme');if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t);}catch{}"
    theme_toggle_js = """
(()=>{
  const btn=document.getElementById('ch-theme-toggle');
  if(!btn) return;
  function apply(mode,save){
    const d=mode==='dark';
    document.documentElement.setAttribute('data-theme',d?'dark':'light');
    btn.setAttribute('aria-pressed',String(d));
    btn.innerHTML=d?'<span aria-hidden="true">☀️</span><span class="t-lbl">亮色</span>':'<span aria-hidden="true">🌙</span><span class="t-lbl">暗色</span>';
    if(save){try{localStorage.setItem('jev-theme',d?'dark':'light')}catch{}}
  }
  apply(document.documentElement.getAttribute('data-theme')||'light',false);
  btn.addEventListener('click',()=>apply(document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark',true));
})();
"""

    total_faqs = 0
    for ch in CHAPTERS:
        ch_path = ROOT / ch["dir"] / ch["file"]
        soup = BeautifulSoup(ch_path.read_text(encoding="utf-8"), "html.parser")

        # Clean previous injected elements for idempotency
        for old in soup.select('[data-seo-geo="1"]'):
            old.decompose()

        html_tag = soup.find("html")
        if html_tag and not html_tag.get("data-theme"):
            html_tag["data-theme"] = "light"

        # Extract FAQ pairs from .quiz-row or fallback
        faqs = []
        for row in soup.select(".quiz-row"):
            lbl = row.find("label")
            ans = row.select_one("details p")
            if lbl and ans:
                q_txt = re.sub(r"^\d+\.\s*", "", lbl.get_text(" ", strip=True))
                a_txt = ans.get_text(" ", strip=True)
                if q_txt and a_txt:
                    faqs.append((q_txt, a_txt))
        if not faqs and ch.get("fallback_faq"):
            faqs = list(ch["fallback_faq"])
        total_faqs += len(faqs)

        # Extract authoritative external citation URLs from article
        citations = []
        seen_cit = set()
        for a in soup.select("article a[href^='http']"):
            u = (a.get("href") or "").strip()
            if not u or u in seen_cit or "liukaiyang11" in u or "zhihu.com/people/pi-pi-kai" in u:
                continue
            seen_cit.add(u)
            citations.append(u)
            if len(citations) >= 15:
                break

        # Inject TL;DR Key Takeaways card right after .hero
        hero_el = soup.select_one("article .hero")
        tldr_html = render_tldr_html(ch, seo_attr='data-seo-geo="1"')
        if hero_el and tldr_html:
            hero_el.insert_after(BeautifulSoup(tldr_html, "html.parser"))

        ch_url = f"{SITE_URL}/{ch['dir']}/"
        md_url = f"{SITE_URL}/{ch['dir']}/{ch['md']}"
        page_title = f"{ch['title']} · AI 决策模型深度研究 · 风柳骑士"

        tech_article = {
            "@type": "TechArticle",
            "headline": ch["title"],
            "description": ch["desc"],
            "keywords": ch["keywords"],
            "url": ch_url,
            "inLanguage": "zh-CN",
            "isAccessibleForFree": True,
            "dateModified": today,
            "author": AUTHOR_SCHEMA,
            "publisher": {"@type": "Organization", "name": "风柳骑士 · Knowledge Visualization", "url": f"{SITE_URL}/"},
            "image": f"{SITE_URL}/og-cover.svg",
            "isPartOf": {"@type": "Book", "name": "AI 决策模型深度研究（JEV / GEV Handbook）", "url": f"{SITE_URL}/"},
        }
        if citations:
            tech_article["citation"] = citations

        graph = [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "AI 决策模型深度研究（合订本）", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": ch["title"], "item": ch_url},
                ],
            },
            tech_article,
        ]
        if faqs:
            graph.append(
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a},
                        }
                        for q, a in faqs
                    ],
                }
            )

        ld_json = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")

        head = soup.find("head")
        if head:
            title_tag = head.find("title")
            if title_tag:
                title_tag.string = page_title
            inject_head_html = f"""
<meta data-seo-geo="1" name="description" content="{E(ch['desc'])}">
<meta data-seo-geo="1" name="keywords" content="{E(ch['keywords'])}">
<meta data-seo-geo="1" name="author" content="风柳骑士">
<meta data-seo-geo="1" name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link data-seo-geo="1" rel="canonical" href="{ch_url}">
<link data-seo-geo="1" rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">
<link data-seo-geo="1" rel="alternate" type="text/markdown" title="{E(ch['title'])} (Markdown)" href="{md_url}">
<meta data-seo-geo="1" property="og:type" content="article">
<meta data-seo-geo="1" property="og:locale" content="zh_CN">
<meta data-seo-geo="1" property="og:site_name" content="风柳骑士 · Knowledge Visualization">
<meta data-seo-geo="1" property="og:title" content="{E(page_title)}">
<meta data-seo-geo="1" property="og:description" content="{E(ch['desc'])}">
<meta data-seo-geo="1" property="og:url" content="{ch_url}">
<meta data-seo-geo="1" property="og:image" content="{SITE_URL}/og-cover.svg">
<meta data-seo-geo="1" name="twitter:card" content="summary_large_image">
<meta data-seo-geo="1" name="twitter:title" content="{E(page_title)}">
<meta data-seo-geo="1" name="twitter:description" content="{E(ch['desc'])}">
<meta data-seo-geo="1" name="twitter:image" content="{SITE_URL}/og-cover.svg">
<script data-seo-geo="1" type="application/ld+json">{ld_json}</script>
{chr(10).join(s.replace("<script ", '<script data-seo-geo="1" ', 1) for s in (analytics_scripts or []))}
<script data-seo-geo="1">{theme_init_js}</script>
<style data-seo-geo="1">{dark_css}</style>
"""
            frag = BeautifulSoup(inject_head_html, "html.parser")
            for node in list(frag.contents):
                if str(node).strip():
                    head.append(node)

        # Update logo SVG fill for dark mode compatibility & inject home/theme controls in header
        header_div = soup.select_one("header > div")
        if header_div:
            logo_svg = header_div.select_one(".logo svg")
            if logo_svg:
                paths = logo_svg.find_all("path")
                if len(paths) >= 1 and paths[0].get("fill") == "#172B3A":
                    paths[0]["fill"] = "currentColor"
                if len(paths) >= 2 and paths[1].get("fill") == "#D96C37":
                    paths[1]["fill"] = "var(--o)"
            util_frag = BeautifulSoup(
                f'<div class="ch-util-bar" data-seo-geo="1">'
                f'<a class="ch-home-link" href="../#ch{ch["num"]}" title="返回全书六章合订本">← <span>全书合订本</span></a>'
                f'<button type="button" id="ch-theme-toggle" class="ch-theme-btn" aria-label="切换亮色或暗色风格" aria-pressed="false">'
                f'<span aria-hidden="true">🌙</span><span class="t-lbl">暗色</span></button>'
                f'</div>',
                "html.parser",
            )
            toc_btn = header_div.find(id="toc")
            if toc_btn:
                toc_btn.insert_before(util_frag)
            else:
                header_div.append(util_frag)

        body = soup.find("body")
        if body:
            sc = soup.new_tag("script", attrs={"data-seo-geo": "1"})
            sc.string = theme_toggle_js
            body.append(sc)

        # Write offline single-file source (base64 intact) to jev-chapter0X.html
        ch_path.write_text(str(soup), encoding="utf-8")
        # Write online SVG-externalized slim page to index.html
        svg_map = build_svg_hash_map(ch_path.parent)
        externalize_svgs_in_soup(soup, svg_map, "svg/")
        (ch_path.parent / "index.html").write_text(str(soup), encoding="utf-8")
    print(f"Enhanced all 6 standalone chapter HTMLs (SEO/GEO meta, TL;DR, citations, dark theme, slim index.html, {total_faqs} FAQPage items)")


def generate_edge_headers():
    """Generate Cloudflare Pages _headers (ignored by GitHub Pages, active on Cloudflare Pages edge)."""
    headers_txt = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN

/*.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/*/*.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/*/*/*.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
"""
    (ROOT / "_headers").write_text(headers_txt, encoding="utf-8")


def assemble_site(out_dir: Path):
    """Assemble clean static deployment bundle (for GitHub Pages _site/ or Cloudflare Pages dist/)."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for fname in ["index.html", "JEV-Handbook.html", "robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt", "og-cover.svg", "_headers"]:
        src = ROOT / fname
        if src.exists():
            shutil.copyfile(src, out_dir / fname)
    if (ROOT / "glossary").exists():
        shutil.copytree(ROOT / "glossary", out_dir / "glossary")
    for ch in CHAPTERS:
        src_d = ROOT / ch["dir"]
        dst_d = out_dir / ch["dir"]
        dst_d.mkdir(parents=True, exist_ok=True)
        for fname in ["index.html", ch["file"], ch["md"]]:
            sf = src_d / fname
            if sf.exists():
                shutil.copyfile(sf, dst_d / fname)
        if (src_d / "svg").exists():
            shutil.copytree(src_d / "svg", dst_d / "svg")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Assembled static deployment bundle -> {out_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build JEV Handbook, SEO/GEO artifacts, and optional static bundle.")
    parser.add_argument("--out", help="Assemble clean static bundle into this directory (e.g. _site or dist)")
    args = parser.parse_args()
    build()
    generate_edge_headers()
    if args.out:
        assemble_site(Path(args.out))
