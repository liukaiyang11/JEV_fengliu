# JEV 决策模型研究 · 第五章 HTML 工程

## 阅读
- 推荐直接打开 `standalone.html`：样式、脚本、26 张 SVG 均内嵌，不依赖 CDN；实验源码链接需保留同目录 labs。
- 或解压后打开 `index.html`，保持 assets、source、labs 目录不变。
- 本地文件的 LocalStorage 支持因浏览器而异。若进度保存受限，可以在本目录运行 `python3 -m http.server 8000`，浏览器访问 http://127.0.0.1:8000/ 。
- 外部参考资料需要联网；网页实验本身不访问模型或远程服务。

## 工程
- source/chapter05.md：结构化重建正文，非原对话逐字导出。
- source/build.py：正文及 SVG 生成器，运行需要 `pip install mistune`。
- source/style.css / interactions.js：响应式样式及原生 JavaScript 交互。
- assets/：26 张独立 SVG；图形采用统一技术文档风格重绘，部分复杂分支简化为逻辑层级，并非原图截图。
- labs/test_contract.py：重建的离线协议测试，`python3 labs/test_contract.py` 可运行；11 项测试通过。
- labs/results.txt：本次重新执行的真实日志。
- preview/：Chromium 实际页面截图。
- QA-report.json：本次浏览器验收结果。

## 证据与限制
第一章原始 HTML/CSS 未取得，按照此前布局描述重建，不保证逐像素一致。保留原章主要章节、5 个实验、17 道自测、23 项资源和 25 条参考资料；部分正文及代码压缩重排。外部链接、许可证、模型参数本次未重新联网审计。真实模型、DSH 插件未运行。当前浏览器禁止 file:// 导航，因此采用内存加载自包含 HTML 验证；未验证本地文件导航、LocalStorage 跨刷新持久化和实际剪贴板操作。浏览器验收不代表所有设备兼容。
