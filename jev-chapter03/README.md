# AI 决策模型深度研究 · 第三章

**决策模型的参数规模、性能评测与工程选型**

## 阅读方式

1. 解压整个目录，双击 `index.html`，建议使用 Chrome、Edge 或 Safari。
2. 左侧章节目录可展开小节，右侧为实验、自测、工程文件快捷入口。手机端点击顶部“目录”。
3. 6 个实验可实时调整参数、重新计算，并恢复默认值；14 道自测题可展开答案及勾选学习进度。浏览器允许 LocalStorage 时会保存进度和主题；否则当前页面仍能使用。
4. 图表均可放大。图表、公式、样式和交互均内嵌在 HTML，无需 CDN、Node.js 或互联网。仅参考资料外链需要联网。
5. 如果浏览器限制直接打开本地文件或持久化存储，可在解压目录运行 `python3 -m http.server 8000`，打开 `http://localhost:8000/`。

## 目录

```text
jev-chapter03/
├── index.html                 # 单文件离线阅读页
├── chapter03.md               # 可阅读的 Markdown 导出
├── README.md
├── QA-report.json             # 浏览器与资源检查
├── assets/                    # 26 个公式 SVG
├── diagrams/                  # 28 张编号图表 + 7 张辅助 SVG
├── source/                    # 正文模板、样式、交互、图表生成、构建/测试脚本
├── labs/                      # 原章实验源码重建、报告数值整理、本次轻量复跑结果
├── research/                  # 20 条研究债务、勘误、来源清单
├── model-registry/            # 原章模型注册表示例
└── preview/                   # 8 张 Chromium 实际页面截图
```

## 继续维护（Codex 或本地开发）

直接编辑 `source/chapter03.md`（正文构建模板）、`source/style.css`、`source/interactions.js`、`source/diagrams.py`，然后运行：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r source/requirements.txt
python source/build.py
```

`chapter03.md` 是适合直接阅读的 Markdown 导出；交互实验链接到 HTML，原公式 LaTeX 保留。构建依赖只在重新生成网页时使用，阅读不需要安装任何依赖。`source/test_offline.py` 为浏览器验收脚本（需要 Chromium/Playwright）。

## 版本及证据边界

- 沿用前两章三栏阅读、青绿色主题、深浅色切换和离线技术文档的布局规范。原第一章 HTML 没有挂载到当前环境，因此不是直接复制原 CSS。
- 以第三章对话正文重建，保留章节结构、核心段落、表格、数值、原始引用入口、公式和交互逻辑。图表样式与部分卡片说明根据 HTML 重建，未进行逐字节原文比较。本次不重新进行模型资料研究或改变原章研究结论。
- `labs/results.json` 是此前对话报告数值的整理件，而非原始日志。原实验代码从可见源码重建，增加相对路径与 32,000 词表的低内存默认模式。本次实际复跑记录见 `labs/rerun-results.json` 和 `labs/rerun.log`，未覆盖原章正文中的数值。实际模型未下载运行。
- 当前容器的托管 Chromium 禁止文件与 localhost 导航，测试以原 HTML 内容注入浏览器的方式执行。已阻断外部网络并验证实际页面渲染、交互、目录和资源；直接 file:// 双击及跨刷新 LocalStorage 保存未在此环境实证。
- `QA-report.json` 记录自动检查范围和结果；预览截图来自实际生成的页面。所有图表仍使用矢量资源，截图只作布局预览。
