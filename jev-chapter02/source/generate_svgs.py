#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all 28 brand-compliant SVGs for JEV Chapter 02 using fengliu-knowledge-viz svg_core."""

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


def theme_map(old):
    return {"teal": "orange", "navy": "dark", "pale": "light", "orange": "orange-tint"}.get(old, old)


def draw_flow(fn, code, title, tag, takeaway, items, width=1040):
    rh, gap = 64, 24
    top_pad, bot_pad = 104, 82
    h = top_pad + len(items) * rh + (len(items) - 1) * gap + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=h, brand=BRAND)
    bx, bw = 150, width - 300
    for i, (t, d, th) in enumerate(items):
        y = top_pad + i * (rh + gap)
        theme = theme_map(th)
        c.box(bx, y, bw, rh, t, d if d else None, theme=theme, rx=6, title_size=17, sub_size=14)
        if i < len(items) - 1:
            stroke = ORANGE if theme in ("orange", "orange-tint") else NAVY
            c.line(width / 2, y + rh, width / 2, y + rh + gap - 3, stroke=stroke, sw=2, arrow="O" if stroke == ORANGE else "N")
    c.save(str(SVG_DIR), fn)


def draw_columns(fn, code, title, tag, takeaway, heads, cols, width=1040):
    n = len(cols)
    mx, cgap = 46, 26
    cw = (width - 2 * mx - (n - 1) * cgap) / n
    max_rows = max(len(col) for col in cols)
    rh, rgap = 66, 24
    top_pad, bot_pad = 142, 82
    h = top_pad + max_rows * rh + (max_rows - 1) * rgap + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=int(h), brand=BRAND)
    for i, (head, items) in enumerate(zip(heads, cols)):
        x = mx + i * (cw + cgap)
        cx = x + cw / 2
        is_hl = (i == n - 1)
        c.rect(x, 96, cw, 34, fill=ORANGE if is_hl else NAVY, fo=0.10 if is_hl else 0.07, stroke=ORANGE if is_hl else NAVY, sw=1.2, rx=4)
        c.text(cx, 118, head, size=16.5, fill=ORANGE if is_hl else NAVY, weight=700, anchor="middle")
        for j, (t, d, th) in enumerate(items):
            y = top_pad + j * (rh + rgap)
            theme = theme_map(th)
            c.box(x, y, cw, rh, t, d if d else None, theme=theme, rx=6, title_size=16.5, sub_size=13.5)
            if j < len(items) - 1:
                stroke = ORANGE if theme == "orange" else NAVY
                c.line(cx, y + rh, cx, y + rh + rgap - 3, stroke=stroke, sw=2, arrow="O" if stroke == ORANGE else "N")
    c.save(str(SVG_DIR), fn)


def draw_grid(fn, code, title, tag, takeaway, items, width=1040):
    rows = math.ceil(len(items) / 2)
    mx, cgap, rgap = 46, 28, 22
    cw = (width - 2 * mx - cgap) / 2
    rh = 84
    top_pad, bot_pad = 108, 82
    h = top_pad + rows * rh + (rows - 1) * rgap + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=int(h), brand=BRAND)
    for i, (t, d, th) in enumerate(items):
        col, row = i % 2, i // 2
        x = mx + col * (cw + cgap)
        y = top_pad + row * (rh + rgap)
        c.box(x, y, cw, rh, t, d, theme=theme_map(th), rx=6, title_size=18, sub_size=14.5)
    c.save(str(SVG_DIR), fn)


def draw_branch(fn, code, title, tag, takeaway, top, mid, branches, bottom=None, width=1040):
    n = len(branches)
    mx, cgap = 46, 22
    bw = (width - 2 * mx - (n - 1) * cgap) / n
    h = 540 if bottom else 450
    c = Canvas(code, title, tag, takeaway, width=width, height=h, brand=BRAND)
    cx_mid = width / 2
    c.box(cx_mid - 260, 102, 520, 62, top[0], top[1] if top[1] else None, theme=theme_map(top[2]), rx=6, title_size=17, sub_size=14)
    c.line(cx_mid, 164, cx_mid, 190, stroke=NAVY, sw=2, arrow="N")
    c.box(cx_mid - 260, 194, 520, 64, mid[0], mid[1] if mid[1] else None, theme=theme_map(mid[2]), rx=6, title_size=17, sub_size=14)
    for i, (t, d, th) in enumerate(branches):
        x = mx + i * (bw + cgap)
        bcx = x + bw / 2
        theme = theme_map(th)
        stroke = ORANGE if theme in ("orange", "orange-tint") else NAVY
        c.path(f"M{cx_mid:.1f} 258 V276 H{bcx:.1f} V296", stroke=stroke, sw=2, arrow="O" if stroke == ORANGE else "N")
        c.box(x, 300, bw, 74, t, d if d else None, theme=theme, rx=6, title_size=16.5, sub_size=13.5)
        if bottom:
            c.path(f"M{bcx:.1f} 374 V394 H{cx_mid:.1f} V412", stroke=stroke, sw=2, arrow="O" if stroke == ORANGE else "N")
    if bottom:
        c.box(cx_mid - 310, 416, 620, 62, bottom[0], bottom[1] if bottom[1] else None, theme=theme_map(bottom[2]), rx=6, title_size=17, sub_size=14)
    c.save(str(SVG_DIR), fn)


def mini_bars(c, vals, labels, x, y, w, h, hl=None, maxval=1.0):
    step = w / len(vals)
    c.line(x, y + h, x + w, y + h, stroke=NAVY, sw=1.4)
    for i, v in enumerate(vals):
        bh = max(3, (v / maxval) * h)
        bx = x + i * step + step * 0.2
        bw = step * 0.6
        is_hl = (i == hl)
        c.rect(bx, y + h - bh, bw, bh, fill=ORANGE if is_hl else NAVY, fo=1.0 if is_hl else 0.72, stroke="none", rx=3)
        c.text(x + (i + 0.5) * step, y + h - bh - 7, f"{v*100:.0f}%", size=13, fill=ORANGE if is_hl else NAVY, weight=700, anchor="middle")
        c.text(x + (i + 0.5) * step, y + h + 20, labels[i], size=13.5, fill=GRAY, weight=600, anchor="middle")


def build_all():
    SVG_DIR.mkdir(parents=True, exist_ok=True)

    # 2-01
    draw_columns(
        "2-01.svg", "2–01", "生成式模型与类型化决策模型", "架构对比图",
        "两者共享预训练 Transformer 主干，区别集中于输入协议、输出头、训练目标与推理路径。",
        ["生成式 LLM", "JEV 类决策模型"],
        [
            [("Prompt", "提示词", "pale"), ("Tokenizer", "分词器", "pale"), ("Transformer", "共享预训练技术底座", "navy"),
             ("LM Head", "语言模型输出头", "navy"), ("逐 Token 生成", "文本 / JSON / 代码", "pale")],
            [("State + Questions", "状态与决策问题", "pale"), ("Decision Template", "决策任务序列化", "pale"), ("Transformer", "共享预训练技术底座", "navy"),
             ("Decision Head", "专用决策输出头", "teal"), ("候选项概率", "Choice / Score / Noul", "orange")],
        ],
    )

    # 2-02: hidden state matrix
    c = Canvas("2–02", "自然语言如何变成隐藏状态矩阵", "表示计算图", "输入词元经嵌入层与 Transformer 主干变换后，输出 L × d 上下文化隐藏状态矩阵 H。", width=1040, height=500, brand=BRAND)
    words = ["课程", "价格", "有点贵", "下周", "联系"]
    ops = [0.22, 0.52, 0.85, 0.35]
    for i, w_txt in enumerate(words):
        x = 64 + i * 188
        c.box(x, 104, 152, 46, w_txt, theme="dark", rx=5, title_size=17)
        c.line(x + 76, 150, x + 76, 172, stroke=NAVY, sw=1.8, arrow="N")
        for j in range(8):
            idx = (i + j * 3) % 4
            c.rect(x + 12 + j * 16, 176, 13, 30, fill=ORANGE if idx == 2 else NAVY, fo=1.0 if idx == 2 else ops[idx], stroke="none", rx=2)
        c.line(x + 76, 208, x + 76, 236, stroke=NAVY, sw=1.8, arrow="N")
    c.box(64, 240, 904, 62, "Transformer 主干网络", "Attention（自注意力机制） + FFN（前馈神经网络）", theme="dark", rx=6, title_size=18, sub_size=14.5)
    for i in range(5):
        x = 64 + i * 188
        c.line(x + 76, 302, x + 76, 330, stroke=ORANGE, sw=1.8, arrow="O")
        for j in range(8):
            idx = (i * 3 + j) % 4
            c.rect(x + 12 + j * 16, 334, 13, 30, fill=ORANGE if idx == 2 else NAVY, fo=1.0 if idx == 2 else ops[idx], stroke="none", rx=2)
        c.text(x + 76, 388, f"h{i+1}", size=15.5, fill=NAVY, weight=700, anchor="middle")
    c.text(520, 418, "H：上下文化隐藏状态矩阵（L × d）· 词元与维度为教学简化示意", size=15, fill=ORANGE, weight=700, anchor="middle")
    c.save(str(SVG_DIR), "2-02.svg")

    # 2-03: semantic attention links
    c = Canvas("2–03", "客户表达与候选动作之间的语义关联", "语义关联图", "自注意力机制在上下文词元与候选动作描述之间建立强弱不一的语义对齐（线宽为概念示意）。", width=1040, height=450, brand=BRAND)
    lefts = ["「价格有点贵」", "「再考虑一下」", "「下周联系」"]
    rights = ["提供优惠", "继续介绍", "创建跟进任务"]
    for i, t in enumerate(lefts):
        c.box(64, 114 + i * 92, 260, 62, t, theme="dark", rx=6, title_size=17)
    for i, t in enumerate(rights):
        c.box(716, 114 + i * 92, 260, 62, t, theme="orange" if i == 2 else "light", rx=6, title_size=17)
    for i, j, w in [(0, 0, 4.5), (0, 1, 2), (1, 1, 3.8), (1, 2, 3), (2, 0, 1.2), (2, 1, 1.2), (2, 2, 6.5)]:
        y1 = 145 + i * 92
        y2 = 145 + j * 92
        col = ORANGE if w >= 5 else GRAY
        op = 0.95 if w >= 5 else (0.55 if w >= 3 else 0.28)
        c.path(f"M324 {y1} C500 {y1}, 540 {y2}, 716 {y2}", stroke=col, sw=w, op=op)
    c.save(str(SVG_DIR), "2-03.svg")

    # 2-04: mark reading positions
    c = Canvas("2–04", "决策问题与隐藏状态读取位置", "读取位置架构图", "支持联合序列的实现可在同一上下文后读取多个 MARK 位置的隐藏状态并送入共享决策头。", width=1040, height=500, brand=BRAND)
    c.box(46, 102, 948, 56, "共享 State（上下文）", "客户对话与业务状态一次编码", theme="dark", rx=6, title_size=17, sub_size=14)
    for i, t in enumerate(["Q1 · Noul", "Q2 · Score", "Q3 · Choice"]):
        x = 46 + i * 324
        c.box(x, 184, 212, 56, t, theme="light", rx=6, title_size=16.5)
        c.box(x + 222, 184, 78, 56, f"h{i+1}", "MARK", theme="orange", rx=6, title_size=16, sub_size=11.5)
        c.path(f"M{x + 261} 240 V268 H520 V290", stroke=ORANGE, sw=2, arrow="O")
    c.box(220, 294, 600, 56, "共享 Decision Head", "读取各 MARK 指定位置的隐藏状态进行评分", theme="orange", rx=6, title_size=17, sub_size=14)
    for i, t in enumerate(["真假概率（Noul）", "等级概率（Score）", "动作概率（Choice）"]):
        x = 46 + i * 324
        cx = x + 150
        c.path(f"M520 350 V372 H{cx} V390", stroke=NAVY, sw=2, arrow="N")
        c.box(x, 394, 300, 44, t, theme="navy-tint", rx=5, title_size=15.5)
    c.save(str(SVG_DIR), "2-04.svg")

    # 2-05
    draw_flow("2-05.svg", "2–05", "决策请求的完整转换链路", "协议转换流程图",
              "业务 JSON 经 Schema 校验、Template 序列化与 Tokenizer 编码后进入模型，再由 Parser 还原字段与概率。",
              [("业务层 JSON", "State + Questions", "navy"),
               ("Decision Schema", "验证类型、候选项与评分标准", "pale"),
               ("Decision Template", "将结构化任务序列化", "pale"),
               ("Tokenizer", "Token IDs、Mask、读取位置", "pale"),
               ("模型计算", "隐藏状态 + 决策头", "teal"),
               ("Answer Parser", "恢复业务字段、选项与概率", "orange")])

    # 2-06: head matrix scale comparison
    c = Canvas("2–06", "语言模型输出头与决策头的参数结构", "参数规模对比图", "输出头矩阵参数相差超 6000 倍，但仅代表输出头差异，不能直接等同于整模型推理加速比。", width=1040, height=490, brand=BRAND)
    c.box(260, 100, 520, 48, "Hidden State · 4096 维", theme="navy-tint", rx=6, title_size=17)
    c.path("M520 148 V168 H282 V188", stroke=NAVY, sw=2, arrow="N")
    c.path("M520 148 V168 H758 V188", stroke=ORANGE, sw=2, arrow="O")
    for i, (t, dim, num_s, col) in enumerate([("LM Head（语言模型头）", "150,000 × 4096", "约 6.14 亿参数", NAVY), ("Decision Head（专用决策头）", "24 × 4096 + 24", "约 9.83 万参数", ORANGE)]):
        x = 64 + i * 476
        c.rect(x, 192, 436, 132, fill=col, fo=0.06, stroke=col, sw=1.5, rx=6)
        cnt = 120 if i == 0 else 24
        for j in range(cnt):
            rx = x + 18 + (j % 20) * 20
            ry = 206 + (j // 20) * 18 + (36 if i else 0)
            c.rect(rx, ry, 15, 12, fill=col, fo=0.88 if i else 0.78, stroke="none", rx=2)
        c.text(x + 218, 354, t, size=18, fill=col, weight=700, anchor="middle")
        c.text(x + 218, 380, dim, size=15, fill=GRAY, weight=600, anchor="middle")
        c.text(x + 218, 408, num_s, size=19, fill=col, weight=700, anchor="middle")
    c.save(str(SVG_DIR), "2-06.svg")

    # 2-07: hidden -> logits -> softmax
    c = Canvas("2–07", "隐藏状态到候选动作概率的计算", "矩阵计算示意图", "三维教学示例：隐藏状态经线性投影得 Logits，再经 Softmax 归一化为候选动作概率分布。", width=1040, height=440, brand=BRAND)
    for i, v in enumerate([0.8, 0.6, 0.9]):
        c.box(64, 114 + i * 82, 148, 52, str(v), theme="dark", rx=6, title_size=18)
    logits = [0.35, 1.52, -0.05]
    for i, v in enumerate(logits):
        c.box(442, 114 + i * 82, 148, 52, str(v), theme="orange" if i == 1 else "light", rx=6, title_size=18)
    for i in range(3):
        for j in range(3):
            c.line(212, 140 + i * 82, 442, 140 + j * 82, stroke=ORANGE if j == 1 else GRAY, sw=1.4 if j == 1 else 1.1, op=0.65 if j == 1 else 0.35)
    ps = [math.exp(x) / sum(math.exp(y) for y in logits) for x in logits]
    for i, p in enumerate(ps):
        cy = 140 + i * 82
        c.line(590, cy, 672, cy, stroke=ORANGE if i == 1 else NAVY, sw=2, arrow="O" if i == 1 else "N")
        c.rect(684, cy - 12, 230, 24, fill=NAVY, fo=0.07, stroke="none", rx=4)
        c.rect(684, cy - 12, 230 * p, 24, fill=ORANGE if i == 1 else NAVY, stroke="none", rx=4)
        c.text(978, cy + 6, f"{p:.1%}", size=16, fill=ORANGE if i == 1 else NAVY, weight=700, anchor="end")
    for x, lbl in [(138, "Hidden State（隐藏状态）"), (516, "Logits（线性评分）"), (810, "Softmax（归一化概率）")]:
        c.text(x, 366, lbl, size=15, fill=GRAY, weight=650, anchor="middle")
    c.save(str(SVG_DIR), "2-07.svg")

    # 2-08: 24 slots
    c = Canvas("2–08", "24 个决策槽位的分区结构", "槽位分区图", "同一 24 槽位决策头按任务类型划分区间，仅对当前任务的有效槽位（Active Slots）做归一化。", width=1040, height=400, brand=BRAND)
    for row, (label, n, off, col, fo) in enumerate([("Noul（2 槽）", 2, 0, NAVY, 1.0), ("Score（6 槽）", 6, 2, GRAY, 0.85), ("Choice（16 槽）", 16, 8, ORANGE, 1.0)]):
        y = 114 + row * 74
        c.text(46, y + 29, label, size=16.5, fill=NAVY, weight=700, anchor="start")
        for j in range(n):
            bx = 216 + j * 48
            c.rect(bx, y, 42, 42, fill=col, fo=fo, stroke="none", rx=5)
            c.text(bx + 21, y + 27, str(off + j), size=14.5, fill=PAPER, weight=700, anchor="middle")
    c.save(str(SVG_DIR), "2-08.svg")

    # 2-09: static vs dynamic slots
    c = Canvas("2–09", "固定类别与动态候选槽位", "机制对比图", "动态槽位不绑定永久业务标签，同一 A / B / C 槽位在不同请求中可映射为完全不同的业务含义。", width=1040, height=460, brand=BRAND)
    rows_209 = [
        ("固定分类器（训练时写死语义）", ["0 · 销售", "1 · 财务", "2 · 技术"], "dark"),
        ("请求一：部门路由（运行时定义）", ["A · 销售", "B · 财务", "C · 技术"], "orange-tint"),
        ("请求二：工具选择（运行时重定义）", ["A · 创建订单", "B · 查询库存", "C · 申请退款"], "orange"),
    ]
    for r, (lbl, vals, theme) in enumerate(rows_209):
        y = 104 + r * 98
        c.text(46, y + 16, lbl, size=15, fill=ORANGE if "请求二" in lbl else NAVY, weight=700, anchor="start")
        for j, t in enumerate(vals):
            c.box(46 + j * 324, y + 26, 300, 50, t, theme=theme, rx=6, title_size=16.5)
    c.save(str(SVG_DIR), "2-09.svg")

    # 2-10: inference timeline
    c = Canvas("2–10", "LLM 与 JEV 推理时间轴", "计算路径时间轴", "直接决策减少逐 Token 串行解码阶段，但主干前向计算（Backbone / Prefill）开销仍然存在。", width=1040, height=400, brand=BRAND)
    c.text(46, 120, "生成式 LLM（Prefill + 逐词元串行解码）", size=16.5, fill=NAVY, weight=700, anchor="start")
    c.box(46, 134, 240, 54, "Prefill", theme="dark", rx=5, title_size=17)
    for i in range(8):
        c.box(298 + i * 87, 134, 78, 54, f"T{i+1}", theme="light", rx=5, title_size=15)
    c.text(46, 236, "直接决策 JEV（前向计算 + 决策头一次输出）", size=16.5, fill=ORANGE, weight=700, anchor="start")
    c.box(46, 250, 240, 54, "Backbone", theme="dark", rx=5, title_size=17)
    c.box(298, 250, 150, 54, "Decision Head", theme="orange", rx=5, title_size=16)
    c.line(448, 277, 514, 277, stroke=ORANGE, sw=2.4, arrow="O")
    c.box(522, 250, 240, 54, "直接输出概率分布", theme="orange-tint", rx=5, title_size=16)
    c.save(str(SVG_DIR), "2-10.svg")

    # 2-11
    draw_columns("2-11.svg", "2–11", "三种决策推理实现路径", "工程实现对比",
                 "不同实现可复用通用推理框架，但需核验自定义 Decision Head 与 LoRA 切换的兼容性。",
                 ["原生决策推理", "通用 LLM 推理", "双模式适配"],
                 [[("Backbone", "", "navy"), ("Decision Head", "", "teal"), ("概率分布", "", "pale")],
                  [("Backbone", "", "navy"), ("受限 LM Head", "", "navy"), ("Logprobs", "", "pale")],
                  [("共享 Backbone", "", "navy"), ("LoRA / Head", "", "teal"), ("决策或生成", "", "orange")]])

    # 2-12
    draw_columns("2-12.svg", "2–12", "多问题决策的三种计算策略", "计算策略对比",
                 "单次 API 请求多问题 ≠ 单批次并行 ≠ 单次联合前向传播；联合序列还需防范问题间干扰。",
                 ["A · 串行（多次前向）", "B · 批量（Batch 并行）", "C · 联合（共享序列）"],
                 [[("State + Q1", "Forward 1", "pale"), ("State + Q2", "Forward 2", "pale"), ("State + Q3", "Forward 3", "pale")],
                  [("3 个独立序列", "State + Q1 / Q2 / Q3", "pale"), ("Batch Forward", "批次并行计算", "navy"), ("3 组结果", "分别恢复业务输出", "pale")],
                  [("1 条共享序列", "State + Q1 + Q2 + Q3", "pale"), ("Joint Forward", "单次联合前向传播", "teal"), ("多个读取位置", "Answer 1 / 2 / 3", "orange")]])

    # 2-13
    draw_flow("2-13.svg", "2–13", "类型化决策模型训练全链路", "训练流程图",
              "从预训练主干出发，依次经历统一决策数据构造、教师监督、决策头/LoRA 训练与温度校准部署。",
              [("01 · 选择预训练基础模型", "Qwen / Gemma / Transformer", "navy"),
               ("02 · 构建统一决策数据", "State · Questions · Criteria · Labels", "pale"),
               ("03 · 获取教师监督信号", "人工标签、教师概率、业务规则", "pale"),
               ("04 · 训练决策头与适配器", "Decision Head + LoRA + Loss", "teal"),
               ("05 · 校准、评测与部署", "Temperature Scaling · 泛化测试 · 服务化", "pale"),
               ("06 · 可部署的决策模型", "可验证的类型化决策接口", "orange")])

    # 2-14
    draw_grid("2-14.svg", "2–14", "通用决策数据集的组成设计", "数据结构矩阵",
              "覆盖文本分类、NLI、工具选择、业务决策、等级评分与对抗样本（建议范围，非商业配比）。",
              [("文本分类", "主题、情感、意图、语言", "pale"),
               ("自然语言推断（NLI）", "蕴含、矛盾、中立", "pale"),
               ("工具选择", "API、工具、技能、工作流", "pale"),
               ("业务决策", "客服、销售、订单、任务分流", "teal"),
               ("等级评分", "质量、意向、相关性、紧急程度", "pale"),
               ("困难与对抗样本", "歧义、否定、未知选项、干扰", "orange")])

    # 2-15: distillation
    c = Canvas("2–15", "教师模型与学生模型的知识蒸馏", "知识蒸馏架构图", "学生模型通过最小化 KL 散度拟合教师完整概率分布；但教师自身的正确性仍须独立验证。", width=1040, height=520, brand=BRAND)
    c.box(220, 100, 600, 50, "相同输入：State + Question + Options", theme="light", rx=6, title_size=17)
    for i, (t, vals, th) in enumerate([("Teacher Model（教师模型）", [0.05, 0.80, 0.10, 0.05], "dark"), ("Student Model（学生模型）", [0.20, 0.45, 0.25, 0.10], "orange")]):
        x = 64 + i * 484
        cx = x + 214
        c.path(f"M520 150 V168 H{cx} V184", stroke=ORANGE if i else NAVY, sw=2, arrow="O" if i else "N")
        c.box(x, 188, 428, 46, t, theme=th, rx=6, title_size=17)
        c.rect(x, 246, 428, 128, fill=NAVY, fo=0.04, stroke=GRAY, sw=1, so=0.3, rx=6)
        mini_bars(c, vals, list("ABCD"), x + 28, 266, 372, 78, hl=1)
        c.path(f"M{cx} 374 V392 H520 V406", stroke=ORANGE if i else NAVY, sw=2, arrow="O" if i else "N")
    c.box(220, 410, 600, 48, "KL 散度损失 → 反向传播更新学生参数", theme="orange", rx=6, title_size=17)
    c.save(str(SVG_DIR), "2-15.svg")

    # 2-16
    draw_branch("2-16.svg", "2–16", "冻结主干网络与 LoRA 增量训练", "参数微调结构图",
                "冻结原始大矩阵 W₀，仅训练低秩分解增量 A / B 与决策头，大幅降低显存与过拟合风险。",
                ("输入向量 x", "", "pale"),
                ("线性层的两条并行计算路径", "", "navy-tint"),
                [("W₀ x", "原始预训练权重冻结", "navy"), ("(α / r) B A x", "A 降维 / B 升维（可训练增量）", "teal")],
                ("相加得到最终输出", "h = W₀ x + (α / r) B A x", "orange"))

    # 2-17: cross entropy curve
    c = Canvas("2–17", "正确类别概率与交叉熵损失的关系", "损失曲线图", "L = −log(p)：正确类别预测概率越低，惩罚呈指数级陡增；p = 0.90 时损失仅 0.105。", width=1040, height=540, brand=BRAND)
    x0, y0, w, h = 118, 118, 840, 310
    for v in range(5):
        gy = y0 + h - v * h / 4.0
        c.line(x0, gy, x0 + w, gy, stroke=GRAY, sw=1, op=0.22)
        c.text(x0 - 14, gy + 5, str(v), size=14, fill=GRAY, anchor="end")
    c.path(f"M{x0} {y0} V{y0 + h} H{x0 + w}", stroke=NAVY, sw=2)
    pts = [(x0 + i / 100.0 * w, y0 + h - min(4.0, -math.log(i / 100.0)) * h / 4.0) for i in range(2, 101)]
    c.path("M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts), stroke=NAVY, sw=3.2)
    for p, dy in [(0.45, -16), (0.90, -24)]:
        px = x0 + p * w
        py = y0 + h + math.log(p) * h / 4.0
        c.circle(px, py, 6.5, fill=ORANGE, stroke=PAPER, sw=1.8)
        c.text(px + 12 if p < 0.6 else px - 10, py + dy, f"p = {p:.2f}  ·  L = {-math.log(p):.3f}", size=14.5, fill=ORANGE, weight=700, anchor="start" if p < 0.6 else "end")
    for p in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        c.text(x0 + p * w, y0 + h + 24, f"{p:.1f}", size=14, fill=GRAY, anchor="middle")
    c.text(x0 + w / 2, y0 + h + 52, "正确类别的预测概率 p", size=16, fill=NAVY, weight=650, anchor="middle")
    c.add(f'<text transform="translate(56 {y0 + h / 2:.1f}) rotate(-90)" text-anchor="middle" font-size="16" font-weight="650" fill="{NAVY}">交叉熵损失 L = −log(p)</text>')
    c.save(str(SVG_DIR), "2-17.svg")

    # 2-18: CE vs RPS
    c = Canvas("2–18", "相同分类损失，不同等级偏差", "损失指标对比图", "真实等级为 4 时两模型交叉熵相同（1.609），但 RPS 能敏感惩罚偏离真实等级更远的预测。", width=1040, height=490, brand=BRAND)
    for i, (t, vals, rps, is_bad) in enumerate([("模型 A · 预测集中在邻近等级 3", [0, 0, 0, 0.8, 0.2, 0], "0.128", False), ("模型 B · 预测偏离至最远等级 0", [0.8, 0, 0, 0, 0.2, 0], "0.512", True)]):
        x = 56 + i * 484
        c.rect(x, 102, 444, 304, fill=ORANGE if is_bad else NAVY, fo=0.05, stroke=ORANGE if is_bad else GRAY, sw=1.4, rx=6)
        c.text(x + 222, 134, t, size=17, fill=ORANGE if is_bad else NAVY, weight=700, anchor="middle")
        mini_bars(c, vals, list("012345"), x + 28, 162, 388, 165, hl=4)
        c.text(x + 222, 386, f"CE = 1.609     RPS = {rps}", size=17, fill=ORANGE if is_bad else NAVY, weight=700, anchor="middle")
    c.save(str(SVG_DIR), "2-18.svg")

    # 2-19: reliability diagram
    c = Canvas("2–19", "可靠性图与置信度校准", "校准可靠性图", "人工构造 1000 条样本（ECE = 9.7%）：橙色缺口直观显示模型在各置信区间的过度自信偏差。", width=1040, height=560, brand=BRAND)
    x0, y0, w, h = 118, 114, 830, 326
    for v in range(0, 101, 20):
        gy = y0 + h - v * h / 100.0
        c.line(x0, gy, x0 + w, gy, stroke=GRAY, sw=1, op=0.22)
        c.text(x0 - 14, gy + 5, f"{v}%", size=13.5, fill=GRAY, anchor="end")
        c.text(x0 + v * w / 100.0, y0 + h + 24, f"{v}%", size=13.5, fill=GRAY, anchor="middle")
    c.path(f"M{x0} {y0} V{y0 + h} H{x0 + w}", stroke=NAVY, sw=2)
    c.line(x0, y0 + h, x0 + w, y0, stroke=GRAY, sw=2, dash="6 5")
    for conf, acc in [(55, 50), (65, 60), (75, 66), (85, 73), (95, 84)]:
        bx = x0 + conf * w / 100.0 - 22
        c.rect(bx, y0 + h - acc * h / 100.0, 44, acc * h / 100.0, fill=NAVY, stroke="none", rx=2)
        c.rect(bx, y0 + h - conf * h / 100.0, 44, (conf - acc) * h / 100.0, fill=ORANGE, fo=0.85, stroke="none", rx=2)
    c.text(x0 + w / 2, y0 + h + 52, "平均预测置信度", size=16, fill=NAVY, weight=650, anchor="middle")
    c.add(f'<text transform="translate(56 {y0 + h / 2:.1f}) rotate(-90)" text-anchor="middle" font-size="16" font-weight="650" fill="{NAVY}">实际正确率</text>')
    # Legend
    c.rect(180, 130, 16, 16, fill=NAVY, stroke="none", rx=2)
    c.text(204, 144, "实际正确率", size=14, fill=NAVY, weight=600)
    c.rect(320, 130, 16, 16, fill=ORANGE, fo=0.85, stroke="none", rx=2)
    c.text(344, 144, "校准偏差（Gap）", size=14, fill=ORANGE, weight=600)
    c.line(490, 138, 524, 138, stroke=GRAY, sw=2, dash="5 4")
    c.text(532, 144, "理想对角线", size=14, fill=GRAY, weight=600)
    c.save(str(SVG_DIR), "2-19.svg")

    # 2-20
    draw_columns("2-20.svg", "2–20", "AutoTrust JEV-9B 双模式架构", "双模式架构图",
                 "共享 Qwen3.5-9B 主干权重，切换 LoRA 适配器与输出头即可兼顾生成与决策。",
                 ["System 2 · 生成模式", "System 1 · 决策模式"],
                 [[("Chat Template", "聊天任务", "pale"), ("Qwen3.5-9B", "共享基础权重", "navy"), ("Adapter Off", "保留原始生成能力", "pale"), ("LM Head", "逐 Token 生成", "navy")],
                  [("Decision Template", "类型化决策", "pale"), ("Qwen3.5-9B", "共享基础权重", "navy"), ("Adapter On", "决策 LoRA 适配器", "teal"), ("Decision Head", "24 槽位 + 校准", "teal")]])

    # 2-21: MoE
    c = Canvas("2–21", "MoE 混合专家网络的基本机制", "MoE 路由架构图", "Router 按 Token 动态激活少数专家（图中 8 选 2 为教学示意），但未激活专家仍占显存。", width=1040, height=510, brand=BRAND)
    c.box(300, 100, 440, 48, "Token Hidden State", theme="light", rx=6, title_size=17)
    c.line(520, 148, 520, 174, stroke=NAVY, sw=2, arrow="N")
    c.box(300, 178, 440, 54, "Router / Gate（门控路由）", "按当前 Token 选择 Top-K 激活专家", theme="dark", rx=6, title_size=17, sub_size=13.5)
    for i in range(8):
        x = 46 + i * 120
        cx = x + 53
        active = i in (1, 5)
        c.path(f"M520 232 V252 H{cx} V272", stroke=ORANGE if active else GRAY, sw=2.2 if active else 1.3, op=1.0 if active else 0.4, arrow="O" if active else "G")
        c.box(x, 276, 106, 58, f"专家 {i+1}", "激活" if active else "", theme="orange" if active else "light", rx=6, title_size=15.5, sub_size=12)
        if active:
            c.path(f"M{cx} 334 V360 H520 V380", stroke=ORANGE, sw=2.2, arrow="O")
    c.box(270, 384, 500, 52, "专家输出加权聚合", "继续后续网络层计算", theme="dark", rx=6, title_size=17, sub_size=13.5)
    c.save(str(SVG_DIR), "2-21.svg")

    # 2-22: multimodal explicit branches
    c = Canvas("2–22", "多模态决策模型的通用架构", "多模态架构图", "文本与视觉信号经融合主干后统一送入 Decision Head，输出受约束的界面状态与动作判断。", width=1040, height=540, brand=BRAND)
    c.box(64, 100, 420, 54, "文本输入", "任务描述、候选动作、约束", theme="light", rx=6, title_size=17, sub_size=13.5)
    c.box(556, 100, 420, 54, "图像输入", "网页截图、界面与环境信息", theme="light", rx=6, title_size=17, sub_size=13.5)
    c.line(274, 154, 274, 178, stroke=NAVY, sw=2, arrow="N")
    c.line(766, 154, 766, 178, stroke=NAVY, sw=2, arrow="N")
    c.box(64, 182, 420, 50, "Text Tokenizer（文本分词）", theme="navy-tint", rx=6, title_size=16)
    c.box(556, 182, 420, 50, "Vision Encoder（视觉编码器）", theme="navy-tint", rx=6, title_size=16)
    c.path("M274 232 V252 H520 V268", stroke=NAVY, sw=2, arrow="N")
    c.path("M766 232 V252 H520 V268", stroke=NAVY, sw=2, arrow="N")
    c.box(200, 272, 640, 54, "Multimodal Backbone（多模态语义融合）", theme="dark", rx=6, title_size=17)
    c.line(520, 326, 520, 350, stroke=ORANGE, sw=2, arrow="O")
    c.box(260, 354, 520, 48, "Decision Head（类型化决策输出头）", theme="orange", rx=6, title_size=17)
    for i, t in enumerate(["界面状态判断", "候选动作选择", "执行结果验证"]):
        x = 64 + i * 316
        cx = x + 140
        c.path(f"M520 402 V418 H{cx} V432", stroke=ORANGE, sw=2, arrow="O")
        c.box(x, 436, 280, 42, t, theme="orange-tint", rx=5, title_size=15.5)
    c.save(str(SVG_DIR), "2-22.svg")

    # 2-23: causal vs bidirectional attention mask
    c = Canvas("2–23", "两种注意力掩码对比", "矩阵掩码对比图", "因果掩码仅访问当前与历史位置；双向掩码可访问完整序列（深色/橙色表示可访问位置）。", width=1040, height=500, brand=BRAND)
    for k, (t, desc, col) in enumerate([("Causal Attention（因果注意力）", "仅访问当前及历史位置", NAVY), ("Bidirectional Attention（双向注意力）", "访问完整输入序列", ORANGE)]):
        ox = 110 + k * 484
        c.text(ox + 150, 120, t, size=17.5, fill=col, weight=700, anchor="middle")
        for i in range(6):
            c.text(ox - 16, 174 + i * 44, str(i + 1), size=13.5, fill=GRAY, weight=600, anchor="end")
            c.text(ox + 20 + i * 44, 146, str(i + 1), size=13.5, fill=GRAY, weight=600, anchor="middle")
            for j in range(6):
                can_see = (k == 1) or (j <= i)
                c.rect(ox + j * 44, 154 + i * 44, 38, 38, fill=col if can_see else GRAY, fo=0.88 if can_see else 0.16, stroke="none", rx=4)
        c.text(ox + 132, 434, desc, size=15, fill=GRAY, weight=600, anchor="middle")
    c.save(str(SVG_DIR), "2-23.svg")

    # 2-24
    draw_branch("2-24.svg", "2–24", "Decision Head 与 Span Head 协同", "双头协同架构图",
                "Decision Head 输出业务判断与置信度，Span Head 定位原文证据片段便于人工复核。",
                ("客户原文", "「订单被重复扣款，请把多扣费用退还给我」", "pale"),
                ("共享语义主干网络", "理解完整客户表达", "navy"),
                [("Decision Head", "退款诉求：是（示意 96%）", "teal"), ("Span Head", "证据：请把多扣费用退还给我", "navy")],
                ("业务结果 + 原文证据片段", "便于复核与审计，但不等同于严格因果解释", "orange"))

    # 2-25
    draw_branch("2-25.svg", "2–25", "自适应快慢决策机制", "快慢路由架构图",
                "System 1 满足置信度与风险边界时直接返回，否则触发 System 2 深度思考并融合策略输出。",
                ("State + Question + Options", "", "pale"),
                ("System 1 快速决策", "置信度 / 复杂度 / 风险判定", "teal"),
                [("保留快速结果", "满足置信度与低风险边界", "pale"), ("System 2 深度思考", "低置信或高复杂度时重新评价", "navy")],
                ("统一类型化决策结果", "融合策略或二次评估 + 独立业务校验", "orange"))

    # 2-26: full panorama with feedback loop
    c = Canvas("2–26", "JEV 类决策模型完整技术全景图", "技术全景架构图", "研究参考架构：双模式、MoE、多模态及 Locate 均为可选能力，由业务数据形成训练闭环。", width=1060, height=820, brand=BRAND)
    top3 = [
        ("01 · 业务输入层", "State + Questions + Criteria", "light"),
        ("02 · 输入协议层", "Schema / Template / Tokenizer", "light"),
        ("03 · 模型主干层", "Pretrained Transformer / Dense / MoE + LoRA", "dark"),
    ]
    for i, (t, d, th) in enumerate(top3):
        y = 100 + i * 74
        c.box(130, y, 800, 54, t, d, theme=th, rx=6, title_size=16.5, sub_size=13.5)
        if i < 2:
            c.line(530, y + 54, 530, y + 72, stroke=NAVY, sw=2, arrow="N")
    c.path("M530 302 V318 H320 V332", stroke=ORANGE, sw=2, arrow="O")
    c.path("M530 302 V318 H740 V332", stroke=NAVY, sw=2, arrow="N")
    c.box(130, 336, 380, 62, "04A · Decision Head", "直接决策 / Softcap / Softmax", theme="orange", rx=6, title_size=16.5, sub_size=13.5)
    c.box(550, 336, 380, 62, "04B · LM Head", "自回归推理 / 复杂任务", theme="dark", rx=6, title_size=16.5, sub_size=13.5)
    c.path("M320 398 V414 H530 V428", stroke=ORANGE, sw=2, arrow="O")
    c.path("M740 398 V414 H530 V428", stroke=NAVY, sw=2, arrow="N")
    bot4 = [
        ("05 · 概率与策略层", "Calibration / Threshold / Risk", "light"),
        ("06 · 类型化输出", "Choice / Score / Noul / 可选 Locate", "navy-tint"),
        ("07 · Agent Harness", "工具、权限、执行、审计、反馈", "dark"),
        ("08 · 训练迭代闭环", "真实业务数据 + Teacher + CE / KL / RPS", "orange"),
    ]
    for i, (t, d, th) in enumerate(bot4):
        y = 432 + i * 80
        c.box(130, y, 800, 58, t, d, theme=th, rx=6, title_size=16.5, sub_size=13.5)
        if i < 3:
            c.line(530, y + 58, 530, y + 78, stroke=ORANGE if th == "orange" else NAVY, sw=2, arrow="O" if th == "orange" else "N")
    # Feedback loop on left
    c.path("M130 701 H56 V275 H126", stroke=ORANGE, sw=2.4, arrow="O")
    c.add(f'<text transform="translate(42 488) rotate(-90)" text-anchor="middle" font-size="14.5" font-weight="700" fill="{ORANGE}">反馈数据持续更新主干适配器及决策头</text>')
    c.save(str(SVG_DIR), "2-26.svg")

    # 2-27: lab-01
    draw_branch("2-27.svg", "2–27", "Lab 01 · 共享决策头实验架构", "实验架构图",
                "128 维隐藏状态经 nn.Linear(128, 24)（3,096 参数）按 Noul / Score / Choice 各自有效槽位归一化。",
                ("Hidden State · 128 维", "单次前向语义向量", "pale"),
                ("nn.Linear(128, 24)", "3,096 个可训练参数", "teal"),
                [("Noul", "2 个槽位", "pale"), ("Score", "6 个槽位", "pale"), ("Choice", "最多 16 个槽位", "pale")],
                ("Softmax 归一化", "仅对当前任务有效槽位输出概率分布", "orange"))

    # 2-28: lab-02
    draw_branch("2-28.svg", "2–28", "Lab 02 · 动态候选项与蒸馏实验架构", "实验架构图",
                "8 维状态与 4 个候选项逐元素乘积后，仅 8 个学生参数通过 KL 散度拟合教师目标概率分布 q。",
                ("State + Option Vectors", "8 维状态向量、4 个动态候选项", "pale"),
                ("逐元素乘积特征匹配", "构造状态与候选项交互表示", "navy-tint"),
                [("教师函数 Teacher", "生成目标概率分布 q", "navy"), ("学生决策头 Student", "预测概率分布 p（8 个参数）", "teal")],
                ("KL 散度损失", "反向传播 → 更新学生决策头参数", "orange"))

    print(f"Generated 28 brand-compliant SVGs in {SVG_DIR}")


if __name__ == "__main__":
    build_all()
