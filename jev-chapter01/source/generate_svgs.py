#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all 23 brand-compliant SVGs for JEV Chapter 01 using fengliu-knowledge-viz svg_core."""

import math
import os
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
SKILL_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "fengliu-knowledge-viz" / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

from svg_core import Canvas, GRAY, NAVY, ORANGE, PAPER, esc, load_profile

PROFILE = load_profile(str(REPO_ROOT))
BRAND = PROFILE.get("brand_footer", "风柳骑士  /  AI 决策模型深度研究")
SVG_DIR = ROOT / "svg"


def wrap(text, max_units):
    """Wrap CJK/Latin text cleanly by visual width units (CJK=2, ASCII=1), avoiding mid-ASCII-word splits."""
    lines, cur, width = [], "", 0
    i = 0
    s = str(text)
    while i < len(s):
        ch = s[i]
        if ch == "\n":
            lines.append(cur)
            cur, width = "", 0
            i += 1
            continue
        # Keep ASCII alphanumeric words together so tokens like SVM or [R07] never split
        if ch.isascii() and (ch.isalnum() or ch in "[-_./"):
            j = i
            while j < len(s) and s[j].isascii() and (s[j].isalnum() or s[j] in "[-_./]"):
                j += 1
            tok = s[i:j]
            u = len(tok)
            if width + u > max_units and cur:
                lines.append(cur.rstrip())
                cur, width = "", 0
            cur += tok
            width += u
            i = j
            continue
        u = 2 if unicodedata.east_asian_width(ch) in ("W", "F", "A") else 1
        if width + u > max_units and cur:
            lines.append(cur.rstrip())
            cur, width = "", 0
        cur += ch
        width += u
        i += 1
    if cur:
        lines.append(cur.rstrip())
    return lines


def draw_flow(filename, code, title, tag, takeaway, rows, width=1040, row_gap=34):
    """Draw a multi-row structured flowchart with Canvas."""
    margin_x = 46
    col_gap = 22
    top_pad = 104
    bot_pad = 84

    # Pre-calculate row heights
    row_heights = []
    wrapped_rows = []
    for row in rows:
        cnt = len(row)
        bw = (width - 2 * margin_x - (cnt - 1) * col_gap) / cnt
        max_h = 68
        w_row = []
        for item in row:
            t, d, theme = item
            t_units = max(8, int((bw - 30) / (17 * 0.56)))
            d_units = max(10, int((bw - 30) / (14 * 0.56)))
            tl = wrap(t, t_units)
            dl = wrap(d, d_units) if d else []
            h = len(tl) * 24 + (len(dl) * 20 + 10 if dl else 0) + 26
            max_h = max(max_h, h)
            w_row.append((tl, dl, theme))
        row_heights.append(max_h)
        wrapped_rows.append(w_row)

    total_h = top_pad + sum(row_heights) + row_gap * (len(rows) - 1) + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=int(total_h), brand=BRAND)

    y = top_pad
    prev = []
    for w_row, rh in zip(wrapped_rows, row_heights):
        cnt = len(w_row)
        bw = (width - 2 * margin_x - (cnt - 1) * col_gap) / cnt
        cur = []
        for j, (tl, dl, theme) in enumerate(w_row):
            x = margin_x + j * (bw + col_gap)
            cur.append((x + bw / 2.0, y, y + rh, theme))
            c.box(x, y, bw, rh, tl, dl if dl else None, theme=theme, rx=6, title_size=17, sub_size=14)
        if prev:
            mid = (prev[0][2] + y) / 2.0
            if len(prev) == len(cur):
                for a, b in zip(prev, cur):
                    stroke = ORANGE if (a[3] in ("orange", "orange-tint") or b[3] in ("orange", "orange-tint")) else NAVY
                    arr = "O" if stroke == ORANGE else "N"
                    c.path(f"M{a[0]:.1f} {a[2]:.1f} V{mid:.1f} H{b[0]:.1f} V{y - 3:.1f}", stroke=stroke, sw=2, arrow=arr)
            else:
                for a in prev:
                    c.path(f"M{a[0]:.1f} {a[2]:.1f} V{mid:.1f}", stroke=GRAY, sw=1.8)
                xs = [p[0] for p in prev + cur]
                c.line(min(xs), mid, max(xs), mid, stroke=GRAY, sw=1.8)
                for b in cur:
                    stroke = ORANGE if b[3] in ("orange", "orange-tint") else NAVY
                    arr = "O" if stroke == ORANGE else "N"
                    c.line(b[0], mid, b[0], y - 3, stroke=stroke, sw=2, arrow=arr)
        prev = cur
        y += rh + row_gap

    c.save(str(SVG_DIR), filename)


def draw_timeline(filename, code, title, tag, takeaway, items, width=1040):
    """Draw a vertical timeline with left spine, date badges, and descriptions."""
    top_pad = 104
    bot_pad = 82
    item_layouts = []
    for i, (date, head, desc) in enumerate(items):
        d_lines = wrap(desc, 84)
        h = max(78, 48 + len(d_lines) * 21 + 14)
        item_layouts.append((date, head, d_lines, h, i == len(items) - 1))

    total_h = top_pad + sum(x[3] for x in item_layouts) + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=int(total_h), brand=BRAND)

    spine_x = 84
    first_cy = top_pad + 18
    last_cy = top_pad + sum(x[3] for x in item_layouts[:-1]) + 18
    c.line(spine_x, first_cy, spine_x, last_cy, stroke=GRAY, sw=2.2, op=0.45)

    y = top_pad
    for date, head, d_lines, h, is_last in item_layouts:
        cy = y + 18
        if is_last:
            c.rect(spine_x + 28, y - 4, width - spine_x - 72, h - 6, fill=ORANGE, fo=0.08, stroke=ORANGE, sw=1.6, rx=6)
            c.circle(spine_x, cy, 10, fill=ORANGE, stroke=PAPER, sw=2.5)
        else:
            c.rect(spine_x + 28, y - 4, width - spine_x - 72, h - 6, fill=NAVY, fo=0.04, stroke=GRAY, sw=1, so=0.35, rx=6)
            c.circle(spine_x, cy, 8, fill=NAVY, stroke=PAPER, sw=2)

        c.text(spine_x + 46, y + 20, date, size=14, fill=ORANGE if is_last else GRAY, weight=700, anchor="start")
        c.text(spine_x + 230, y + 21, head, size=18, fill=NAVY, weight=700, anchor="start")
        for li, line in enumerate(d_lines):
            c.text(spine_x + 46, y + 48 + li * 21, line, size=14.5, fill=GRAY, weight=500, anchor="start")
        y += h

    c.save(str(SVG_DIR), filename)


def draw_hbar(filename, code, title, tag, takeaway, items, suffix="%", log=False, width=1040, highlight_note=None):
    """Draw horizontal bar chart with optional logarithmic scale."""
    row_h = 52
    top_pad = 112
    bot_pad = 92
    total_h = top_pad + len(items) * row_h + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=int(total_h), brand=BRAND)

    bar_x = 265
    bar_w = 640
    # Subtle vertical reference grid
    if not log:
        for pct in (0, 25, 50, 75, 100):
            gx = bar_x + bar_w * (pct / 100.0)
            c.line(gx, top_pad - 12, gx, top_pad + len(items) * row_h - 6, stroke=GRAY, sw=1, op=0.22, dash="3 4")
            c.text(gx, top_pad - 18, f"{pct}{suffix}", size=12.5, fill=GRAY, weight=500, anchor="middle")
    else:
        for val, lbl in [(0.1, "0.1B"), (1, "1B"), (10, "10B"), (100, "100B")]:
            frac = math.log10(val / 0.05) / math.log10(100 / 0.05)
            gx = bar_x + bar_w * frac
            c.line(gx, top_pad - 12, gx, top_pad + len(items) * row_h - 6, stroke=GRAY, sw=1, op=0.25, dash="3 4")
            c.text(gx, top_pad - 18, lbl, size=12.5, fill=GRAY, weight=500, anchor="middle")

    for i, (label, val, theme) in enumerate(items):
        y = top_pad + i * row_h
        is_hl = theme == "orange"
        c.text(bar_x - 16, y + 23, label, size=16, fill=NAVY if is_hl or theme == "navy" else GRAY, weight=700 if is_hl else 500, anchor="end")
        c.rect(bar_x, y + 4, bar_w, 28, fill=NAVY, fo=0.07, stroke="none", rx=4)
        frac = math.log10(val / 0.05) / math.log10(100 / 0.05) if log else min(1.0, val / 100.0)
        fill = ORANGE if theme == "orange" else (NAVY if theme == "navy" else GRAY)
        fo = 1.0 if theme in ("orange", "navy") else 0.55
        c.rect(bar_x, y + 4, max(4, bar_w * frac), 28, fill=fill, fo=fo, stroke="none", rx=4)
        c.text(bar_x + bar_w + 16, y + 23, f"{val:g}{suffix}", size=16, fill=ORANGE if is_hl else NAVY, weight=700, anchor="start")

    c.save(str(SVG_DIR), filename)


def build_all():
    SVG_DIR.mkdir(parents=True, exist_ok=True)

    # 1-01: fig01 (strictly sequential 01 -> 06 matching original topology)
    draw_flow(
        "1-01.svg", "1–01", "企业智能客服中的决策与生成", "业务流程图",
        "前五个节点均为语义判断与路由决策，仅最后一步属于开放式自然语言生成。",
        [
            [("客户发起请求", "「我的订单被重复扣款了，帮我处理一下。」", "navy-tint")],
            [("01 意图识别 · 决策任务", "判断客户属于退款、投诉还是售前咨询", "orange-tint")],
            [("02 任务路由 · 决策任务", "选择财务、售后或销售工作流", "orange-tint")],
            [("03 工具选择 · 决策任务", "查询订单、查询支付记录或查询退款记录", "orange-tint")],
            [("04 风险判断 · 决策任务", "确定是否需要人工审批", "orange-tint")],
            [("05 业务动作选择 · 决策任务", "退款、继续核查或转接人工", "orange")],
            [("06 生成客户回复 · 生成任务", "根据实际处理结果生成自然、完整的回复。", "dark")],
        ],
        row_gap=22,
    )

    # 1-02: fig02
    draw_flow(
        "1-02.svg", "1–02", "生成式决策与直接决策的计算路径", "计算路径对比",
        "直接决策路径省去逐词元自回归解码，将语义判断压缩为受约束的候选概率输出。",
        [
            [("路径 A：生成式 LLM", "输入上下文与指令", "dark"),
             ("路径 B：直接决策模型", "输入上下文、问题与候选选项", "orange")],
            [("Prefill（输入预填充计算）", "编码全部上下文与提示词", "light"),
             ("神经网络前向计算", "Decision Head（决策头）直接评分", "orange-tint")],
            [("Decode（逐步解码生成）", "Token 1 → Token 2 → Token 3 → Token N", "navy-tint"),
             ("候选概率输出", "售后 96% · 销售 3% · 其他 1%", "orange-tint")],
            [("解析输出、校验、业务执行", "需容错 JSON 解析与格式校验", "light"),
             ("业务策略校验与执行", "确定性软件逻辑直接消费概率", "navy-tint")],
        ],
    )

    # 1-03: fig03
    draw_timeline(
        "1-03.svg", "1–03", "人工智能相关决策技术的发展脉络", "技术演进时间线",
        "决策能力并非由 LLM 发明；通用类型化决策模型是语义理解与受约束接口的工程融合。",
        [
            ("1950s—1980s", "规则引擎与专家系统", "人类显式编写知识与判断条件，计算机根据确定性逻辑进行决策。IF 条件满足 → THEN 执行动作"),
            ("1980s—2000s", "统计机器学习", "从历史数据中学习概率关系，形成分类、回归与预测能力。代表：逻辑回归、决策树、SVM（支持向量机）"),
            ("2000s—2010s", "集成学习与深度学习", "提升复杂模式识别能力，逐步减少手工特征工程。代表：随机森林、CNN、RNN、XGBoost"),
            ("2017—2020", "Transformer 与预训练模型", "通过大规模预训练学习可迁移的语义表示。代表：BERT、GPT、基于自然语言推断的零样本分类"),
            ("2020—2024", "通用大语言模型", "通过自然语言指令解决不同任务，并具备上下文学习和生成能力。代表：GPT、Llama、Qwen、DeepSeek"),
            ("2024—2026", "推理模型与 Agent 系统", "模型参与复杂任务规划、工具调用、环境交互与多步骤执行。"),
            ("2026 年 · 研究重点", "通用类型化决策模型", "尝试保留通用语义理解能力，同时将判断结果限制在软件定义的输出空间内。代表：TypeSafe Jev、AutoTrust JEV / GEV、Perplexity Decider"),
        ],
    )

    # 1-04: fig04
    draw_timeline(
        "1-04.svg", "1–04", "新一轮类型化决策模型发展时间线", "生态演进时间线",
        "2026 年下半年起，商业模型、开放权重实现、推理框架集成与公开评测数据集已初具雏形。",
        [
            ("2026.09.15", "TypeSafe 正式发布 Jev", "将 System One Model 作为独立的模型产品方向。[R01]"),
            ("2026.09.29", "出现独立学术评测", "《Evaluating and Benchmarking the System One Model Jev》研究开始评估其决策能力。[R07]"),
            ("2026.10", "开放权重决策模型生态扩展", "AutoTrust JEV、GEV 及 Perplexity Decider 等实现进入公开技术讨论与评测。"),
            ("2026.10", "TypeSafe Jev 1.14", "开始进一步探索图像输入、新决策类型和更长上下文。"),
            ("2026.11.09", "Hugging Face Transformers 接入 JEV", "决策模型逐步进入通用模型加载与推理工具体系。[R03]"),
            ("2026.11.12", "Perplexity Decider v1.3 技术报告", "进一步拓展类型化判断与证据片段提取能力。[R06]"),
            ("2026.11", "决策模型标准化与研究进一步展开", "Hugging Face 推动通用决策接口，研究者开始对不同决策头进行受控实验。[R02, R08]"),
        ],
    )

    # 1-05: fig05
    draw_flow(
        "1-05.svg", "1–05", "类型化决策模型的通用逻辑结构", "逻辑架构图",
        "状态与运行时定义的问题经由主干网络和决策头映射为 Choice、Score、Noul 三类结构化输出。",
        [
            [("State 状态", "文本、图片、JSON、业务数据、会话记录", "light"),
             ("Question 问题", "判断目标、候选选项、评分标准、约束", "light")],
            [("Backbone（主干网络）", "上下文理解与语义表示", "dark")],
            [("Decision Head（决策头）", "候选选项评分与概率计算", "orange")],
            [("Choice", "类别选择", "orange-tint"),
             ("Score", "等级评分", "orange-tint"),
             ("Noul", "真假判断", "orange-tint")],
        ],
    )

    # 1-06: choice
    draw_hbar(
        "1-06.svg", "1–06", "Choice 决策结果示例", "概率分布图",
        "推荐部门：财务与支付（97%）。候选类别可在运行时动态增改，无需立即重训模型。",
        [
            ("财务与支付 (billing)", 97, "orange"),
            ("技术支持 (technical)", 2, "gray"),
            ("销售咨询 (sales)", 1, "gray"),
        ],
    )

    # 1-07: score (vertical bar chart)
    c = Canvas(
        "1–07", "Score 决策结果示例", "等级分布图",
        "最可能意向等级为 3 / 5（62%），期望值 E[X] = 2.96；评分等级不能直接等同于成交概率。",
        width=1040, height=490, brand=BRAND,
    )
    c.rect(46, 98, 290, 36, fill=ORANGE, fo=0.10, stroke=ORANGE, sw=1.4, rx=5)
    c.text(191, 121, "最可能的意向等级：3 / 5（62%）", size=15.5, fill=ORANGE, weight=700, anchor="middle")
    c.rect(354, 98, 240, 36, fill=NAVY, fo=0.06, stroke=NAVY, sw=1.2, rx=5)
    c.text(474, 121, "期望值 E[X] = 2.96", size=15.5, fill=NAVY, weight=700, anchor="middle")

    base_y = 376
    top_y = 166
    c.line(70, base_y, 980, base_y, stroke=NAVY, sw=1.8)
    for pct in (20, 40, 60):
        gy = base_y - (base_y - top_y) * (pct / 70.0)
        c.line(70, gy, 980, gy, stroke=GRAY, sw=1, op=0.22, dash="4 4")
        c.text(62, gy + 5, f"{pct}%", size=13, fill=GRAY, weight=500, anchor="end")

    labels = ["0 明确拒绝", "1 暂无需求", "2 潜在兴趣", "3 主动询问", "4 明确计划", "5 准备成交"]
    vals = [1, 3, 16, 62, 15, 3]
    for i, (lbl, v) in enumerate(zip(labels, vals)):
        cx = 148 + i * 148
        bh = max(4, (base_y - top_y) * (v / 70.0))
        bw = 74
        is_hl = i == 3
        c.rect(cx - bw / 2.0, base_y - bh, bw, bh, fill=ORANGE if is_hl else GRAY, fo=1.0 if is_hl else 0.50, stroke="none", rx=4)
        c.text(cx, base_y - bh - 10, f"{v}%", size=16, fill=ORANGE if is_hl else NAVY, weight=700, anchor="middle")
        c.text(cx, base_y + 26, lbl, size=14, fill=NAVY if is_hl else GRAY, weight=700 if is_hl else 500, anchor="middle")
    c.save(str(SVG_DIR), "1-07.svg")

    # 1-08: fig06 (calibration curve)
    c = Canvas(
        "1–08", "概率校准与实际准确率", "趋势曲线图",
        "模型输出高置信度不等于高准确率；过度自信会直接破坏自动执行与人工审核的分流阈值。",
        width=1040, height=610, brand=BRAND,
    )
    x0, y0, x1, y1 = 128, 434, 956, 118
    for v in range(0, 101, 20):
        gx = x0 + (x1 - x0) * v / 100.0
        gy = y0 - (y0 - y1) * v / 100.0
        c.line(x0, gy, x1, gy, stroke=GRAY, sw=1, op=0.22)
        c.line(gx, y1, gx, y0, stroke=GRAY, sw=1, op=0.14)
        c.text(x0 - 14, gy + 5, f"{v}%", size=13.5, fill=GRAY, anchor="end")
        c.text(gx, y0 + 24, f"{v}%", size=13.5, fill=GRAY, anchor="middle")
    c.path(f"M{x0} {y1} V{y0} H{x1}", stroke=NAVY, sw=2)
    c.text((x0 + x1) / 2.0, y0 + 52, "模型预测置信度", size=16, fill=NAVY, weight=650, anchor="middle")
    c.add(f'<text transform="translate(56 {(y0 + y1) / 2.0:.1f}) rotate(-90)" text-anchor="middle" font-size="16" font-weight="650" fill="{NAVY}">实际正确率</text>')

    curves = [
        ([0, 20, 40, 60, 80, 100], GRAY, "7 5", 2.2),
        ([0, 18, 39, 58, 77, 97], NAVY, None, 3.2),
        ([0, 10, 21, 34, 48, 64], ORANGE, None, 3.2),
    ]
    for vals_c, col, dash, sw in curves:
        pts = [(x0 + (x1 - x0) * i / 5.0, y0 - (y0 - y1) * v / 100.0) for i, v in enumerate(vals_c)]
        d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        c.path(d, stroke=col, sw=sw, dash=dash)
        if not dash:
            for px, py in pts:
                c.circle(px, py, 5, fill=col, stroke=PAPER, sw=1.5)
    # Clean non-overlapping callout labels
    c.text(x0 + (x1 - x0) * 0.54, y0 - (y0 - y1) * 0.62, "理想校准（对角线）", size=13.5, fill=GRAY, weight=600, anchor="end")
    c.text(x0 + (x1 - x0) * 0.80, y0 - (y0 - y1) * 0.72 + 12, "较好校准", size=14, fill=NAVY, weight=700, anchor="start")
    c.text(x1 - 8, y0 - (y0 - y1) * 0.52, "过度自信（如预测 100% 仅 64% 正确）", size=14, fill=ORANGE, weight=700, anchor="end")
    # Legend row with ample spacing below x-axis title
    for i, (lbl, col, dash) in enumerate([("理想校准", GRAY, "6 4"), ("较好校准", NAVY, None), ("过度自信", ORANGE, None)]):
        lx = 220 + i * 220
        c.line(lx, 522, lx + 34, 522, stroke=col, sw=3, dash=dash)
        c.text(lx + 44, 527, lbl, size=14.5, fill=NAVY if col != GRAY else GRAY, weight=600, anchor="start")
    c.save(str(SVG_DIR), "1-08.svg")

    # 1-09: fig07 (nested AI/ML/DL hierarchy)
    c = Canvas(
        "1–09", "JEV 在人工智能技术体系中的位置", "层级包含图",
        "JEV 仍属于深度学习与预训练 Transformer 体系，并非独立于 ML 与 DL 之外的新算法层级。",
        width=1040, height=580, brand=BRAND,
    )
    c.rect(44, 98, 952, 404, fill=NAVY, fo=0.03, stroke=NAVY, sw=1.6, rx=8)
    c.text(64, 128, "AI（人工智能）", size=19, fill=NAVY, weight=700)

    c.rect(66, 144, 908, 304, fill=NAVY, fo=0.05, stroke=NAVY, sw=1.4, so=0.6, rx=7)
    c.text(86, 172, "ML（机器学习）", size=18, fill=NAVY, weight=700)

    c.rect(88, 188, 864, 198, fill=NAVY, fo=0.07, stroke=NAVY, sw=1.4, so=0.75, rx=6)
    c.text(108, 215, "DL（深度学习）", size=17.5, fill=NAVY, weight=700)

    c.rect(110, 228, 820, 114, fill=PAPER, stroke=NAVY, sw=1.4, rx=6)
    c.text(130, 254, "预训练 Transformer 模型", size=16.5, fill=NAVY, weight=650)

    c.box(130, 268, 372, 60, "生成式 LLM", theme="dark", rx=5, title_size=18)
    c.box(536, 268, 372, 60, "JEV / GEV（类型化决策模型）", theme="orange", rx=5, title_size=18)

    c.text(520, 369, "CNN · RNN · 其他深度网络", size=16, fill=GRAY, weight=600, anchor="middle")
    c.box(88, 398, 864, 38, "传统机器学习：LR · SVM · 决策树 · XGBoost", theme="light", rx=5, title_size=15.5)
    c.text(520, 482, "专家系统 · 符号推理 · 规则系统", size=16.5, fill=GRAY, weight=600, anchor="middle")
    c.save(str(SVG_DIR), "1-09.svg")

    # 1-10: fig08
    draw_flow(
        "1-10.svg", "1–10", "生成头与决策头的区别", "模型架构对比",
        "共享相同的预训练 Transformer 主干，差异在于输出头面向全词表自回归还是有限候选线性评分。",
        [
            [("输入 Token 序列", "状态上下文 + 决策问题 / 指令", "light")],
            [("预训练 Transformer Backbone", "Embedding（嵌入层） · Attention（注意力机制） · FFN（前馈神经网络） · Hidden State（隐藏状态表示）", "navy-tint")],
            [("LM Head（语言模型输出头）", "计算整个词表的预测分数", "dark"),
             ("Decision Head（专用决策输出头）", "仅计算有限候选选项的分数", "orange")],
            [("自回归生成", "逐步预测后续 Token 序列", "light"),
             ("结构化决策", "直接输出类别、等级与概率分布", "orange-tint")],
        ],
    )

    # 1-11: fig09 (2D positioning map)
    c = Canvas(
        "1–11", "不同模型的应用能力定位", "二维定位图",
        "JEV / GEV 试图在受约束输出空间与通用语义泛化之间找到工程平衡点。",
        width=1040, height=580, brand=BRAND,
    )
    ax0, ay0, ax1, ay1 = 124, 456, 964, 114
    c.line(ax0, ay0, ax1, ay0, stroke=NAVY, sw=2, arrow="N")
    c.line(ax0, ay0, ax0, ay1, stroke=NAVY, sw=2, arrow="N")
    # Quadrant helper dashed lines
    c.line((ax0 + ax1) / 2.0, ay1 + 10, (ax0 + ax1) / 2.0, ay0, stroke=GRAY, sw=1, op=0.25, dash="5 5")
    c.line(ax0, (ay0 + ay1) / 2.0, ax1 - 10, (ay0 + ay1) / 2.0, stroke=GRAY, sw=1, op=0.25, dash="5 5")

    c.text((ax0 + ax1) / 2.0, ay0 + 48, "输出空间的开放程度", size=16.5, fill=NAVY, weight=650, anchor="middle")
    c.text(ax0 + 6, ay0 + 26, "固定", size=14, fill=GRAY, weight=600, anchor="start")
    c.text(ax1 - 6, ay0 + 26, "开放", size=14, fill=GRAY, weight=600, anchor="end")
    c.add(f'<text transform="translate(56 {(ay0 + ay1) / 2.0:.1f}) rotate(-90)" text-anchor="middle" font-size="16.5" font-weight="650" fill="{NAVY}">任务适用范围与通用性</text>')
    c.text(ax0 - 14, ay1 + 14, "高", size=14, fill=GRAY, weight=600, anchor="end")
    c.text(ax0 - 14, ay0 - 4, "低", size=14, fill=GRAY, weight=600, anchor="end")

    blobs = [
        (240, 404, 92, 34, "规则引擎", "", "light"),
        (332, 326, 112, 38, "传统 ML", "结构化特征预测", "light"),
        (444, 240, 146, 42, "BERT / 零样本", "分类模型", "navy-tint"),
        (606, 174, 150, 48, "JEV / GEV", "受约束的语义决策", "orange-tint"),
        (866, 152, 86, 40, "LLM", "开放推理与生成", "dark"),
    ]
    for bx, by, rx, ry, t, d, theme in blobs:
        if theme == "dark":
            c.add(f'<ellipse cx="{bx}" cy="{by}" rx="{rx}" ry="{ry}" fill="{NAVY}" stroke="{NAVY}" stroke-width="1.8"/>')
            tc, sc = PAPER, PAPER
        elif theme == "orange-tint":
            c.add(f'<ellipse cx="{bx}" cy="{by}" rx="{rx}" ry="{ry}" fill="{ORANGE}" fill-opacity="0.14" stroke="{ORANGE}" stroke-width="2.4"/>')
            tc, sc = ORANGE, NAVY
        elif theme == "navy-tint":
            c.add(f'<ellipse cx="{bx}" cy="{by}" rx="{rx}" ry="{ry}" fill="{NAVY}" fill-opacity="0.08" stroke="{NAVY}" stroke-width="1.5"/>')
            tc, sc = NAVY, GRAY
        else:
            c.add(f'<ellipse cx="{bx}" cy="{by}" rx="{rx}" ry="{ry}" fill="{PAPER}" stroke="{GRAY}" stroke-width="1.5"/>')
            tc, sc = NAVY, GRAY
        c.text(bx, by + (6 if not d else -4), t, size=18, fill=tc, weight=700, anchor="middle")
        if d:
            c.text(bx, by + 18, d, size=13.5, fill=sc, weight=500, anchor="middle", op=0.92 if theme == "dark" else 1)
    c.save(str(SVG_DIR), "1-11.svg")

    # 1-12: params (log horizontal bar)
    draw_hbar(
        "1-12.svg", "1–12", "不同模型的代表性参数规模", "对数尺度对比图",
        "决策模型不一定是小模型；总参数量与激活参数量需区分，且不能直接换算为推理速度。",
        [
            ("BERT Base", 0.11, "gray"),
            ("BERT Large", 0.34, "gray"),
            ("JEV-9B", 9, "orange"),
            ("GEV-26B (MoE)", 26, "orange"),
            ("JEV-27B", 27, "orange"),
            ("JEV-35B", 35, "orange"),
            ("Qwen-72B 示例", 72, "navy"),
        ],
        suffix="B",
        log=True,
    )

    # 1-13: fig10
    draw_flow(
        "1-13.svg", "1–13", "快速决策与深度思考的协同架构", "双系统架构图",
        "由 System 1 承接高频常规判断，结合业务策略将复杂任务升级至 System 2、高风险任务拦截审核。",
        [
            [("用户请求 / 业务事件", "", "light")],
            [("System 1 · 快速决策", "候选判断、复杂度识别、风险初判", "orange")],
            [("业务策略分流", "结合风险等级、置信度阈值与任务类型", "navy-tint")],
            [("直接执行", "简单且可靠 · Tool / Skill", "orange-tint"),
             ("System 2 深度思考", "复杂或不确定 · LLM 推理规划", "dark"),
             ("拦截审核", "高风险或无权限 · 规则 / 人工", "dashed")],
            [("统一执行与治理层", "验证 · 权限 · 状态 · 日志 · 反馈", "navy-tint")],
        ],
    )

    # 1-14: fig11 (RL interaction loop)
    c = Canvas(
        "1–14", "强化学习的基本交互机制", "闭环交互图",
        "强化学习通过环境交互与长期奖励信号优化策略，而 JEV 侧重单次语义判断接口。",
        width=1040, height=450, brand=BRAND,
    )
    c.box(310, 114, 420, 88, "Agent 智能体", "Policy（策略网络） πθ(a | s)", theme="orange", rx=8, title_size=20, sub_size=15)
    c.box(310, 274, 420, 88, "Environment 环境", "业务系统或物理环境", theme="dark", rx=8, title_size=20, sub_size=15)
    # Right loop: Action a
    c.path("M730 158 H832 V318 H734", stroke=ORANGE, sw=2.6, arrow="O")
    c.rect(760, 218, 146, 36, fill=PAPER, stroke=ORANGE, sw=1.4, rx=4)
    c.text(833, 241, "动作 Action a", size=15.5, fill=ORANGE, weight=700, anchor="middle")
    # Left loop: State s & Reward r
    c.path("M310 318 H208 V158 H306", stroke=NAVY, sw=2.6, arrow="N")
    c.rect(118, 206, 178, 60, fill=PAPER, stroke=NAVY, sw=1.4, rx=4)
    c.text(207, 231, "状态 State s", size=15.5, fill=NAVY, weight=700, anchor="middle")
    c.text(207, 254, "奖励 Reward r", size=15.5, fill=GRAY, weight=650, anchor="middle")
    c.save(str(SVG_DIR), "1-14.svg")

    # 1-15: fig12
    draw_flow(
        "1-15.svg", "1–15", "重排序模型与决策模型", "结构对比图",
        "Reranker 专注文档相关性排序，决策模型则可扩展至检索必要性、证据充分性与拒答判断。",
        [
            [("Reranker（重排序模型）", "输入：Query + 候选文档", "light"),
             ("Decision Model（决策模型）", "输入：状态 + 问题 + 候选动作", "orange-tint")],
            [("文档相关性评价", "计算查询与文档匹配分", "dark"),
             ("语义决策评价", "按运行时标准评估各候选动作", "orange")],
            [("输出相关性排序", "文档 A：0.94 · 文档 B：0.76 · 文档 C：0.32", "navy-tint"),
             ("输出候选动作判断", "直接回答：72% · 继续检索：23% · 拒绝回答：5%", "orange-tint")],
        ],
    )

    # 1-16: fig13
    draw_flow(
        "1-16.svg", "1–16", "世界模型与决策模型的协同关系", "协同架构图",
        "世界模型回答「这样做会发生什么」，决策模型回答「给定目标与约束应如何选择」。",
        [
            [("当前环境状态 sₜ", "", "light")],
            [("World Model（世界模型）", "理解环境规律并预测动作后果 P(sₜ₊₁ | sₜ, aₜ)", "dark")],
            [("动作 A", "预测后果 A", "light"),
             ("动作 B", "预测后果 B", "light"),
             ("动作 C", "预测后果 C", "light")],
            [("Decision Model（决策模型）", "结合业务目标与约束评价候选动作 P(aₜ | sₜ, q, A)", "orange")],
            [("安全校验与动作执行", "确定性权限校验与动作落地", "navy-tint")],
        ],
    )

    # 1-17: fig14
    draw_flow(
        "1-17.svg", "1–17", "决策相关技术能力地图", "技术能力地图",
        "相邻技术并非互相替代，而是围绕目标判断、推理生成与执行治理构成互补协同网络。",
        [
            [("World Model", "理解状态与预测未来", "light"),
             ("Reward Model", "评价行为或结果质量", "light"),
             ("Reranker", "候选对象相关性排序", "light"),
             ("Rule Engine", "确定性条件与约束", "light")],
            [("Decision Model（类型化决策模型）", "基于目标与上下文评价候选选项并输出概率分布", "orange")],
            [("LLM（大语言模型）", "复杂推理与开放式内容生成", "dark"),
             ("Agent Harness", "统一执行、权限、状态与审计治理", "dark")],
        ],
    )

    # 1-18: bert
    draw_flow(
        "1-18.svg", "1–18", "BERT 分类架构", "模型架构图",
        "传统微调 BERT 在固定类别上精准高效，但新增业务动作或更改判断标准时往往需重新训练。",
        [
            [("客户对话文本", "「我觉得课程价格有点贵，下周再联系我吧。」", "light")],
            [("BERT Encoder（编码器）", "自动提取文本语义特征表示", "navy-tint")],
            [("Classification Head（固定分类头）", "训练阶段预定义五种业务类别", "dark")],
            [("预测类别：创建跟进任务", "输出固定类别概率", "orange-tint")],
        ],
    )

    # 1-19: sales_probs
    draw_hbar(
        "1-19.svg", "1–19", "JEV 候选动作概率模拟", "概率分布图",
        "推荐动作：创建跟进任务（86%）；执行前仍需通过业务规则核验联系授权与跟进权限。",
        [
            ("继续介绍价值", 7, "gray"),
            ("提供优惠方案", 1, "gray"),
            ("创建跟进任务", 86, "orange"),
            ("转接人工销售", 4, "gray"),
            ("停止后续联系", 2, "gray"),
        ],
    )

    # 1-20: fig15
    draw_flow(
        "1-20.svg", "1–20", "智能销售 Agent 的混合决策架构", "混合系统架构图",
        "不是用 JEV 替代一切，而是让规则、传统 ML、JEV、LLM 与 Harness 各司其职形成数据闭环。",
        [
            [("客户语音 / 在线会话", "", "light")],
            [("ASR（自动语音识别）与上下文构建", "当前表达 · CRM 客户数据 · 历史沟通记录", "navy-tint")],
            [("确定性规则层", "联系授权、黑名单、退订状态、优惠权限", "light")],
            [("传统机器学习", "客户成交概率预测 · 历史客户价值评估", "navy-tint"),
             ("JEV 决策模型", "客户实时意图判断 · 候选业务动作选择", "orange")],
            [("策略融合与风险校验", "综合模型置信度、规则边界与风险等级", "navy-tint")],
            [("模板回复", "简单高频问题", "light"),
             ("LLM 回复", "复杂沟通生成", "dark"),
             ("人工接管", "高风险与特殊情况", "dashed")],
            [("Harness 统一执行层", "CRM 更新 · 跟进任务 · 工具调用 · 权限与日志", "dark")],
            [("业务结果与数据闭环", "真实 QA · Bad Case（失败案例）· 转化结果 · 模型评测", "orange-tint")],
        ],
        row_gap=26,
    )

    # 1-21: fig16 (2x4 domain grid with priority badges)
    c = Canvas(
        "1–21", "类型化决策模型的潜在应用领域", "行业应用矩阵",
        "优先级反映本系列研究推进顺序，优先从高频、动态类别、强语义判断的 Agent 与客服场景切入。",
        width=1060, height=630, brand=BRAND,
    )
    domains = [
        ("AI Agent", "意图识别、工具选择、任务路由、结果验证", "优先研究", "orange-tint"),
        ("智能客服", "客户分类、售后分流、转人工判断", "优先研究", "orange-tint"),
        ("智能营销", "客户意向、跟进策略、话术路径", "优先研究", "orange-tint"),
        ("AI Coding", "上下文筛选、工具路由、操作风险判断", "优先研究", "orange-tint"),
        ("电子商务", "商品分类、评价质检、售后流程", "重点探索", "navy-tint"),
        ("内容与安全治理", "内容审核、异常识别、输出验证", "重点探索", "navy-tint"),
        ("工业制造", "告警分级、异常辅助判断、任务调度", "审慎验证", "light"),
        ("具身智能", "视觉判断、候选动作选择、任务规划辅助", "审慎验证", "light"),
    ]
    cw, ch = 468, 96
    for i, (t, d, prio, theme) in enumerate(domains):
        col = i % 2
        row = i // 2
        x = 46 + col * (cw + 32)
        y = 112 + row * (ch + 20)
        c.box(x, y, cw, ch, t, d, theme=theme, rx=6, title_size=18, sub_size=14, badge=prio)
    c.save(str(SVG_DIR), "1-21.svg")

    # 1-22: benchmark
    draw_hbar(
        "1-22.svg", "1–22", "部分模型公开决策评测准确率", "公开基准对比图",
        "专用决策模型并非在所有任务上都优于基础 LLM，大参数也不必然优于小参数，须实测选型。",
        [
            ("FastBrain-9B", 75.25, "navy"),
            ("d3-mini 4B", 74.3, "navy"),
            ("TypeSafe Jev 1.13", 72.7, "orange"),
            ("JEV-35B", 70.0, "orange"),
            ("JEV-27B-VL", 68.8, "orange"),
            ("Qwen3.8-27B", 66.1, "gray"),
            ("GEV-26B-Decide", 52.2, "orange"),
            ("JEV-27B", 49.5, "orange"),
        ],
    )

    # 1-23: fig17 (decision tree path)
    c = Canvas(
        "1–23", "企业 AI 决策技术选型路径", "技术选型路径图",
        "从业务目标与约束出发逐级初筛，全链路必须叠加规则、权限、风险及成本校验。",
        width=1040, height=740, brand=BRAND,
    )
    c.box(46, 102, 948, 56, "明确业务目标、输入数据类型、输出形式与安全约束", theme="dark", rx=6, title_size=18)
    c.line(316, 158, 316, 186, stroke=NAVY, sw=2, arrow="N")

    steps = [
        ("是否存在确定性规则？", "规则引擎", "light"),
        ("是否为结构化数值预测？", "传统 ML（如 XGBoost）", "light"),
        ("是否为稳定的固定分类？", "小型分类模型（如 BERT）", "navy-tint"),
        ("是否为动态候选语义判断？", "JEV / GEV / 零样本", "orange"),
        ("是否需要开放式生成推理？", "LLM（大语言模型）", "dark"),
    ]
    for i, (q, ans, theme) in enumerate(steps):
        y = 190 + i * 78
        c.box(46, y, 540, 52, q, theme="orange-tint" if i == 3 else "light", rx=6, title_size=16.5)
        c.line(586, y + 26, 650, y + 26, stroke=ORANGE if i == 3 else NAVY, sw=2, arrow="O" if i == 3 else "N")
        c.text(618, y + 17, "是", size=14, fill=ORANGE if i == 3 else NAVY, weight=700, anchor="middle")
        c.box(656, y, 338, 52, ans, theme=theme, rx=6, title_size=16.5)
        lbl = "否" if i < 4 else "其他"
        c.line(316, y + 52, 316, y + 74, stroke=GRAY, sw=1.8, arrow="N")
        c.text(332, y + 68, lbl, size=13.5, fill=GRAY, weight=600, anchor="start")

    c.box(46, 582, 948, 60, "考虑专用算法、工具或混合架构", "最终通过真实业务数据集实验确定技术路线 · 全链路增加规则、权限、风险及成本校验", theme="navy-tint", rx=6, title_size=17, sub_size=14)
    c.save(str(SVG_DIR), "1-23.svg")

    print(f"Generated 23 brand-compliant SVGs in {SVG_DIR}")


if __name__ == "__main__":
    build_all()
