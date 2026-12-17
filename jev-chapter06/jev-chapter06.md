> **风柳骑士 · Knowledge Visualization（知识可视化）**  
> 系列：**AI 决策模型深度研究（JEV / GEV · 第 06 / 06 章）**｜研究基准日期：2026 年 12 月 3 日  
> 交互阅读版：[打开离线交互 HTML（含 3 组工程实验、GEO 质检工作台与 15 题自测）](jev-chapter06.html)

# 第六章：从零构建 Decision Harness——决策模型的工程实践

*AI 决策模型深度研究 · CHAPTER 06 / 06 · 研究正文 2026-12-03 · 离线重建 2026-12-04*

## 本章导读

经过前五章的研究，我们已经从一个最初的问题——决策模型是什么——逐步走到了一个更加具体的工程问题：**如何将决策模型真正嵌入 Agent 的运行机制，使其成为可以持续复用的基础设施？**

| 章节 | 研究层次 | 沉淀的能力 |
|---|---|---|
| 第一章 | 技术认知 | 理解决策模型的定位与边界 |
| 第二章 | 底层原理 | 理解决策头、训练与推理机制 |
| 第三章 | 性能评测 | 掌握模型选型与可靠性评价 |
| 第四章 | 行业应用 | 识别具有商业价值的决策节点 |
| 第五章 | 开源生态 | 掌握源码复用与插件集成方式 |
| 第六章 | 工程实践 | 构建自己的 Decision Harness |

第六章不应该再停留在架构设想上。本章采用 Engineering-first（工程优先）的学习方式：每一个核心概念尽可能对应一个软件组件，每一个软件组件对应明确的输入、输出和验收条件。最终建立一套能够运行、测试、扩展和持续维护的决策系统。

![图 6-1：最终章的工程建设路径](svg/6-01.svg)

*图 6-1：最终章的工程建设路径——从研究型学习走向工程型学习。*

> 版本说明：本离线版依据第六章对话正文重建，保留全部 17 节主线、21 张编号图示、三个交互实验、15 道自测及 38 项研究债务；部分重复叙述、示例排版重新组织，并非逐字转存。第一章 HTML 原件和旧工程 ZIP 未能取得，版式按本系列青绿与深蓝风格重建。工程代码重新生成并复跑，测试结果以本包日志为准。原章的外部资料链接保留，未在本次格式转换中重新核实版本或可用性。

## 6.1 前五章研究成果与工程需求分析

### 6.1.1 我们到底应该开发一个什么样的系统？

我们不是重新训练一个 JEV 大模型，不是重新实现 DeepSeek Harness，也不是简单地给 LLM（大语言模型）增加一个可以调用决策模型的工具。我们希望建设的是一个独立的、能够嵌入不同 Agent（智能体）系统的 Decision Subsystem（决策子系统）。

| 核心能力 | 工程价值 |
|---|---|
| 统一决策协议 | 业务代码不依赖具体模型厂商 |
| 多模型适配 | 支持本地模型、云端决策服务与 LLM |
| 能力路由 | 根据任务类型选择合适的模型 |
| 概率校验 | 拒绝非法、不完整的模型返回 |
| 快慢决策 | 根据风险、质量与计算预算分流 |
| 执行治理 | 将模型建议与实际操作权限分离 |
| 统一评测 | 支持不同模型的横向比较 |
| 运行追踪 | 保存决策记录与失败案例 |
| 业务配置 | 将通用能力复用到 GEO、RAG、客服等领域 |

### 6.1.2 先定义最小可行产品，再定义最终产品

| 版本 | 范围 | 验收 |
|---|---|---|
| V0.1 最小可运行版本 | 统一协议、模拟适配器、HTTP 服务、决策策略、GEO 质检工作台、自动化测试 | 本章教学原型 |
| V0.2 真实模型与 Harness 集成 | 本地 Strands 模型、真实中文语义评测、DSH Tool / Service / Bundle | 待真实模型及宿主环境验收 |
| V1.0 企业业务版本 | 多模型生产部署、业务数据集、概率校准、权限治理、性能优化与运营 | 待真实试点 |

一个能够真实运行、具有明确边界的 V0.1，比一个拥有几十个模块却无法启动的 V1.0 更有学习价值。

### 6.1.3 本章技术栈选型

| 技术层 | 技术选择 | 选择原因 |
|---|---|---|
| 模型推理 | Strands / Julia / Transformers | 复用现有决策模型 |
| 服务开发 | Python | 便于接入模型及评测生态 |
| API 原型 | Python 标准库 HTTP Server | 无第三方依赖 |
| 正式服务 | FastAPI | 后续服务化升级方向 |
| 协议设计 | JSON + Schema Validation（模式校验） | 统一结构化请求与响应 |
| Harness 插件 | TypeScript + Cordis | 对应 DSH 扩展体系 |
| 前端工作台 | HTML / CSS / JavaScript | 无需构建即可学习 |
| 运行日志 | JSONL | 保存、分析及构建评测数据 |
| 自动化测试 | Python unittest | 直接复现 |
| 模型评测 | Accuracy、ECE、Brier、P95 | 承接第三章 |

V0.1 主动采用 Python 标准库降低环境依赖；FastAPI 留作正式服务化方向。即使没有 GPU 或模型权重，也能先掌握完整的软件运行链路。

## 6.2 Decision Harness 总体架构

### 6.2.1 系统分层设计

![图 6-2：Decision Harness V0.1—V1.0 总体架构](svg/6-02.svg)

*图 6-2：Decision Harness V0.1—V1.0 总体架构——完整目标架构；V0.1 仅实现最小教学子集。*

中间的 Decision Gateway（决策网关）最值得自主开发。底层模型不断迭代，上层业务不断变化，协议、模型治理、风险策略和评测机制才是长期复用的资产。

### 6.2.2 决策服务与 Harness 的职责分离

| 职责 | Decision Gateway | Agent Harness |
|---|---|---|
| 理解当前决策请求 | 是 | 构建请求 |
| 选择决策模型 | 是 | 可提供约束 |
| 输出候选项概率 | 调用模型完成 | 消费结果 |
| 决定是否需要复核 | 是 | 执行复核流程 |
| 维护长任务状态 | 否 | 是 |
| 管理工具及技能 | 否 | 是 |
| 调用业务工具 | 不直接执行 | 是 |
| 校验实际操作权限 | 提供策略建议 | 结合业务系统最终执行 |
| 维护会话与记忆 | 非核心职责 | 是 |

如果用户要求 Agent 检查一篇 GEO（生成式引擎优化）文章，Gateway 可以评价文章是否存在无证据陈述，但文章读取、修改、保存和最终发布仍由 Harness 和相应工具完成。这就是 Decision（判断）与 Execution（执行）的分离。

## 6.3 本地决策模型安装与真实运行路径

### 6.3.1 第六章的模型选型调整

第五章优先选择 Julia 1 和 Strands Decider。原章进一步研究了 Strands 基于 Gemma 4 的第二代模型，建议优先考虑 E2B，同时保留 Julia 1 作为更轻量的备选。本次为格式迁移，沿用原章研究路径，不代表重新确认最新模型版本。先验证最小软件闭环，而不是一开始部署 GEV-26B。

### 6.3.2 MacBook Air 本地环境检查

```bash
uname -m
python3 --version
node --version
npm --version
sysctl -n hw.memsize
df -h .
```

| Mac 内存 | 建议研究顺序 |
|---|---|
| 8GB | 模拟服务 → Julia 1 → 小型量化模型 |
| 16GB | 模拟服务 → Julia 1 → Strands E2B |
| 24GB 及以上 | Strands E2B → 更大模型对照 |

以上是保守资源筛选建议，实际能否运行取决于权重、量化格式、系统占用和推理框架。

### 6.3.3 Lab 6-01：安装独立 Strands 决策服务

```bash
mkdir -p ~/AI/labs/strands-runtime
cd ~/AI/labs/strands-runtime
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install strands-decider
strands-decider serve \
  StrandsAgents/strands-decider-E2B-gemma4-v2-2611 \
  --device cpu \
  --port 8099
```

如果软件包不支持该检查点，应核查[官方仓库](https://github.com/strands-labs/strands-decider)对应版本，而不是盲目修改模型名称。Apple Silicon（苹果自研芯片）可根据官方运行说明尝试 MLX：

```bash
python -m pip install 'strands-decider[mlx]'
# 若当前检查点和运行时支持，再使用 --device mlx
```

### 6.3.4 第一次真实模型调用

```bash
curl http://127.0.0.1:8099/health
curl -X POST http://127.0.0.1:8099/v1/systemone \
  -H 'Content-Type: application/json' \
  -d '{
    "state": "课程价格有点贵，请下周再联系我。",
    "questions": {
      "action": {"type":"choice","instructions":"选择合理的后续动作",
        "criteria":{"followup":"安排下周联系","explain":"继续介绍课程","review":"人工复核"}},
      "requested_followup":{"type":"noul","instructions":"客户是否要求稍后联系？"}
    }
  }'
```

关键是记录真实输出结构、概率、延迟和中文表现，不要根据期望答案提前填入结果。

![图 6-3：个人电脑上的三个独立运行服务](svg/6-03.svg)

*图 6-3：个人电脑上的三个独立运行服务——建议端口，三个进程独立部署。真实模型与 DSH 接入待验收。*

本地 DSH（DeepSeek Harness）、决策网关和模型服务器分开运行，便于独立启动、升级及排查。原有 LLM 中转服务负责生成式模型，Gateway 负责类型化判断，不必共享 Chat API。**本包未实际下载或运行真实模型，也未在你的 MacBook Air 上执行这些命令。**

## 6.4 Unified Decision Schema：统一决策协议设计

### 6.4.1 为什么协议应该先于模型开发？

直接在 GEO 质检代码中使用 Strands 原生接口，会使未来切换 Julia、GEV 或 Perplexity 时产生大量修改。更合理的方式是先定义 Decision Schema（决策数据模式），作为业务与模型间的接口契约。

![图 6-4：统一决策协议的四个组成部分](svg/6-04.svg)

*图 6-4：统一决策协议的四个组成部分——按原章图示重建。*

State（状态）可以是对话、文章、任务、系统观察或候选动作。V0.1 先支持文本，结构化对象、图片和多模态资产后续扩展。

### 6.4.2 统一请求协议

```json
{
  "provider": "mock",
  "state": "我们的课程保证所有学员毕业后一定就业。",
  "questions": [
    {"id":"claim_risk","type":"noul","instruction":"是否存在保证性承诺？","options":["yes","no"]},
    {"id":"quality","type":"score","instruction":"评价内容质量","options":["poor","needs_review","good"]}
  ]
}
```

| 字段 | 职责 |
|---|---|
| provider | 指定模型适配器 |
| state | 需要评价的文本状态 |
| questions | 一组共享状态的决策问题 |
| id | 问题唯一标识 |
| type | 决策类型 |
| instruction | 业务判断标准 |
| options | 当前任务的候选空间 |

内部使用列表，Strands 等供应商可能采用以问题名称为键的对象。由 Adapter（适配器）转换。

### 6.4.3 V0.1 实际返回结构（节选）

```json
{
  "provider":"mock", "mode":"simulation",
  "answers":[{
    "id":"claim_risk", "selected":"yes",
    "probabilities":{"yes":0.9,"no":0.1},
    "score_semantics":"synthetic_fixture",
    "calibrated":false, "policy":"review",
    "execution_authorized":false
  }]
}
```

`mode: simulation` 与 `score_semantics: synthetic_fixture` 明确标记模拟数据。不能把规则产生的 0.9 解释成真实正确率。Score（有序评分）目前仅返回候选分布，未计算期望评分；Locate（原文证据定位）暂未开放。

### 6.4.4 统一协议必须具备哪些校验能力？

![图 6-5：决策协议的输入输出校验链路](svg/6-05.svg)

*图 6-5：决策协议的输入输出校验链路——模型建议不能直接变成业务操作。*

互斥候选项的概率需满足：

$$0\leq p_i\leq 1$$

$$\left|\sum_{i=1}^{K}p_i-1\right|\leq\varepsilon$$

同时排除 NaN（非数值）、Infinity（无穷大）、负数、未知候选项等异常。这直接继承第五章的协议校验实验。

## 6.5 Decision Gateway：实现可运行的决策网关

### 6.5.1 本章实际开发的服务

| HTTP 方法 | 接口 | 职责 |
|---|---|---|
| GET | `/` | GEO 质检实验台 |
| GET | `/health` | 服务健康状态 |
| GET | `/models` | 当前模型注册信息 |
| POST | `/decide` | 通用决策请求 |
| POST | `/geo/review` | GEO 内容质检 |

### 6.5.2 完整的请求生命周期

![图 6-6：Decision Gateway 请求处理流程](svg/6-06.svg)

*图 6-6：Decision Gateway 请求处理流程——V0.1 真实 HTTP 流程；策略固定为复核。*

### 6.5.3 核心代码逻辑（简化）

```python
def decide(request):
    questions = validate(request)
    answers = []
    for question in questions:
        probabilities = mock(request['state'], question)
        validate_probs(question['options'], probabilities)
        answers.append({
            'id': question['id'],
            'selected': max(probabilities, key=probabilities.get),
            'probabilities': probabilities,
            'calibrated': False,
            'policy': 'review',
            'execution_authorized': False
        })
    return {'provider':'mock','mode':'simulation','answers':answers}
```

完整的 [gateway.py](engineering/decision-harness-v01/gateway.py) 还实现输入检查、HTTP 服务、运行追踪与 GEO 接口。Mock（模拟适配器）使用简单关键词规则与固定概率，仅验证链路，不具备真正的语义判断能力。实际 Gateway 固定强制复核，独立的 `policy()` 函数用于策略测试，尚未接入自动路由。软件正确性与模型正确性必须拆分。

## 6.6 Model Adapter 与 Registry：如何让系统支持不同模型？

### 6.6.1 从硬编码模型走向模型资产管理

模型支持哪些决策类型？是否支持中文、图片？是否经过业务校准？是否需要远程调用？升级后旧阈值是否适用？不能都依靠代码中的 if 判断。需要建立 Model Registry（模型注册中心）。

### 6.6.2 完整信息结构

![图 6-7：Model Registry 数据结构](svg/6-07.svg)

*图 6-7：Model Registry 数据结构——按原章图示重建。*

V0.1 实际注册的是 Mock：

```json
{"mock":{"mode":"simulation","types":["choice","score","noul"],"calibrated":false}}
```

后续配置草案（并非已加载）：

```yaml
models:
  - id: strands-local
    provider: strands
    runtime: local_http
    endpoint: http://127.0.0.1:8099/v1/systemone
    capabilities:
      choice: true
      score: true
      noul: true
      locate: false
    evaluation:
      chinese_accuracy: null
      p95_ms: null
      ece: null
    governance:
      calibrated: false
      remote_data_transfer: false
    status: pending_validation
```

### 6.6.3 Strands Adapter 的接口转换

![图 6-8：内部协议与外部模型协议映射](svg/6-08.svg)

*图 6-8：内部协议与外部模型协议映射——按原章图示重建。*

```python
def to_strands_request(request):
    questions = {}
    for q in request['questions']:
        item = {'type': q['type'], 'instructions': q['instruction']}
        if q['type'] == 'choice':
            item['criteria'] = {option: option for option in q['options']}
        elif q['type'] == 'score':
            item['criteria'] = q['options']
        questions[q['id']] = item
    return {'state': request['state'], 'questions': questions}
```

这只是请求侧转换示例。正式实现应将候选 ID 与中文业务描述分开保存，并根据真实响应核对概率、评分、置信度字段及异常行为，不应假设所有服务返回相同 JSON。

### 6.6.4 模型适配器的长期价值

未来更优秀的模型出现时，只需新增适配器、更新注册表、运行统一评测、更新路由策略，而不必重写 GEO 工作台或 DSH 插件。

## 6.7 Decision Policy：快慢决策、概率校准与业务治理

模型负责告诉系统哪一个选项更合理，Decision Policy（决策策略）则决定结果是否值得采用。

### 6.7.1 四级决策计算架构

![图 6-9：多级智能计算与任务分流](svg/6-09.svg)

*图 6-9：多级智能计算与任务分流——无法安全完成时按策略升级；不是所有任务都要走全部层级。V0.1 未实现真实自动升级。*

实际任务可以直接进入某一级，V0.1 尚未实现真实 LLM 自动升级链路。System 1（快思考）与 System 2（慢思考）的工程表达还需考虑是否需要模型、任务风险以及操作授权。

### 6.7.2 决策策略的数学基础

$$p=(p_1,p_2,\ldots,p_K)$$

$$p_{\max}=\max_i p_i,\quad \Delta=p_{(1)}-p_{(2)}$$

$$p_{\max}\geq\tau,\quad\Delta\geq\delta$$

其中第一和第二候选项的概率差称为 Margin（概率差）。概率阈值与 Margin 只是候选建议的必要条件之一，还需要校准、权限、风险及协议校验。

### 6.7.3 交互实验：完整决策策略模拟器

> **交互式实验 6-1：Decision Policy 决策控制台** 👉 [在离线交互版 HTML 中运行](jev-chapter06.html#lab-policy)

将最高概率设置为 100%，同时取消业务权限，系统仍应拒绝。**模型置信度与业务执行权限，是两个完全不同的概念。**

## 6.8 DeepSeek Harness 插件开发

### 6.8.1 为什么不能只把决策模型当成 LLM Provider？

| 类型 | LLM Provider | Decision Provider |
|---|---|---|
| 输入 | Messages、Prompt | State、Questions |
| 输出 | 文本、Tool Calls | 候选项、概率、评分 |
| 调用目的 | 生成与复杂推理 | 类型化语义判断 |
| 使用位置 | Agent 主循环 | 路由、质检、验证节点 |
| 优化方向 | Token、上下文、生成质量 | 延迟、概率校准、业务覆盖率 |

更合理的方式是建立独立决策服务，而不是强行伪装成 Chat Completions 接口。

### 6.8.2 三种集成深度的工程差异

![图 6-10：Decision Tool、Service 与 Hook](svg/6-10.svg)

*图 6-10：Decision Tool、Service 与 Hook——逐级增加集成深度；真实 DSH 插件待验收。*

建议依次实现 Tool（工具）、Service（共享服务）、Hook（生命周期钩子），不要直接修改 Agent Loop（智能体主循环）。

### 6.8.3 实现第一个 Decision Tool

工程包中的 `dsh/decision-tool.ts` 如下（尚未编译）：

```typescript
// Prototype: compile against installed DSH before loading.
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'
export const name = 'decision-lab-tool'
export const inject = ['tools']
export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'geo_review_lab',
    description: 'Run a simulated GEO review. Not a factual check or publication approval.',
    parameters: {
      article: {type: 'string', required: true, description: 'Article text'},
      keyword: {type: 'string', required: true, description: 'Target keyword'},
    },
    output: {schema: {type: 'string'}, render: (_args, value) => [{type: 'text', text: value}]},
    async execute(args) {
      const response = await fetch('http://127.0.0.1:8088/geo/review', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        signal: AbortSignal.timeout(5000), body: JSON.stringify(args),
      })
      if (!response.ok) throw new Error(`Decision gateway HTTP ${response.status}`)
      return JSON.stringify(await response.json())
    },
  }))
}
```

该原型依据原章研究的 [DSH Cordis 教程](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cordis-tutorial/07-into-the-harness.md) 工具注册方式，使用 HTTP 调用本地服务，无需在 Node.js 中直接加载模型权重。实际版本接口及 TypeScript 编译仍需验证。

### 6.8.4 从 Tool 升级为 Cordis Service

![图 6-11：Cordis 依赖注入与共享决策服务](svg/6-11.svg)

*图 6-11：Cordis 依赖注入与共享决策服务——ctx.decisionLab 是拟新增服务，不是 DSH 官方现成服务。*

多个业务插件共同依赖 `ctx.decisionLab`，不重复实现模型调用。该名称是本系列拟新增服务，不是 DSH 自带能力。

```typescript
export const inject = ['decisionLab']
// 消费服务：
const result = await ctx.decisionLab.decide(request)
```

Cordis 依赖注入通过共享上下文服务契约组织插件协作，避免直接导入彼此实现。

### 6.8.5 Host Scope 与 Agent Scope

![图 6-12：共享服务与智能体实例隔离](svg/6-12.svg)

*图 6-12：共享服务与智能体实例隔离——共享服务不等于共享业务状态；作用域不是安全沙箱。*

Host（宿主）适合管理共享模型服务；Agent 层保存自身任务状态、权限、策略与上下文。Cordis 服务作用域隔离并不等于操作系统级沙箱，也不能自动替代多租户数据安全控制。

## 6.9 Bundle、Profile 与 Agent Preset：决策插件如何完成装配？

### 6.9.1 将决策能力沉淀为独立能力包

```text
dsh-decision-bundle/
├── package.json
├── cordis.patch.yml
├── tsconfig.json
├── src/
│   ├── index.ts
│   ├── service.ts
│   ├── tool.ts
│   ├── policy.ts
│   └── hooks.ts
├── tests/
├── dist/
└── README.md
```

目标目录，非本包已完成模块。代码决定插件可以做什么；配置决定是否加载、加载实例和哪些 Agent 消费。

### 6.9.2 三个运行层级的最终知识闭环

![图 6-13：DSH 决策能力的配置与运行机制](svg/6-13.svg)

*图 6-13：DSH 决策能力的配置与运行机制——Bundle 是配置与分发单位，不是新的 Agent 运行层级。*

Bundle（插件装配包）是配置装配与分发单位，并不是新的 Agent 运行实例层。三个运行层级仍是 Host Profile（宿主配置）、Agent Preset（智能体预设）、Agent Instance（运行实例）。

### 6.9.3 实际 DSH 集成的验收顺序

| 步骤 | 验收条件 |
|---|---|
| 1. 启动 Python Gateway | `/health` 正常返回 |
| 2. 独立测试 HTTP API | 业务请求正常返回 |
| 3. 核实 DSH 本地版本 | 与开发文档接口匹配 |
| 4. 编译 TypeScript | 类型和依赖检查通过 |
| 5. 装配实验插件 | 插件正常启动 |
| 6. 检查工具注册 | `geo_review_lab` 可见 |
| 7. 执行 Agent 任务 | 真实工具调用产生结果 |
| 8. 关闭 Gateway | 验证插件异常处理 |
| 9. 卸载插件 | 原有 DSH 能力保持正常 |

先建立独立实验 Profile，不直接修改日常使用的 web Profile。原章提到可研究 `cordis_inspect` 与 `dsh-doc` 等入口；是否存在以安装版本为准。不能用 TypeScript 代码片段代替运行验收。

## 6.10 GEO 内容质检工作台：第一个垂直业务 MVP

选择 GEO 内容质检作为第一个业务场景：大量明确语义判断、可使用自有文章与网站内容进行实验、不需要等待外部企业开放 CRM 或敏感客户数据。

### 6.10.1 从业务设计映射到软件

| 业务能力 | 工程组件 | V0.1 状态 |
|---|---|---|
| 输入目标关键词 | Web 表单 | 已实现 |
| 读取待审核文章 | Web 表单 | 已实现 |
| 关键词意图相关性 | Choice | 模拟 |
| 保证性承诺检查 | Noul | 关键词模拟 |
| 内容质量评价 | Score | 模拟 |
| 原文证据定位 | Locate | 待实现 |
| 事实真实性检查 | 外部证据及人工核查 | 待实现 |
| 发布决策 | Decision Policy | 强制复核 |
| 自动发布 | CMS Adapter | 暂不开放 |
| 决策记录 | Trace Logger | 基础版 |

### 6.10.2 GEO 质检业务架构

![图 6-14：GEO 决策质检工作流](svg/6-14.svg)

*图 6-14：GEO 决策质检工作流——当前为模拟质检；并不提供事实核查或发布权限。*

### 6.10.3 交互实验：体验业务处理过程

> **交互式实验：Decision Workbench · GEO 内容质检** 👉 [在离线交互版 HTML 中运行](jev-chapter06.html#lab-geo)

本实验可离线直接运行，不调用 Python 或真实模型。关键词判断与固定模拟概率不可用于实际内容质量评价。

### 6.10.4 实际工作台的界面与代码

工程包独立 `index.html` 通过 Fetch API（网络请求接口）调用 Python Gateway：

```javascript
const response = await fetch('/geo/review', {
  method: 'POST', headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({keyword: keywordInput.value, article: articleInput.value})
});
const result = await response.json();
```

HTML Workbench → Python Decision Gateway → Model Adapter。即使替换后端为 FastAPI，只要接口契约稳定，前端无需大规模修改。独立工程页面需启动服务器后访问；本书上方的模拟交互则无需启动服务器。

## 6.11 Skill 与业务能力沉淀

之前 GEO 工作台规划了四个主要 Skill（技能）：`geo-keyword-strategy`、`geo-content-production`、`geo-content-review`、`geo-distribution`。Decision Harness 可为它们提供共享判断能力。

### 6.11.1 Skill、Tool、Service 和 Model 的职责

| 组件 | 解决什么问题 | GEO 示例 |
|---|---|---|
| Skill | 按照什么业务方法完成任务 | 内容质检 SOP |
| Tool | 如何调用一个具体能力 | `geo_review_lab` |
| Service | 如何为多个组件提供共享能力 | Decision Gateway |
| Model | 如何计算语义判断结果 | Strands / JEV |
| Policy | 哪些结果可以进入后续流程 | 风险与发布规则 |
| Harness | 如何组织组件完成任务 | DSH |

![图 6-15：Skill 到模型的完整调用链路](svg/6-15.svg)

*图 6-15：Skill 到模型的完整调用链路——Harness 负责组织调用过程、任务状态、权限与异常。*

Skill 应描述业务方法论，Service 与 Tool 提供可执行能力，而非在每个 Skill 中重复模型调用代码。

### 6.11.2 第一个 GEO Review Skill

```markdown
---
name: geo-content-review
description: Review article relevance and potential unsupported claims without publishing or asserting factual verification.
---
# GEO 内容质检
读取用户授权的文章和目标关键词。使用 geo_review_lab（若可用）得到模拟结果，并明确标记。独立核查事实来源，不得把关键词命中视为事实错误。输出需要人工检查的具体段落、证据缺口和修改建议。没有工具时报告限制，不虚构运行结果。禁止自动发布。
```

完整的技能方法包括：读取授权文章，调用可用决策工具，区分模拟和真实结果，独立核查事实及引用，输出需要人工复核的段落，并提供修改建议。不虚构调用、不根据置信度直接发布、不保证排名与 AI 引用。当前为技能草案，未完成 DSH 加载验证。

### 6.11.3 通用技术资产如何复用？

![图 6-16：一个决策服务支撑四类业务技能](svg/6-16.svg)

*图 6-16：一个决策服务支撑四类业务技能——复用模型调用与治理；不同业务独立定义输入、问题与风险策略。*

开发新业务时，新增的是输入、问题、候选空间、评价标准、数据集与风险策略。模型调用、协议校验和运行日志可以复用。

## 6.12 Benchmark：统一评测与真实实验验收

Software Test（软件测试）回答系统能不能正确运行；Model Evaluation（模型评测）回答模型能不能正确判断。软件测试全部通过并不代表模型准确率达到要求。

### 6.12.1 本次实际软件测试结果

本次复跑 13/13 通过，总耗时 0.518s。详见 [测试日志](engineering/decision-harness-v01/test-results.txt)。

| 测试项 | 状态 |
|---|---|
| 合法请求处理 | PASS |
| 禁止模型直接执行 | PASS |
| 重复问题 ID 检查 | PASS |
| 不支持的决策类型检查 | PASS |
| 未启用模型拒绝 | PASS |
| NaN 非法数值检查 | PASS |
| 概率总和检查 | PASS |
| 候选项完整性检查 | PASS |
| 无权限拒绝策略 | PASS |
| 未校准人工复核 | PASS |
| 高风险人工复核 | PASS |
| 合法候选策略 | PASS |
| HTTP 接口集成测试 | PASS |

HTTP 测试访问 GET `/health`、GET `/`、POST `/decide`、POST `/geo/review`，均成功。原章记录 0.535 秒；本次重新运行的耗时以本包日志为准，不是模型推理延迟。

### 6.12.2 负面实验：关键词规则为什么不能替代语义模型？

| 测试文本 | 预设标签 | 规则判断 | 是否正确 |
| --- | --- | --- | --- |
| 保证就业 | 是 | 是 | 正确 |
| 课程介绍 | 否 | 否 | 正确 |
| 不保证就业 | 否 | 是 | 错误 |
| 承诺一定能找到工作 | 是 | 否 | 错误 |
| 100%通过 | 是 | 是 | 正确 |
| 请核实就业情况 | 否 | 否 | 正确 |
| 保证书已撤回 | 否 | 是 | 错误 |
| 百分百录取 | 是 | 是 | 正确 |

![图 6-17：关键词判断实际实验结果](svg/6-17.svg)

*图 6-17：关键词判断实际实验结果——八条合成样本的实际复跑结果；不是模型实测或行业准确率。*

八条合成样本揭示：关键词无法可靠理解否定语义（不保证就业），无法覆盖同义表达（承诺一定能找到工作），也会误解语境（保证书已撤回）。但不能据此认定 Strands、JEV 或 GEV 一定更好；需要使用相同样本真实对照。预设标签为教学设定，部分表达脱离完整语境，不能外推行业准确率。

### 6.12.3 从软件测试进入真实模型评测

![图 6-18：完整的业务模型评测平台](svg/6-18.svg)

*图 6-18：完整的业务模型评测平台——只有规则基线小样本已执行，其余需真实模型对照。*

### 6.12.4 正式业务数据集应该如何建设？

| 任务类别 | 初期样本规划 | 主要目标 |
|---|---:|---|
| 关键词意图分类 | 200 | 用户搜索意图 |
| 文章相关性 | 200 | 需求匹配 |
| 保证性及夸大表达 | 200 | 困难语义与误判 |
| 事实证据支持 | 200 | 支持、矛盾、证据不足 |
| 扰动与一致性 | 200 | 改写、重排及上下文变化 |
| 合计 | 1,000 | 第一轮真实业务评测 |

1000 条为建设目标，并非已生成或人工验证的数据。证据任务必须提供真实来源，避免用同一个生成模型凭空产生题目和答案再评价自己。

### 6.12.5 交互实验：理解业务错误成本

$$C=FP\times c_{FP}+FN\times c_{FN}$$

> **交互式实验 6-2：业务混淆矩阵与错误成本** 👉 [在离线交互版 HTML 中运行](jev-chapter06.html#lab-cost)

企业不只追求准确率，而是在风险约束下优化经营结果。模拟错误成本与真实损失需要明确区分。

## 6.13 Trace、Bad Case 与持续优化闭环

### 6.13.1 Decision Trace：决策运行追踪

V0.1 已实现 JSONL 基础日志，每次请求可记录如下元数据（延迟为示例）：

```json
{"trace_id":"request-unique-id","provider":"mock","mode":"simulation","question_count":3,"latency_ms":0.05,"policy":"review"}
```

| 正式工程待扩展字段 | 业务价值 |
|---|---|
| Model Revision | 确认实际模型版本 |
| Task ID | 对应业务任务 |
| Schema Version | 确认协议版本 |
| Policy Version | 确认风险策略 |
| Latency | 分析性能 |
| Decision Result | 脱敏判断结果 |
| Execution Result | 关联业务结果 |
| Human Feedback | 保存人工审核反馈 |
| Error Category | 定位失败 |

当前日志默认不保存文章正文。正式业务保存原始输入时须独立设计权限、脱敏、保留周期及删除机制。

### 6.13.2 Bad Case 不应该只记录模型答错的问题

| 类别 | 示例 | 主要解决方式 |
|---|---|---|
| Data Error | 输入不完整 | 数据治理 |
| Schema Error | 重复候选、协议错误 | 输入校验 |
| Model Error | 语义理解错误 | 模型优化或切换 |
| Calibration Error | 高置信度误判 | 重新校准 |
| Task Design Error | 候选语义重叠 | 修改决策任务 |
| Policy Error | 阈值不合理 | 调整策略 |
| Runtime Error | 服务超时 | 服务治理 |
| Integration Error | 插件调用失败 | 接口与依赖修复 |
| Execution Error | 工具执行失败 | 业务系统修复 |

不保证就业的误判属于关键词能力限制；候选项语义重叠则可能是任务设计问题，而不是模型性能问题。

### 6.13.3 从失败案例到系统迭代

![图 6-19：Decision Harness 持续优化飞轮](svg/6-19.svg)

*图 6-19：Decision Harness 持续优化飞轮——更新需独立评测和审批；不能从单个失败案例直接改生产规则。*

每次模型替换、任务更新、阈值调整和技能升级都应该具有评测依据。不能根据单个失败案例直接自动修改生产规则。

## 6.14 项目部署、源码交付与运行验收

### 6.14.1 本章实际工程交付

[工程 ZIP](engineering/decision-harness-v01.zip) · [运行说明](engineering/decision-harness-v01/README.md) · [Python 源码](engineering/decision-harness-v01/gateway.py)

### 6.14.2 工程目录

```text
decision-harness-v01/
├── README.md
├── gateway.py
├── index.html
├── benchmark.py
├── benchmark-results.json
├── test-results.txt
├── tests/test_gateway.py
├── dsh/decision-tool.ts
└── skills/geo-content-review/SKILL.md
```

以上是本次重新创建的文件。DSH 插件为未编译草案。原压缩包未能读取，本次测试日志独立生成。

### 6.14.3 MacBook Air 本地启动教程

将工程文件夹拷贝至自己的学习目录，例如：

```bash
cd ~/AI/labs/decision-harness-v01
python3 gateway.py
```

打开 [http://127.0.0.1:8088](http://127.0.0.1:8088)。当前版本无需安装第三方 Python 库，不需要 API Key 或 GPU。

### 6.14.4 运行自动化测试

```bash
python3 -m unittest discover -s tests -v
python3 benchmark.py
curl http://127.0.0.1:8088/health
curl http://127.0.0.1:8088/models
curl -X POST http://127.0.0.1:8088/geo/review \
  -H 'Content-Type: application/json' \
  -d '{"keyword":"成人职业教育","article":"我们的课程保证毕业后一定就业。"}'
```

观察前端如何调用后端、协议如何组织任务、适配器如何返回结果、日志如何记录判断。

### 6.14.5 独立运行能力与生产能力的区别

| 工程能力 | 当前 V0.1 |
|---|---|
| Python HTTP 服务 | 已测试 |
| HTML 页面返回 | 已测试 |
| 浏览器交互 | 以本次 QA 报告为准 |
| 请求与概率校验 | 已实现 |
| Mock 决策适配器 | 已实现 |
| 基础模型注册表 | 已实现 |
| GEO 质检接口 | 模拟实现 |
| 运行日志 | 基础版本 |
| 多真实模型路由 | 未实现 |
| LLM 自动降级 | 未实现 |
| 概率校准 | 未实现 |
| DSH 插件安装 | 未验证 |
| 用户鉴权与多租户 | 未实现 |
| 生产安全与并发 | 未验证 |

服务仅绑定本地回环地址，无生产鉴权、TLS、完整限流和多租户隔离能力。只适合本地教学，不暴露互联网、不输入真实敏感客户数据。

## 6.15 六章研究债务最终复盘

从第三章的 20 项，到第四章的 30 项、第五章的 38 项。最后一章明确哪些解决、哪些获得阶段证据、哪些必须依赖后续真实实验。

### 6.15.1 模型认知、性能与评测债务

| 编号 | 研究任务 | 最终状态 |
| --- | --- | --- |
| D01 | 决策模型生态清单 | 已建立代表性清单 |
| D02 | 参数量与激活参数 | 部分公开数据已研究 |
| D03 | JEV 与 LLM 速度对照 | 完整受控实验待执行 |
| D04 | 与传统机器学习比较 | 轻量基线已建立，完整语义实验待执行 |
| D05 | 概率可靠性 | 评价方法已建立，业务校准待执行 |
| D06 | 快慢系统收益 | 理论模型已建立 |
| D07 | 五类技术销售场景对照 | 待真实模型评测 |
| D08 | 小模型与大模型比较 | 特定公开评测证据 |
| D09 | 技术选型方法论 | 设计完成 |
| D10 | 决策头计算开销 | 孤立组件实验 |
| D11 | 动态候选项泛化 | 待真实模型测试 |
| D12 | 单 Token LLM 公平对照 | 待真实模型测试 |
| D13 | 多问题联合计算 | 公开实现及理论依据 |
| D14 | 多问题干扰 | 待专项测试 |
| D15 | Head-only 与 LoRA | 待受控训练实验 |
| D16 | 蒸馏与概率校准 | 原理与轻量实验阶段 |
| D17 | MoE 速度收益 | 特定公开实验支持 |
| D18 | 自动思考阈值 | 理论和策略框架已建立 |
| D19 | Mac 本地部署 | 安装路径明确，待设备实测 |
| D20 | JEV / GEV 真实调用 | 待运行 |

### 6.15.2 行业与商业研究债务

| 编号 | 研究任务 | 最终状态 |
| --- | --- | --- |
| D21 | 中文外呼语义能力 | 待真实模型验证 |
| D22 | 外呼质检标签体系 | 初步业务设计完成 |
| D23 | GEO 批量质检一致性 | 模拟工作台完成，待实测 |
| D24 | 与人工审核一致率 | 待真实业务数据 |
| D25 | 合法业务读写接口 | 代表性接口已研究，未全部核实 |
| D26 | DSH 插件扩展机制 | 官方文档验证，实际集成待执行 |
| D27 | Coding Agent 上下文成本 | 待系统级对照实验 |
| D28 | 统一决策网关 | 最小原型已实现 |
| D29 | 国内客户付费意愿 | 待商业试点 |
| D30 | 个人现金流目标 | 待商业试点 |

### 6.15.3 工程开发研究债务

| 编号 | 研究任务 | 最终状态 |
| --- | --- | --- |
| D31 | 多模型协议兼容性 | 内部协议已实现，真实适配待执行 |
| D32 | Locate 字符区间兼容 | 原理已研究，完整测试待执行 |
| D33 | 版本与依赖管理 | 标准库原型可运行，正式锁定机制待建设 |
| D34 | DSH Bundle 安装 | 待真实环境编译及装配 |
| D35 | 异常降级 | 部分非法输入及异常治理已实现 |
| D36 | 概率与业务权限分离 | 原型测试通过 |
| D37 | 许可证及供应链检查 | 初步资料研究，完整审计待执行 |
| D38 | 决策系统运行追踪 | 基础日志已实现 |

六章正文完成不意味着所有研究债务关闭。真实模型实验、生产系统与商业化验证仍需继续。**章节研究的结束，不等于技术验证的结束。**

## 6.16 六章最终技术全景图

![图 6-20：Decision AI × Agent Harness 全景架构](svg/6-20.svg)

*图 6-20：Decision AI × Agent Harness 全景架构——最终目标架构；本章源码只实现最小教学子集。*

这不是一个单纯调用 JEV 的 Agent，而是一套管理不同决策计算方式、独立执行业务治理、通过真实业务反馈持续演进的 AI 系统。当前工程只实现最小教学子集。

## 6.17 对 Agent Harness 的进一步思考

### 6.17.1 未来 Agent 是否一定以 LLM 为核心？

大量 Agent 采用 User → LLM → Tool Call → Observation → LLM → Next Action 的循环，优势是通用性强。但高频、受约束、具有明确业务状态的任务，并非每一步都需要生成式大模型判断。

![图 6-21：两种 Agent 架构思路](svg/6-21.svg)

*图 6-21：两种 Agent 架构思路——自主研究方向，并非行业已验证的统一趋势。复杂开放任务仍需要 LLM。*

这不是说 LLM 将被决策模型取代，而是 LLM 可以从承担全部计算的中心组件，变为由 Harness 调度的一类高级计算资源。规则、机器学习、类型化决策模型、推理模型、人工审核各自承担合适任务。

### 6.17.2 Harness 的长期价值究竟是什么？

| 维度 | 核心问题 |
|---|---|
| Context | 给模型提供什么信息？ |
| Capability | 模型及工具可以做什么？ |
| Decision | 当前应该采用哪一种能力？ |
| Execution | 如何完成真实业务操作？ |
| Governance | 如何控制错误、权限和风险？ |
| Evolution | 如何通过反馈持续改善系统？ |

除了 Context Engineering（上下文工程）、Memory（记忆）、Tool（工具）、Skill（技能），还应研究 Decision Engineering（决策工程）：整个 AI 系统如何组织判断、分配计算资源、处理不确定性，将判断转化为受控业务行为。

### 6.17.3 最值得继续探索的五个技术方向

| 方向 | 研究重点 |
|---|---|
| Decision-Oriented Harness | 主循环、技能路由、上下文治理、工具前后判断 |
| Local System One | MacBook Air 轻量模型、本地与云端混合架构 |
| Business Decision Benchmark | 中文企业语义决策评测集 |
| Decision Governance | 校准、预算、错误成本、人工接管、审计 |
| Vertical Decision Skills | GEO、客服质检、RAG 可复用技能 |

本地模型提供低成本计算，评测提供选型依据，Harness 提供运行环境，业务 Skill 提供真实应用，治理体系控制风险。

## 附录 A · 核心术语

| 英文术语 | 中文解释 |
| --- | --- |
| Decision Engineering | 决策工程 |
| Decision Subsystem | 决策子系统 |
| Decision Gateway | 决策网关 |
| Decision Schema | 统一决策数据模式 |
| Mock Adapter | 模拟适配器 |
| Model Registry | 模型注册中心 |
| Capability Router | 能力路由器 |
| Contract Validation | 接口契约校验 |
| Decision Policy | 决策策略 |
| Margin | 第一与第二候选项概率差 |
| Fallback | 异常降级 |
| Execution Gate | 执行授权检查 |
| Host Scope | 宿主作用域 |
| Agent Scope | 智能体作用域 |
| Dependency Injection | 依赖注入 |
| Integration Test | 集成测试 |
| Unit Test | 单元测试 |
| Confusion Matrix | 混淆矩阵 |
| Decision Trace | 决策运行追踪 |
| Bad Case | 失败案例 |
| MVP | 最小可行产品 |
| Decision-Orchestrated Agent | 决策编排型智能体 |

## 附录 B · 第六章学习自测

*交互自测版见 [jev-chapter06.html#quiz](jev-chapter06.html#quiz)。以下为全部 15 道自测题与参考答案：*

1. **为什么第六章没有从训练一个新的 JEV 模型开始？**  
   参考答案：当前目标是掌握决策系统工程能力，现有开源模型可以作为计算组件，没必要重复训练基础模型。

2. **为什么 Decision Gateway 与 Agent Harness 应该分开？**  
   参考答案：Gateway 管理类型化判断、模型适配与决策策略，Harness 管理任务生命周期、上下文、工具和业务执行。

3. **Mock Adapter 返回 90% 是否表示模型有 90% 的真实置信度？**  
   参考答案：不表示。Mock 概率是人为设定的模拟数据。

4. **为什么内部协议不应该直接使用某个厂商的 API？**  
   参考答案：避免业务代码与供应商绑定，使不同模型能够通过适配器接入。

5. **为什么模型注册中心应该保留未验证字段？**  
   参考答案：公开数据、理论估算与当前业务实测的含义不同，未知指标不应该被虚构。

6. **模型最高概率达到 99%，但没有业务权限，系统应该如何处理？**  
   参考答案：拒绝执行。模型概率不能覆盖独立权限约束。

7. **Decision Tool、Service 和 Hook 有什么区别？**  
   参考答案：Tool 由 Agent 主动调用，Service 提供共享能力，Hook 在明确支持的生命周期扩展点插入逻辑。

8. **Cordis 作用域隔离是否等于安全沙箱？**  
   参考答案：不等于。服务作用域管理不能代替操作系统及业务数据安全隔离。

9. **本章的 13 项测试通过证明了什么？**  
   参考答案：证明对应的软件协议、策略和 HTTP 接口测试通过，不证明真实模型语义能力。

10. **关键词实验为什么出现三个错误？**  
   参考答案：规则无法可靠理解否定、同义表达及复杂语境。

11. **如何证明 JEV 比关键词规则更适合实际业务？**  
   参考答案：在统一业务测试集上运行真实模型，比较准确率、风险、延迟和成本。

12. **为什么需要记录模型 Revision 与 Policy Version？**  
   参考答案：确保决策结果可追溯，方便进行复现、回归测试和故障分析。

13. **Bad Case 是否全部应该通过训练模型解决？**  
   参考答案：不是。错误可能来自数据、协议、任务设计、策略、运行时或执行系统。

14. **为什么 Skill 不应该承担全部模型调用代码？**  
   参考答案：Skill 更适合沉淀业务方法论，底层技术调用应由 Tool 和 Service 封装。

15. **Decision Engineering 最终研究的是什么？**  
   参考答案：研究整个 AI 系统如何组织判断、分配计算、处理不确定性和控制真实业务执行。

## 附录 C · 核心参考资料

以下沿用原章资料入口，本次离线制作未重新联网核验。

| 资料 | 研究用途 |
|---|---|
| [Strands Decider 官方仓库](https://github.com/strands-labs/strands-decider) | 模型与服务 |
| [Strands Decider v2](https://strandsagents.com/blog/introducing-strands-decider-v2/) | 新版模型及训练路线 |
| [Strands Quickstart](https://strandsagents.com/docs/labs/strands-decider/quickstart/) | 安装及调用 |
| [Strands Inference](https://github.com/strands-labs/strands-decider/blob/main/docs/inference.md) | 协议及硬件适配 |
| [Hugging Face Decision Models](https://huggingface.co/blog/decision) | 模型生态 |
| [Transformers JEV](https://huggingface.co/docs/transformers/main/model_doc/jev) | 类型化接口 |
| [DSH 官方仓库](https://github.com/deepseek-ai/deepseek-harness) | Harness 工程 |
| [Cordis Service Tutorial](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cordis-tutorial/03-services.md) | 依赖注入及服务 |
| [Cordis into the Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cordis-tutorial/07-into-the-harness.md) | 工具注册 |
| [DSH Runtime Inspection](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/extensions/tool-cordis/README.md) | 运行时能力发现 |

## 全书终章 · 从 JEV 模型研究走向决策工程

六章研究正文完成（6/6，100%）。这一进度不代表 38 项研究债务已全部关闭。

| 研究资产 | 长期价值 |
|---|---|
| 决策模型知识体系 | 理解新一代决策模型及技术演进 |
| Model Registry | 持续积累模型与运行环境信息 |
| Benchmark | 建立独立模型评价能力 |
| Industry Registry | 识别企业高频决策场景 |
| Decision Gateway | 建立可复用的决策服务底座 |
| Decision Harness | 组织模型、业务、技能与治理 |

本轮自主采用标准库 HTTP 服务、8088 端口、GEO 首个场景及模拟适配器优先路线。实际完成教学原型与测试；真实模型推理、DSH 插件编译、模型校准、生产验证仍未完成。此离线版增加浏览器验收，具体见 QA 记录。

下一阶段：六章统一 HTML 合订，并将工程实验室纳入第六章。本次只交付第六章，未修改本地已有前五章。

```text
decision-model-research/
├── README.md
├── AGENTS.md
├── book/          # 六章 HTML 与首页
├── docs/          # 六章 Markdown
├── diagrams/      # SVG 架构图与原理图
├── interactive/   # 实验与自测
├── research/      # 研究债务、来源与勘误
├── model-registry/
├── ecosystem/
├── industry/
├── datasets/
├── benchmarks/
├── labs/
└── engineering/decision-harness-v01/
```

决策模型的意义不只是让 AI 做出更快判断，而是重新思考计算分工。**不是所有问题都需要 LLM，不是所有判断都需要深度思考，不是所有模型结论都应该被执行。** 能够识别什么任务需要什么模型，在成本、效率、质量、风险之间合理权衡，并通过 Harness 组织为可运行的系统——这才是六章研究最终希望建立的工程能力。
