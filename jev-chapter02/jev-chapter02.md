> **风柳骑士 · Knowledge Visualization（知识可视化）**  
> 系列：**AI 决策模型深度研究（JEV / GEV · 第 02 / 06 章）**｜研究基准日期：2026 年 11 月 30 日  
> 交互阅读版：[打开离线交互 HTML（含 7 组实时模拟实验与 12 题自测）](jev-chapter02.html)

# 第二章：JEV 底层架构与训练机制

*AI 决策模型深度研究 · 从 JEV 技术原理、行业应用到 Agent Harness 工程实践*

## 本章导读

第一章完成了决策模型的技术定位：JEV 并不是独立于机器学习和深度学习之外的新算法体系，而是一条面向通用语义判断、类型化输出和高频业务决策的专用模型路线。本章要回答：为什么部分模型只需一次前向传播就能完成决策？底层同样采用 Transformer，JEV 与 LLM 的区别在哪里？为什么可以在运行时动态指定候选项？如果自己训练一个决策模型，应该训练哪些参数、使用什么数据、如何设计损失函数？

| 研究对象 | 可以研究的内容 | 公开信息限制 |
|---|---|---|
| TypeSafe Jev | 产品接口、决策类型、公开评测 | 完整内部架构和训练细节未公开 |
| AutoTrust JEV / GEV | 开放权重、决策头、基础模型、推理实现 | 完整训练过程仍有待核实 |
| 通用类型化决策模型 | 数学原理、训练方法、工程实现 | 不同模型实现并不统一 |

本章以开放权重模型与 Hugging Face Transformers 的公开实现为研究入口，不将它们等同于 TypeSafe 原版 Jev。原章参考资料见附录 C；本 HTML 版本未重新开展外部资料核验，模型版本相关的事实与接口应以对应检查点和官方文档为准。所有示意图和交互概率均为教学构造，除明确列出的合成数据实验外，不是实际模型测量结果。

## 2.1 Transformer：JEV 与 LLM 共享的技术底座

### 2.1.1 从一个最重要的问题开始

假设我们已经拥有一个训练完成的 Qwen 大语言模型，现在希望把它改造成专门负责业务决策的模型。我们是否需要重新设计整个 Transformer？通常不需要。一个已经完成大规模预训练的语言模型，本身就具备文本理解、语义表示、上下文关联和一定的逻辑判断能力。

真正需要改变的，主要是三个方面：**模型如何接收决策任务、如何读取内部语义表示、如何输出和优化决策结果。**

![图 2-1：生成式模型与类型化决策模型](svg/2-01.svg)

*图 2-1：生成式模型与类型化决策模型*

### 2.1.2 Transformer 主干网络到底在计算什么？

假设输入是一段客户对话：“课程价格有点贵，我想再考虑一下，下周再联系我吧。” Tokenizer（分词器）首先将文本转换为 Token ID（词元编号），随后通过 Embedding（嵌入层）转换为高维向量。

$$X\in\mathbb{R}^{L\times d}$$

其中 L 表示输入序列 Token（词元）数量，d 表示 Hidden Size（隐藏层维度）。经过多层 Transformer 计算后，模型输出 Hidden State（隐藏状态）矩阵：

$$H=f_\theta(X),\qquad H\in\mathbb{R}^{L\times d}$$

![图 2-2：自然语言如何变成隐藏状态矩阵](svg/2-02.svg)

*图 2-2：自然语言如何变成隐藏状态矩阵*

模型在生成任何文字之前，就已经通过隐藏状态获得输入内容的内部表示。价格敏感、暂缓购买、客户要求后续跟进等信息，可能以分布式特征存在于隐藏状态中。JEV 所要做的，是通过适当的读取方式和训练目标将这些表示转换成业务决策。

### 2.1.3 Attention（注意力机制）为什么与决策有关？

经典注意力计算如下，Q 是查询向量、K 是键向量、V 是值向量、M 是 Attention Mask（注意力掩码）。

$$\mathrm{Attention}(Q,K,V)=\mathrm{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}+M\right)V$$

![图 2-3：客户表达与候选动作之间的语义关联](svg/2-03.svg)

*图 2-3：客户表达与候选动作之间的语义关联*

注意力机制允许模型关联客户表达、业务问题和候选动作的信息。但注意力权重并不等于因果解释；部分 JEV / GEV 基础模型还使用混合注意力或专家网络，不能把标准 Transformer 示意当成所有模型的逐层实现。

## 2.2 输入协议：JEV 如何把业务问题转换成模型输入？

### 2.2.1 理解 State 与 Questions

普通 LLM 通常用 Message（消息）与 Prompt（提示词）组织输入，而类型化决策模型更强调状态和决策问题。

| 对象 | 中文解释 | 作用 |
|---|---|---|
| State | 当前状态 | 提供判断所需事实与上下文 |
| Questions | 决策问题集合 | 定义判断对象与输出类型 |
| Instructions | 判断指令 | 定义决策标准 |
| Criteria | 候选项或评分标准 | 限定输出空间 |

可以将它理解为 `decide(state, questions) -> decisions`。传统函数的内部逻辑由程序员编写，而这里部分判断逻辑由神经网络完成。延续第一章的教育销售案例，我们希望同时判断客户是否希望后续联系、购买意向处于哪个等级、下一步应该采取什么动作。

```json
{
  "state": {
    "conversation": "课程价格有点贵，我再考虑一下，下周联系我吧。",
    "customer_stage": "试听邀约",
    "discount_available": false,
    "contact_permission": true
  },
  "questions": {
    "followup_requested": {
      "type": "noul",
      "instructions": "客户是否明确希望后续联系？"
    },
    "purchase_intent": {
      "type": "score",
      "criteria": ["明确拒绝", "暂无需求", "存在潜在兴趣", "正在考虑购买", "明确准备购买"]
    },
    "next_action": {
      "type": "choice",
      "criteria": {
        "A": "继续介绍产品",
        "B": "创建跟进任务",
        "C": "转接人工",
        "D": "结束联系"
      }
    }
  }
}
```

以上为概念性业务协议，不是所有 JEV SDK 的真实请求格式。

### 2.2.2 Decision Template：决策模板如何工作？

LLM 通过 Chat Template（聊天模板）将消息转换为序列，决策模型则进一步编码状态、问题类型、判断标准、候选项以及结果读取位置。

```text
STATE:
课程价格有点贵，我再考虑一下，下周联系我吧。
QUESTION 1: type = noul
客户是否明确希望后续联系？ false / true
<|mark|>
QUESTION 2: type = score
0 = 明确拒绝; 1 = 暂无需求; 2 = 存在潜在兴趣
3 = 正在考虑购买; 4 = 明确准备购买
<|mark|>
QUESTION 3: type = choice
A = 继续介绍产品; B = 创建跟进任务
C = 转接人工; D = 结束联系
<|mark|>
```

这是教学序列，不是官方模板的逐字复现。公开 JEV 实现中使用标记来指定决策读取位置；确切的标记与偏移以版本源码为准（R2-01）。

### 2.2.3 Mark（读取位置标记）的作用

![图 2-4：决策问题与隐藏状态读取位置](svg/2-04.svg)

*图 2-4：决策问题与隐藏状态读取位置*

普通生成模型通常读取最后一个位置的隐藏状态预测下一个词元。支持多问题联合输入的模型可以读取多个指定位置。例如，当读取位置定义为标记之前时：

$$h_1=H_{m_1-1},\quad h_2=H_{m_2-1},\quad h_3=H_{m_3-1}$$

其中 m 表示标记位置。这使一次联合计算能够产生多个待处理的决策表示。不过 API 多问题请求也可能在内部拆开计算。

### 2.2.4 为什么这对开发者很重要？

![图 2-5：决策请求的完整转换链路](svg/2-05.svg)

*图 2-5：决策请求的完整转换链路*

Decision Schema（决策数据模式）验证输入类型和范围，Decision Template（决策模板）完成序列化，Tokenizer 生成 Token IDs、Mask 与读取位置，模型完成语义计算，Answer Parser（结果转换器）恢复业务字段与概率。即使基础网络相同，输入模板、选项编码和决策头不同，也会影响效果。未来构建决策服务时，应该将 Schema 与 Template 纳入版本管理。

## 2.3 Decision Head：决策头究竟是如何设计的？

### 2.3.1 普通 LLM 的语言模型输出头

设 Transformer 输出隐藏向量 h，LM Head（语言模型输出头）将它映射到词表空间：

$$h\in\mathbb{R}^{d},\qquad z=W_{\mathrm{lm}}h+b_{\mathrm{lm}}$$

$$W_{\mathrm{lm}}\in\mathbb{R}^{V\times d}$$

V 为 Vocabulary Size（词表大小）。假设隐藏维度 4096、词表 150000，则输出头权重矩阵约含 6.14 亿个元素。若输入 Embedding 与输出头共享权重，不能重复计入总参数。

$$150000\times4096=614400000$$

### 2.3.2 JEV 的专用决策头

决策任务可能只需要一小组 Verbalizer（标签映射词）：false、true、0 至 5、A 至 P。原章以公开 JEV 的典型 24 槽位设计说明：

| 类型 | 槽位数量 | 对应行索引 |
|---|---:|---|
| Noul | 2 | 0—1 |
| Score | 6 | 2—7 |
| Choice | 16 | 8—23 |
| 合计 | 24 | 0—23 |

这是特定配置的设计，不是所有决策模型的候选项上限。线性决策头将隐藏向量直接映射为槽位分数：

$$z=W_{\mathrm{decision}}h+b,\qquad W_{\mathrm{decision}}\in\mathbb{R}^{24\times4096}$$

$$24\times4096+24=98328$$

![图 2-6：语言模型输出头与决策头的参数结构](svg/2-06.svg)

*图 2-6：语言模型输出头与决策头的参数结构*

**JEV 的决策头可以非常小，但整个 JEV 模型仍可能非常大。** 真正承担自然语言理解的主要还是数十亿参数的预训练主干网络。以上参数量仅比较输出层，不是全模型加速比。

### 2.3.3 交互实验：决策头的参数量到底有多大？

> **交互式实验 2-1：输出头参数量计算器**  
> 只比较输出头矩阵参数，不等于整模型推理加速比。  
> 👉 [在离线交互版 HTML 中运行实验 2-1](jev-chapter02.html#lab-1)

### 2.3.4 一个线性层为什么能够完成复杂决策？

复杂语义理解不是线性层单独完成的。主干网络已经将信息编码进隐藏状态，决策头更类似 Readout（读出层）。用三维向量和三组权重演示：

![图 2-7：隐藏状态到候选动作概率的计算](svg/2-07.svg)

*图 2-7：隐藏状态到候选动作概率的计算*

设 h=(0.8, 0.6, 0.9)，W 的三行分别为 (0.1,0.3,0.1)、(0.4,0.2,1.2)、(0.2,0.1,-0.3)。忽略偏置，结果为：

$$z=Wh=(0.35,\ 1.52,\ -0.05)^\top$$

$$p_i=\frac{e^{z_i}}{\sum_j e^{z_j}}$$

Softmax（归一化指数函数）将分数转换为概率。真实隐藏状态通常为数千维，不能将每个维度直接解释为一个业务特征。

### 2.3.5 决策头一定要复杂吗？

原章引用《Small Heads, Strong Decisions: A Controlled Study of Typed-Decision Models》（R2-07）中的作者报告：在其指定 Qwen3-0.6B 基础模型与数据条件下，不同读出层的域内准确率约 81.3%—82.0%；余弦相似度头约 50 万参数，联合 Schema 头约 2700 万参数；小型余弦头推理时间约为复杂头的一半。该数值为原章摘录，未在本次排版时重新核验或复现。

对于我们自己训练模型，更合理的路线是先建立简单线性头或相似度头作为 Baseline（基线），再验证复杂结构是否真的有价值。

## 2.4 Choice、Score、Noul 的底层计算机制

### 2.4.1 共享决策头与 Active Slots（有效槽位）

![图 2-8：24 个决策槽位的分区结构](svg/2-08.svg)

*图 2-8：24 个决策槽位的分区结构*

假设模型得到 24 个 Logits（未归一化预测分数）。Noul 使用第 0—1 行；Score 有五级时从第 2 行起取五个；Choice 有四项时从第 8 行起取四个。在有效槽位内进行归一化：

$$p_i=\frac{e^{z_i}}{\sum_{j\in A_{\mathrm{active}}} e^{z_j}}$$

### 2.4.2 动态候选选项到底是如何实现的？

![图 2-9：固定类别与动态候选槽位](svg/2-09.svg)

*图 2-9：固定类别与动态候选槽位*

固定 BERT 分类头常将输出类别与业务含义绑定。例如 0 代表销售、1 代表财务、2 代表技术；新增类别通常需要改变训练方案。槽位式决策模型则可以在一次请求中定义 A/B/C 对应部门，在另一次请求中对应创建订单/查询库存/申请退款。模型学习的是结合上下文评价当前槽位含义，而非单纯记忆固定类别。

这种能力不是槽位本身创造的，而来自预训练语义理解、候选描述、任务编码、多样化训练与损失优化的共同作用。

### 2.4.3 Choice 与候选动作空间

假设四个候选动作 A={a1,a2,a3,a4} 的 Logits 是 [0.8,2.6,0.3,-0.2]。通过下面的互动直接观察概率如何改变。

> **交互式实验 2-2：Choice 的 Logits → Softmax**  
> 只模拟数学计算。所有选项错误时仍可能出现高概率，须设置拒绝判断路径。  
> 👉 [在离线交互版 HTML 中运行实验 2-2](jev-chapter02.html#lab-2)

即使所有选项均不正确，Softmax 仍会产生总和为 1 的分布。业务必须考虑“其他”“无法判断”“需要人工审核”等逃逸选项，不能强迫模型永远在错误选项中选择一个。

### 2.4.4 Noul 与 Sigmoid（逻辑函数）的关系

二元 Softmax 可写成两个 Logits 差值的 Sigmoid：

$$p_{\mathrm{true}}=\frac{e^{z_{\mathrm{true}}}}{e^{z_{\mathrm{true}}}+e^{z_{\mathrm{false}}}}$$

$$p_{\mathrm{true}}=\sigma(z_{\mathrm{true}}-z_{\mathrm{false}}),\qquad \sigma(x)=\frac{1}{1+e^{-x}}$$

它与传统逻辑回归在数学形式上有相通之处，但输入表示来自大型预训练网络，判断问题也可以在运行时变化。

### 2.4.5 Score 为什么不能完全当作普通分类？

Score 等级存在 Ordinal（有序）关系。真实等级为 4 时，预测为 3 与预测为 0 的严重程度不同。普通交叉熵并不直接体现类别距离，因此可以引入专门的有序概率损失（见 2.7）。

## 2.5 推理机制：为什么 JEV 能够减少自回归生成？

### 2.5.1 普通 LLM 的两个计算阶段

| 阶段 | 中文解释 | 主要工作 |
|---|---|---|
| Prefill | 预填充 | 处理输入，建立内部表示及缓存 |
| Decode | 解码 | 根据历史词元逐步产生后续词元 |

![图 2-10：LLM 与 JEV 推理时间轴](svg/2-10.svg)

*图 2-10：LLM 与 JEV 推理时间轴*

即使使用 KV Cache（键值缓存），后续词元生成仍然存在序列依赖。直接决策模型可以从前向传播阶段读取候选分数，省去逐词元生成业务 JSON 或解释文本。单次前向传播并非只执行一层，也不是一个 GPU Kernel（计算内核）；主干的必要计算仍存在。

### 2.5.2 JEV 是否必须使用专门的推理引擎？

| 推理方式 | 原理 | 特点 |
|---|---|---|
| 原生决策头 | 读取隐藏状态并计算候选概率 | 计算路径清晰 |
| 语言模型概率读取 | 限定候选 Token，读取 Logprobs（对数概率） | 可复用生成式推理框架 |
| 决策头适配 LM Head | 将决策权重映射到输出头的指定标签行 | 便于复用现有推理服务 |

![图 2-11：三种决策推理实现路径](svg/2-11.svg)

*图 2-11：三种决策推理实现路径*

原章以 AutoTrust 的 vLLM（大模型推理引擎）适配方法为例，说明可以使用受约束的单词元预测获取决策分数（R2-03）。原生头与受限 LLM 在准确率、吞吐量、延迟上的真实差异留到第三章验证。

### 2.5.3 一次请求多个问题，是否等于一次前向传播？

![图 2-12：多问题决策的三种计算策略](svg/2-12.svg)

*图 2-12：多问题决策的三种计算策略*

不一定。业务接口可能将多个问题串行处理，也可能在同一批次中进行独立序列计算，或在一条共享序列中读取多个位置。Single Request（单次请求）、Single Batch（单批次）、Single Forward Pass（单次前向传播）不能混为一谈。

### 2.5.4 多问题联合计算的风险：问题之间可能相互干扰

Cross-question Interference（跨问题干扰）是联合决策必须评测的风险：增加其他问题后，原问题答案可能改变。原章引用独立研究 R2-08，报告部分小模型在指定实验中的二元判断翻转率超过 10%；这不是所有模型的通用结果。

| 测试方式 | 验证目标 |
|---|---|
| 单问题与多问题对比 | 联合输入是否改变原判断 |
| 调整问题顺序 | 是否有问题顺序偏差 |
| 调整候选项顺序 | 是否有选项位置偏差 |
| 修改名称而保持含义 | 是否过度依赖标签文字 |
| 添加无关问题 | 是否产生额外干扰 |
| 添加拒绝判断选项 | 是否能识别证据不足 |

高风险业务不能仅为了减少延迟就无条件合并全部问题。

## 2.6 训练机制：如何训练一个 JEV 类决策模型？

![图 2-13：类型化决策模型训练全链路](svg/2-13.svg)

*图 2-13：类型化决策模型训练全链路*

### 2.6.1 第一阶段：选择基础模型 Backbone（主干网络）

| 基础模型规模 | 研究定位 | 适用实验 |
|---|---|---|
| 0.5B—1B | 轻量学习 | 决策头训练、固定任务验证 |
| 2B—4B | 小型通用模型 | 动态分类、语义路由 |
| 7B—9B | 中型决策模型 | 多领域与复杂语义 |
| 20B—35B | 较大型模型 | 复杂语义、多模态与混合推理 |

这是学习规划而非能力排名。MacBook Air 可先用 CPU 或 MPS（Metal Performance Shaders，苹果 GPU 加速接口）理解小型训练机制，再根据统一内存选择合适的预训练模型。

### 2.6.2 第二阶段：构建训练数据

固定分类数据可能只包含 text 和 label；类型化决策训练样本还应包含问题、候选项及目标概率。

```json
{
  "state": "我的订单重复扣款了",
  "question": "应该由哪个部门处理？",
  "type": "choice",
  "options": ["销售部门", "财务部门", "技术部门"],
  "target_probs": [0.02, 0.96, 0.02]
}
```

目标概率为教学构造。除了正确类别，训练还需要覆盖问题含义、选项语义及不同任务的知识共享。

### 2.6.3 训练数据必须覆盖哪些类型？

![图 2-14：通用决策数据集的组成设计](svg/2-14.svg)

*图 2-14：通用决策数据集的组成设计*

数据质量并非只取决于规模。如果正确答案总出现在 B，模型可能学会选 B，而不是理解语义。

| 数据处理操作 | 作用 |
|---|---|
| 随机打乱候选项 | 降低位置偏差 |
| 同义改写问题 | 提升表达泛化 |
| 增加困难负样本 | 区分相近候选项 |
| 调整候选项数量 | 适应不同决策空间 |
| 加入无答案样本 | 学习拒绝判断 |
| 按任务族划分训练与测试 | 验证跨任务泛化 |
| 删除评测数据重叠 | 防止训练集污染 |
| 保留业务规则版本 | 避免学习过期判断 |

### 2.6.4 第三阶段：Knowledge Distillation（知识蒸馏）

教师模型 Teacher Model 提供监督，学生模型 Student Model 学习其输出。Hard Label（硬标签）只保留被选类别，Soft Label（软标签）还保留其他选项之间的相对判断信息。

$$q=[0.05,0.80,0.10,0.05],\qquad y=[0,1,0,0]$$

![图 2-15：教师模型与学生模型的知识蒸馏](svg/2-15.svg)

*图 2-15：教师模型与学生模型的知识蒸馏*

教师一般冻结，学生通过 Backpropagation（反向传播）优化 KL Divergence（KL 散度）。但教师的错误与不可靠置信度也可能被继承，因此必须用独立真实业务标注验证，而不能只评价教师一致率。

### 2.6.5 第四阶段：LoRA（低秩适配）微调

不必直接更新 90 亿原始参数。LoRA 冻结原始矩阵，训练低秩增量。Rank（低秩维度）为 r，缩放参数为 alpha：

$$W_0\in\mathbb{R}^{d_{\mathrm{out}}\times d_{\mathrm{in}}},\qquad W=W_0+\frac{\alpha}{r}BA$$

$$A\in\mathbb{R}^{r\times d_{\mathrm{in}}},\qquad B\in\mathbb{R}^{d_{\mathrm{out}}\times r}$$

![图 2-16：冻结主干网络与 LoRA 增量训练](svg/2-16.svg)

*图 2-16：冻结主干网络与 LoRA 增量训练*

当输入、输出均为 4096 维，Rank=16：

$$4096\times4096=16777216$$

$$16\times4096+4096\times16=131072$$

约 13.1 万增量参数，占原矩阵的 0.78%，不等于整个模型的显存比例。

> **交互式实验 2-3：LoRA 可训练参数量计算**  
> 这里计算单个方形线性层，不代表整个模型训练显存比例。  
> 👉 [在离线交互版 HTML 中运行实验 2-3](jev-chapter02.html#lab-3)

### 2.6.6 三种常见训练策略

| 训练策略 | 主干网络 | 决策头 | 优点 | 局限 |
|---|---|---|---|---|
| Head-only（仅训练头部） | 冻结 | 更新 | 成本低 | 受已有表示限制 |
| LoRA + Head | 冻结原始权重，训练增量 | 更新 | 成本与效果较平衡 | 需选择适配层与超参 |
| Full Fine-tuning（全参数微调） | 更新 | 更新 | 适配空间较大 | 成本高，可能损害原有能力 |

先建立 Head-only 基线，再评估 LoRA 的收益；不要直接从全参数微调开始。

## 2.7 损失函数与概率校准：模型究竟在优化什么？

| 技术 | 中文解释 | 主要作用 |
|---|---|---|
| Cross Entropy | 交叉熵 | 学习正确类别 |
| KL Divergence | KL 散度 | 匹配教师概率分布 |
| RPS | 排序概率评分 | 优化有序等级预测 |
| Temperature Scaling | 温度缩放 | 调整概率校准 |

### 2.7.1 Cross Entropy：交叉熵损失

四种候选动作的预测为 p=[0.20,0.45,0.25,0.10]，真实标签 B 的 One-hot（独热编码）为 y=[0,1,0,0]。

$$\mathcal{L}_{\mathrm{CE}}=-\sum_{i=1}^{K}y_i\log p_i$$

$$-\log(0.45)\approx0.799,\qquad -\log(0.90)\approx0.105$$

![图 2-17：正确类别概率与交叉熵损失的关系](svg/2-17.svg)

*图 2-17：正确类别概率与交叉熵损失的关系*

正确类别获得的概率越高，损失越低。交叉熵适合具有明确正确答案的监督学习，但如果要学习教师完整分布，就需要软标签训练。

### 2.7.2 KL Divergence：如何学习教师模型的概率分布？

$$D_{\mathrm{KL}}(q\Vert p)=\sum_{i=1}^{K}q_i\log\frac{q_i}{p_i}$$

$$D_{\mathrm{KL}}(q\Vert p)=H(q,p)-H(q)$$

教师 q 固定时，H(q) 是常数，最小化 KL 与最小化软标签交叉熵具有相同优化方向。两个分布一致时 KL=0；这不代表教师一定正确。

> **交互式实验 2-4：知识蒸馏与 KL 散度模拟**  
> 教师概率固定；散度越小，分布越接近，但不代表教师一定正确。  
> 👉 [在离线交互版 HTML 中运行实验 2-4](jev-chapter02.html#lab-4)

### 2.7.3 RPS：为什么 Score 需要考虑等级之间的距离？

RPS（Ranked Probability Score，排序概率评分）比较有序类别的累计概率。

$$\mathrm{RPS}(p,q)=\frac{1}{K-1}\sum_{k=1}^{K-1}\left(\sum_{i=1}^{k}p_i-\sum_{i=1}^{k}q_i\right)^2$$

真实等级为 4（0—5）。模型 A 预测 [0,0,0,0.8,0.2,0]；模型 B 预测 [0.8,0,0,0,0.2,0]。两者正确类概率都为 0.2，因此交叉熵同为 1.609，但 A 的 RPS 为 0.128，B 的 RPS 为 0.512。

![图 2-18：相同分类损失，不同等级偏差](svg/2-18.svg)

*图 2-18：相同分类损失，不同等级偏差*

原章将公开 JEV 训练接口的目标抽象为 KL 与 Score 专属 RPS 的组合：

$$\mathcal{L}_{\mathrm{JEV}}=D_{\mathrm{KL}}(q\Vert p)+\frac{1}{2}\mathbf{1}_{\mathrm{score}}\,\mathrm{RPS}(p,q)$$

具体权重与归一化以对应版本源码为准；上述公式为教学抽象而非逐行实现。

### 2.7.4 Softcap 与 Temperature 的区别

Softcap（软截断）限制极端 Logits 的幅度；Temperature Scaling（温度缩放）改变概率分布的尖锐程度。两者不等价。

$$z'=c\tanh\left(\frac{z}{c}\right)$$

$$p_i(T)=\frac{e^{z_i/T}}{\sum_j e^{z_j/T}}$$

> **交互式实验 2-5：Temperature 如何改变概率分布？**  
> 固定 Logits：[1.1, 3.2, 0.6, −0.4]。正温度缩放不改变最大概率选项。  
> 👉 [在离线交互版 HTML 中运行实验 2-5](jev-chapter02.html#lab-5)

正温度缩放不会改变最大概率选项，但会改变置信度。概率可靠性不能只通过最终选项判断。

### 2.7.5 如何验证模型是否真正完成概率校准？

| 指标 | 中文解释 | 优化方向 |
|---|---|---|
| NLL | 负对数似然 | 越低越好 |
| Brier Score | 布里尔分数，概率平方误差 | 越低越好 |
| ECE | 期望校准误差 | 越低越好 |

$$\mathrm{ECE}=\sum_{m=1}^{M}\frac{|B_m|}{N}\left|\mathrm{acc}(B_m)-\mathrm{conf}(B_m)\right|$$

![图 2-19：可靠性图与置信度校准](svg/2-19.svg)

*图 2-19：可靠性图与置信度校准*

| 平均置信度 | 样本数 | 实际正确率 | 偏差 |
|---:|---:|---:|---:|
| 55% | 100 | 50% | 5% |
| 65% | 100 | 60% | 5% |
| 75% | 200 | 66% | 9% |
| 85% | 300 | 73% | 12% |
| 95% | 300 | 84% | 11% |

上述合成数据的 ECE 为 9.7%。实际校准应在独立验证集拟合温度、在独立测试集报告结果，避免在测试集反复调参。

| 输出指标 | 含义 |
|---|---|
| 最大选项概率 | 最倾向选项的归一化概率 |
| 分布置信度 | 依据熵、边际差等衡量集中程度 |
| 实际正确率 | 真实标签上的经验统计 |
| 业务成功率 | 动作执行后是否达成业务目标 |

**决策概率解决的是模型如何表达判断，概率校准解决的是我们应该在多大程度上相信这个表达。**

## 2.8 主流决策模型的底层架构横向拆解

本节延续原章的三个重点对象：AutoTrust JEV-9B（小型决策头、蒸馏与双模式）、GEV-26B-Decide（MoE、多模态与自适应思考）、Perplexity Decider v1.3（双向注意力与证据提取）。TypeSafe Jev 的完整内部结构未公开，不进行未经证实的源码推断。

### 2.8.1 AutoTrust JEV-9B：最适合研究基础原理的架构

![图 2-20：AutoTrust JEV-9B 双模式架构](svg/2-20.svg)

*图 2-20：AutoTrust JEV-9B 双模式架构*

原章根据开放模型资料描述了 Qwen3.5-9B 共享主干、决策 LoRA 与输出头的双模式设计。普通生成路径与类型化决策路径可以共享主干，但模板和适配器不同；vLLM 部署还可将决策头映射到 LM Head 的标签行。具体结构与加载方式以对应版本的检查点为准。

| 组件 | 职责 |
|---|---|
| Qwen3.5-9B | 预训练语义理解与生成 |
| Decision Template | 编码状态、问题、候选项 |
| LoRA Adapter | 适配决策任务 |
| Decision Head | 输出候选槽位分数 |
| Calibration Config | 保存概率校准参数 |
| LM Head | 保留生成路径 |
| vLLM Adapter | 适配生成式推理服务 |

原章资料称该模型蒸馏了 TypeSafe Jev 的判断分布，因此可能继承教师错误（R2-03、R2-05）。

### 2.8.2 如果我们下载 JEV 模型，应该重点阅读哪些文件？

不建议直接从几十亿参数的权重文件入手。先阅读模型卡、配置、模板和推理实现，再看权重与适配器。

| 文件或目录（示例） | 研究内容 | 优先级 |
|---|---|---|
| README.md | 模型设计、训练、运行方法 | P0 |
| config.json | 主干网络结构 | P0 |
| judge_config.json | 决策头配置、标签映射 | P0 |
| head.safetensors | 决策头权重与偏置 | P0 |
| adapter/ | 决策 LoRA 权重 | P1 |
| adapter_vllm/ | vLLM 适配方式 | P1 |
| calibration.json | 校准参数 | P1 |
| reports/ | 评测与实验记录 | P1 |

文件名与布局可能随模型版本变化。推荐阅读顺序：README → 基础模型配置 → Decision / Judge Config → 输入模板 → 决策头读取代码 → LoRA 加载 → Softmax 与概率校准 → API 服务。

### 2.8.3 AutoTrust GEV-26B-Decide：MoE 与快慢决策

原章以 Gemma 4 26B-A4B 为 GEV 的基础模型，标称总参数约 26B、激活参数约 4B（R2-04）。MoE（Mixture of Experts，混合专家）通过路由选择部分专家参与计算。

![图 2-21：MoE 混合专家网络的基本机制](svg/2-21.svg)

*图 2-21：MoE 混合专家网络的基本机制*

$$y=\sum_{i\in S(x)}g_i(x)E_i(x)$$

E 表示专家输出，g 表示路由权重，S(x) 表示当前输入选择的专家集合。Dense Model（稠密模型）的大部分主干参数参与每次前向，而 MoE 的部分层可以动态选择专家。全部专家权重通常仍需驻留或由系统管理，不能直接按 4B 模型估算完整部署内存。

### 2.8.4 GEV 的多模态决策

![图 2-22：多模态决策模型的通用架构](svg/2-22.svg)

*图 2-22：多模态决策模型的通用架构*

多模态决策可以输入文本、网页截图、图片及图形界面信息，由 Vision Encoder（视觉编码器）与文本主干融合表示，再通过决策头评价候选动作。原章指出 GEV 模型卡介绍过计算机界面和机器人仿真实验，并称相关决策头主要经文本训练，视觉决策属于零样本探索（R2-04）。这不等于已经实现生产级物理控制。

### 2.8.5 Perplexity Decider v1.3：双向注意力与证据提取

原章参考 Decider v1.3 技术报告（R2-06），讨论 Bidirectional Attention（双向注意力）、教师蒸馏、Flash 版本及 Locate（证据片段定位）等设计。

![图 2-23：两种注意力掩码对比](svg/2-23.svg)

*图 2-23：两种注意力掩码对比*

生成式 LLM 通常采用 Causal Attention（因果注意力），当前位置仅访问自身和历史位置。对于已提供完整输入的决策任务，可以考虑双向访问，使不同位置结合前后文。与此同时，传统因果模型的 Prefix Cache（前缀缓存）不一定能原样复用；双向注意力不能直接等同于更快，需要评测准确率与成本。

### 2.8.6 Locate：从决策结果扩展到证据定位

普通决策只返回退款请求是否成立及概率，Locate 尝试进一步提供相关原文片段。

![图 2-24：Decision Head 与 Span Head 协同](svg/2-24.svg)

*图 2-24：Decision Head 与 Span Head 协同*

```json
{
  "refund_requested": true,
  "probability": 0.96,
  "evidence": "请把多扣的费用退还给我"
}
```

这是教学格式。原章引用报告中额外 Span Head（文本片段定位头）和适配器的方式，对原文起止位置评分并返回区间。证据片段可以辅助质检、RAG（检索增强生成）答案验证、合同条款识别、意向提取和审核，但不代表已经获得完整因果解释。

### 2.8.7 主流模型技术路线汇总

| 维度 | TypeSafe Jev | AutoTrust JEV-9B | AutoTrust GEV-26B | Perplexity Decider v1.3 |
|---|---|---|---|---|
| 基础模型 | 未完整公开 | Qwen3.5-9B | Gemma 4 26B-A4B | 公开权重系列 |
| 技术重点 | 类型化决策 | 决策与生成双模式 | MoE、自适应思考 | 分类、证据定位 |
| 决策头 | 内部未公开 | 线性槽位读出 | 专用决策读出 | 决策读出 |
| 参数规模 | 未确认 | 约 9B | 约 26B | 随版本变化 |
| 蒸馏 | 细节未公开 | 有相关设计 | 有相关设计 | 有相关设计 |
| LoRA | 未确认 | 支持 | 支持 | 部分阶段使用 |
| 生成 | 非主要产品能力 | 独立生成路径 | 思考路径 | 主要面向决策 |
| 双向注意力 | 未确认 | 依基础模型 | 依基础模型 | v1.3 技术重点 |
| 多模态 | 依版本 | 依版本 | 支持 | 依版本 |
| 权重 | 托管 | 开放权重 | 开放权重 | 开放权重 |

此表延续原章技术路线，未对厂商版本重新核验，不作性能排名。详细参数、内存、延迟、吞吐量和成本统一留到第三章。

## 2.9 自适应决策：System 1 与 System 2 如何在模型内部协同？

### 2.9.1 三种运行模式

| 模式 | 中文解释 | 适用任务 |
|---|---|---|
| Thinking Off | 关闭思考，直接决策 | 常规判断 |
| Thinking Auto | 根据条件动态升级计算 | 混合难度任务 |
| Thinking On | 增加推理预算 | 复杂问题 |

最终业务输出仍可以是结构化决策，而不是将完整推理文本直接交给下游程序。

### 2.9.2 自适应决策的运行链路

![图 2-25：自适应快慢决策机制](svg/2-25.svg)

*图 2-25：自适应快慢决策机制*

原章引用 GEV 模型卡中默认 0.8 升级条件的示例：初始判断不满足条件时，使用同一基础模型的深度思考路径并用于最终判断。0.8 是特定实现配置，不能作为所有决策模型的通用最佳阈值。企业还需要独立的风险策略。

### 2.9.3 如何理解“融合决策结果”？

假设快速路径为 [0.10,0.55,0.30,0.05]，慢速路径为 [0.05,0.85,0.08,0.02]。一种简单教学融合方式是：

$$p_{\mathrm{final}}=(1-\lambda)p_{\mathrm{fast}}+\lambda p_{\mathrm{slow}}$$

> **交互式实验 2-6：自适应决策与概率融合模拟器**  
> 线性概率融合为教学设计，不是 GEV 官方算法复现。  
> 👉 [在离线交互版 HTML 中运行实验 2-6](jev-chapter02.html#lab-6)

该线性融合不是 GEV 官方算法的复现。深度思考也不保证一定修正错误，两条路径可能具有高度相关的错误；必须用真实业务标签验证策略。

### 2.9.4 只依赖最高概率来决定是否思考，合理吗？

两组分布 [0.6,0.4,0,0] 与 [0.6,0.15,0.15,0.1] 的最大概率均为 60%，但前两名差距分别为 20% 和 45%。同一最大概率并不代表相同的分布形态。

| 指标 | 含义 |
|---|---|
| Max Probability | 最高预测概率 |
| Margin | 第一与第二候选的概率差 |
| Entropy | 概率分布的信息熵 |
| OOD Detection | 分布外任务检测 |
| Task Complexity | 业务任务复杂度 |
| Business Risk | 错误执行可能造成的业务损失 |

$$H(p)=-\sum_{i=1}^{K}p_i\ln p_i$$

概率集中时通常熵低，但低熵不能证明判断正确。严重过度自信的模型同样可能给出低熵分布。

### 2.9.5 从模型内部机制走向 Agent Harness

在未来的 Harness（智能体运行与治理框架）中设计 Decision Policy（决策策略）模块，统一管理 Probability Threshold（最低概率）、Margin Threshold（候选区分度）、Task Complexity（复杂度）、Risk Policy（风险与审批）、Execution Policy（执行、升级、拒绝或人工）。

```python
def route_decision(probabilities, high_risk=False, out_of_scope=False):
    if high_risk:
        return "human_review"
    if out_of_scope or len(probabilities) < 2:
        return "clarify_or_reject"
    ranked = sorted(probabilities, reverse=True)
    top1 = ranked[0]
    margin = ranked[0] - ranked[1]
    if top1 >= 0.90 and margin >= 0.30:
        return "fast_path"
    return "deep_reasoning"
```

这是教学策略，真实服务还应验证输入概率合法性、权限、状态、候选动作和业务风险，阈值须评测。模型不能为自己授予执行权限。

## 2.10 工程实践：从零实现一个最小决策模型

前九节研究模型原理，本节安排三个递进实验。

| 实验 | 目标 | 环境 | 难度 |
|---|---|---|---|
| Lab 01 | 决策头与 Softmax | Mac CPU | 入门 |
| Lab 02 | 动态候选项与知识蒸馏 | Mac CPU / PyTorch | 进阶 |
| Lab 03 | 真实 JEV / GEV 模型调用 | 远程 GPU 或模型服务 | 实战 |

### 2.10.1 实验工程目录

```text
jev-chapter02/
├── index.html
├── assets/
│   ├── diagrams/
│   └── formulas/
├── source/
│   ├── chapter02.md
│   ├── diagrams.py
│   ├── build.py
│   ├── style.css
│   └── interactions.js
├── labs/
│   ├── README.md
│   ├── requirements.txt
│   ├── 01_decision_head.py
│   ├── 02_distillation.py
│   └── 03_real_model.py
├── preview/
└── QA-report.json
```

### 2.10.2 MacBook Air 环境准备

```bash
cd labs
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

```python
import torch
print("PyTorch:", torch.__version__)
print("MPS:", torch.backends.mps.is_available())
print("CUDA:", torch.cuda.is_available())
```

前两个实验可以仅使用 CPU，无需 CUDA，也不需要购买远程算力。安装依赖需要网络；HTML 阅读和七个浏览器交互不需要。

### 2.10.3 Lab 01：实现一个 JEV 风格的共享决策头

目标：理解同一个线性决策头通过槽位分区处理 Choice、Score、Noul。随机隐藏状态为 128 维，线性头为 24 槽位，包含 3096 个参数。

![图 2-27：Lab 01 · 共享决策头实验架构](svg/2-27.svg)

*图 2-27：Lab 01 · 共享决策头实验架构*

```python
import torch
from torch import nn

torch.manual_seed(42)

class TypedDecisionHead(nn.Module):
    OFFSETS = {"noul": 0, "score": 2, "choice": 8}
    CAPACITIES = {"noul": 2, "score": 6, "choice": 16}

    def __init__(self, hidden_size=128):
        super().__init__()
        self.projection = nn.Linear(hidden_size, 24)

    def forward(self, hidden_state, question_type, num_options):
        offset = self.OFFSETS[question_type]
        capacity = self.CAPACITIES[question_type]
        if not 2 <= num_options <= capacity:
            raise ValueError("Invalid option count")
        if question_type == "noul" and num_options != 2:
            raise ValueError("Noul requires two options")
        logits = self.projection(hidden_state)
        return logits[..., offset:offset + num_options]

model = TypedDecisionHead()
hidden_state = torch.randn(1, 128)
with torch.no_grad():
    for kind, count in [("noul", 2), ("score", 6), ("choice", 4)]:
        logits = model(hidden_state, kind, count)
        probs = torch.softmax(logits, dim=-1)
        assert logits.shape == (1, count)
        assert torch.allclose(probs.sum(-1), torch.ones(1))
        print(f"\nQuestion type: {kind}")
        print("Logits:", logits.tolist())
        print("Probabilities:", probs.tolist())
        print("Probability sum:", probs.sum().item())
params = sum(p.numel() for p in model.parameters())
assert params == 3096
print("\nTotal parameters:", params)
```

运行 `python 01_decision_head.py`，观察 Noul 为 1×2、Score 为 1×6、Choice 为 1×4，概率和约为 1。

$$128\times24+24=3096$$

随机初始化的隐藏状态和决策头不具备实际业务语义。

### 2.10.4 Lab 02：实现动态候选项与知识蒸馏

目标：学习教师概率分布、检验候选项重排一致性、训练极小决策头。该实验以合成语义向量和候选匹配结构进行教学，并不是 JEV 的 24 槽位头复现。

![图 2-28：Lab 02 · 动态候选项与蒸馏实验架构](svg/2-28.svg)

*图 2-28：Lab 02 · 动态候选项与蒸馏实验架构*

```python
import torch
from torch import nn
import torch.nn.functional as F

torch.manual_seed(42)
torch.set_num_threads(1)
N = 600
state = torch.randn(N, 8)
options = torch.randn(N, 4, 8)
teacher_logits = torch.einsum("nd,nkd->nk", state, options) * 1.5
teacher_probs = teacher_logits.softmax(-1)

class DecisionHead(nn.Module):
    def __init__(self):
        super().__init__()
        self.readout = nn.Linear(8, 1, bias=False)

    def forward(self, state, options):
        features = state[:, None, :] * options
        return self.readout(features).squeeze(-1)

model = DecisionHead()
optimizer = torch.optim.Adam(model.parameters(), lr=0.05)
for step in range(250):
    logits = model(state[:480], options[:480])
    loss = F.kl_div(logits.log_softmax(-1), teacher_probs[:480], reduction="batchmean")
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

with torch.no_grad():
    logits = model(state[480:], options[480:])
    accuracy = (logits.argmax(-1) == teacher_probs[480:].argmax(-1)).float().mean()
    kl = F.kl_div(logits.log_softmax(-1), teacher_probs[480:], reduction="batchmean")
    permutation = torch.tensor([2, 0, 3, 1])
    reordered_logits = model(state[480:], options[480:][:, permutation])
    permutation_error = (reordered_logits - logits[:, permutation]).abs().max()
    assert permutation_error.item() < 1e-5

print(f"Accuracy: {accuracy.item():.4f}")
print(f"KL divergence: {kl.item():.6f}")
print(f"Permutation error: {permutation_error.item():.6f}")
print("Trainable parameters:", sum(p.numel() for p in model.parameters()))
```

运行 `python 02_distillation.py`。600 条合成数据：480 条训练、120 条测试、250 次参数更新。教师函数是固定向量匹配，学生仅有 8 个可训练参数。其数学形式能够逼近教师，因此高一致率只证明合成函数拟合与候选项重排机制，不代表真实自然语言准确率。

**本次实际执行结果（合成数据）**

```text
Accuracy: 1.0000
KL divergence: 0.000003
Permutation error: 0.000000
Trainable parameters: 8
```

### 2.10.5 Lab 03：调用真实 JEV / GEV 模型

以下为原章依据公开接口整理的示例，尚未下载权重或验证真实推理。安装兼容版本的 Transformers 和正确决策适配器后才能使用；不同检查点的 Schema、权重格式和接口可能变化。先阅读官方模型卡，不建议直接在内存未知的 MacBook Air 上加载 26B 模型。

```python
"""Original chapter's illustrative interface; not runtime-verified.
Requires a compatible Transformers release, checkpoint and sufficient GPU/RAM.
Run only after checking model card; opt in explicitly to download weights.
"""
import argparse

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true', help='Explicitly allow model download and inference')
    args = parser.parse_args()
    if not args.run:
        print('Illustrative only. Verify model card and hardware, then use --run.')
        return
    from transformers import pipeline
    decide = pipeline("decision", model="autotrust/GEV-26B-Decide")
    result = decide({
        "state": "课程价格有点贵，我再考虑一下，下周联系我吧。",
        "questions": {
            "followup_requested": {
                "type": "noul",
                "instructions": "客户是否希望后续联系？"
            },
            "next_action": {
                "type": "choice",
                "criteria": {
                    "explain": "继续介绍课程",
                    "followup": "创建后续跟进任务",
                    "human": "转接人工销售",
                    "stop": "停止联系"
                }
            }
        }
    })
    print(result)

if __name__ == '__main__':
    main()
```

### 2.10.6 为什么不建议直接在 Mac 上部署大型 GEV？

理论权重大小（十进制）等于参数量乘以位宽除以 8。

$$\mathrm{Weight\ Size}=\mathrm{Parameters}\times\frac{\mathrm{Bits}}{8}$$

> **交互式实验 2-7：本地模型权重内存估算器**  
> 仅为十进制权重理论值；还需操作系统、缓存、量化及框架内存。70% 为教学预警线。  
> 👉 [在离线交互版 HTML 中运行实验 2-7](jev-chapter02.html#lab-7)

| 模型规模 | 16-bit 权重 | 8-bit 权重 | 4-bit 权重 |
|---|---:|---:|---:|
| 0.6B | 1.2 GB | 0.6 GB | 0.3 GB |
| 4B | 8 GB | 4 GB | 2 GB |
| 9B | 18 GB | 9 GB | 4.5 GB |
| 26B | 52 GB | 26 GB | 13 GB |
| 35B | 70 GB | 35 GB | 17.5 GB |

还需要考虑操作系统、激活值、缓存、量化元数据和推理框架开销；权重可装入内存并不保证模型格式受到支持。推荐先运行 CPU 数学实验，再使用 0.6B—1B 预训练模型训练读出头；核实小型决策模型的 MLX / Transformers 支持，再使用远程 GPU 做大型模型测试，最终封装 Decision API 接入 Harness。

## 2.11 本章技术全景总结

![图 2-26：JEV 类决策模型完整技术全景图](svg/2-26.svg)

*图 2-26：JEV 类决策模型完整技术全景图*

完整链路分为业务输入、输入协议、模型主干、快慢决策路径、概率与策略、类型化输出、Harness 执行、训练反馈八个层次。该图为整合知识点的研究参考架构，不是任一厂商的完整内部结构；双模式、MoE、多模态和证据提取均为可选能力。

## 2.12 本章十大核心结论

| 编号 | 核心结论 |
|---|---|
| 01 | JEV 类模型的语义理解能力主要来自预训练主干网络。 |
| 02 | 主干相同不代表任务编码、输出机制与训练目标相同。 |
| 03 | Decision Template 是业务协议与神经网络计算的重要连接组件。 |
| 04 | 决策头可能只有数万参数，但模型整体仍可达数十亿参数。 |
| 05 | 动态候选项来自预训练、任务编码与专用训练的共同作用。 |
| 06 | 减少自回归解码是直接决策的重要性能优势来源。 |
| 07 | 知识蒸馏传递概率知识，也可能继承教师错误。 |
| 08 | LoRA 降低训练参数规模，保留共享基础模型价值。 |
| 09 | Softmax、Softcap、概率校准和真实准确率是不同概念。 |
| 10 | 自适应决策需要概率、复杂度、风险与业务评测共同治理。 |

## 附录 A · 核心技术术语表

| 英文术语 | 中文名称 | 通俗理解 |
|---|---|---|
| Tokenizer | 分词器 | 输入文本转词元编号 |
| Embedding | 嵌入表示 | 离散词元转向量 |
| Attention | 注意力机制 | 建立输入位置之间关联 |
| Attention Mask | 注意力掩码 | 控制哪些位置互相访问 |
| Causal Attention | 因果注意力 | 只访问当前与之前位置 |
| Bidirectional Attention | 双向注意力 | 利用完整输入前后文 |
| FFN | 前馈神经网络 | 内部特征非线性变换 |
| Hidden Size | 隐藏层维度 | 内部表示向量的长度 |
| Decision Schema | 决策数据模式 | 定义请求结构和约束 |
| Decision Template | 决策模板 | 将任务转换成模型输入 |
| Verbalizer | 标签映射词 | 代表候选结果的标签 |
| Active Slots | 有效槽位 | 当前允许使用的输出位置 |
| Readout | 读出层 | 从内部表示提取任务输出 |
| Head-only | 仅头部训练 | 冻结主干，仅更新头部 |
| Soft Label | 软标签 | 概率分布形式的监督 |
| Hard Label | 硬标签 | 明确指定正确类别 |
| Knowledge Distillation | 知识蒸馏 | 教师能力迁移到学生 |
| Cross Entropy | 交叉熵 | 衡量预测与标签差异 |
| KL Divergence | KL 散度 | 衡量两个概率分布差异 |
| RPS | 排序概率评分 | 衡量有序等级预测误差 |
| Softcap | 软截断 | 限制极端分数 |
| Temperature Scaling | 温度缩放 | 调整概率集中程度 |
| LoRA | 低秩适配 | 用小规模增量微调 |
| Rank | 低秩维度 | 决定增量矩阵的秩 |
| Entropy | 信息熵 | 衡量分布不确定程度 |
| Margin | 概率间隔 | 第一、第二候选概率差 |
| Span Head | 文本片段定位头 | 预测证据的起止位置 |
| Adaptive Thinking | 自适应思考 | 动态增加计算预算 |
| Permutation Equivariance | 排列等变性 | 候选重排，输出同样重排 |

## 附录 B · 第二章学习自测

*交互自测版见 [jev-chapter02.html#quiz](jev-chapter02.html#quiz)。以下为全部 12 道自测题与参考答案：*

1. **为什么预训练语言模型可以改造成决策模型？**  
   参考答案：主干已具备语义表示能力，通过任务编码、专用决策头及训练目标将隐藏状态转换成候选概率。

2. **Decision Template 的主要作用是什么？**  
   参考答案：将 State、Question、候选选项等转换为模型输入序列，并组织决策结果读取位置。

3. **4096 维隐藏状态、24 槽位线性决策头包含多少参数？**  
   参考答案：4096 × 24 + 24 = 98,328 个参数（包含偏置）。

4. **为什么 JEV 的决策头很小，但模型整体仍然很大？**  
   参考答案：语义理解主要由数十亿参数的预训练主干承担，决策头仅为读出组件。

5. **Noul 与 Sigmoid 之间是什么关系？**  
   参考答案：二元 Softmax 的正类概率等于两 Logits 差值经过 Sigmoid 后的结果。

6. **一次 API 请求多个问题，就一定只需要一次前向传播吗？**  
   参考答案：不一定。可能逐问题处理、批量处理或联合序列计算。

7. **为什么知识蒸馏需要保留教师的完整概率分布？**  
   参考答案：分布包含候选项相对判断的信息，硬标签只保留被选类别。

8. **LoRA 为什么能够减少可训练参数？**  
   参考答案：冻结原始权重，以低秩矩阵表示增量更新。

9. **KL 散度与 RPS 分别解决什么问题？**  
   参考答案：KL 匹配概率分布，RPS 衡量有顺序的等级预测偏差。

10. **温度缩放是否会改变最大概率类别？**  
   参考答案：正温度缩放不改变排序，但会改变概率分布集中程度。

11. **MoE 的激活参数量能否直接用于估算模型完整内存？**  
   参考答案：不能，未被激活的专家权重仍可能需要驻留或管理。

12. **为什么自适应决策不能只依赖最高概率？**  
   参考答案：模型可能过度自信，还须考虑候选差距、分布外任务、复杂度、风险与权限。

## 附录 C · 核心参考资料与源码阅读入口

下列为原章提供的研究入口，本次 HTML 转制未重新核验外部链接可用性或未来版本变化。

| 编号 | 参考资料 | 研究价值 |
|---|---|---|
| R2-01 | [Transformers JEV 官方文档](https://huggingface.co/docs/transformers/main/model_doc/jev) | 模型类、决策头、训练接口 |
| R2-02 | [Hugging Face Decision Models](https://huggingface.co/blog/decision) | 决策生态与统一接口 |
| R2-03 | [AutoTrust JEV-9B](https://huggingface.co/autotrust/JEV-9B) | 双模式、决策头、蒸馏 |
| R2-04 | [AutoTrust GEV-26B-Decide](https://huggingface.co/autotrust/GEV-26B-Decide) | MoE、多模态、思考 |
| R2-05 | [JEV 推理参考代码](https://huggingface.co/spaces/autotrust/jev-9b-decision-demo/blob/main/jev_core.py) | 决策计算实现 |
| R2-06 | [Perplexity Decider](https://www.perplexity.ai/zh/hub/blog/perplexity-decider) | 双向注意力、蒸馏、Locate |
| R2-07 | [Small Heads, Strong Decisions](https://arxiv.org/abs/2611.15592) | 决策头复杂度研究 |
| R2-08 | [Jev 风格模型的可靠性与扰动审计](https://arxiv.org/abs/2611.12521) | 概率与问题干扰 |
| R2-09 | [Evaluating and Benchmarking Jev](https://arxiv.org/abs/2609.37647) | 独立评测 |
| R2-10 | [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | Transformer 原理 |
| R2-11 | [LoRA 原始论文](https://arxiv.org/abs/2106.09685) | 低秩适配 |
| R2-12 | [Distilling the Knowledge in a Neural Network](https://arxiv.org/abs/1503.02531) | 知识蒸馏 |
| R2-13 | [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) | 概率校准 |

## 附录 D · 本章研究与交付状态

本章延续原研究的技术结构、贯穿案例、数学原理、代码、图示及七个交互实验。原章关于 JEV、GEV、Perplexity 具体实现的描述保留为研究入口；TypeSafe 原版完整架构及训练数据仍未确认。此版本是根据对话正文重排的 HTML 阅读稿，部分重复叙述被合并，不是逐字归档。部分图示重新绘制，未将教学模拟当作模型实测。真实大型模型未下载或运行；Python 轻量实验的本次执行结果和页面验收详见 QA-report.json。

## 下一章 · 参数规模、性能评测与模型选型

第一章解决“是什么”，第二章解决“如何实现”。第三章将以统一基准测试回答“究竟应该选择哪个模型”，围绕模型清单、总参数与激活参数、准确率与概率校准、部署内存、P95 延迟、吞吐量、并发能力、XGBoost / BERT / JEV / GEV / LLM 对照、单次成本、快慢系统收益以及统一评测实验展开。

建议先运行 Lab 02，理解教师概率、学生概率、KL 散度与候选项重排，再进入第三章真实模型评测。
