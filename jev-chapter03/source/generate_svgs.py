#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all 35 brand-compliant SVGs for JEV Chapter 03 using fengliu-knowledge-viz svg_core."""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
SKILL_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "fengliu-knowledge-viz" / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

from svg_core import Canvas, GRAY, NAVY, ORANGE, PAPER, load_profile

PROFILE = load_profile(str(REPO_ROOT))
BRAND = PROFILE.get("brand_footer", "风柳骑士  /  AI 决策模型深度研究")
SVG_DIR = ROOT / "svg"

MANIFEST = {}
SEQ = 0


def next_id(key, title, cap, tag):
    global SEQ
    SEQ += 1
    code = f"3–{SEQ:02d}"
    fn = f"3-{SEQ:02d}.svg"
    clean_title = title
    for pref in ("图 3-",):
        if clean_title.startswith(pref) and "：" in clean_title:
            clean_title = clean_title.split("：", 1)[1]
    MANIFEST[key] = {"file": fn, "code": code, "fig_num": f"图 3-{SEQ}", "title": clean_title, "caption": cap, "tag": tag}
    return fn, code, clean_title


def short_takeaway(cap):
    s = cap.strip()
    if len(s) > 46:
        for sep in ("。", "；"):
            if sep in s[:46]:
                return s.split(sep, 1)[0] + sep
        return s[:44] + "…"
    return s


def draw_flow(key, title, rows, cap, cols=1, tag="架构流程图"):
    fn, code, ct = next_id(key, title, cap, tag)
    w = 1040
    if cols == 1:
        rh, gap = 60, 22
        top_pad, bot_pad = 102, 82
        h = top_pad + len(rows) * rh + (len(rows) - 1) * gap + bot_pad
        c = Canvas(code, ct, tag, short_takeaway(cap), width=w, height=h, brand=BRAND)
        bx, bw = 130, w - 260
        for i, (a, b) in enumerate(rows):
            y = top_pad + i * (rh + gap)
            is_hl = (i == len(rows) - 1) or ("Decision" in a) or ("决策模型" in a) or ("Evaluation" in a)
            theme = "orange" if is_hl else ("dark" if i == 0 else "light")
            c.box(bx, y, bw, rh, a, b if b else None, theme=theme, rx=6, title_size=16.5, sub_size=13.5)
            if i < len(rows) - 1:
                st = ORANGE if theme == "orange" else NAVY
                c.line(w / 2, y + rh, w / 2, y + rh + gap - 3, stroke=st, sw=2, arrow="O" if st == ORANGE else "N")
        c.save(str(SVG_DIR), fn)
    else:
        mx, cgap, rgap = 46, 22, 22
        cw = (w - 2 * mx - (cols - 1) * cgap) / cols
        rh = 84
        nrows = math.ceil(len(rows) / cols)
        h = 104 + nrows * rh + (nrows - 1) * rgap + 82
        c = Canvas(code, ct, tag, short_takeaway(cap), width=w, height=int(h), brand=BRAND)
        for i, (a, b) in enumerate(rows):
            col, row = i % cols, i // cols
            x = mx + col * (cw + cgap)
            y = 104 + row * (rh + rgap)
            theme = "orange-tint" if i % 2 == 0 else "navy-tint"
            c.box(x, y, cw, rh, a, b, theme=theme, rx=6, title_size=18 if len(a) <= 10 else 16.5, sub_size=13.5)
        c.save(str(SVG_DIR), fn)


def draw_bars(key, title, rows, cap, unit="", maxv=None, log=False, lo=0.01, tag="数据对比图"):
    fn, code, ct = next_id(key, title, cap, tag)
    w = 1040
    row_h = 46
    top_pad, bot_pad = 110, 88
    h = top_pad + len(rows) * row_h + bot_pad
    c = Canvas(code, ct, tag, short_takeaway(cap), width=w, height=h, brand=BRAND)
    maxv = maxv or max(r[1] for r in rows)
    bx, bw = 270, 620
    if log:
        c.text(bx, top_pad - 14, "对数刻度（Log Scale）", size=12.5, fill=GRAY, weight=600, anchor="start")
    for i, row in enumerate(rows):
        name, v, *rest = row
        hl = rest[0] if rest else "orange"
        y = top_pad + i * row_h
        is_o = (hl == "orange")
        is_n = (hl == "navy")
        c.text(bx - 16, y + 21, name, size=15, fill=NAVY if (is_o or is_n) else GRAY, weight=700 if is_o else 500, anchor="end")
        c.rect(bx, y + 4, bw, 24, fill=NAVY, fo=0.07, stroke="none", rx=4)
        p = (math.log10(v / lo) / math.log10(maxv / lo)) if log else (v / maxv)
        fill = ORANGE if is_o else (NAVY if is_n else GRAY)
        fo = 1.0 if (is_o or is_n) else 0.50
        c.rect(bx, y + 4, max(4, bw * min(1.0, max(0.0, p))), 24, fill=fill, fo=fo, stroke="none", rx=4)
        c.text(bx + bw + 14, y + 21, f"{v:g}{unit}", size=15, fill=ORANGE if is_o else NAVY, weight=700, anchor="start")
    c.save(str(SVG_DIR), fn)


def draw_group(key, title, rows, cap, leg=("方案 A", "方案 B"), unit="%", maxv=100, tag="分组对比图"):
    fn, code, ct = next_id(key, title, cap, tag)
    w = 1040
    row_h = 68
    top_pad, bot_pad = 136, 84
    h = top_pad + len(rows) * row_h + bot_pad
    c = Canvas(code, ct, tag, short_takeaway(cap), width=w, height=h, brand=BRAND)
    bx, bw = 230, 660
    # Legend
    c.rect(bx, 98, 16, 16, fill=NAVY, stroke="none", rx=2)
    c.text(bx + 24, 111, leg[0], size=14.5, fill=NAVY, weight=650)
    c.rect(bx + 220, 98, 16, 16, fill=ORANGE, stroke="none", rx=2)
    c.text(bx + 244, 111, leg[1], size=14.5, fill=ORANGE, weight=650)
    for i, (n, a, b) in enumerate(rows):
        y = top_pad + i * row_h
        c.text(bx - 16, y + 28, n, size=15.5, fill=NAVY, weight=650, anchor="end")
        for j, (v, col) in enumerate([(a, NAVY), (b, ORANGE)]):
            yy = y + j * 24
            c.rect(bx, yy, bw, 18, fill=NAVY, fo=0.07, stroke="none", rx=3)
            c.rect(bx, yy, max(3, bw * min(1.0, v / maxv)), 18, fill=col, stroke="none", rx=3)
            c.text(bx + bw + 14, yy + 14, f"{v:g}{unit}", size=13.5, fill=col, weight=700, anchor="start")
    c.save(str(SVG_DIR), fn)


def draw_chart(key, title, points, cap, xrange, yrange, xlabel, ylabel, xticks, yticks, series=None, threshold=None, tag="散点趋势图"):
    fn, code, ct = next_id(key, title, cap, tag)
    w, h = 1040, 560
    c = Canvas(code, ct, tag, short_takeaway(cap), width=w, height=h, brand=BRAND)
    x0, y0, ww, hh = 118, 120, 840, 320
    xx = lambda v: x0 + (v - xrange[0]) / (xrange[1] - xrange[0]) * ww
    yy = lambda v: y0 + hh - (v - yrange[0]) / (yrange[1] - yrange[0]) * hh
    for v in xticks:
        c.line(xx(v), y0, xx(v), y0 + hh, stroke=GRAY, sw=1, op=0.20)
        c.text(xx(v), y0 + hh + 24, str(v), size=13.5, fill=GRAY, anchor="middle")
    for v in yticks:
        c.line(x0, yy(v), x0 + ww, yy(v), stroke=GRAY, sw=1, op=0.20)
        c.text(x0 - 12, yy(v) + 5, str(v), size=13.5, fill=GRAY, anchor="end")
    c.path(f"M{x0} {y0} V{y0 + hh} H{x0 + ww}", stroke=NAVY, sw=2)
    c.text(x0 + ww / 2, y0 + hh + 52, xlabel, size=15.5, fill=NAVY, weight=650, anchor="middle")
    c.add(f'<text transform="translate(52 {y0 + hh / 2:.1f}) rotate(-90)" text-anchor="middle" font-size="15.5" font-weight="650" fill="{NAVY}">{ylabel}</text>')
    if threshold is not None:
        c.line(x0, yy(threshold), x0 + ww, yy(threshold), stroke=ORANGE, sw=2, dash="6 4")
        c.text(x0 + ww - 8, yy(threshold) - 10, f"风险限制 {threshold}%", size=13.5, fill=ORANGE, weight=700, anchor="end")
    if series:
        for j, (n, ps) in enumerate(series):
            col = ORANGE if j == 0 else NAVY
            d = "M" + " L".join(f"{xx(px):.1f} {yy(py):.1f}" for px, py in ps)
            c.path(d, stroke=col, sw=3.2)
            for px, py in ps:
                c.circle(xx(px), yy(py), 4.5, fill=col, stroke=PAPER, sw=1.4)
            lx = x0 + 20 + j * 200
            c.rect(lx, y0 - 24, 14, 14, fill=col, stroke="none", rx=2)
            c.text(lx + 22, y0 - 12, n, size=14, fill=col, weight=650)
    for row in points:
        n, px, py, *off = row
        dx, dy = off if off else (10, -10)
        is_hl = any(k in n for k in ("Jev", "JEV", "GEV"))
        col = ORANGE if is_hl else NAVY
        c.circle(xx(px), yy(py), 6.5, fill=col, stroke=PAPER, sw=1.8)
        c.text(xx(px) + dx, yy(py) + dy, n, size=13.5, fill=col, weight=700 if is_hl else 600, anchor="end" if dx < 0 else "start")
    c.save(str(SVG_DIR), fn)


def build_all():
    SVG_DIR.mkdir(parents=True, exist_ok=True)

    draw_flow("fig01", "图 3-1：本章研究全链路", [
        ("01 · Model Registry", "模型资产清单与版本核查"),
        ("02 · Compute Analysis", "参数规模与实际计算开销"),
        ("03 · Benchmark", "公开评测与统一对照实验"),
        ("04 · Reliability", "准确率、概率校准与泛化能力"),
        ("05 · Deployment", "CPU、GPU、Mac 与量化部署"),
        ("06 · Cost Modeling", "运行成本、错误成本与商业价值"),
        ("07 · Model Selection", "基于业务需求进行模型选型"),
        ("可复用的企业决策模型选型体系", "承接前两章的 20 项研究债务"),
    ], "本章研究路线。")

    draw_flow("fig02", "图 3-2：当前决策模型的四类技术路线", [
        ("商业托管决策模型", "TypeSafe Jev · API 标准化服务"),
        ("共享主干双模式模型", "AutoTrust JEV · 适配器与决策头"),
        ("轻量专用决策模型", "Julia 1、Jeff · 低资源占用"),
        ("混合及扩展决策模型", "GEV、Decider · 思考、多模态、证据"),
    ], "根据公开模型主要能力进行分类，各路线并不互斥。", cols=2, tag="技术路线矩阵")

    draw_bars("extra_julia", "Julia 1 · 官方模型卡报告", [
        ("Julia 1 · 144.3M", 73.15, "orange"),
        ("Jev 参考结果", 72.7, "gray"),
    ], "来源：Julia 1 模型卡 [R3-10]。2,000 项测试判断上的报告结果，不代表所有业务场景均优于 Jev。", "%", 100)

    draw_bars("fig03", "图 3-3：决策模型参数规模跨度", [
        (n, v, "orange" if v < 3 else "navy")
        for n, v in [("Julia 1", 0.1443), ("Jeff 0.8B", 0.8), ("Jeff 2B", 2), ("NeoHorse 4B", 4), ("JEV-9B", 9), ("GEV-26B", 26), ("JEV-27B", 27), ("JEV-35B", 35)]
    ], "公开标称总参数规模，不表示性能排名。MoE 使用总参数量。", "B", 50, log=True, lo=0.1, tag="对数参数对比")

    # fig04: Dense vs MoE
    fn, code, ct = next_id("fig04", "图 3-4：Dense 与 MoE 模型的参数差异", "基础模型标称规模。忽略适配器和附加组件，不是实际 FLOPs 测量。", "结构对比图")
    c = Canvas(code, ct, "结构对比图", "GEV-26B 每次仅激活约 4B 参数，但其余 22B 专家权重仍须驻留与管理。", width=1040, height=340, brand=BRAND)
    c.text(46, 122, "JEV-9B · 稠密主干（Dense）", size=16.5, fill=NAVY, weight=700)
    c.rect(46, 136, 948 * 9 / 26, 42, fill=NAVY, stroke="none", rx=5)
    c.text(64, 163, "9B 全部参与计算", size=15, fill=PAPER, weight=700)
    c.text(46, 212, "GEV-26B · 混合专家主干（约 4B 激活 / 26B 总量）", size=16.5, fill=NAVY, weight=700)
    w4 = 948 * 4 / 26
    c.rect(46, 226, w4, 42, fill=ORANGE, stroke="none", rx=5)
    c.rect(46 + w4 + 6, 226, 948 - w4 - 6, 42, fill=GRAY, fo=0.45, stroke="none", rx=5)
    c.text(46 + w4 / 2, 253, "4B 激活", size=14.5, fill=PAPER, weight=700, anchor="middle")
    c.text(46 + w4 + (948 - w4) / 2, 253, "约 22B 其余专家权重（仍占显存/内存）", size=15, fill=NAVY, weight=650, anchor="middle")
    c.save(str(SVG_DIR), fn)

    # fig05: Roofline
    fn, code, ct = next_id("fig05", "图 3-5：模型推理性能的两类瓶颈", "屋顶线模型原理示意。实际瓶颈受序列长度、批次及硬件影响。", "屋顶线模型图")
    c = Canvas(code, ct, "屋顶线模型图", "小批次单请求常受内存带宽限制，大批次高算力密度下才触及计算能力天花板。", width=1040, height=520, brand=BRAND)
    c.path("M118 118 V418 H956", stroke=NAVY, sw=2)
    c.path("M118 418 L470 156 H956", stroke=ORANGE, sw=3.8)
    c.line(470, 156, 470, 418, stroke=GRAY, sw=1.6, dash="6 5")
    c.text(286, 240, "内存带宽限制", size=19, fill=NAVY, weight=700, anchor="middle")
    c.text(286, 266, "Memory Bound", size=14.5, fill=GRAY, weight=600, anchor="middle")
    c.text(712, 140, "计算能力限制（Compute Bound）", size=19, fill=ORANGE, weight=700, anchor="middle")
    c.text(537, 452, "Arithmetic Intensity（计算强度：FLOPs / Byte）", size=15.5, fill=NAVY, weight=650, anchor="middle")
    c.add(f'<text transform="translate(58 268) rotate(-90)" text-anchor="middle" font-size="15.5" font-weight="650" fill="{NAVY}">有效计算性能（FLOP/s）</text>')
    c.save(str(SVG_DIR), fn)

    draw_flow("fig06", "图 3-6：多问题业务决策评测结构", [
        ("State：客户沟通记录", "价格偏高，暂时不购买，希望下周再次联系"),
        ("Q1 · Noul", "是否有后续联系意愿？"),
        ("Q2 · Score", "当前购买意向等级？"),
        ("Q3 · Choice", "下一步应该执行什么动作？"),
        ("Q4 · Noul", "是否需要立即转人工？"),
        ("Q5 · Choice", "当前主要购买障碍是什么？"),
    ], "统一业务案例，不是评测数据集原始样本。")

    draw_flow("extra_typed", "Typed Decisions · 评测数据规模", [("400", "业务案例"), ("5", "每案例问题数"), ("2,000", "总决策问题")], "来源：Typed Decisions [R3-05]。", cols=3, tag="指标概览")
    draw_flow("extra_gev", "GEV · 不同评测口径", [("62.48", "Decision Index 0.2.1 · 混合模式综合分"), ("52.2%", "Typed Decisions · 零样本准确率")], "来源：[R3-04] [R3-05]。两项指标不能直接比较。", cols=2, tag="口径对照")

    draw_bars("fig07", "图 3-7：Typed Decisions 部分模型准确率", [
        (n, v, "orange" if ("JEV" in n or "GEV" in n or "TypeSafe" in n) else "gray")
        for n, v in [
            ("Quyet-1.0-Large · 31B", 79.1), ("Amos 1 medium · 9B", 76.45), ("Amos 1 large · 27B", 76.1),
            ("signpost-d-9b", 73.45), ("Clef · 27B", 72.8), ("TypeSafe Jev 1.13", 72.7),
            ("GEV-26B-Decide", 52.2), ("Jeff-Qwen3.5-2B", 51.1), ("JEV-27B", 49.5),
            ("Jeff-Qwen3.5-0.8B", 48.3), ("类别先验基线", 47),
        ]
    ], "来源：[R3-05]。400 个案例，2,000 个决策问题；不同提交者和请求方式可能不同。", "%", 100, tag="公开基准对比")

    draw_chart("fig08", "图 3-8：模型准确率与校准误差", [
        ("Quyet", 79.1, 9.3, -10, 18), ("Amos 9B", 76.45, 10.3, -10, -12), ("Clef", 72.8, 2.5, 10, -8),
        ("Jev 1.13", 72.7, 14.4, 10, -10), ("GEV", 52.2, 6.6, 10, 16), ("JEV 27B", 49.5, 13.6, 10, -10), ("Prior", 47, 8.8, -10, -10),
    ], "依据 [R3-05]。右下通常更理想，仍需考虑覆盖率与其他概率指标。", (40, 82), (0, 20), "准确率 %（向右更好）", "ECE %（向下更好）", [40, 50, 60, 70, 80], [0, 5, 10, 15, 20], tag="二维散点图")

    draw_chart("fig09", "图 3-9：风险与自动执行覆盖率", [], "教学假设曲线，非实际 JEV 结果。", (0, 100), (0, 22), "自动执行覆盖率 %", "自动执行错误率 %", [0, 20, 40, 60, 80, 100], [0, 5, 10, 15, 20],
               series=[("模型 A（较好校准）", [(10, 0.1), (20, 0.2), (40, 0.55), (60, 1), (80, 3), (100, 10)]),
                       ("模型 B（偏差较大）", [(10, 0.55), (20, 1.1), (40, 3), (60, 6), (80, 11), (100, 18)])],
               threshold=1, tag="风险覆盖曲线")

    draw_group("fig10", "图 3-10：不同参数规模的模型权重内存需求",
               [(n, round(p * 2, 2), round(p * 0.5, 2)) for n, p in [("Julia 1", 0.1443), ("0.8B", 0.8), ("2B", 2), ("4B", 4), ("9B", 9), ("26B", 26), ("35B", 35)]],
               "理论权重，不含运行开销；不代表量化格式可用。", ("BF16 (16-bit)", "INT4 (4-bit)"), " GB", 70)

    draw_flow("fig11", "图 3-11：模型部署内存组成", [
        ("模型权重", "Backbone、Decision Head、Adapter"),
        ("中间激活值", "前向传播过程中的临时张量"),
        ("缓存", "KV Cache、共享上下文及其他缓存"),
        ("运行时开销", "推理框架、算子工作区、内存分配器"),
        ("系统与其他服务", "操作系统、API 服务、业务进程"),
    ], "占比受模型结构、长度、并发、推理实现影响，不使用固定比例。")

    draw_group("fig12", "图 3-12：量化对决策概率的潜在影响",
               [(f"动作 {n}", a, b) for n, a, b in zip("ABCD", [5, 91, 3, 1], [10, 76, 11, 3])],
               "教学假设：90% 自动执行阈值下，BF16 允许进入自动路径，INT4 升级二次判断。", ("BF16 模型", "INT4 模型"))

    draw_bars("fig13", "图 3-13：计算机界面操作实验", [("GEV-26B", 85, "orange"), ("JEV-9B", 200, "navy"), ("JEV-27B-VL", 260, "navy")],
              "官方报告 [R3-04]：60 个多步骤任务，单张 B200，三者任务完成率均为 95%；特定浏览器操作原型。", " ms", 260)

    draw_chart("fig14", "图 3-14：机器人机械臂仿真决策实验",
               [("GEV-26B (61ms/40%)", 61, 40, 10, -10), ("JEV-9B (163ms/50%)", 163, 50, 10, -10), ("JEV-27B-VL (239ms/75%)", 239, 75, -10, -12)],
               "官方模型卡 [R3-04]：20 个随机仿真场景。61ms/40%，163ms/50%，239ms/75%。样本较少。",
               (0, 270), (0, 100), "单次决策延迟 ms", "任务成功率 %", [0, 50, 100, 150, 200, 250], [0, 20, 40, 60, 80, 100], tag="延迟-成功率图")

    draw_bars("extra_latency", "第三方评测中的部分低延迟模型",
              [("Celeris-1.1 Decision", 56, "orange"), ("Elephant 9B", 70, "navy"), ("TypeSafe Jev 1.14", 92, "orange")],
              "来源：[R3-07]。特定单任务耗时，非 P95 API 延迟。", " ms", 100)

    # fig15: single request vs batch
    fn, code, ct = next_id("fig15", "图 3-15：单请求延迟与批处理效率", "批处理可以降低平均每个决策的资源消耗，但也可能引入等待时间。", "吞吐对比图")
    c = Canvas(code, ct, "吞吐对比图", "批处理摊薄了单位计算成本，却可能因凑批排队拉长单次请求的端到端延迟。", width=1040, height=500, brand=BRAND)
    c.text(46, 118, "单请求推理 · 端到端完整响应时间", size=16.5, fill=NAVY, weight=700)
    c.box(46, 130, 150, 46, "请求到达", theme="light", rx=5, title_size=15)
    c.box(208, 130, 620, 46, "模型前向计算（独占等待）", theme="dark", rx=5, title_size=15.5)
    c.box(840, 130, 154, 46, "返回结果", theme="light", rx=5, title_size=15)
    c.text(46, 214, "批量推理（Batch = 32）· 均摊单位计算成本", size=16.5, fill=ORANGE, weight=700)
    for i in range(32):
        col, row = i % 8, i // 8
        c.rect(46 + col * 120, 228 + row * 34, 110, 26, fill=NAVY, fo=0.07, stroke=GRAY, sw=1, so=0.35, rx=4)
        c.text(101 + col * 120, 246 + row * 34, f"Req {i+1}", size=12.5, fill=NAVY, weight=600, anchor="middle")
    c.line(520, 362, 520, 384, stroke=ORANGE, sw=2, arrow="O")
    c.box(140, 388, 760, 46, "GPU Batch Forward · 共享权重读取与并行算力", theme="orange", rx=6, title_size=16.5)
    c.save(str(SVG_DIR), fn)

    draw_flow("fig16", "图 3-16：统一业务决策评测架构", [
        ("统一业务数据集", "客户对话、业务状态、候选动作、真实标签"),
        ("A · 传统机器学习", "LR / XGBoost"),
        ("B · 深度学习分类", "BERT / NLI"),
        ("C · 生成式语言模型", "LLM + JSON"),
        ("D · 优化语言模型", "LLM + 单 Token / Logits"),
        ("E · 专用决策模型", "JEV / GEV / Decider"),
        ("Evaluation Engine", "准确率、F1、P50/P95、ECE、风险覆盖、泛化、成本"),
    ], "公平对照：算法级、模型级、业务级分别控制变量。")

    draw_bars("fig17", "图 3-17：本次自主实验准确率", [("LR", 87.9, "orange"), ("MLP", 86.8, "navy"), ("HistGB", 82.1, "navy")],
              "第三章原文报告的合成数据实测结果。近似线性数据天然有利于 LR，不能外推。", "%", 100)
    draw_bars("fig18", "图 3-18：本次自主实验概率校准误差", [("LR", 1.97, "orange"), ("HistGB", 3.67, "gray"), ("MLP", 7.73, "gray")],
              "第三章原文报告值。ECE 越低越好，但不能单独评价模型。", "%", 10)
    draw_bars("fig19", "图 3-19：CPU 单样本推理延迟", [("MLP", 0.017967, "orange"), ("LR", 0.0340165, "navy"), ("HistGB", 1.860599, "navy")],
              "第三章原文报告的 CPU P50；包含部分预测接口开销，不含文本处理、通信或业务执行。", " ms", 3, log=True, lo=0.01)

    draw_flow("extra_head", "Lab 3-02 · 输出头独立计算实验", [
        ("0.0084 ms", "24 槽位决策头 · 中位时间"),
        ("118.76 ms", "150,000 词表输出头 · 中位时间"),
        ("6,250 倍", "权重矩阵大小之比"),
    ], "原文报告值；仅测试随机初始化线性层，较大矩阵约 2.46 GB FP32。", cols=3, tag="实验数据")

    draw_flow("extra_distill", "Lab 3-03 · 第二章实验复核", [
        ("100%", "教师动作一致率"),
        ("0.00000348", "测试集 KL 散度"),
        ("0.000000", "候选重排误差"),
        ("8", "可训练参数"),
    ], "原文报告值；合成数据原理验证，不是自然语言泛化实测。", cols=2, tag="复核指标")

    draw_flow("extra_price", "TypeSafe Jev · 官方公开报价", [
        ("$0.042 / 百万输入 Token", "输出 Token 免费；无额外请求费用"),
        ("80 请求/s", "初始请求速率限制"),
        ("100,000 Token/s", "初始 Token 速率限制"),
    ], "原章核查日期 2026-11-30；来源：[R3-11]。", cols=1, tag="定价参考")

    draw_bars("fig20", "图 3-20：部分决策模型的百万任务成本", [
        ("Celeris-1.1 Decision", 14, "orange"), ("Decider v1.2", 68, "gray"), ("Drex Max v1.1", 102, "gray"), ("Clef", 859, "gray"),
    ], "来源：[R3-07]。美元/百万标准评测任务；非统一 Token 单价，质量不同。", " USD", 859)

    draw_flow("fig21", "图 3-21：企业 AI 决策系统成本结构", [
        ("模型成本", "Token、API、推理费用"), ("基础设施成本", "GPU、服务器、存储"),
        ("开发成本", "集成、数据、评测"), ("运维成本", "监控、更新、稳定性"),
        ("人工成本", "审核、接管、异常处理"), ("错误成本", "返工、投诉、业务损失"),
    ], "TCO 六类成本。", cols=2, tag="TCO 结构矩阵")

    draw_group("fig22", "图 3-22：复杂推理任务的快慢决策对比",
               [("扫雷逻辑判断", 21, 86), ("四子棋单步判断", 54, 99.5), ("Wordle 候选词判断", 52, 100), ("数独判断", 76, 99.5)],
               "AutoTrust 官方实验 [R3-04]；特定生成式谜题任务，不能外推。", ("System 1", "自适应思考"))

    # fig23: table card
    fn, code, ct = next_id("fig23", "图 3-23：工具调用与分类任务的快慢决策对比", "来源：[R3-04]。BFCL/API-Bank 准确率类指标；CLINC150/BANKING77 Macro-F1；ToolRet nDCG@10。", "指标对照表")
    c = Canvas(code, ct, "指标对照表", "自适应思考并非稳赚：在 BANKING77 上反而从 88 降至 85，须分任务实测。", width=1040, height=430, brand=BRAND)
    xs = [76, 390, 595, 810]
    c.rect(46, 104, 948, 42, fill=NAVY, stroke="none", rx=4)
    for x, h_lbl in zip(xs, ["评测集", "System 1", "自适应思考", "思考触发比例"]):
        c.text(x, 131, h_lbl, size=15.5, fill=PAPER, weight=700)
    trows = [("BFCL", "94.4", "96.0", "7%"), ("API-Bank", "84.3", "86.0", "18%"), ("CLINC150+OOS", "93.3", "94.4", "10%"), ("ToolRet", "66.8", "66.9", "84%"), ("BANKING77", "88.0", "85.0 ↓", "19%")]
    for i, r in enumerate(trows):
        y = 152 + i * 42
        c.rect(46, y, 948, 38, fill=NAVY if i % 2 == 0 else PAPER, fo=0.05 if i % 2 == 0 else 1, stroke=GRAY, sw=0.8, so=0.22, rx=3)
        for j, (x, v) in enumerate(zip(xs, r)):
            is_drop = (i == 4 and j == 2)
            c.text(x, y + 25, v, size=15, fill=ORANGE if is_drop else NAVY, weight=700 if (j == 0 or is_drop) else 500)
    c.save(str(SVG_DIR), fn)

    draw_bars("fig24", "图 3-24：快慢路径的时间尺度差异", [
        ("快速判断", 0.045, "orange"), ("自适应 + 推测解码", 7.7, "navy"), ("自适应思考", 13.4, "navy"), ("复杂任务 P90", 33, "navy"),
    ], "来源：[R3-04]。45ms 与复杂任务估算值不同统计口径；仅展示时间量级。", " s", 40, log=True, lo=0.01)

    # fig25: multi-level budget governance
    fn, code, ct = next_id("fig25", "图 3-25：多级决策与计算预算治理架构", "本系列研究设计，非厂商现有实现。各路径可独立运行或按条件升级。", "分层治理架构")
    c = Canvas(code, ct, "分层治理架构", "通过 Policy Router 按规则与预算分流至四级路径，再由 Decision Gateway 统一校验落地。", width=1060, height=580, brand=BRAND)
    c.box(220, 100, 620, 56, "业务请求", "状态 · 任务 · 候选动作 · 业务约束", theme="light", rx=6, title_size=16.5, sub_size=13.5)
    c.line(530, 156, 530, 178, stroke=NAVY, sw=2, arrow="N")
    c.box(220, 182, 620, 56, "Policy Router（策略路由器）", "规则 · 任务类型 · 时间预算 · 风险等级", theme="dark", rx=6, title_size=16.5, sub_size=13.5)
    lvls = [("LEVEL 0 · 规则 / ML", "确定性判断与结构化预测", "light"), ("LEVEL 1 · Decision Model", "动态语义选择与评分", "orange"),
            ("LEVEL 2 · Reasoning LLM", "复杂推理与开放式生成", "dark"), ("LEVEL 3 · HITL 人在环", "高风险与异常业务审核", "dashed")]
    c.line(530, 238, 530, 256, stroke=GRAY, sw=1.8)
    c.line(162, 256, 898, 256, stroke=GRAY, sw=1.8)
    for i, (a, b, th) in enumerate(lvls):
        x = 46 + i * 245
        cx = x + 116
        c.line(cx, 256, cx, 276, stroke=ORANGE if th == "orange" else NAVY, sw=2, arrow="O" if th == "orange" else "N")
        c.box(x, 280, 232, 82, a, b, theme=th, rx=6, title_size=14.5, sub_size=12.5)
        c.line(cx, 362, cx, 382, stroke=GRAY, sw=1.8)
    c.line(162, 382, 898, 382, stroke=GRAY, sw=1.8)
    c.line(530, 382, 530, 402, stroke=NAVY, sw=2, arrow="N")
    c.box(220, 406, 620, 54, "Decision Gateway（决策网关）", "统一结果 · 阈值 · 权限 · 审计", theme="navy-tint", rx=6, title_size=16, sub_size=13.5)
    c.line(530, 460, 530, 478, stroke=ORANGE, sw=2, arrow="O")
    c.box(220, 482, 620, 34, "Tool / Skill / Workflow 执行层", theme="orange", rx=5, title_size=15.5)
    c.save(str(SVG_DIR), fn)

    # fig26: 8-axis radar
    fn, code, ct = next_id("fig26", "图 3-26：企业决策模型综合评价体系", "教学框架。分数为构造数据，统一越高越好，不代表真实模型评价。", "八维能力雷达图")
    c = Canvas(code, ct, "八维能力雷达图", "企业选型须综合准确率、校准、延迟、吞吐、部署、成本与生态八大维度，不可唯精度论。", width=1040, height=610, brand=BRAND)
    cx, cy = 520, 286
    names = ["准确率", "泛化能力", "概率校准", "决策延迟", "吞吐量", "部署难度", "运行成本", "生态成熟度"]
    pt = lambda i, r: (cx + math.cos(-math.pi / 2 + i * math.pi / 4) * r, cy + math.sin(-math.pi / 2 + i * math.pi / 4) * r)
    for r in (38, 76, 114, 152):
        c.polygon([pt(i, r) for i in range(8)], fill="none", stroke=GRAY, sw=1)
    for i, n in enumerate(names):
        px, py = pt(i, 152)
        lx, ly = pt(i, 184)
        c.line(cx, cy, px, py, stroke=GRAY, sw=1, op=0.35)
        c.text(lx, ly + 5, n, size=14.5, fill=NAVY, weight=650, anchor="middle")
    for vals, col in [([85, 78, 75, 90, 85, 55, 80, 65], ORANGE), ([90, 92, 55, 40, 50, 78, 48, 95], NAVY)]:
        c.polygon([pt(i, 1.52 * v) for i, v in enumerate(vals)], fill=col, stroke=col, sw=2.6, fo=0.14)
    c.rect(280, 512, 16, 16, fill=ORANGE, stroke="none", rx=2)
    c.text(304, 525, "假设候选方案 A（专用决策侧重）", size=14.5, fill=ORANGE, weight=650)
    c.rect(560, 512, 16, 16, fill=NAVY, stroke="none", rx=2)
    c.text(584, 525, "假设候选方案 B（通用大模型侧重）", size=14.5, fill=NAVY, weight=650)
    c.save(str(SVG_DIR), fn)

    # fig27: 20 research debts stacked bar
    fn, code, ct = next_id("fig27", "图 3-27：20 项研究债务当前状态", "阶段性完成不等于全部技术假设通过生产级验证。", "进度分布图")
    c = Canvas(code, ct, "进度分布图", "20 项研究债务中 4 项达标、11 项获阶段性证据、5 项关键实验待补齐。", width=1040, height=340, brand=BRAND)
    x = 46
    for v, col, fo in [(4, ORANGE, 1.0), (11, NAVY, 0.85), (5, GRAY, 0.45)]:
        bw = 948 * v / 20
        c.rect(x, 110, bw, 36, fill=col, fo=fo, stroke="none", rx=2)
        c.text(x + bw / 2, 134, f"{v} 项", size=15, fill=PAPER if col != GRAY else NAVY, weight=700, anchor="middle")
        x += bw
    items27 = [("达到当前理论、设计或公开证据目标", 4, ORANGE, 1.0), ("已获得阶段性证据，仍需补充实验", 11, NAVY, 0.85), ("关键实验尚未执行", 5, GRAY, 0.45)]
    for i, (n, v, col, fo) in enumerate(items27):
        y = 178 + i * 34
        c.rect(46, y - 12, 16, 16, fill=col, fo=fo, stroke="none", rx=2)
        c.text(74, y + 1, n, size=15.5, fill=NAVY, weight=600)
        c.text(994, y + 1, f"{v} 项（{v*5}%）", size=15.5, fill=ORANGE if i == 0 else NAVY, weight=700, anchor="end")
    c.save(str(SVG_DIR), fn)

    draw_flow("fig28", "图 3-28：企业决策模型评测与选型全景图", [
        ("01 · 业务需求层", "任务类型 · 输入输出 · 响应时间 · 风险 · 成本"),
        ("02 · Model Registry", "模型版本、参数、许可证、能力、运行环境"),
        ("03 · 多技术路线候选层", "Rule / ML · BERT / NLI · Decision Model · LLM"),
        ("04 · 统一评测层", "Quality · Reliability · Performance · Robustness"),
        ("05 · 工程部署层", "CPU / Mac / GPU / Cloud API · 量化、内存、并发"),
        ("06 · 经济评估层", "TCO · Performance-Cost Frontier · 错误成本"),
        ("07 · Model Selection & Decision Policy", "最低合理计算成本 + 业务质量约束"),
        ("08 · Agent Harness", "路由、执行、权限、审计、反馈与持续评测"),
        ("持续评测与模型更新闭环", "Bad Case → Benchmark → Registry → Policy"),
    ], "前三章知识整合形成的工程参考架构。", tag="选型全景图")

    (ROOT / "source" / "manifest_fengliu.json").write_text(json.dumps(MANIFEST, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(MANIFEST)} brand-compliant SVGs in {SVG_DIR}")


if __name__ == "__main__":
    build_all()
