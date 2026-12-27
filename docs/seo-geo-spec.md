# SEO & GEO 优化技术规范（Spec）

> **适用项目**：AI 决策模型深度研究（JEV / GEV Handbook）  
> **线上站点**：`https://liukaiyang11.github.io/JEV_fengliu/`  
> **状态**：已确认并落地实施  
> **维护方式**：由 `build_handbook.py` 在本地与 GitHub Actions 中统一生成并随每次 `push` 自动更新

---

## 1. 背景与问题诊断

本站点最初采用单文件离线合订本（`index.html`，约 1.61 MB，内嵌 158 张 base64 SVG）配合 Hash 路由（`#ch01`～`#ch06`）的方式发布，存在两类可发现性瓶颈：

1. **传统搜索引擎（SEO）瓶颈**
   - 缺少 `meta description`、`canonical`、`robots`、Open Graph（`og:*`）与 Twitter Card 元数据；
   - 缺少 `robots.txt` 与 `sitemap.xml`；
   - 合订本中第 02–06 章默认 `display: none`，Hash 锚点不会被索引为独立页面。
2. **生成式 AI 引擎（GEO）瓶颈**
   - AI 爬虫（`GPTBot`、`OAI-SearchBot`、`PerplexityBot`、`ClaudeBot`、Bing/Google AI Overviews 等）普遍存在单页字节或 Token 截断限制，1.61 MB 含大量 base64 SVG 的 HTML 极易在正文前部被截断；
   - 缺少面向大模型检索的 `/llms.txt`、纯文本 `/llms-full.txt`、各章纯 Markdown 入口，以及 `Schema.org`（`Book` / `TechArticle` / `FAQPage`）结构化数据。

---

## 2. 优化目标与四大模块设计

### 模块 1：SEO 基础基建

| 产出项 | 路径 | 规范说明 |
| :--- | :--- | :--- |
| HTML 元数据 | `index.html`、`jev-chapter01..06/index.html` | 包含 `<title>`、`meta[name="description"]`、`link[rel="canonical"]`、`meta[name="robots"]`、`meta[name="author"]`、`link[rel="icon"]`（内联 SVG）、`og:*` 与 `twitter:*` 标签 |
| 社交分享封面 | `og-cover.svg` | 1200×630 标准尺寸品牌封面图，适配社交平台卡片预览 |
| 爬虫协议 | `robots.txt` | 显式允许主流搜索引擎及 AI 爬虫（`GPTBot`、`OAI-SearchBot`、`PerplexityBot`、`ClaudeBot`、`Google-Extended` 等），并声明 `Sitemap` 地址 |
| 站点地图 | `sitemap.xml` | 收录首页、6 个独立章节页、`/llms.txt`、`/llms-full.txt` 及 6 个独立章节 Markdown 地址，自动写入最新 `lastmod` 日期 |

### 模块 2：GEO 核心优化（面向 AI 搜索引擎与大模型）

| 产出项 | 路径 | 规范说明 |
| :--- | :--- | :--- |
| AI 站点索引 | `/llms.txt` | 遵循 [llmstxt.org](https://llmstxt.org/) 规范，提供项目一句话定位、核心技术关键词、全书 6 章精华摘要与 Markdown/HTML 直达链接 |
| 全书纯文本语料 | `/llms-full.txt` | 自动拼接 6 章已清理的纯净 Markdown 正文（零 base64 SVG 噪音，总大小约 300 KB），供 AI 爬虫一次完整读取 |
| 单章纯文本入口 | `/jev-chapter01/jev-chapter01.md` ～ `06` | 随静态站点同步发布，并在对应 HTML `<head>` 中通过 `<link rel="alternate" type="text/markdown" href="...">` 声明机器可读版本 |
| 结构化数据 | JSON-LD（内嵌于 HTML `<head>`） | 首页注入 `WebSite` + `Book`（含 6 章 `hasPart` 与 `dateModified`）；各独立章节页注入 `TechArticle` + `BreadcrumbList` + `FAQPage`（自动提取章节内全部自测问答，全书共 83 题） |

### 模块 3：单章入口与可抓取性微调

1. **首页语义化章节外链**：在合订本页脚提供指向 `/jev-chapter01/` ～ `/jev-chapter06/` 与 `/llms.txt` 的真实 `<a href>` 链接，让爬虫能顺着链接发现全部独立章节页，同时保留顶部 0 刷新 SPA 切换体验。
2. **独立章节页体验统一**：
   - 自动为 6 个独立章节页（`jev-chapter01..06/index.html` 与 `jev-chapter0*.html`）注入统一的品牌亮/暗双主题样式与切换按钮（共享 `localStorage['jev-theme']`）；
   - 在独立章节页顶栏提供「← 返回全书合订本」导航，避免用户从搜索引擎或 AI 引用落地单章后迷失。

### 模块 4：站外收录、流量统计与权重反哺

1. **GitHub 仓库元数据优化**：配置仓库 `homepage` 为 `https://liukaiyang11.github.io/JEV_fengliu/`，并设置精准 Topics 标签（`jev`、`gev`、`decision-models`、`agent-harness`、`ai-agents`、`llm`、`knowledge-visualization`、`geo`）。
2. **双层轻量访问统计（零 Cookie、零后端）**：
   - **前台展示**：接入 Vercount（`https://events.vercount.one/js`），在页脚实时展示全站访客数（UV）与阅读量（PV），离线打开自动静默隐藏；
   - **后台看板**：接入开源无 Cookie 统计 **GoatCounter**（配置于 `viz-profile.json` → `analytics.goatcounter_code: "fengliu-jev"`，后台看板地址：`https://fengliu-jev.goatcounter.com/`），覆盖首页与全部 6 个独立章节页，用于追踪每日趋势、热门章节及知乎/GitHub/搜索引擎引流来源。
3. **搜索引擎主动提交**（上线后操作）：
   - Google Search Console 提交 `https://liukaiyang11.github.io/JEV_fengliu/sitemap.xml`
   - Bing Webmaster Tools 提交同上 Sitemap（Bing 索引同步服务于 ChatGPT Search / Copilot）

---

## 3. GEO v2 深度内容与架构优化（四大升级项）

在完成外围基建（`llms.txt` / `sitemap.xml` / 基础 JSON-LD）后，针对「认知、原理、性能、业务、生态、工程」六大主题页实施第二阶段 GEO 内容与抓取信号升级：

1. **渐进增强的真实 `<a href>` 顶栏六章导航**
   - 首页顶栏 `01 认知` ～ `06 工程` 改为真实 `<a href="jev-chapter01/" data-switch="01">` 语义超链接（JS 拦截普通点击继续保持零刷新 SPA 切换，右键/中键或爬虫抓取直达独立章节页）；
   - 6 个独立章节页顶栏同步注入统一导航体验，主导航权重直接流向 6 大独立主题 URL。
2. **线上网页 SVG 外链瘦身（离线合订本保持单文件内嵌）**
   - 线上部署的 `index.html` 与 `jev-chapter01..06/index.html` 将 158 张内联 base64 SVG 替换为 `<img src="jev-chapter0X/svg/X-YY.svg" loading="lazy" alt="...">`（独立章节页使用 `svg/X-YY.svg`），并在 `.github/workflows/deploy.yml` 中同步发布 `jev-chapter0*/svg/*.svg`；
   - `index.html` 体积由 ~2.19 MB 降至 ~400–500 KB，单章页面由 ~317 KB 降至 ~60–90 KB，正文信噪比提升 4 倍以上，消除 AI 爬虫截断风险并支持图片/多模态搜索索引；
   - `JEV-Handbook.html`（离线下载版）与 `jev-chapter0X/jev-chapter0X.html` 源文件依然保留完整 base64 内嵌，确保离线单文件 100% 独立可用。
3. **六章顶部「TL;DR 核心结论卡（Key Takeaways）」**
   - 在每章（认知 / 原理 / 性能 / 业务 / 生态 / 工程）导读与正文前，注入结构化的 `<section class="tldr-box" aria-label="本章核心结论">`，包含一句话定义与 4 条自带数据/工程判断的独立结论句，便于人类速览与 AI 检索直接摘录引用。
4. **实体权威性（E-E-A-T）与独立术语词典页 `/glossary/`**
   - **作者身份绑定（`sameAs`）**：全站 JSON-LD 中 `author: 风柳骑士` 绑定 GitHub 主页（`https://github.com/liukaiyang11`）与知乎主页（`https://www.zhihu.com/people/pi-pi-kai-9-84`）；
   - **文献引用链（`citation`）**：自动从各章正文中提取权威外部参考链接（arXiv、Hugging Face、Strands、DSH 等）注入 `TechArticle` JSON-LD 的 `citation` 数组；
   - **独立核心术语定义页 `/glossary/index.html`**：自动汇总全书核心术语并生成带 `DefinedTermSet` JSON-LD、亮/暗双主题与锚点直达的轻量术语词典页，同步纳入 `sitemap.xml` 与 `llms.txt`。

---

## 4. 自动化构建与发布契约

每次推送到 `main` 分支后，`.github/workflows/deploy.yml` 自动执行：
1. `python3 build_handbook.py`：
   - 重新生成轻量外链 SVG 线上入口 `index.html` 与 100% 离线单文件合订本 `JEV-Handbook.html`；
   - 同步增强 6 个独立章节页 `jev-chapter01..06/index.html`（外链 SVG 瘦身、SEO/GEO `<head>`、`sameAs` + `citation` + `FAQPage` JSON-LD、顶部 TL;DR 结论卡、亮/暗双主题）；
   - 自动生成 `glossary/index.html`、`robots.txt`、`sitemap.xml`、`llms.txt`、`llms-full.txt`、`og-cover.svg`。
2. 打包 `_site/` 静态产物（包含根目录文件、`glossary/`、`jev-chapter01..06/*.html`、`jev-chapter01..06/jev-chapter0*.md`、`jev-chapter01..06/svg/*.svg`）并部署至 GitHub Pages。

---

## 5. 验收清单

- [ ] `https://liukaiyang11.github.io/JEV_fengliu/` 顶栏 6 章为真实 `<a href="jev-chapter01/">` 链接，且 `index.html` 体积 < 700 KB（外链 SVG 生效）
- [ ] `https://liukaiyang11.github.io/JEV_fengliu/JEV-Handbook.html` 仍保留完整离线单文件 base64 SVG
- [ ] `https://liukaiyang11.github.io/JEV_fengliu/glossary/` 返回 `HTTP 200` 且包含合法 `DefinedTermSet` JSON-LD
- [ ] `https://liukaiyang11.github.io/JEV_fengliu/jev-chapter01/svg/1-01.svg` 等静态 SVG 返回 `HTTP 200`
- [ ] 6 个独立章节页均含顶部 TL;DR 核心结论卡、`author.sameAs`、`citation` 与 `FAQPage` JSON-LD
- [ ] `robots.txt`、`sitemap.xml`、`llms.txt`、`llms-full.txt` 均返回 `HTTP 200` 且收录 `/glossary/`
