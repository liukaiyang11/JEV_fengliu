# 第五章：开源生态与真实项目深度拆解

## 5.0 本章导读

第一章建立认知，第二章理解底层架构，第三章建立评测选型方法，第四章分析行业应用。第五章研究现有开源工程，第六章将开发自己的 Decision Harness（决策智能体运行框架）。

本章重点不是罗列链接，而是核查权重、源码、运行机制、协议、许可证与二次开发价值。
<figure><a href="assets/fig01.svg" target="_blank"><img loading="lazy" src="assets/fig01.svg" alt="第五章研究全链路"></a><figcaption>图 5-1 · 第五章研究全链路（矢量重建，点击放大）</figcaption></figure>


| 等级 | 验收状态 | 标准 |
| --- | --- | --- |
| R0 | 项目发现 | 公开地址 |
| R1 | 文档核查 | 官方功能与接口 |
| R2 | 源码核查 | 关键源码与调用链 |
| R3 | 环境运行 | 实际安装和运行 |
| R4 | 业务集成 | 真实业务测试 |
| R5 | 生产验证 | 稳定性、安全及长期维护 |



## 5.1 全球决策模型开源生态地图

### 5.1.1 生态分层
决策模型开始形成模型、推理、接口、评测、应用的分层体系。Hugging Face 的 Decision Models 文档是统一调用研究入口。接口仍可能变化，不能假设所有模型兼容所有框架。
<figure><a href="assets/fig02.svg" target="_blank"><img loading="lazy" src="assets/fig02.svg" alt="全球决策模型工程生态地图"></a><figcaption>图 5-2 · 全球决策模型工程生态地图（矢量重建，点击放大）</figcaption></figure>

### 5.1.2 核心资产

| 项目 | 研究资产 | 优先级 |
| --- | --- | --- |
| TypeSafe Jev | 商业协议与 API | P0 |
| AutoTrust JEV-9B | 决策头与 LoRA | P0 |
| GEV-26B | MoE、多模态 | P1 |
| Perplexity Decider | 多问题与证据定位 | P0 |
| Cloudflare Clef | 托管服务 | P1 |
| Strands Decider | 轻量服务及训练 | P0 |
| Julia 1 | 亿级模型 | P0 |
| Transformers | 统一推理 | P0 |
| LangChain4j | 决策抽象 | P1 |
| JevBench | 基准评测 | P0 |
| DSH | 插件化框架 | P0 |

### 5.1.3 开放权重不等于完全开源
API 可用、开放权重、推理代码、训练代码、训练数据、可复现训练和商业许可必须分别核查。

## 5.2 TypeSafe Jev：统一决策协议

### 5.2.1 Chat API 与 Decision API
Chat API 生成文本或 JSON，Decision API 则明确 State（状态）、Questions（问题）及候选空间。两者都需要校验。
<figure><a href="assets/fig03.svg" target="_blank"><img loading="lazy" src="assets/fig03.svg" alt="Chat API 与 Decision API"></a><figcaption>图 5-3 · Chat API 与 Decision API（矢量重建，点击放大）</figcaption></figure>

### 5.2.2 四类决策原语

| 原语 | 含义 | 例子 |
| --- | --- | --- |
| Choice | 候选项选择 | Skill 选择 |
| Score | 有序等级评分 | 文章质量 |
| Noul | 二元判断 | 是否检索 |
| Locate | 证据定位 | 退款原文 |

内部协议示例（不是厂商官方请求格式）：
```json
{"request_id":"decision-001","state":{"text":"课程价格有点贵，下周再联系我吧。"},"questions":[{"id":"next_action","type":"choice","instruction":"选择后续处理方式","options":[{"id":"followup","label":"安排后续联系"},{"id":"review","label":"人工复核"}]}]}
```
### 5.2.3 概率语义
不能只返回 confidence。应记录概率分布、score_semantics、calibration_status、model_id、decision_status 与 execution_authorized。概率未校准不能当作真实正确率，模型不能自行授权。
### 5.2.4 接口趋同与适配器

| 服务 | 接口或调用 |
| --- | --- |
| TypeSafe | POST /v1/systemone |
| Strands | POST /v1/systemone |
| Perplexity | POST /v1/decisions |
| Cloudflare | Workers AI REST API |
| Julia | engine.predict() |
| Transformers | pipeline("decision") |


<figure><a href="assets/fig04.svg" target="_blank"><img loading="lazy" src="assets/fig04.svg" alt="统一协议与模型适配器"></a><figcaption>图 5-4 · 统一协议与模型适配器（矢量重建，点击放大）</figcaption></figure>



## 5.3 AutoTrust JEV / GEV：模型与源码

### 5.3.1 研究仓库
[AutoTrust JEV-9B](https://huggingface.co/autotrust/JEV-9B) · [GEV-26B-Decide](https://huggingface.co/autotrust/GEV-26B-Decide) · [Transformers JEV](https://huggingface.co/docs/transformers/main/model_doc/jev)。GEV 是独立研发的开放权重模型，不是 TypeSafe Jev 官方开源版本。
### 5.3.2 源码阅读路径
<figure><a href="assets/fig05.svg" target="_blank"><img loading="lazy" src="assets/fig05.svg" alt="JEV 源码阅读路径"></a><figcaption>图 5-5 · JEV 源码阅读路径（矢量重建，点击放大）</figcaption></figure>

### 5.3.3 关键组件

| 组件 | 职责 |
| --- | --- |
| JevConfig | 模型与决策头配置 |
| JevForDecision | 前向计算 |
| DecisionConfig | 决策任务协议 |
| AutoModelForDecision | 自动加载 |
| DecisionPipeline | 推理流程 |
| PEFT Adapter | 低秩适配权重 |

特定标记前的隐藏状态、线性投影与 Softcap（软截断）是值得对应第二章源码研究的机制。
### 5.3.4 GEV 双路径
<figure><a href="assets/fig06.svg" target="_blank"><img loading="lazy" src="assets/fig06.svg" alt="GEV 双路径推理"></a><figcaption>图 5-6 · GEV 双路径推理（矢量重建，点击放大）</figcaption></figure>

### 5.3.5 调用入口
```python
from transformers import pipeline
decide = pipeline("decision", model="autotrust/GEV-26B-Decide")
```
固定框架版本及模型 revision，检查适配器加载，保存原始结果，建立回归测试，分别验证视觉、思考及概率融合。当前未实测。

## 5.4 Perplexity Decider：证据级决策

### 5.4.1 模型资产
[完整版本](https://huggingface.co/perplexity-ai/pplx-decider-v1.3) · [Flash 版本](https://huggingface.co/perplexity-ai/pplx-decider-flash-v1.3)。原章记录完整版本为 27B、Apache 2.0、约 49 GiB BF16 权重、Python 3.12+ 与 CUDA；下载授权及具体版本仍需运行前复核。
### 5.4.2 Locate 的价值
<figure><a href="assets/fig07.svg" target="_blank"><img loading="lazy" src="assets/fig07.svg" alt="从单纯判断到证据级决策"></a><figcaption>图 5-7 · 从单纯判断到证据级决策（矢量重建，点击放大）</figcaption></figure>

### 5.4.3 字符区间实验
<div id="locate" class="experiment"></div>

Python 按 Unicode 码点索引，JavaScript 使用 UTF-16 代码单元。真实协议需要声明 offset_unit 并验证原文。
### 5.4.4 产品能力递进
Label（标签）→ Probability（概率）→ Evidence（证据）→ Policy（业务策略）。前三层属于模型服务，最后一层属于业务治理。

## 5.5 AWS Strands 与 Cloudflare Clef

### 5.5.1 Strands Decider
[官方仓库](https://github.com/strands-labs/strands-decider)。研究重点：模型、训练、概率校准、CPU/MPS/CUDA/MLX、本地 HTTP 服务和 Agent 集成。
### 5.5.2 源码目录
```text
src/strands_decider/
  schema.py
  confidence.py
  prompting.py
  modeling.py
  infer.py
  mps_kernels.py
  cpu_kernels.py
  mlx_engine.py
  server.py
  cli.py
  hf_export.py
```

<figure><a href="assets/fig08.svg" target="_blank"><img loading="lazy" src="assets/fig08.svg" alt="Strands 模型推理工程分层"></a><figcaption>图 5-8 · Strands 模型推理工程分层（矢量重建，点击放大）</figcaption></figure>

### 5.5.3 决策读出结构
Slot Head（槽位头）映射固定槽位；Pointer Head（指针头）根据候选表示计算匹配；Similarity Head（相似度头）比较表示。简化公式：
<div class="formula"><math display="block"><msub><mi>z</mi><mi>i</mi></msub><mo>=</mo><msup><mi>q</mi><mi>T</mi></msup><mi>W</mi><msub><mi>k</mi><mi>i</mi></msub></math><math display="block"><msub><mi>p</mi><mi>i</mi></msub><mo>=</mo><mfrac><msup><mi>e</mi><msub><mi>z</mi><mi>i</mi></msub></msup><mrow><msub><mo>∑</mo><mi>j</mi></msub><msup><mi>e</mi><msub><mi>z</mi><mi>j</mi></msub></msup></mrow></mfrac></math></div>
这只是通用示意，不是特定检查点的精确公式。
<figure><a href="assets/fig09.svg" target="_blank"><img loading="lazy" src="assets/fig09.svg" alt="槽位式与指针式决策头"></a><figcaption>图 5-9 · 槽位式与指针式决策头（矢量重建，点击放大）</figcaption></figure>

### 5.5.4 共享状态计算
<figure><a href="assets/fig10.svg" target="_blank"><img loading="lazy" src="assets/fig10.svg" alt="共享 State 推理"></a><figcaption>图 5-10 · 共享 State 推理（矢量重建，点击放大）</figcaption></figure>

### 5.5.5 Cloudflare Clef

| 模型 | 标称规模 | 输入 |
| --- | --- | --- |
| Clef | 27B | 文本、图像 |
| Clef-flash | 9B | 文本、图像 |
| Clef-omni | 30B / 约3B激活 | 文本、图像、音频、视频 |


<figure><a href="assets/fig11.svg" target="_blank"><img loading="lazy" src="assets/fig11.svg" alt="Cloudflare 决策服务集成"></a><figcaption>图 5-11 · Cloudflare 决策服务集成（矢量重建，点击放大）</figcaption></figure>

### 5.5.6 两种路线
Strands 优先研究本地服务、训练代码及运行控制；Clef 优先研究托管推理与云端集成。云端需要审查数据处理条件。

## 5.6 轻量本地决策模型：Mac 实验

### 5.6.1 候选清单

| 模型 | 规模 | 运行入口 |
| --- | --- | --- |
| Julia 1 | 144.3M | Python / ONNX |
| Qwen3.5-0.8B-decision | 0.8B | MLX 社区 |
| Strands Qwen3.5 | 2B | CPU / MPS / MLX |
| Strands Gemma 4 | E2B | 原生 Python |
| JEV-9B | 9B | Transformers |
| GEV-26B | 26B | 远程 GPU |

### 5.6.2 Lab 5-01：Julia 1
原章记录检查点 550.5 MiB、Python 3.11+、Apache 2.0。实际存储大小不等于理论量化权重。以下为未运行的原章实验入口；安装前检查代码、依赖与 revision。
```bash
mkdir julia-decision-lab && cd julia-decision-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install huggingface_hub
python -c "from huggingface_hub import snapshot_download; snapshot_download('SupersonicLabs/Julia-1', local_dir='Julia-1')"
python -m pip install -e ./Julia-1
```
```python
from julia import load_model
engine = load_model('Julia-1', device='cpu', strict_encoding=True, max_length=8192, head_length=512)
print(engine.predict(state='课程价格有点贵，下周再联系我吧。', questions={'followup_requested':{'type':'noul','instructions':'客户是否要求后续联系？'}}))
```
### 5.6.3 Lab 5-02：Strands 本地服务
<figure><a href="assets/fig12.svg" target="_blank"><img loading="lazy" src="assets/fig12.svg" alt="Mac 本地决策服务"></a><figcaption>图 5-12 · Mac 本地决策服务（矢量重建，点击放大）</figcaption></figure>

```bash
git clone https://github.com/strands-labs/strands-decider.git
cd strands-decider
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
strands-decider serve StrandsAgents/strands-decider-2B-qwen3.5-v1-2610 --device cpu --port 8099
```
```bash
curl http://127.0.0.1:8099/health
curl http://127.0.0.1:8099/ping
curl -X POST http://127.0.0.1:8099/v1/systemone -H 'Content-Type: application/json' -d '{"state":"客户希望下周再次联系。","questions":{"followup_requested":{"type":"noul","instructions":"客户是否要求后续联系？"}}}'
```
MLX 路径可以研究 `pip install -e ".[mlx]"` 与 `--device mlx`；先核实当前版本 CLI。
### 5.6.4 独立进程的理由
Python 与 Node.js 独立，方便重启模型、隔离故障、切换推理框架，但有 HTTP 开销。
### 5.6.5 官方 Mac 数据（原章记录）
<figure><a href="assets/fig13.svg" target="_blank"><img loading="lazy" src="assets/fig13.svg" alt="Strands Mac 内存报告"></a><figcaption>图 5-13 · Strands Mac 内存报告（矢量重建，点击放大）</figcaption></figure>

M4 Pro 48GB、BF16、v19 检查点。测量口径不同，不能外推 MacBook Air。
### 5.6.6 资源预算
<div id="memory" class="experiment"></div>

## 5.7 真实开源应用项目拆解

### 5.7.1 Jev RAG
[源码](https://github.com/aifabrice/jev-rag)。SQLite FTS5 全文检索与 BM25 召回，Jev 评价证据，LLM 生成。原章记录 NFCorpus 3,633 篇文档、323 查询；固定阈值 Passage Gate 未提高 nDCG@10。需消融实验，托管模型可能接收文档内容。
<figure><a href="assets/fig14.svg" target="_blank"><img loading="lazy" src="assets/fig14.svg" alt="Jev RAG 与传统向量 RAG"></a><figcaption>图 5-14 · Jev RAG 与传统向量 RAG（矢量重建，点击放大）</figcaption></figure>

### 5.7.2 n8n Jev Classification
[源码](https://github.com/khmuhtadin/n8n-nodes-jev-classification)。低代码分类、评分、二元判断及人工复核。
<figure><a href="assets/fig15.svg" target="_blank"><img loading="lazy" src="assets/fig15.svg" alt="低代码决策工作流"></a><figcaption>图 5-15 · 低代码决策工作流（矢量重建，点击放大）</figcaption></figure>

### 5.7.3 Strands Agent 工具拦截
[示例](https://github.com/strands-labs/strands-decider/tree/main/examples/strands)。工具调用前检查城市信息是否明确；不明确则要求补充。Agent 示例可能需要 Bedrock 凭据。
<figure><a href="assets/fig16.svg" target="_blank"><img loading="lazy" src="assets/fig16.svg" alt="工具执行前决策拦截"></a><figcaption>图 5-16 · 工具执行前决策拦截（矢量重建，点击放大）</figcaption></figure>

### 5.7.4 AnyJev
[源码](https://github.com/nokia-applied-research/AnyJev)。原章研究免训练转换及 Tacit 自蒸馏模型，适合成为优化 LLM 对照组。
<figure><a href="assets/fig17.svg" target="_blank"><img loading="lazy" src="assets/fig17.svg" alt="AnyJev 公平对照实验"></a><figcaption>图 5-17 · AnyJev 公平对照实验（矢量重建，点击放大）</figcaption></figure>

### 5.7.5 JevBench
[源码](https://github.com/Leanmcp/jevbench)。公共评测加中文垂直任务；核查任务覆盖和计分口径。
### 5.7.6 优先级
Strands 示例、AnyJev、Jev RAG、JevBench 为 P0；n8n 节点为 P1。均不能据本文认定已达到 R3。

## 5.8 Decision API 与推理框架

### 5.8.1 推理技术路线

| 框架 | 用途 | 限制 |
| --- | --- | --- |
| Transformers | 模型研究 | 实验接口 |
| PyTorch | 原生计算 | 自行服务化 |
| vLLM | GPU 并发 | 决策头适配 |
| ONNX Runtime | 跨平台 CPU | 完整计算图导出 |
| MLX | 苹果芯片 | 决策读出适配 |


<figure><a href="assets/fig18.svg" target="_blank"><img loading="lazy" src="assets/fig18.svg" alt="推理框架与业务服务"></a><figcaption>图 5-18 · 推理框架与业务服务（矢量重建，点击放大）</figcaption></figure>

### 5.8.2 适配器职责
请求转换、能力检查、上下文及候选限制、业务 ID 映射、概率校验、错误处理、版本与延迟元数据。缺失能力返回 unsupported_capability，不伪造证据。
### 5.8.3 注册表
```yaml
providers:
  - id: local-strands
    endpoint: http://127.0.0.1:8099/v1/systemone
    capabilities: {choice: true, score: true, noul: true, locate: false}
    status: pending_runtime_test
  - id: perplexity-decider
    endpoint: https://api.perplexity.ai/v1/decisions
    capabilities: {choice: true, score: true, noul: true, locate: true}
    status: pending_api_test
```
### 5.8.4 能力路由
<div id="capability" class="experiment"></div>

### 5.8.5 异常治理
<figure><a href="assets/fig19.svg" target="_blank"><img loading="lazy" src="assets/fig19.svg" alt="决策服务异常处理"></a><figcaption>图 5-19 · 决策服务异常处理（矢量重建，点击放大）</figcaption></figure>



## 5.9 DeepSeek Harness 扩展机制

### 5.9.1 配置与运行层级
<figure><a href="assets/fig20.svg" target="_blank"><img loading="lazy" src="assets/fig20.svg" alt="DSH 配置、插件与运行层级"></a><figcaption>图 5-20 · DSH 配置、插件与运行层级（矢量重建，点击放大）</figcaption></figure>

### 5.9.2 Cordis 服务
Context（上下文）、Service（服务）、Inject（依赖注入）、Event（事件）。ctx.decision 为拟开发服务，不是官方已有服务。
<figure><a href="assets/fig21.svg" target="_blank"><img loading="lazy" src="assets/fig21.svg" alt="Decision Plugin 与 Cordis"></a><figcaption>图 5-21 · Decision Plugin 与 Cordis（矢量重建，点击放大）</figcaption></figure>

### 5.9.3 三种集成深度
Tool：由 Agent 主动调用；Service：业务插件共享；Middleware：在生命周期中自动判断。先 Tool，再 Service，再 Hook。
### 5.9.4 Tool 原型（未编译）
```typescript
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'
export const name = 'decision-tool'
export const inject = ['tools']
export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'decide', description: 'Evaluate a semantic question',
    parameters: {state: {type:'string',required:true}, question:{type:'string',required:true}},
    output: {schema:{type:'string'}, render:(_args,value)=>[{type:'text',text:value}]},
    async execute(args) {
      const response = await fetch('http://127.0.0.1:8099/v1/systemone',{
        method:'POST',headers:{'Content-Type':'application/json'},
        signal:AbortSignal.timeout(3000),
        body:JSON.stringify({state:args.state,questions:{result:{type:'noul',instructions:args.question}}})
      })
      if (!response.ok) throw new Error(`Decision service error: ${response.status}`)
      return JSON.stringify(await response.json())
    }
  }))
}
```
### 5.9.5 Service 原型（未编译）
```typescript
import { Service, type Context } from '@deepseek-ai/cordis'
export default class DecisionService extends Service {
  constructor(ctx: Context) { super(ctx,'decision') }
  async decide(request: unknown): Promise<unknown> {
    const response = await fetch('http://127.0.0.1:8099/v1/systemone',{method:'POST',headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(3000),body:JSON.stringify(request)})
    if (!response.ok) throw new Error(`Decision request failed: ${response.status}`)
    return response.json()
  }
}
declare module '@deepseek-ai/cordis' { interface Context { decision: DecisionService } }
```
### 5.9.6 生命周期扩展点

| 扩展点 | 研究用途 |
| --- | --- |
| agent/pre-step | 步骤前 |
| agent/request | 模型请求 |
| agent/request-error | 异常 |
| tools/pre-execute | 执行前拦截 |
| tools/execute | 执行包装 |
| tools/post-execute | 结果处理 |
| tools/result | 结果观察 |
| session/event | 会话事件 |
| ctx.tools.guard() | 强制约束 |

事件可订阅不等于可修改参数，需核实当前版本类型。
### 5.9.7 Hook 与 Guard
<figure><a href="assets/fig22.svg" target="_blank"><img loading="lazy" src="assets/fig22.svg" alt="Hook 与确定性 Guard"></a><figcaption>图 5-22 · Hook 与确定性 Guard（矢量重建，点击放大）</figcaption></figure>

### 5.9.8 Bundle 与 Profile
```json
{"name":"dsh-decision-bundle","version":"0.1.0","private":true,"dsh":{"bundle":{"patch":"./cordis.patch.yml"}}}
```
这是清单草案，需补齐构建、依赖与入口。`dsh plugin --profile web add <package>` 是待核对安装入口；建议独立测试 Profile。
### 5.9.9 源码阅读地图
[DSH 仓库](https://github.com/deepseek-ai/deepseek-harness) · [架构](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/architecture.md) · [Service](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/develop/framework/service.md) · [Tool](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/develop/basic/tool.md) · [Cookbook](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cookbook/extension-cookbook.md)。

## 5.10 许可证与二次开发选型

### 5.10.1 开放程度

| 项目 | 权重 | 代码 | 许可证（原章记录） |
| --- | --- | --- | --- |
| TypeSafe | 未开放 | API | 商业条款 |
| AutoTrust | 开放权重或适配器 | 公开实现 | 按检查点核查 |
| Perplexity | 开放许可 | 原生运行时 | Apache 2.0 |
| Strands | 开放 | 训练与服务 | Apache 2.0，权重另查 |
| Julia | 开放 | Python / ONNX | Apache 2.0 |
| AnyJev | 复用基础模型 | 转换与推理 | Apache 2.0 |
| DSH | 不适用 | 源码 | MIT |

### 5.10.2 授权区别
MIT 通常保留版权及许可声明；Apache 2.0 含专利授权及声明义务。模型、数据、依赖和 API 条款需要分别审查。
### 5.10.3 Fork 与 Adapter
<figure><a href="assets/fig23.svg" target="_blank"><img loading="lazy" src="assets/fig23.svg" alt="开源复用路线"></a><figcaption>图 5-23 · 开源复用路线（矢量重建，点击放大）</figcaption></figure>

### 5.10.4 项目研究选型
<div id="ranking" class="experiment"></div>

优先 Julia 1、Strands Decider、DeepSeek Harness，再研究 AnyJev、Perplexity 和 GEV。

## 5.11 第六章工程方案准备

### 5.11.1 目标架构
<figure><a href="assets/fig24.svg" target="_blank"><img loading="lazy" src="assets/fig24.svg" alt="Decision Harness 目标工程架构"></a><figcaption>图 5-24 · Decision Harness 目标工程架构（矢量重建，点击放大）</figcaption></figure>

### 5.11.2 自主开发边界
复用主干、模型权重、推理服务及 DSH；自主开发协议、适配器、注册中心、业务策略、插件和垂直业务；公共评测复用并扩展。
### 5.11.3 Lab 5-03：离线协议验证
候选项一致性、有限数值、概率范围与总和校验；权限、风险、校准及阈值治理。
```python
import math
def validate_choice(options, probabilities):
    if len(options)<2 or len(set(options))!=len(options):
        raise ValueError('invalid candidates')
    if set(options)!=set(probabilities):
        raise ValueError('candidate mismatch')
    if any(isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or not 0<=v<=1 for v in probabilities.values()):
        raise ValueError('invalid probability')
    if not math.isclose(sum(probabilities.values()),1,abs_tol=1e-6):
        raise ValueError('invalid sum')
    return max(options,key=probabilities.get)
```
### 5.11.4 单元测试
原章 11 项离线测试；本包重建并重新执行同类测试。见 [实验源码](labs/test_contract.py) 和 [本次日志](labs/results.txt)。不代表真实模型运行或 DSH 编译。
### 5.11.5 策略模拟
<div id="policy" class="experiment"></div>

## 5.12 研究债务与实施计划

### 5.12.1 历史债务更新

| 编号 | 问题 | 状态 |
| --- | --- | --- |
| D10 | 决策头计算 | 部分完成 |
| D11 | 动态候选泛化 | 待实测 |
| D12 | 优化 LLM 对照 | AnyJev 入口明确 |
| D13 | 共享状态 | 源码路径明确 |
| D14 | 多问题干扰 | 待实测 |
| D15 | Head-only / LoRA | 待训练 |
| D16 | 蒸馏与校准 | 部分完成 |
| D19 | Mac 部署 | 待设备实测 |
| D20 | 真实模型调用 | 待运行 |
| D21 | 中文外呼 | 待实测 |
| D23 | GEO 质检 | 待业务验证 |
| D25 | 合法接口 | 未全部关闭 |
| D26 | DSH 扩展点 | 文档层验证 |
| D27 | 上下文成本 | 待系统实测 |
| D28 | 统一协议 | 部分完成 |
| D29 | 客户付费 | 待验证 |
| D30 | 现金流 | 待验证 |

### 5.12.2 新增债务

| 编号 | 问题 | 验收 |
| --- | --- | --- |
| D31 | 协议兼容 | 多适配器同请求 |
| D32 | Locate 区间 | 中文英文 Emoji |
| D33 | 版本依赖 | 可重复构建 |
| D34 | Bundle 安装 | 独立 Profile |
| D35 | 异常降级 | 超时与故障 |
| D36 | 权限分离 | 不可绕过 |
| D37 | 许可证及供应链 | 依赖清单 |
| D38 | 运行追踪 | 版本、延迟、结果 |


<figure><a href="assets/fig25.svg" target="_blank"><img loading="lazy" src="assets/fig25.svg" alt="第六章实施路线"></a><figcaption>图 5-25 · 第六章实施路线（矢量重建，点击放大）</figcaption></figure>



## 5.13 本章工程全景


<figure><a href="assets/fig26.svg" target="_blank"><img loading="lazy" src="assets/fig26.svg" alt="开源生态到自主工程资产"></a><figcaption>图 5-26 · 开源生态到自主工程资产（矢量重建，点击放大）</figcaption></figure>



## 5.14 十二条核心结论

1. 生态形成多层体系。
2. 权重、代码、数据和商业许可不同。
3. API 趋同但尚未完全统一。
4. JEV 适合槽位头研究，GEV 适合混合专家及快慢路径。
5. Locate 支持证据定位。
6. Strands 值得本地服务研究。
7. Julia 提供轻量模型入口。
8. AnyJev 提供优化 LLM 对照。
9. 增加决策组件不必然提升效果。
10. DSH 有工具、服务、事件和装配机制。
11. 模型不能取代权限。
12. 第六章重点为 Gateway 与 DSH 插件。

## A 项目资产库

<div id="registry" class="experiment"></div>

## B 工程目录与开发规范

```text
decision-model-research/
  docs/01–06
  research/{research-debt.yaml,source-registry.yaml,ERRATA.md}
  model-registry/{models.yaml,capabilities.yaml,hardware-matrix.yaml}
  ecosystem/{project-registry.yaml,license-registry.yaml,source-audit/}
  decision-gateway/{schemas,adapters,registry,router,policies,tests}/
  harness/dsh-decision-bundle/{package.json,cordis.patch.yml,src,tests}
  skills/{decision-model-evaluation,geo-content-review,sales-quality-review,rag-evidence-verification}/
  datasets/  benchmarks/  industry/  business/
  labs/chapter-05/  diagrams/chapter-05/  book/
```
### AGENTS.md 建议
区分模拟与实测；不把开放权重当完整开源；固定 revision；未验证指标 null；优先适配器而非改核心；所有结果校验；概率不可绕过权限；新增功能附测试；维护研究债务、来源和勘误；HTML 验证图表、公式及交互。

## C 核心术语

| 英文 | 中文 |
|---|---|
| Open Weights | 开放权重 |
| Inference Code | 推理代码 |
| Training Pipeline | 训练流水线 |
| Checkpoint | 检查点 |
| Revision | 版本提交 |
| Runtime | 运行时 |
| Adapter Pattern | 适配器模式 |
| Wire Schema | 传输模式 |
| Contract Validator | 协议校验器 |
| Capability Registry | 能力注册表 |
| Capability Router | 能力路由器 |
| Pointer Head | 指针头 |
| Slot Head | 槽位头 |
| Shared State Encoding | 共享状态编码 |
| Locate | 证据定位 |
| Span | 文本片段 |
| Offset | 偏移 |
| ONNX | 开放神经网络交换格式 |
| MLX | 苹果芯片机器学习框架 |
| MPS | 苹果GPU加速接口 |
| Service Abstraction | 服务抽象 |
| Dependency Injection | 依赖注入 |
| Context | 上下文 |
| Hook | 钩子 |
| Guard | 守卫 |
| Middleware | 中间件 |
| Bundle | 装配包 |
| Profile | 宿主配置 |
| Fork | 派生仓库 |
| Monorepo | 单体多包仓库 |
| Contract Test | 契约测试 |
| Regression Test | 回归测试 |
| Ablation Study | 消融实验 |

## D 学习自测

<div id="quiz" class="experiment"></div>

## E 参考资料与第六章预告

<div id="refs"></div>

### 第六章：从零构建 Decision Harness
需求分析 → 总体架构 → Julia/Strands 真实运行 → Decision Schema → FastAPI Gateway → Adapter/Registry → Policy → DSH 插件 → Bundle/Profile/Preset → GEO MVP → Skill → Benchmark → Trace → 部署验收 → 研究债务复盘。

**交付边界：** 本网页是第五章的结构化重建版本，保留主要知识点、26 张编号图、5 个交互实验、17 道自测和项目库；部分长段落、代码及图形布局经压缩重排，不是对话原文逐字导出。未复核所有历史外部链接、模型参数或许可证；真实模型及 DSH 仍未运行。