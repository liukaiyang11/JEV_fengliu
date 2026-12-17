#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all 25 brand-compliant SVGs for JEV Chapter 04 using fengliu-knowledge-viz svg_core."""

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


def reg(n, title, tag, takeaway, caption=""):
    code = f"4–{n:02d}"
    fn = f"4-{n:02d}.svg"
    MANIFEST[f"fig{n}"] = {"file": fn, "code": code, "fig_num": f"图 4-{n}", "title": title, "caption": caption, "tag": tag}
    return fn, code


def theme_map(c):
    return {"teal": "orange", "navy": "dark", "light": "light", "amber": "orange-tint", "grey": "light"}.get(c, c)


def draw_flow(n, title, tag, takeaway, items, cap="", width=1040):
    fn, code = reg(n, title, tag, takeaway, cap)
    rh, gap = 62, 20
    top_pad, bot_pad = 102, 82
    h = top_pad + len(items) * rh + (len(items) - 1) * gap + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=h, brand=BRAND)
    bx, bw = 110, width - 220
    for i, (t, d, th) in enumerate(items):
        y = top_pad + i * (rh + gap)
        theme = theme_map(th)
        c.box(bx, y, bw, rh, t, d if d else None, theme=theme, rx=6, title_size=16.5, sub_size=13.5)
        if i < len(items) - 1:
            st = ORANGE if theme == "orange" else NAVY
            c.line(width / 2, y + rh, width / 2, y + rh + gap - 3, stroke=st, sw=2, arrow="O" if st == ORANGE else "N")
    c.save(str(SVG_DIR), fn)


def draw_grid(n, title, tag, takeaway, items, cap="", cols=2, width=1040):
    fn, code = reg(n, title, tag, takeaway, cap)
    mx, cgap, rgap = 46, 24, 22
    cw = (width - 2 * mx - (cols - 1) * cgap) / cols
    rh = 88
    nrows = math.ceil(len(items) / cols)
    h = 106 + nrows * rh + (nrows - 1) * rgap + 82
    c = Canvas(code, title, tag, takeaway, width=width, height=int(h), brand=BRAND)
    for i, (t, d, th) in enumerate(items):
        col, row = i % cols, i // cols
        x = mx + col * (cw + cgap)
        y = 106 + row * (rh + rgap)
        c.box(x, y, cw, rh, t, d, theme=theme_map(th), rx=6, title_size=17.5, sub_size=14)
    c.save(str(SVG_DIR), fn)


def draw_bars(n, title, tag, takeaway, rows, cap="", maxv=None, suffix="%", width=1040):
    fn, code = reg(n, title, tag, takeaway, cap)
    maxv = maxv or max(v for _, v, _ in rows)
    row_h = 54
    top_pad, bot_pad = 112, 86
    h = top_pad + len(rows) * row_h + bot_pad
    c = Canvas(code, title, tag, takeaway, width=width, height=h, brand=BRAND)
    bx, bw = 270, 610
    for i, (lbl, v, th) in enumerate(rows):
        y = top_pad + i * row_h
        is_o = th in ("teal", "amber", "orange")
        is_n = th == "navy"
        c.text(bx - 16, y + 23, lbl, size=16, fill=NAVY if (is_o or is_n) else GRAY, weight=700 if is_o else 500, anchor="end")
        c.rect(bx, y + 4, bw, 28, fill=NAVY, fo=0.07, stroke="none", rx=4)
        fill = ORANGE if is_o else (NAVY if is_n else GRAY)
        fo = 1.0 if (is_o or is_n) else 0.50
        c.rect(bx, y + 4, max(4, bw * min(1.0, v / maxv)), 28, fill=fill, fo=fo, stroke="none", rx=4)
        c.text(bx + bw + 14, y + 23, f"{v:g}{suffix}", size=16, fill=ORANGE if is_o else NAVY, weight=700, anchor="start")
    c.save(str(SVG_DIR), fn)


def draw_branched(n, title, tag, takeaway, top, mid, branches, end, cap="", width=1040):
    fn, code = reg(n, title, tag, takeaway, cap)
    h = 540
    c = Canvas(code, title, tag, takeaway, width=width, height=h, brand=BRAND)
    cx = width / 2
    c.box(cx - 280, 102, 560, 62, top[0], top[1] if top[1] else None, theme=theme_map(top[2]), rx=6, title_size=17, sub_size=13.5)
    c.line(cx, 164, cx, 188, stroke=NAVY, sw=2, arrow="N")
    c.box(cx - 280, 192, 560, 62, mid[0], mid[1] if mid[1] else None, theme=theme_map(mid[2]), rx=6, title_size=17, sub_size=13.5)
    nb = len(branches)
    mx, gap = 64, 24
    bw = (width - 2 * mx - (nb - 1) * gap) / nb
    for i, (t, d, th) in enumerate(branches):
        x = mx + i * (bw + gap)
        bcx = x + bw / 2
        theme = theme_map(th)
        st = ORANGE if theme == "orange" else NAVY
        c.path(f"M{cx:.1f} 254 V274 H{bcx:.1f} V294", stroke=st, sw=2, arrow="O" if st == ORANGE else "N")
        c.box(x, 298, bw, 76, t, d if d else None, theme=theme, rx=6, title_size=16.5, sub_size=13.5)
        c.path(f"M{bcx:.1f} 374 V394 H{cx:.1f} V412", stroke=st, sw=2, arrow="O" if st == ORANGE else "N")
    c.box(cx - 290, 416, 580, 62, end[0], end[1] if end[1] else None, theme=theme_map(end[2]), rx=6, title_size=17, sub_size=13.5)
    c.save(str(SVG_DIR), fn)


def build_all():
    SVG_DIR.mkdir(parents=True, exist_ok=True)

    draw_flow(1, "从模型能力到企业商业价值", "商业转化路径", "技术指标必须经过节点识别、工作流集成与商业评估，才能转化为可交付价值。", [
        ("01 · Industry Research 行业研究", "了解行业现状、业务流程与现有技术", "light"),
        ("02 · Decision Mapping 决策节点识别", "拆解业务中重复发生的判断任务", "light"),
        ("03 · Technology Selection 技术选型", "规则、ML、决策模型、LLM 的合理分工", "light"),
        ("04 · Workflow Integration 工作流集成", "业务数据、工具接口、执行权限", "light"),
        ("05 · Business Evaluation 商业价值评估", "准确率、效率、转化、错误成本", "light"),
        ("06 · Productization 产品化", "可复用模块、行业产品、服务交付", "light"),
        ("可衡量、可交付、可持续优化的业务系统", "", "teal"),
    ])

    draw_flow(2, "企业决策能力的技术演进", "演进路线图", "五类决策形态长期共存互补，并非后一代完全替代前一代。", [
        ("第一阶段 · Human Decision 人工判断", "人读取信息、判断业务状态并操作系统；受限于人工成本与规模", "light"),
        ("第二阶段 · Rule Engine 规则引擎", "明确业务规则转化成确定性程序；难应对复杂语义与规则膨胀", "light"),
        ("第三阶段 · Machine Learning 机器学习", "学习分类、预测与排序关系；动态语义与新类别适配成本高", "light"),
        ("第四阶段 · LLM 大语言模型", "自然语言理解与复杂判断生成；部分高频简单判断计算成本偏高", "navy"),
        ("第五阶段 · Typed Decision Model 类型化决策模型", "优化受约束语义判断；仍需验证准确率、泛化与可靠性", "teal"),
    ], "这是企业决策能力的演进视角，各种技术长期共存，并非后一代完全替代前一代。")

    draw_flow(3, "决策模型在企业业务链路中的位置", "业务分层架构", "决策模型核心位于理解与决策层，可兼任执行前后校验，但不能替代整个系统。", [
        ("感知层 · Perception", "ASR、OCR、图片识别、业务数据读取", "navy"),
        ("理解与决策层 · Decision", "意图识别、业务状态判断、任务路由", "teal"),
        ("规划与生成层 · Reasoning & Generation", "复杂推理、内容生成、任务规划", "navy"),
        ("执行层 · Execution", "API、数据库、Tool、Skill、Workflow", "navy"),
        ("治理与反馈层 · Governance", "权限、审计、结果校验、评测与迭代", "navy"),
    ], "决策模型主要参与第二层，也可以作为执行前后验证组件，但不能替代整个业务系统。")

    # 4-04: donut chart
    fn, code = reg(4, "真实决策请求的业务分布", "占比环形图", "信息提取、领域分类与情感分析合计占 50.8%，其余七类任务占 49.2%。",
                   '根据 Perplexity 官方技术报告计算。其他任务包括意图路由、相关性排序、内容审核、质量合规、实体匹配、商业分析等。样本经过隐私脱敏并取得研究许可，不代表全球决策模型市场份额。 <a class="ref" href="#r4-02">[R4-02]</a>')
    c = Canvas(code, "真实决策请求的业务分布", "占比环形图", "信息提取、领域分类与情感分析合计占 50.8%，其余七类任务占 49.2%。", width=1040, height=450, brand=BRAND)
    cx, cy, r = 270, 236, 108
    circ = 2 * math.pi * r
    c.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRAY}" stroke-opacity="0.22" stroke-width="46"/>')
    acc = 0.0
    for name, v, col, op in [("信息提取", 18.344, ORANGE, 1.0), ("领域分类", 17.662, NAVY, 1.0), ("情感分析", 14.841, GRAY, 0.78)]:
        dash = f"{v/100*circ:.2f} {circ - v/100*circ:.2f}"
        c.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="46" stroke-dasharray="{dash}" stroke-dashoffset="{-acc/100*circ:.2f}" transform="rotate(-90 {cx} {cy})"/>')
        acc += v
    c.text(cx, cy + 4, "50.8%", size=34, fill=NAVY, weight=700, anchor="middle")
    c.text(cx, cy + 32, "前三类任务", size=15, fill=GRAY, weight=600, anchor="middle")
    for i, (name, v, col, op) in enumerate([("信息提取", "18.3%（425,402）", ORANGE, 1.0), ("领域分类", "17.7%（409,564）", NAVY, 1.0), ("情感分析", "14.8%（344,158）", GRAY, 0.78), ("其他七类任务", "49.2%（1,139,763）", GRAY, 0.28)]):
        y = 148 + i * 54
        c.rect(492, y - 14, 18, 18, fill=col, fo=op, stroke="none", rx=3)
        c.text(524, y, name, size=17, fill=NAVY, weight=650)
        c.text(978, y, v, size=16.5, fill=ORANGE if i == 0 else NAVY, weight=700, anchor="end")
    c.save(str(SVG_DIR), fn)

    draw_flow(5, "Agent 生命周期中的决策节点", "生命周期流程图", "焦橙色标注 6 个高频语义判断节点，实际落地可合并判断而非逐点调用模型。", [
        (f"{i+1:02d} · {t}", d, "teal" if k else "light")
        for i, (t, d, k) in enumerate([
            ("接收用户任务", "构建用户目标与当前上下文", 0),
            ("Intent Router 意图路由", "判断任务类型、是否需要调用 Agent", 1),
            ("Context Selector 上下文筛选", "选择相关 Memory、文档与历史记录", 1),
            ("Planner 任务规划", "生成行动计划，拆解复杂任务", 0),
            ("Tool / Skill Selector", "从可用工具与技能中选择候选项", 1),
            ("Policy Check 策略检查", "语义风险初判、确定性权限校验", 1),
            ("Execution 执行", "调用 API、执行代码、更新业务状态", 0),
            ("Observation Verification", "判断工具结果是否满足当前任务要求", 1),
            ("Completion Check 完成判断", "继续执行、重新规划、结束或人工接管", 1),
        ])
    ], "焦橙色为值得验证专用决策模型的节点，不代表这些节点都必须独立调用一次模型。")

    draw_branched(6, "规则优先的 Agent 快速路径", "规则优先架构", "确定性规则优先处理常规路径，语义决策层兜底并在低置信时升级至 LLM。",
                  ("业务请求", "", "light"), ("Deterministic Check", "确定性规则检查", "navy"),
                  [("直接处理", "业务规则 / 普通代码", "light"), ("Decision Model", "语义判断；不确定时升级 LLM", "teal")],
                  ("执行前权限与策略校验", "", "navy-tint"),
                  '根据 AWS 的工程设计思想绘制，并非 AWS 某个现成产品的完整架构图。证据等级 L1—L2。 <a class="ref" href="#r4-03">[R4-03]</a>')

    draw_branched(7, "Perplexity 的 Agent 安全治理案例", "安全治理闭环", "实时规则与 Decider 离线分析协同，单日分析 10 亿 Token 并经人工审批迭代规则。",
                  ("Agent 运行日志", "单日 10 亿 Token · 7,000 会话", "light"), ("分析与治理", "实时检查与离线分析双轨", "navy"),
                  [("实时规则检查", "确定性、低延迟拦截", "light"), ("Decider 离线分析", "发现 14 项漏报与误报修复项", "teal")],
                  ("生成修复建议 → 人工审批 → 更新规则", "两天内审批并上线 6 项", "navy"),
                  'Perplexity 自身披露的内部生产应用。证据等级 L3；尚非独立审计的商业收益数据。 <a class="ref" href="#r4-02">[R4-02]</a>')

    draw_flow(8, "面向业务转化的实时语音决策系统", "语音决策架构", "授权与策略网关前置，实时语义决策模型驱动话术分支、LLM 兜底或人工接管。", [
        ("客户语音输入", "电话线路 / 在线语音会话", "light"),
        ("VAD 语音活动检测 · ASR 自动语音识别", "", "light"),
        ("Conversation State 会话状态", "当前表达、历史沟通、CRM、产品及业务规则", "light"),
        ("Consent & Policy Gate", "联系授权、拒接退订、通话限制、敏感操作权限", "navy"),
        ("实时语义决策模型", "客户意向 · 拒绝联系识别 · 购买障碍 · 下一步动作 · 话术分支 · 人工接管", "teal"),
        ("Decision Policy 决策策略", "话术模板 / LLM 回复 / 人工接管 / 结束联系", "light"),
        ("执行与反馈层", "TTS 语音合成 · CRM 更新 · 跟进任务 · 质检记录", "navy"),
    ], "本系列提出的目标架构。没有真实上线数据，属于 L0 业务方案。")

    draw_flow(9, "Jack & Jill 的模型替换路径", "漏斗替换案例", "用专用决策模型承担 6,000→2,000 人的高频初筛层，保留强模型负责精筛。", [
        ("每个岗位的候选池 · 6,000 人", "", "light"),
        ("Initial Scoring 初步评价", "原有模型 Gemini Flash Lite → 替换模型 TypeSafe Jev", "teal"),
        ("候选名单：约 2,000 人", "", "light"),
        ("更强模型进行深入评价", "", "navy"),
        ("提供给招聘方的候选名单", "", "light"),
    ], '依据 TypeSafe 公布的客户案例重新绘制。属于供应商披露的生产应用，不代表独立审计结论。 <a class="ref" href="#r4-01">[R4-01]</a>')

    draw_bars(10, "模型替换前后的核心业务指标", "成本对比图", "每千名候选人初筛费用由 $0.755 降至 $0.092（约降 88%），中位耗时缩短约 49%。",
              [("Gemini Flash Lite", 0.755, "navy"), ("TypeSafe Jev", 0.092, "teal")],
              '来源：TypeSafe 客户案例。质量评估基于 150 个真实岗位的离线对照，召回率差异未达到统计显著。预计年度节省 50 万美元是基于未来业务增长的预测，而非已经兑现的收益。 <a class="ref" href="#r4-01">[R4-01]</a>',
              maxv=0.8, suffix=" 美元")

    # 4-11: ecommerce funnel
    fn, code = reg(11, "电商商品匹配漏斗", "多级漏斗图", "SQL 与向量召回先将十万级商品压缩至 200 件，再由决策模型精排 20 件交 LLM 生成说明。", "以下候选数量为教学设定。")
    c = Canvas(code, "电商商品匹配漏斗", "多级漏斗图", "SQL 与向量召回先将十万级商品压缩至 200 件，再由决策模型精排 20 件交 LLM 生成说明。", width=1040, height=560, brand=BRAND)
    funnel = [("商品数据库", "100,000 件", 900, "dark"), ("SQL 确定性过滤", "5,000 件", 760, "navy-tint"),
              ("向量召回 / 搜索引擎", "200 件", 620, "light"), ("决策模型 / Reranker 评价", "20 件", 480, "orange"),
              ("LLM 生成推荐说明", "5 件", 340, "dark")]
    for i, (lbl, val, ww, th) in enumerate(funnel):
        y = 104 + i * 78
        c.box((1040 - ww) / 2, y, ww, 58, f"{lbl}  ·  {val}", theme=th, rx=6, title_size=16.5)
        if i < 4:
            c.line(520, y + 58, 520, y + 76, stroke=ORANGE if th == "orange" else NAVY, sw=2, arrow="O" if th == "orange" else "N")
    c.save(str(SVG_DIR), fn)

    # 4-12: RAG comparison
    fn, code = reg(12, "传统 RAG 与 Decision-Augmented RAG", "双列架构对比", "决策增强 RAG 在检索前、路由、证据充分性与答案验证四个关口引入类型化判断。", "概念架构对比。现有 Advanced RAG 系统已经包含类似路由与验证机制，专用决策模型只是其中一种新的实现方案。")
    c = Canvas(code, "传统 RAG 与 Decision-Augmented RAG", "双列架构对比", "决策增强 RAG 在检索前、路由、证据充分性与答案验证四个关口引入类型化判断。", width=1040, height=690, brand=BRAND)
    cols = [("传统 RAG", ["用户问题", "向量检索", "Top-K 文档", "Reranker", "LLM 生成", "返回答案"], False),
            ("决策增强 RAG（Decision-Augmented）", ["用户问题", "检索必要性判断", "知识库路由", "检索 + Reranker", "证据充分性判断", "LLM 生成", "答案证据验证"], True)]
    for j, (head, arr, is_r) in enumerate(cols):
        x = 56 + j * 484
        cw = 444
        c.rect(x, 96, cw, 36, fill=ORANGE if is_r else NAVY, fo=0.10 if is_r else 0.07, stroke=ORANGE if is_r else NAVY, sw=1.2, rx=4)
        c.text(x + cw / 2, 120, head, size=16.5, fill=ORANGE if is_r else NAVY, weight=700, anchor="middle")
        for i, t in enumerate(arr):
            y = 148 + i * 68
            th = "orange" if (is_r and i in (1, 2, 4, 6)) else ("dark" if "LLM" in t else "light")
            c.box(x, y, cw, 48, t, theme=th, rx=6, title_size=16)
            if i < len(arr) - 1:
                c.line(x + cw / 2, y + 48, x + cw / 2, y + 66, stroke=ORANGE if th == "orange" else NAVY, sw=2, arrow="O" if th == "orange" else "N")
    c.save(str(SVG_DIR), fn)

    draw_bars(13, "公开检索重排序实验（平均 nDCG@10）", "排序基准对比", "Decider v1.3 取得 83.99 nDCG@10，支持特定排序能力，但不代表应全面替换 Reranker。",
              [("Decider v1.3", 83.99, "teal"), ("Qwen3-Reranker-8B", 82.18, "navy"), ("Jev 1.14", 81.75, "navy")],
              '研发方报告，后两项根据报告中的分差计算。证据支持特定任务下的排序能力，不代表所有 Reranker 都应该被替换。 <a class="ref" href="#r4-02">[R4-02]</a>',
              maxv=100, suffix="")

    draw_bars(14, "知识库答案证据验证", "证据校验分布", "待验证陈述（15 天无条件退货）与原文（7 天）存在 97% 证据矛盾，触发拦截修正。",
              [("证据支持", 1, "grey"), ("证据矛盾（触发拦截）", 97, "amber"), ("证据不足", 2, "grey")],
              "教学模拟概率，不是实际模型调用结果。", maxv=100, suffix="%")

    draw_flow(15, "决策增强型 GEO 工作台", "内容运营流水线", "焦橙色标注 6 个语义判断与质检节点；最终发布许可与真实性仍须独立规则把关。", [
        (t, d, "teal" if k else "light") for t, d, k in [
            ("关键词发现", "站点数据、行业词、真实用户查询", 0),
            ("关键词意图判断", "信息型、交易型、导航型、其他", 1),
            ("选题与内容价值评价", "需求匹配、已有内容重复、业务相关性", 1),
            ("素材与证据筛选", "资料相关性、来源可靠性、证据充分性", 1),
            ("内容规划与生成", "LLM 生成大纲、正文与页面", 0),
            ("多维内容质检", "语义质量、事实支持、品牌规范", 1),
            ("发布资格判断", "规则校验、人工审核、发布条件", 1),
            ("平台执行与数据监控", "CMS、Search Console、业务 API", 0),
            ("内容优化决策", "更新、合并、补充证据或保留", 1),
        ]
    ], "焦橙色为适合验证语义决策的节点。实际发布许可与真实性校验仍需独立业务规则。")

    draw_grid(16, "GEO 工作台的读、判、写、监控能力", "四象限能力图", "围绕 READ / DECIDE / WRITE / MONITOR 构建内容生产与持续优化闭环。", [
        ("READ · 数据读取", "网站、关键词、业务数据、公开资料", "light"),
        ("DECIDE · 语义决策", "分类、评价、质检、内容优化建议", "teal"),
        ("WRITE · 内容执行", "CMS 更新、授权发布、文章修改", "light"),
        ("MONITOR · 效果监控", "索引状态、曝光、点击、转化", "navy"),
    ])

    draw_bars(17, "Coding Agent 的动态技能路由", "技能路由概率", "geo-content-review 概率 94%；多技能协同场景应使用多标签或 Top-K 召回而非强制单选。",
              [("geo-content-review", 94, "teal"), ("geo-content-production", 3, "grey"), ("code-review", 2, "grey"), ("geo-distribution", 1, "grey")],
              "概率为教学模拟。实际任务可能需要多个技能，应使用多标签判断或候选召回与排序，而不是强制单选。", maxv=100, suffix="%")

    # 4-18: coding context funnel
    fn, code = reg(18, "Coding Agent 上下文筛选漏斗", "三层过滤漏斗", "确定性检索 + 语义召回 + 任务相关性决策层层压缩上下文，保留必要指令与依赖。", "本系列提出的组合架构。实际系统应保留强制加载的项目指令和必要依赖，不能由模型随意过滤。")
    c = Canvas(code, "Coding Agent 上下文筛选漏斗", "三层过滤漏斗", "确定性检索 + 语义召回 + 任务相关性决策层层压缩上下文，保留必要指令与依赖。", width=1040, height=580, brand=BRAND)
    c_funnel = [("完整代码仓库与知识资产", "", 920, "light"),
                ("第一层：确定性检索", "文件路径、关键字、AST 抽象语法树、依赖关系", 810, "light"),
                ("第二层：语义召回", "Embedding、向量检索、Reranker", 700, "navy-tint"),
                ("第三层：任务相关性决策", "相关、可能相关、无关", 590, "orange"),
                ("LLM Context（精简后的高信噪比上下文）", "", 480, "dark")]
    for i, (t, d, ww, th) in enumerate(c_funnel):
        y = 104 + i * 82
        c.box((1040 - ww) / 2, y, ww, 62, t, d if d else None, theme=th, rx=6, title_size=16, sub_size=13)
        if i < 4:
            c.line(520, y + 62, 520, y + 80, stroke=ORANGE if th == "orange" else NAVY, sw=2, arrow="O" if th == "orange" else "N")
    c.save(str(SVG_DIR), fn)

    draw_flow(19, "Decision-Enhanced Harness 插件架构", "插件分层架构", "通过统一决策服务将本地模型、云端决策 API 与 LLM 兜底能力解耦接入 Harness 宿主。", [
        ("DeepSeek Harness Host", "宿主与运行环境", "navy"),
        ("Decision Plugin 决策插件", "Intent Router · Skill Router · Context Selector · Result Verifier", "light"),
        ("Model Registry / Decision Policy", "模型注册与决策策略", "light"),
        ("Unified Decision Service", "统一决策服务", "teal"),
        ("本地模型 CPU / MLX · 云端 API · LLM", "Jev / Decider · 复杂判断兜底", "light"),
        ("Tool / Skill / Workflow", "实际业务执行与结果反馈", "light"),
    ], "第六章的候选工程设计。当前尚未核实全部 DSH 插件扩展点，也没有实际完成插件开发。")

    draw_flow(20, "具身智能的分层决策架构", "分层控制架构", "语义决策位于高层任务理解与底层运动控制之间；独立安全系统须全程监督拦截。", [
        ("任务目标", "将桌面上的指定物品移动到目标位置", "light"),
        ("Task Planner 任务规划器", "理解任务、拆解步骤", "navy"),
        ("Semantic Decision 语义决策", "识别目标、评价候选动作、判断任务状态", "teal"),
        ("Motion Planner 运动规划器", "轨迹规划、碰撞检测、运动学计算", "light"),
        ("Controller 实时控制器", "电机、传感器、闭环控制", "light"),
        ("Safety System 独立安全系统", "安全约束、保护机制、紧急停止（全程监督各层）", "navy"),
    ], "逻辑分层示意。独立安全系统应能够监督并拦截各层动作，不应被理解为只在最后执行一次检查。")

    draw_grid(21, "技术价值向商业价值的转化关系", "价值映射矩阵", "延迟、准确率、校准、吞吐、动态槽位与联合决策须经业务实验验证为真实 ROI。", [
        ("推理延迟降低", "业务响应速度改善；等待与处理时间减少", "light"),
        ("决策准确率提高", "错误流程减少；返工、投诉与人工成本降低", "light"),
        ("概率校准改善", "安全自动化覆盖扩大；人工审核工作量减少", "teal"),
        ("吞吐量提高", "单位时间任务增加；资源利用率提高", "light"),
        ("动态候选项支持", "业务配置更灵活；降低维护与接入成本", "light"),
        ("多问题联合决策", "减少重复计算；批量质检与分类成本降低", "navy"),
    ], "这些是需要通过实际业务实验验证的因果链路，而不是只要替换模型就必然发生的收益。")

    draw_flow(22, "决策模型产业链与创业切入位置", "产业链分层图", "个人与小团队宜优先切入 L3 中间件、L4 垂直质检产品与 L5 业务交付层（焦橙色）。", [
        ("L1 · 硬件与推理基础设施", "GPU、云算力、推理引擎", "navy"),
        ("L2 · 基础决策模型", "预训练、蒸馏、模型权重、训练数据", "navy"),
        ("L3 · Decision Service 决策中间件", "模型适配、决策协议、评测与策略", "teal"),
        ("L4 · 垂直行业决策产品", "客服质检、GEO 质检、Agent 路由", "teal"),
        ("L5 · 企业集成与业务服务", "业务交付、陪跑、数据与持续运营", "teal"),
    ], "焦橙色表示本系列建议个人开发者优先研究的产业链位置，而不是市场份额或盈利能力排名。")

    # 4-23: heatmap matrix
    fn, code = reg(23, "四类产品机会的初步评价", "矩阵热力图", "GEO 内容质检在数据便利性与风险控制上得分更均衡，AI 外呼质检与决策网关次之。", "主观研究评分，5 为更有利。外呼质检假设拥有合法授权的脱敏数据；GEO 质检假设使用自有站点和获授权的内容。")
    c = Canvas(code, "四类产品机会的初步评价", "矩阵热力图", "GEO 内容质检在数据便利性与风险控制上得分更均衡，AI 外呼质检与决策网关次之。", width=1040, height=540, brand=BRAND)
    cols_hm = ["外呼质检", "GEO 质检", "决策网关", "RAG 治理"]
    dims_hm = ["已有业务基础", "初期开发难度低", "数据获取便利性", "商业验证周期短", "长期技术复用价值", "初期风险较低"]
    vals_hm = [[5, 4, 3, 4, 4, 3], [5, 4, 5, 4, 4, 4], [4, 3, 4, 2, 5, 4], [4, 4, 3, 3, 4, 4]]
    for j, cn in enumerate(cols_hm):
        c.text(350 + j * 180, 120, cn, size=17, fill=NAVY, weight=700, anchor="middle")
    for i, dn in enumerate(dims_hm):
        y = 140 + i * 54
        c.text(240, y + 29, dn, size=15.5, fill=NAVY, weight=600, anchor="end")
        for j in range(4):
            v = vals_hm[j][i]
            x = 272 + j * 180
            if v == 5:
                fill, fo, tc = ORANGE, 0.92, PAPER
            elif v == 4:
                fill, fo, tc = NAVY, 0.80, PAPER
            elif v == 3:
                fill, fo, tc = NAVY, 0.22, NAVY
            else:
                fill, fo, tc = GRAY, 0.14, GRAY
            c.rect(x, y + 2, 156, 42, fill=fill, fo=fo, stroke="none", rx=5)
            c.text(x + 78, y + 29, f"{v} / 5", size=17, fill=tc, weight=700, anchor="middle")
    c.save(str(SVG_DIR), fn)

    # 4-24: dual-layer architecture
    fn, code = reg(24, "业务产品与技术底座的双层架构", "双层演进架构", "上层并行验证外呼质检与 GEO 质检产品，下层沉淀统一的 Decision Harness 共享底座。")
    c = Canvas(code, "业务产品与技术底座的双层架构", "双层演进架构", "上层并行验证外呼质检与 GEO 质检产品，下层沉淀统一的 Decision Harness 共享底座。", width=1040, height=460, brand=BRAND)
    c.box(64, 104, 436, 78, "AI 外呼质检产品", "客户意图、质量检查、跟进建议", theme="light", rx=6, title_size=18, sub_size=14)
    c.box(540, 104, 436, 78, "GEO 内容质检产品", "关键词、证据、质量与优化", theme="light", rx=6, title_size=18, sub_size=14)
    c.path("M282 182 V208 H758 V182 M520 208 V228", stroke=NAVY, sw=2, arrow="N")
    c.box(100, 232, 840, 82, "Decision Harness · 共享技术底座", "统一协议 · 模型适配器 · 评测引擎 · 概率校准 · 策略路由 · 执行治理", theme="orange", rx=6, title_size=18, sub_size=14)
    c.line(520, 314, 520, 336, stroke=ORANGE, sw=2, arrow="O")
    c.box(100, 340, 840, 56, "真实业务数据与 Bad Case 闭环（沉淀新规则、评测数据、决策技能与模型配置）", theme="dark", rx=6, title_size=16)
    c.save(str(SVG_DIR), fn)

    draw_flow(25, "Decision AI 行业应用与商业价值全景图", "行业应用全景图", "以业务决策单元为入口，串联多级计算、Harness 治理、商业 ROI 评估与数据迭代闭环。", [
        ("01 · 行业业务入口", "智能客服 / 外呼 / 电商 / 营销 / RAG / GEO / Coding / 办公 / 工业运维", "light"),
        ("02 · Business Decision Unit", "输入状态、任务问题、候选动作、评价标准", "light"),
        ("03 · 多级智能计算层", "Rule Engine / ML / BERT / Decision Model / Reasoning LLM", "teal"),
        ("04 · Decision Service", "类型化协议、模型注册、概率校准、策略路由", "light"),
        ("05 · Agent Harness", "Context · Memory · Tool · Skill · Workflow", "navy"),
        ("06 · 企业业务执行层", "CRM / ERP / CMS / API / MCP · 权限、操作、事务、人工审核", "light"),
        ("07 · 商业价值评估层", "成本 Cost · 效率 Efficiency · 质量 Quality · 风险 Risk · 转化 Conversion · 收益 ROI", "light"),
        ("08 · 业务数据与持续优化闭环", "真实结果 → Bad Case → Benchmark → Policy", "teal"),
    ], "整合前四章形成的行业参考架构，并非已完成的商业软件系统。")

    (ROOT / "source" / "manifest_fengliu.json").write_text(json.dumps(MANIFEST, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(MANIFEST)} brand-compliant SVGs in {SVG_DIR}")


if __name__ == "__main__":
    build_all()
