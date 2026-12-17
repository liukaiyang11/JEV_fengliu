---
name: fengliu-knowledge-viz
description: >-
  Universal editorial publishing and knowledge visualization engine for
  「风柳骑士 · Knowledge Visualization」. Supports both long-form essays (essay mode,
  e.g. FDE series) and deep technical research handbooks (handbook mode, e.g. JEV
  series with 2-level collapsible TOC, chapter progress bar, dark code blocks with
  copy, MathML formulas, interactive labs, and quizzes). Reads project-level
  viz-profile.json to adapt series branding, diagram footers, and enabled modules.
---

# 风柳骑士 · Knowledge Visualization（通用知识可视化出版引擎）

本技能用于将各类长文、实战指南或深度技术研究手册制作/统一为「风柳骑士 · Knowledge Visualization」出版级交付包，实现跨系列一致的品牌视觉、程序化 SVG 图形、离线单文件交互 HTML、完整 Markdown、3000px 高清 PNG 与 ZIP 打包。

---

## 1. 项目级配置（`viz-profile.json`）

开始工作前，先读取当前项目根目录的 `viz-profile.json`（若不存在，则按默认 `essay` 模式执行或先引导创建）：

```json
{
  "series_name": "AI 决策模型深度研究",
  "series_code": "JEV / GEV",
  "brand_footer": "风柳骑士  /  AI 决策模型深度研究",
  "mode": "handbook",
  "file_pattern": "jev-chapter0N",
  "features": {
    "two_level_toc": true,
    "chapter_bar": true,
    "dark_code_copy": true,
    "mathml": true,
    "quiz": true,
    "lab": true
  },
  "chapters": [
    {"num": "01", "label": "认知"},
    {"num": "02", "label": "原理"},
    {"num": "03", "label": "性能"},
    {"num": "04", "label": "业务"},
    {"num": "05", "label": "生态"},
    {"num": "06", "label": "工程"}
  ]
}
```

### 两种内置出版模式
- **`essay`（实战长文模式，如 FDE 系列）**：单级编号目录（`01`–`XX`）、精简工具快捷区、标准 `.tool` 商业测算/清单卡片。
- **`handbook`（深度研究手册模式，如 JEV 系列）**：两级自动折叠目录（`1.1` + `1.1.1`）、顶部章节进度条（`.chapter-bar`）、深色代码块+一键复制、MathML 公式排版、交互实验（`.lab`）与自测题（`.quiz`）。

---

## 2. 品牌视觉与原稿保护铁律

### 四色体系（严禁引入品牌外杂色，包括原有的青绿色 `#087f8c`）
- **深墨蓝 `#172B3A`**：主体结构、深色表头、深色代码块底、正文文字、次级箭头
- **暖纸白 `#F5F4EF`**：画布与页面底色、卡片底色、深底反白文字
- **焦橙色 `#D96C37`**：顶部阅读进度条、图框竖条、核心节点、当前章高亮、关键控件与主链路箭头
- **石墨灰 `#56616C`**：辅助说明、参考线、图注、页脚洞察

### 原始内容保护
- **严禁擅自删减、摘要或改写已确认的正文、表格、数学公式、代码示例、实验参数、自测题、图注与参考资料**。
- 严禁简化图形结构或改变节点/箭头关系。
- 英文专业术语首次出现时附带中文解释（优先采用独立术语条 `.term`，不改动原稿正文）。

---

## 3. 标准六步交付工作流

### 第 1 步：读取配置与内容盘点
1. 读取项目根目录 `viz-profile.json`，确认 `series_name`、`brand_footer`、`mode` 与 `features`。
2. 逐节盘点章节结构、图注、表格、公式（LaTeX / MathML）、代码块、交互实验（Lab）与自测题（Quiz）。
3. 创建标准交付目录（按 `file_pattern` 命名，内含 `svg/` 与 `png/`），留档原稿。

### 第 2 步：程序化绘制统一品牌 SVG
使用 [svg_core.py](./scripts/svg_core.py)：
- 导入 `Canvas` 及四色常量，实例化时传入 `brand=profile["brand_footer"]`（自动应用当前系列的图尾落款，不再写死单一路径）。
- 统一图框：焦橙竖条 + 编号（如 `1–01`）+ 中文图题 + 右上角图型标签 + 底线 + 一句话洞察 + 品牌落款。
- 画布宽度 `1000`–`1120`，高度随内容自适应，保证中文清晰无重叠。

### 第 3 步：渲染 3000px 高清 PNG 并目视抽检
```bash
python3 .agents/skills/fengliu-knowledge-viz/scripts/render_pngs.py \
  --dir <chapter_dir> \
  --sheet-out /tmp/viz_sheets
```
- 自动校验 XML 合法性与四色规范（0 品牌外杂色）。
- 通过 Chrome Headless 批量渲染 **3000px 宽**高清 PNG，并生成 4×4 目视抽检拼图。
- **必须用 `read_file` 查看拼图**，发现压线、拥挤或遮挡立即微调坐标并重导出。

### 第 4 步：组装离线 HTML 与完整 Markdown
- 以 [article_shell.html](./resources/article_shell.html) 为母版填充：
  - 统一几何品牌 Logo 顶部栏 + 焦橙色阅读进度条 + 右侧快捷入口（如 `自测 ↘` / `实验 ↘`）+ 移动端抽屉目录。
  - 按 `features` 按需启用两级折叠目录、`.chapter-bar`、深色代码块一键复制、MathML、`.lab` 与 `.quiz`。
  - 全部 SVG 以 Base64 内嵌实现单文件离线可读，配 `图 N-X　标题` + `放大查看 ↗` 标准灯箱（适应窗口 / 原始尺寸 / 关闭）。
- Markdown 保留完整正文、表格、公式与参考资料，插图使用相对路径 `svg/<id>.svg` 并链接至同级离线 HTML。

### 第 5 步：自动化布局、交互验收与 ZIP 打包
```bash
python3 .agents/skills/fengliu-knowledge-viz/scripts/qa_and_package.py \
  --dir <chapter_dir> \
  --name <base_name> \
  --zip
```
- 在 Chrome Headless 离线环境验证 `1440px` 与 `390px` 视口：断图数为 0、无横向溢出、锚点零失效、JS 零报错。
- 校验 Markdown 中所有相对图链零缺失，并打包/校验 ZIP 完整性。
- 针对本章交互实验（Lab）与自测题（Quiz），补充定向脚本验证默认值、动态响应与重置。

### 第 6 步：撰写交付与验收说明
在交付目录下生成 `交付与验收说明.md`，明确列出文件清单、原稿保护说明、实测通过项与未验证边界。
