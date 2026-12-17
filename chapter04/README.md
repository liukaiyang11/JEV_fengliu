# AI 决策模型深度研究 · 第四章

## 快速阅读

解压后双击 `index.html`，建议使用最新版 Chrome / Edge / Safari。正文、公式、图示、交互逻辑和场景数据全部内嵌在此 HTML 中，不需要联网、安装依赖或启动服务器（外部参考资料需要网络）。单独复制 `index.html` 也可以阅读。浏览器如禁止 file:// 本地存储或剪贴板，请使用 CSV 下载功能；自测进度保存依赖浏览器允许本地存储。

## 页面功能

- 左侧章节目录、滚动高亮、阅读进度、移动端目录、返回顶部、打印 / PDF。
- 25 张编号 SVG 图示，可点击放大；原始 SVG 文件在 assets/。
- 8 个交互实验，支持滑块、数值输入、选择、动态结果和恢复默认参数。
- 30 条行业决策场景，支持关键词和行业联合筛选，CSV 下载与复制。
- 15 道自测题，答案折叠、完成勾选、进度统计、重置；支持本地存储时跨刷新保留。
- 14 条参考资料、代码块复制、数学公式 MathML。

## 工程目录

```
chapter04/
├── index.html                 # 完整单文件 HTML
├── chapter-04.md              # Markdown 阅读版本，实验跳转至 HTML
├── README.md                  # 使用说明
├── VERIFICATION.md            # 人类可读验收结果
├── verification.json          # 机器可读验收结果
├── assets/
│   ├── figure-4-01.svg ... figure-4-25.svg
│   ├── scenario-registry.csv
│   └── preview-*.png          # 实际浏览器截图
└── source/
    ├── chapter-04.md           # 生成用 Markdown 正文模板
    ├── visuals.py             # SVG 与可视化生成
    ├── data.py                # 场景、题目及引用数据
    ├── chapter-data.json       # 结构化数据快照
    ├── app.js                 # 实验、场景筛选、自测、导航
    ├── style.css              # 响应式页面样式
    ├── build.py               # HTML 构建脚本
    └── verify.py              # 浏览器验收脚本
```

## 后续使用 Codex 维护

编辑 source 下的正文、数据、图示、CSS 和 JS，再执行：

```bash
# 以下仅用于开发者重建，并非阅读依赖
# macOS: brew install pandoc
python3 -m pip install beautifulsoup4
python3 source/build.py
```

`build.py` 将生成 `index.html`、独立 SVG、数据 JSON 与 CSV。正文模板中的 `{{figN}}`、`{{labN}}` 是构建时占位符，不会在最终 HTML 中显示。根目录 Markdown 是本次另外导出的阅读版本，编辑源模板后若要同步更新该 Markdown，请相应重新导出。

## 内容保真与证据边界

本版本以第四章已输出的正文为依据，人工迁移原章节、正文、表格、公式和代码示例，重建图示、计算器和自测功能。无法获取第一章原始 HTML 包，因此采用相同的青绿色与蓝灰色研究手册设计思路而非原模板逐像素复用；未进行与原聊天逐字符自动差异比对。架构图使用 SVG 重绘，排版和部分图内表达进行了适配。原正文研究结论、厂商报告与教学模拟的区分予以保留。外部参考链接沿用原章，未另作事实核验。原正文“尚未生成 HTML”的描述作为历史交付状态保留，本包为后续转换成果。

浏览器测试报告见 VERIFICATION.md。测试容器无法直接导航 file:// 或 localhost，所以用 Chromium set_content 渲染 HTML 验证功能与布局；未在用户实际 Mac/Safari 环境验证本地文件打开、进度持久化及浏览器剪贴板权限。参考资料、业务案例与模型数据并未因为转换而变为新的独立实测结果。
