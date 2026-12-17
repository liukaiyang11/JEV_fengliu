# AI 决策模型深度研究（JEV / GEV Handbook）

> **风柳骑士 · Knowledge Visualization（知识可视化）**  
> 一个**完全开放**的 AI 决策模型深度研究交互式技术手册项目——从技术定位、架构训练、评测选型、商业价值、开源生态到工程实践，全书 6 章 · 158 张原创矢量图 · 33 个交互式实验 · 83 道自测题。

🌐 **在线阅读站点**：[https://liukaiyang11.github.io/JEV_fengliu/](https://liukaiyang11.github.io/JEV_fengliu/)

---

## ✨ 开放声明

本项目是一个**完全开放**的知识可视化与技术研究仓库：
- 所有章节正文、SVG 矢量图、交互式实验、自测题库、构建脚本及工程代码均对外公开；
- 欢迎自由阅读、下载离线单文件合订本（`JEV-Handbook.html`）、Fork 复用、二次创作与分享传播；
- 欢迎通过 **Issue** 提出勘误与建议，或通过 **Pull Request** 一起完善内容与交互体验。

---

## 📚 全书六章目录

| 章节 | 主题 | 在线直达 | 源码目录 |
| :--- | :--- | :--- | :--- |
| **第 01 章** | 认知 · 技术定位 | [在线阅读](https://liukaiyang11.github.io/JEV_fengliu/#ch01) | [`jev-chapter01/`](./jev-chapter01/) |
| **第 02 章** | 原理 · 架构训练 | [在线阅读](https://liukaiyang11.github.io/JEV_fengliu/#ch02) | [`jev-chapter02/`](./jev-chapter02/) |
| **第 03 章** | 性能 · 评测选型 | [在线阅读](https://liukaiyang11.github.io/JEV_fengliu/#ch03) | [`jev-chapter03/`](./jev-chapter03/) |
| **第 04 章** | 业务 · 商业价值 | [在线阅读](https://liukaiyang11.github.io/JEV_fengliu/#ch04) | [`jev-chapter04/`](./jev-chapter04/) |
| **第 05 章** | 生态 · 开源拆解 | [在线阅读](https://liukaiyang11.github.io/JEV_fengliu/#ch05) | [`jev-chapter05/`](./jev-chapter05/) |
| **第 06 章** | 工程 · 工程实践 | [在线阅读](https://liukaiyang11.github.io/JEV_fengliu/#ch06) | [`jev-chapter06/`](./jev-chapter06/) |

---

## 🎨 界面与交互特性

- **亮色 / 暗色双主题切换**：
  - **亮色风格（默认）**：温润纸感底色（`#F5F4EF`）搭配深海军蓝（`#172B3A`）与赤陶橙（`#D96C37`），适合日间沉浸式长文阅读；
  - **暗色风格**：深曜石板岩底色（`#0F141B`）搭配柔和象牙白文字（`#E8E6DF`）与暖琥珀强调色（`#E8824D`），全量适配代码块、表格、实验面板、弹窗与 158 张 SVG 图表，自动记忆偏好设置。
- **全书零刷新阅读**：顶部 6 章标签页一键切换，支持 URL Hash 直达任意章节或小节。
- **全书目录检索**：支持 `⌘K` / `Ctrl+K` 跨六章实时检索 429 个标题节点。
- **交互式实验与自测**：内置 33 个可调参计算器/模拟器与 83 道全书自测题，侧边栏实时汇总学习进度。
- **矢量图放大查看**：所有 158 张 SVG 图表均支持点击进入灯箱，自由切换“适应窗口 / 原始尺寸”。
- **离线单文件可用**：`JEV-Handbook.html` 与 `index.html` 为完全自包含的单文件 HTML，无需联网即可打开全部内容与交互。

---

## 🗂️ 仓库结构

```text
JEV_fengliu/
├── .github/workflows/deploy.yml   # GitHub Actions 自动构建并部署至 GitHub Pages
├── build_handbook.py              # 全书六章合订本构建脚本（输出 index.html 与 JEV-Handbook.html）
├── viz-profile.json               # 系列视觉与模块配置
├── index.html                     # 在线站点入口（自动构建产物）
├── JEV-Handbook.html              # 离线单文件合订本（与 index.html 同步）
├── jev-chapter01/ ~ jev-chapter06/# 各章节文档、SVG/PNG 图表、源码与工程样例
└── .agents/skills/                # Knowledge Visualization 模板与排版资源
```

---

## 🛠️ 本地构建与自动部署

### 本地构建

只需要 Python 3 和 `beautifulsoup4`：

```bash
pip install beautifulsoup4
python3 build_handbook.py
```

执行后会自动汇总 6 个章节并更新根目录的 `index.html` 与 `JEV-Handbook.html`，直接用浏览器打开即可预览。

### 自动部署（GitHub Actions）

本仓库已配置 [`.github/workflows/deploy.yml`](./.github/workflows/deploy.yml)：每次推送代码或文档修改到 `main` 分支后，GitHub Actions 会自动运行 `python3 build_handbook.py` 并将最新站点发布到 [GitHub Pages](https://liukaiyang11.github.io/JEV_fengliu/)。

---

## 🤝 参与贡献

1. Fork 本仓库并创建你的分支；
2. 修改章节内容、图表或脚本，本地运行 `python3 build_handbook.py` 验证构建；
3. 提交 Pull Request 或直接开 Issue 交流讨论。
