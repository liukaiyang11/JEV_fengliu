# AI 决策模型深度研究 · 第二章

## 阅读方式

解压后双击 `index.html`，使用 Safari、Chrome 或 Edge 阅读。不需要 Node.js、后端服务或在线 CDN。HTML 内嵌全部 SVG、公式、样式与 JavaScript，独立复制这一 HTML 文件也可以阅读。外部参考资料链接与安装 Python 依赖需要联网。

## 本次交付

- 12 个正文小节及四个附录，延续第一章的六章路线。
- 26 张正文 SVG 图、2 张 Python 实验架构图、33 个公式 SVG。
- 7 个可调参数的浏览器交互实验；12 道可展开答案的自测题。
- 三栏阅读界面、章节与小节导航、阅读进度、深浅色切换、移动端适配、图示放大与 SVG 导出、代码复制。
- 两个 CPU PyTorch 实验已在本次环境执行验证；真实大型模型示例默认不下载，未进行实际推理验证。

## 目录

```
index.html                     # 独立离线 HTML
assets/diagrams/                # 28 张可编辑 SVG
assets/formulas/                # 33 个矢量公式
source/chapter02.md             # 构建模板（含插图及交互标记）
source/chapter02-expanded.md    # 展开图片、代码及自测的 Markdown 阅读稿
source/style.css                # 样式
source/interactions.js          # 七个实验与阅读交互
source/diagrams.py              # 图示生成源码
source/build.py                 # HTML 构建脚本
source/test_offline.py          # 离线浏览器验收脚本
source/formula-index.json       # LaTeX 与 SVG 对照索引
source/lab01-output.txt         # 实际运行输出
source/lab02-output.txt         # 实际运行输出
labs/                          # 可运行 Python 实验与安装说明
preview/                       # 9 张实际浏览器截图
QA-report.json                 # 验收结果与限制
```

## 在 Codex 中继续编辑

编辑 `source/chapter02.md`、`source/diagrams.py`、`source/style.css` 或 `source/interactions.js`，安装 `mistune beautifulsoup4 matplotlib` 后运行 `python source/build.py`。生成时会刷新独立 HTML 和展开 Markdown。验收脚本使用 Playwright + Chromium；如在 Mac 上运行，需安装对应浏览器并修改脚本中 Chromium 的执行路径。

## 验收边界

- 已在桌面及手机尺寸的 Chromium 离线环境中，以实际 HTML 字节加载测试：61 张 SVG（含公式）全部加载，七个交互实验均通过数值或状态检查，自测、目录、主题、放大功能通过测试，未出现外部网络请求或 JavaScript 异常。
- 当前环境限制了 file:// 导航，因此采用 Chromium 的 set_content 加载同一份 HTML 进行离线测试，未直接测试双击本地文件或持久化存储；未在用户的 Mac/Safari 真机验证。
- 第一章原始 HTML 文件未能取得；根据先前描述重建同类阅读风格，非像素级样式复用。
- 正文为对话第二章的重新编排稿，保留章节结构、核心技术点、案例、公式、图、实验、自测和参考入口，部分重复叙述有合并，不是逐字转录。未在此排版任务中重新核验所有外部引用及模型版本事实。
