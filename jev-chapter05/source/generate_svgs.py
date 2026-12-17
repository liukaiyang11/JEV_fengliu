#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all 26 brand-compliant SVGs for JEV Chapter 05 using fengliu-knowledge-viz svg_core."""

import json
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

FIG_SPECS = [
    (1, "第五章研究全链路", "研究路线图", "从生态盘点、协议与源码审计到运行集成，沉淀第六章 Decision Harness 实施蓝图。",
     ["Ecosystem Mapping|生态资产梳理", "Protocol Analysis|协议与数据结构", "Source Code Analysis|模型与源码", "Runtime Integration|推理及本地运行", "Harness Extension|插件与服务", "Reuse Strategy|许可证与复用", "Engineering Blueprint|第六章实施蓝图"]),
    (2, "全球决策模型工程生态地图", "生态分层图", "模型、推理、接口、评测与应用五层体系已初具雏形，跨层兼容性仍须逐一实测。",
     ["模型层|TypeSafe、AutoTrust、Perplexity、Clef、Strands、Julia", "推理层|Transformers、vLLM、PyTorch、ONNX、MLX", "接口层|Decision Pipeline、REST API、Adapter、MCP", "评测层|Typed Decisions、Decision Index、JevBench", "应用层|Agent 路由、客服、RAG、GEO、AI Coding"]),
    (3, "Chat API 与 Decision API", "协议对比图", "Decision API 显式约束状态、问题与候选空间，但仍须叠加业务策略与权限校验。",
     ["Chat API|自然语言 → LLM → 文本或 JSON → 解析", "Decision API|状态与候选项 → Decider → 概率分布", "业务策略|输出校验、权限、审核"]),
    (4, "统一协议与模型适配器", "适配器架构图", "通过 Unified Decision API 与独立 Adapter 屏蔽厂商接口差异并保留能力边界。",
     ["业务应用|Agent Harness", "Unified Decision API|请求、响应、能力与错误", "Adapter|TypeSafe、Perplexity、Strands、Julia、LLM", "Runtime|真实模型服务；保留能力差异"]),
    (5, "JEV 源码阅读路径", "源码审计路径", "沿配置、模板、主干与 LoRA、决策头到 Pipeline 逐层审计，再接入统一业务适配器。",
     ["Model Config|主干、隐藏维度、槽位", "Decision Config|问题与输出", "Tokenizer / Template|输入编码", "Backbone + LoRA|主干与低秩适配", "Decision Head|读取隐藏状态、计算分数", "Pipeline|预处理、前向、结果转换", "Business Adapter|接入统一服务"]),
    (6, "GEV 双路径推理", "双路径架构图", "共享 Gemma 4 26B-A4B 混合专家主干，按任务路由至快速决策或深度推理路径。",
     ["Decision Request|文本、图片、问题、候选项", "Template + Processor|输入组织", "Gemma 4 26B-A4B|共享混合专家主干", "System 1 / System 2|快速决策 / 生成与复杂推理", "Decision Result|融合依赖具体运行时"]),
    (7, "从单纯判断到证据级决策", "证据决策链路", "Noul 给出真假判断，Locate 定位原文证据区间，最终由业务策略决定人工复核。",
     ["客户对话|销售称保证毕业后找到工作", "Noul|是否存在保证性承诺？", "Locate|定位对应原文", "Policy|人工复核，不自动作出合规结论"]),
    (8, "Strands 模型推理工程分层", "工程分层架构", "Strands Decider 将协议、提示词、推理调度、硬件内核与置信度处理清晰分层解耦。",
     ["接口层|schema.py / server.py", "输入层|prompting.py", "调度层|infer.py / mlx_engine.py", "计算层|modeling.py", "硬件层|cpu_kernels.py / mps_kernels.py", "结果层|confidence.py"]),
    (9, "槽位式与指针式决策头", "读出结构对比", "Slot Head 面向固定槽位投影，Pointer Head 计算候选匹配，评测须覆盖选项重排。",
     ["Slot Head|问题隐藏状态 → 固定线性投影 → A/B/C", "Pointer Head|问题与候选表示 → 匹配计算 → 候选分数", "评测|选项重排、动态候选泛化"]),
    (10, "共享 State 推理", "共享状态架构", "同一客户对话仅编码一次，随后共享状态并发完成多问题意图、评分与路由判断。",
     ["State|完整客户对话", "Shared State Encoding|共享状态编码", "Q1 / Q2 / Q3|意图、评分、路由", "Answers|统一结果"]),
    (11, "Cloudflare 决策服务集成", "云端集成架构", "通过 Cloudflare Workers 直接调用 Workers AI 托管的 Clef 系列模型接入业务流。",
     ["Web / Agent|应用入口", "Cloudflare Workers|业务接口", "Workers AI|Clef / Flash / Omni", "Decision Result|业务工作流"]),
    (12, "Mac 本地决策服务", "本地部署架构", "以独立 Python HTTP 进程隔离模型运行时，便于故障隔离、重启与跨语言调用。",
     ["Python / TypeScript / DSH|客户端", "HTTP|127.0.0.1:8099", "Strands Server|独立 Python 进程", "CPU / MPS / MLX|硬件运行时", "模型权重|2B 级"]),
    (13, "Strands Mac 内存报告", "内存对比图", "M4 Pro 48GB / BF16 报告口径：MLX 单请求约 3.8–4.9 GiB，批次 16 增至 9.5 GiB。",
     ["MLX 单请求|3.8–4.9 GiB", "MPS 单请求|4.2–6.3 GiB", "MPS 批次16 × 1024 Token|9.5 GiB"]),
    (14, "Jev RAG 与传统向量 RAG", "RAG 路线对比", "词法路线用 SQLite FTS5 + BM25 替代向量库召回，再由 Jev 评价证据并辅助拒答。",
     ["向量路线|切分 → Embedding → 向量召回 → Reranker", "词法路线|切分 → SQLite FTS5 → BM25 → Jev 评价", "LLM|生成答案；证据不足时拒答"]),
    (15, "低代码决策工作流", "工作流集成图", "在 n8n 等低代码编排中接入动态分类与阈值分流，低置信工单转入人工复核。",
     ["Webhook|业务工单", "Jev Classification|动态类别和阈值", "分流|财务、技术、销售、人工复核"]),
    (16, "工具执行前决策拦截", "安全拦截链路", "在工具执行前触发语义检查，参数不明确时先要求补充信息而非盲目调用。",
     ["Agent|提议工具调用", "Before Tool Call|语义检查", "Decision Model|参数是否明确", "分流|继续调用或补充信息"]),
    (17, "AnyJev 公平对照实验", "基准对照架构", "固定主干、任务与硬件，将 JSON LLM、AnyJev 与专用 Decider 置于同一基准对照。",
     ["统一业务输入|相同基础模型、任务和硬件", "三组对照|JSON LLM / AnyJev / 专用 Decider", "Benchmark|准确率、P95、校准、成本、重排"]),
    (18, "推理框架与业务服务", "服务分层图", "业务应用仅面向统一 Decision API，由适配器层按需对接不同推理框架与硬件后端。",
     ["业务应用|DSH / n8n / LangGraph", "Decision API|业务接口", "Adapter + Runtime|模型适配", "Hardware|CPU / CUDA / Metal / MPS"]),
    (19, "决策服务异常处理", "容错治理流程", "输入校验、能力匹配、超时限流保护、概率/证据校验与降级复核构成五道防线。",
     ["请求|输入模式校验", "能力匹配|不支持则拒绝", "模型调用|超时、网络、限流", "结果校验|候选、概率、证据", "策略|权限、风险、降级或复核"]),
    (20, "DSH 配置、插件与运行层级", "宿主分层架构", "Host Profile 定义形态，Bundle 负责插件装配，Agent Preset 驱动实际实例运行。",
     ["Host Profile|启动产品形态", "Bundle|可分发插件装配，不是独立运行层", "Agent Preset|工具、指令、模型与插件", "Agent Instance|实际执行"]),
    (21, "Decision Plugin 与 Cordis", "插件服务架构", "基于 Cordis 依赖注入体系扩展拟新增服务 ctx.decision，赋能各类垂直业务插件。",
     ["Cordis Context|服务注册、作用域及依赖", "共享服务|ctx.llm / ctx.tools / ctx.agents / 拟新增 ctx.decision", "业务插件|Tool Router、GEO Review、RAG Verify、Quality Monitor"]),
    (22, "Hook 与确定性 Guard", "双层防护机制", "Decision Hook 负责语义风险初判，Deterministic Guard 强制保障权限、路径与沙箱安全。",
     ["Agent|提议工具操作", "Decision Hook|语义风险初判", "Deterministic Guard|权限、路径、沙箱、白名单", "处理结果|允许下一步或拒绝、审核"]),
    (23, "开源复用路线", "复用策略对比", "遵循「能用插件不改核心、能用 HTTP 不改推理引擎」原则，优先 Adapter 而非 Fork。",
     ["Fork|派生完整仓库，持续维护上游合并", "Adapter|独立适配器，保持上游核心不变", "选择原则|能用插件不改核心；能用 HTTP 不改推理引擎"]),
    (24, "Decision Harness 目标工程架构", "目标工程全景", "以 Decision Gateway 与 DSH Bundle 为自主核心，向上支撑垂直业务、向下解耦多模型运行时。",
     ["业务工作台|GEO / 外呼 / RAG / Agent 路由", "DeepSeek Harness|Runtime、Tool、Skill、Memory", "Decision Bundle|Tool、Service、Hook、Guard", "Decision Gateway|Protocol、Registry、Router、Policy、Calibration、Fallback", "Adapter|Julia、Strands、AnyJev、Perplexity、GEV、LLM", "Runtime|CPU / MLX / Transformers / vLLM / API", "评测治理|Benchmark、Trace、Bad Case、Risk-Coverage、Human Review"]),
    (25, "第六章实施路线", "迭代路线图", "分五个 Sprint 依次打通真实模型运行、统一网关、DSH 插件、GEO MVP 与可靠性评测。",
     ["Sprint 1|真实模型运行", "Sprint 2|统一决策服务", "Sprint 3|DSH 插件集成", "Sprint 4|GEO 质检 MVP", "Sprint 5|性能与可靠性评测"]),
    (26, "开源生态到自主工程资产", "资产转化全景", "借力全球开源模型与推理引擎，沉淀自有网关、Harness 插件与持续优化数据闭环。",
     ["资源|Julia、Strands、GEV、Decider、Clef、AnyJev", "推理|CPU、PyTorch、MLX、vLLM、API", "自主核心|Unified Decision Gateway", "Harness|Cordis Service、Tool、Hook、Bundle", "行业|GEO、Sales QA、RAG、Routing", "业务|读取、判断、审核、执行、反馈", "持续优化|Trace → Bad Case → Benchmark → Policy → Release"]),
]


def build_all():
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for n, title, tag, takeaway, items in FIG_SPECS:
        code = f"5–{n:02d}"
        fn = f"5-{n:02d}.svg"
        manifest[f"fig{n:02d}"] = {"file": fn, "code": code, "fig_num": f"图 5-{n}", "title": title, "tag": tag}

        if n == 13:
            # Render Mac memory report as a crisp horizontal bar chart
            c = Canvas(code, title, tag, takeaway, width=1040, height=370, brand=BRAND)
            bars_13 = [("MLX 单请求（3.8–4.9 GiB）", 4.9, "orange"), ("MPS 单请求（4.2–6.3 GiB）", 6.3, "navy"), ("MPS 批次 16 × 1024 Token", 9.5, "dark")]
            bx, bw = 310, 560
            for i, (lbl, v, th) in enumerate(bars_13):
                y = 114 + i * 62
                c.text(bx - 16, y + 23, lbl, size=15.5, fill=NAVY, weight=650 if i == 0 else 500, anchor="end")
                c.rect(bx, y + 4, bw, 28, fill=NAVY, fo=0.07, stroke="none", rx=4)
                fill = ORANGE if th == "orange" else (NAVY if th == "dark" else GRAY)
                c.rect(bx, y + 4, bw * (v / 10.0), 28, fill=fill, stroke="none", rx=4)
                c.text(bx + bw + 14, y + 23, f"{v:g} GiB", size=16, fill=ORANGE if th == "orange" else NAVY, weight=700)
            c.save(str(SVG_DIR), fn)
            continue

        rh, gap = 60, 22
        top_pad, bot_pad = 102, 82
        h = top_pad + len(items) * rh + (len(items) - 1) * gap + bot_pad
        c = Canvas(code, title, tag, takeaway, width=1040, height=h, brand=BRAND)
        bx, bw = 110, 820
        for i, raw in enumerate(items):
            a, b = raw.split("|", 1) if "|" in raw else (raw, "")
            y = top_pad + i * (rh + gap)
            is_last = (i == len(items) - 1)
            is_hl = is_last or ("Decision Gateway" in a) or ("Decision API" in a) or ("Locate" in a) or ("Decision Head" in a) or ("Unified Decision" in a) or ("自主核心" in a)
            theme = "orange" if is_hl else ("dark" if i == 0 else "light")
            c.box(bx, y, bw, rh, a, b if b else None, theme=theme, rx=6, title_size=16.5, sub_size=13.5)
            if not is_last:
                st = ORANGE if theme == "orange" else NAVY
                c.line(520, y + rh, 520, y + rh + gap - 3, stroke=st, sw=2, arrow="O" if st == ORANGE else "N")
        c.save(str(SVG_DIR), fn)

    (ROOT / "source" / "manifest_fengliu.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} brand-compliant SVGs in {SVG_DIR}")


if __name__ == "__main__":
    build_all()
