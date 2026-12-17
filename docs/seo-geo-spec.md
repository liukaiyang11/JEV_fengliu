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

## 3. 自动化构建与发布契约

每次推送到 `main` 分支后，`.github/workflows/deploy.yml` 自动执行：
1. `python3 build_handbook.py`：
   - 重新生成 `index.html`、`JEV-Handbook.html`；
   - 同步增强 6 个独立章节页的 SEO/GEO `<head>`、JSON-LD 与亮/暗双主题；
   - 自动生成 `robots.txt`、`sitemap.xml`、`llms.txt`、`llms-full.txt`、`og-cover.svg`。
2. 打包 `_site/` 静态产物（包含上述所有根目录文件及 `jev-chapter01..06/*.html`、`jev-chapter01..06/jev-chapter0*.md`）并部署至 GitHub Pages。

---

## 4. 验收清单

- [ ] `https://liukaiyang11.github.io/JEV_fengliu/robots.txt` 返回 `HTTP 200`
- [ ] `https://liukaiyang11.github.io/JEV_fengliu/sitemap.xml` 返回 `HTTP 200` 且包含全部 15 个核心 URL
- [ ] `https://liukaiyang11.github.io/JEV_fengliu/llms.txt` 与 `/llms-full.txt` 返回 `HTTP 200` 且无 base64 噪音
- [ ] 首页与 6 个单章页均包含合法 JSON-LD（`Book` / `TechArticle` / `FAQPage`）、`canonical` 与 `og:*` 标签
- [ ] 6 个独立章节页支持亮/暗双主题切换及返回合订本首页
- [ ] GitHub 仓库 About 已配置站点地址与 Topics
