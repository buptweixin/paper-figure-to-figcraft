<div align="center">

<h1>Paper Figure to FigCraft</h1>

### 将 NanoBanana 生图稿或论文截图高保真重建为 macOS 本地可编辑的 FigCraft 矢量科研图。

[![License: MIT](https://img.shields.io/badge/license-MIT-236d4c?style=flat-square)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.3.0--figcraft.1-236d4c?style=flat-square)](CHANGELOG.md)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-FigCraft-1f2328?style=flat-square)](.agents/skills/paper-figure-to-figcraft/SKILL.md)
[![FigCraft](https://img.shields.io/badge/FigCraft-%E5%BC%80%E6%BA%90%20Rust%20%C2%B7%20%E7%A6%BB%E7%BA%BF-0EA5C6?style=flat-square)](https://github.com/storytold/figcraft)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon%20%26%20Intel-111111?style=flat-square)](docs/CODEX_QUICKSTART.md)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](docs/DEVELOPMENT.md)

[English](README.md) · **简体中文**

[快速开始](#-快速开始) • [工作原理](#-工作原理) • [案例](#-案例) • [Demo](#-demo) • [最近更新](#最近更新) • [常见问题](#-常见问题)

<br>

<a href="examples/agentthink/README.md"><img src="assets/agentthink-reconstruction.png" alt="原图、截图重建与有来源重建的效果对比" width="100%"></a>

<sub>原图 · 截图重建 · 有来源重建 · <a href="examples/agentthink/README.md">案例与文件</a> · <a href="assets/agentthink-reconstruction-details.png">放大细节</a></sub>

</div>

<br>

**Paper Figure to FigCraft** 是基于 [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma) fork 并深度适配开源 Rust 设计软件 [**FigCraft**](https://github.com/storytold/figcraft) 与 **macOS** 的 Agent Skill。它可将 NanoBanana 等生图模型生成的概念图或论文截图重建为**本地离线、完全可编辑的 `.figcraft` 文件**，无需 Figma 账号、无需云端 OAuth、不受 MCP 50,000 字符载荷上限限制，并可直接导出用于 LaTeX 投稿的矢量 PDF / SVG 以及 `.fig` 文件（同时保留原版 Figma MCP 与 Windows PowerPoint 路径）。

## 最近更新

**0.3.0-figcraft.1 · 2026 年 12 月 22 日** — [完整更新日志](CHANGELOG.md)

- **新增原生 FigCraft 渲染与导入引擎（`tools/figcraft_import.py`）**：通过 `figcraft-cli run` 一次性原子构建 `.figcraft` 文档，完整还原画板分区、矩形圆角、线性渐变（含色标透明度）、虚线描边、原生可编辑文字（默认 Times New Roman）、受控 RGB 图像层（`image.place`）以及内联 SVG 矢量子树（`file.import` + `node.reparent`）。
- **深度适配 macOS**：自动探测 `/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`，兼容 macOS 系统自带 Python 3.9+，支持 `--check-env` 环境体检、`--strict-fonts` 字体检查、`--render` 导出 2x 高清 PNG 预览、`--export-pdf` / `--export-svg` / `--export-fig`，以及 `--open`（直接用 `FigCraft.app` 打开）。
- **安全增量更新与位图审计**：`--in existing.figcraft --in-place` 支持全量或 `--panel` / `--node-range` 局部更新；先写入临时文件并完成位图边界审计，通过后再原子替换，保留无关图层且失败零损坏。
- **多助手一键安装**：`python3 tools/install_skill.py --target codex|claude|agents|gemini`（或 `--dest` 自定义路径）。
- **支持 FigCraft MCP 实时协作（`prompts/06-figcraft.md`）**：默认走零配置本地 CLI，也支持连接 `figcraft-cli mcp` 在打开的 FigCraft 窗口中实时编辑。

已有安装可在仓库目录运行：

```bash
git pull --ff-only
python3 tools/install_skill.py --update
```

旧安装会自动备份。通过 ZIP 安装的用户，可下载新版仓库后运行同一安装命令，并加上 `--update`。

## ✨ 特性

- **原生可编辑图层**：文字保持为文字，形状和箭头保持为矢量；只有输入、输出照片保留为图片层。
- **还原容易丢失的细节**：渐变、局部文字底板、透明度、虚线、贝塞尔曲线和图层叠放顺序。
- **内置复核闭环**：先查整图，再查局部细节和可编辑性，只修正受影响的元素。
- **修改无需从头再来**：后续修改直接更新已有 Figma 画板，指定保持不变的元素不受影响。
- **论文级排版默认值**：正文默认 Times New Roman，并设置清晰的字号层级；均可按需覆盖。
- **无需额外 API Key**：在 AI 助手及所选绘图工具中运行，不需要 VLM API Key 或原始生图提示词。
- **Figma 或 PowerPoint**：默认交付 Figma 画板，也可直接生成原生 `.pptx`；SVG/PDF 按需导出。
- **两条重建流程**：有来源时获取、核对并使用原始素材；无来源时完成整张截图的重建。
- **按外观选择方法**：通过匹配的 SVG、几何重建或局部描摹，保留轮廓、配色与可辨认的组成部分。

## 🚀 快速开始

**准备（macOS）**

- 本机安装 [FigCraft](https://github.com/storytold/figcraft)（macOS 可执行 `brew install --cask figcraft`）。`figcraft_import.py` 会自动查找 `/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`，无需手改 `PATH`。
- 支持看图、加载本地 Skill 并运行脚本的 AI 助手（Codex、Claude Code、Antigravity / T3 Code 等）。
- Python 3.9+（兼容 macOS 系统自带 `python3`）。图片裁剪、描摹和 PDF 提取按需使用可选依赖（Pillow / VTracer / PyMuPDF）。
- *（可选）* 如需输出到云端 Figma 或 Windows PowerPoint，仍保留原版路线。

**1. 安装 FigCraft 与 Skill**

```bash
brew install --cask figcraft
git clone https://github.com/buptweixin/paper-figure-to-figcraft.git
cd paper-figure-to-figcraft
python3 tools/figcraft_import.py --check-env
python3 tools/install_skill.py            # 默认安装到 Codex (~/.codex/skills/paper-figure-to-figcraft)
# 其他助手预设目录：
# python3 tools/install_skill.py --target claude
# python3 tools/install_skill.py --target agents
# python3 tools/install_skill.py --target gemini
```

用 `--update` 更新已有安装；也可用 `--dest <技能目录>/paper-figure-to-figcraft` 指定位置。不想安装时，在助手中打开仓库并让它读取 `.agents/skills/paper-figure-to-figcraft/SKILL.md` 即可。

**2. 用 FigCraft 重建一张科研图**

上传完整参考图（例如 NanoBanana 生图结果或论文截图），发送：

```text
使用 $paper-figure-to-figcraft，将附图重建为可编辑的 FigCraft (.figcraft) 文件，
用 FigCraft 实际渲染的 2x 预览核对整图与局部细节，
修正后交付 .figcraft 文件、预览图以及可用于 LaTeX 的矢量 PDF。
来源（可选）：<论文链接、PDF 或原始素材位置>
```

也可以直接用内置案例测试完整流水线：

```bash
python3 tools/figcraft_import.py examples/planwam/planwam.scene.json \
  local-outputs/planwam.figcraft \
  --render local-outputs/planwam.png --scale 2 \
  --export-pdf local-outputs/planwam.pdf --strict-fonts --open
```

完整安装、macOS 与 FigCraft MCP 指南：[docs/CODEX_QUICKSTART.md](docs/CODEX_QUICKSTART.md) · [prompts/06-figcraft.md](prompts/06-figcraft.md)

## 🔄 工作原理

```mermaid
flowchart LR
    A[参考图与可选来源] --> B{有匹配的可用来源?}
    B -->|有| C[获取并核对原始素材]
    B -->|无| D[识别截图中的可见特征]
    C --> E[重建文字、几何与局部轮廓]
    D --> E
    E --> T{输出方式}
    T --> F[可编辑 Figma 图]
    T --> P[原生 PowerPoint 对象]
    F --> G[整图与局部对照复核]
    P --> G
    G -->|修正差异| E
    G --> H[交付 Figma 画板或 PPTX]
```

**有来源重建**：根据论文、PDF 或项目来源自行获取可访问的素材，确认与参考图匹配，再提取并重建相关对象。提取到的位图仍需进行矢量重建。

**截图重建**：保留能辨认的轮廓、配色和组成关系，规则部分用几何形状重建，不规则轮廓按需描摹，再修复碎边和失真。处理范围覆盖整张图。

来源为可选信息。只有标题时，默认将查找控制在约 90 秒；来源无法访问或不匹配时继续使用截图。两条流程都检查实际 Figma 或 PowerPoint 结果，先核对整图，再放大细节；修正顺序为内容与连接关系、可读性、外观。[完整流程](prompts/04-source-routing.md)

<details>
<summary><b>复核检查什么</b></summary>

<br>

| 检查层次 | 检查内容 | 输出 |
| --- | --- | --- |
| 整图 | 内容遗漏、分区布局、相对尺寸、分组及跨区箭头端点 | 定位结构差异 |
| 局部放大 | 文字准确性与完整显示、间距、曲线、渐变、底板、重复元素和遮挡顺序 | 标明区域、实际差异及修正方式 |
| 可编辑性 | 可编辑文字、独立矢量元素、合理分组及受保护内容 | 确认可继续修改，且不影响受保护元素 |

完整说明：[prompts/02-review.md](prompts/02-review.md)

</details>

## 🎨 案例

### PowerPoint

文字可以直接改，模块、箭头和曲线使用原生形状，复杂插画保留为独立 SVG。下面展示的是 PowerPoint 中实际选中对象的状态。

![PowerPoint 原生可编辑对象展示](assets/powerpoint-showcase.png)

| Aurora | P-GenRM |
| --- | --- |
| [**下载 PPTX**](examples/aurora/Aurora.pptx) · [案例说明](examples/aurora/README.md#powerpoint) | [**下载 PPTX**](examples/pgenrm/P-GenRM.pptx) · [案例说明](examples/pgenrm/README.md) |
| 83 个文字框 · 64 个原生形状 · 27 个 SVG 对象 | 69 个文字框 · 122 个原生形状 · 13 个 SVG 对象 |
| [干净成图](examples/aurora/powerpoint.png) · [选中对象](examples/aurora/powerpoint-selected.png) | [干净成图](examples/pgenrm/powerpoint.png) · [选中对象](examples/pgenrm/powerpoint-selected.png) |

<details>
<summary><b>对比原图与 PowerPoint 重建结果</b></summary>

![Aurora 原图与 PowerPoint 结果](assets/aurora-powerpoint.png)

![P-GenRM 原图与 PowerPoint 结果](assets/pgenrm-powerpoint.png)

</details>

PPT 生成与自动验收当前支持 Windows＋本机 PowerPoint。论文引用和重建条件放在各案例说明中。[PowerPoint 环境配置](docs/CODEX_QUICKSTART.md#powerpoint)


### AgentThink

将截图中的文字、模块、图标和连线重建为可编辑图层；提供匹配的论文或原始素材时，还可以利用其中保留的更多细节。

![原图与截图重建的细节对比](assets/agentthink-v2-focus.png)

<details>
<summary><b>放大查看两种重建方式的细节</b></summary>

![原图、截图重建与有来源重建的细节对比](assets/agentthink-reconstruction-details.png)

对比覆盖训练素材、地图与车辆、冻结与训练标记、评估图标及角色轮廓。

</details>

[案例文件与来源](examples/agentthink/README.md) · [历史版本对比](examples/agentthink-v2/README.md)

<table>
  <tr>
    <th width="50%">AgentThink</th>
    <th width="50%">PlanWAM</th>
  </tr>
  <tr>
    <td><a href="examples/agentthink/README.md"><img src="assets/agentthink-comparison.png" alt="AgentThink 原图与重建结果"></a></td>
    <td><a href="examples/planwam/README.md"><img src="assets/planwam-comparison.png" alt="PlanWAM 原图与重建结果"></a></td>
  </tr>
  <tr>
    <td>数据生成、两阶段训练、推理与评估的完整流程图。<br>文字、图形与连线均可独立编辑</td>
    <td>四联对比的世界模型规划方法示意图。<br><b>43</b> 个文字层 · <b>334</b> 个矢量对象 · <b>8</b> 处渐变</td>
  </tr>
  <tr>
    <td><a href="https://arxiv.org/abs/2505.15298">论文</a> · <a href="examples/agentthink/reference.png">参考图</a> · <a href="examples/agentthink/reconstruction.svg">SVG</a> · <a href="examples/agentthink/agentthink.scene.json">绘图文件</a></td>
    <td><a href="https://arxiv.org/abs/2610.11382">论文</a> · <a href="examples/planwam/reference.png">参考图</a> · <a href="examples/planwam/reconstruction.svg">SVG</a> · <a href="examples/planwam/planwam.scene.json">绘图文件</a></td>
  </tr>
</table>

<details>
<summary><b>局部细节对比</b></summary>

<br>

**AgentThink**：模型模块、曲线分支和奖励层

![AgentThink 局部细节对比](assets/agentthink-details.png)

**PlanWAM**：曲线连接、渐变和文字底板

![PlanWAM 局部细节对比](assets/planwam-details.png)

</details>

### Aurora

同一张时间序列科研图，分别根据截图和匹配的论文 PDF 重建。对照原图，查看弧形文字、序列曲线、领域插画和模态图标的还原效果。

![Aurora 原图、截图重建与有来源重建](assets/aurora-reconstruction.png)

<details>
<summary><b>放大查看 Aurora 细节</b></summary>

![Aurora 局部细节对比](assets/aurora-reconstruction-details.png)

</details>

来源：Wu 等，*[Aurora: Towards Universal Generative Multimodal Time Series Forecasting](https://arxiv.org/abs/2509.22295)*，Figure 1，PDF 第 2 页（arXiv v6）。两版均保留可编辑文字和矢量，无图片图层；正文使用新罗马字体。

[案例说明与论文引用](examples/aurora/README.md) · [截图重建结果](examples/aurora/screenshot.png) · [论文来源重建结果](examples/aurora/source-assisted.png)

参考图版权归原作者所有，来源与近似处理见各案例说明。

## 🎮 Demo

下载仓库后用浏览器打开 **`demo/index.html`**，无需安装，可离线使用。拖动分界线对照原图与重建结果，修改文字、填色和曲线，然后下载编辑后的 SVG。

![在离线 Demo 中对照原图并编辑 SVG](assets/workflow.gif)

Demo 使用预先重建好的 PlanWAM 样例展示可编辑效果，不执行 AI 重建。[操作说明](docs/SHOWCASE.md)

## 🧭 路线图

- [x] Agent Skill 调用 Figma 完成绘制、复核和导出
- [x] PlanWAM、AgentThink 可编辑案例及可视化对比
- [x] ~~Aurora 截图与有来源重建，配套整图及局部细节对比~~
- [x] Prompt 生成页面与离线 Demo
- [x] ~~来源获取、PDF 图片提取与截图重建流程~~
- [x] ~~AgentThink 完整重建、整图及多区域细节对比~~
- [x] ~~内置彩色与线性 SVG 素材，保留来源记录和许可~~
- [ ] 改善低分辨率角色轮廓、小配件及背景残边的处理
- [ ] 从原始 PDF 提取可复用的矢量与文字对象
- [ ] 按论文最终尺寸检查字号、线宽和间距
- [ ] 完善局部更新，保留用户在 Figma 中的手动修改
- [ ] 改善数学符号与公式的还原
- [ ] 风格迁移：保留内容与结构，调整配色、字体和视觉样式
- [x] ~~原生 PowerPoint 科研图与自动渲染、可编辑性检查~~
- [x] ~~Aurora、P-GenRM PPTX 示例和选中对象截图~~
- [ ] 扩展更多平台的 PPT 生成与验收
- [ ] 兼容 draw.io 等工具的可编辑导入与导出
- [ ] 扩充案例，提供可复现的还原质量评估
- [ ] 扩展更多助手与操作系统的兼容性验证

## 🚧 局限

- **不是像素级复刻**：还原度通过整图与局部复核判断，不提供通用的准确率数字。
- **小插画为近似重绘**：图库替换和局部描摹可能与原图存在差异；无法辨认的原文会被标注，不会臆测。
- **照片裁剪受参考图分辨率限制**：正式排版时优先使用原始数据集图片。
- **整图重新导入会覆盖托管图层上的手动修改**：重建前先复制一份手动编辑过的图。
- **已在 Codex 的 Figma 连接，以及 Windows＋本机 PowerPoint 上验证**：其他助手和 PPT 平台尚未全部测试。
- **PPT 复杂插画保留为 SVG 对象**：可移动、缩放和替换，不保证拆开后内部路径仍能完整编辑。
- **最终尺寸可读性需单独检查**：确定论文实际尺寸后再确认字号和线宽。

## ❓ 常见问题

<details>
<summary><b>需要 API Key 或原始生图提示词吗？</b></summary>

不需要。Skill 在 AI 助手内运行，只需要图片本身。论文链接、PDF 或原始来源为可选信息，可帮助找回更清晰的素材。

</details>

<details>
<summary><b>支持哪些 AI 助手？</b></summary>

已在 Codex 上验证。其他助手需要支持图片输入、本地 Skill 与脚本执行以及外部工具调用；安装时用 `--dest` 指向其技能目录。

</details>

<details>
<summary><b>需要安装 Figma 插件吗？</b></summary>

不需要自定义插件。Skill 使用助手中已连接的 Figma 工具，需要对目标 Design 文件有编辑权限。

</details>

<details>
<summary><b>Figma 没连上会怎样？</b></summary>

Skill 会先在本地准备绘图文件和 SVG，并说明缺少哪一步（未连接、授权过期、只读权限或无文件访问权限），问题解决后继续写入 Figma。

</details>

<details>
<summary><b>生成后还能继续改吗？</b></summary>

可以。直接在 Figma 中编辑，或把同一个 Figma 链接和修改要求发给助手，并说明哪些元素需要保持不变。

</details>

## 🤝 参与贡献

欢迎提交 Issue、想法和新案例。

- **问题或效果不符合预期**：提交 Issue，附上参考图（如可公开）、你的指令和所用助手。
- **新案例**：附上论文来源、可公开分发的参考图、`.scene.json` 和导出的 SVG。
- **代码修改**：提交 PR 前运行 [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) 中的检查。

## 🙏 致谢

**本开源项目已链接并认可 [LINUX DO 社区](https://linux.do/)。** 感谢社区在 AI 与设计工作流方面的分享和交流。

工作流参考了 [Image To Slice](https://github.com/50kg/image-to-slice) 和 [Linux.do 讨论：AI 与设计工作流参考](https://linux.do/t/topic/2314994/53)。局部描摹流程参考了 [ScanSci SVG](https://github.com/Rimagination/scansci-svg)，图标来源与许可见 [素材目录](assets/icons/catalog.json)。

## 📄 许可与合规声明

代码采用 [MIT 许可](LICENSE)，完整保留上游项目 [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma) 的版权与署名声明。参考图片、论文内容及据此重建的示例图保留原作者原有权利，来源见各案例说明；内置图标按 [素材目录](assets/icons/catalog.json) 及各自目录中的 `LICENSE` 文件分发。

本仓库**不包含也不再分发** FigCraft 源码或二进制文件，用户需从 [FigCraft 官方发布页](https://github.com/storytold/figcraft)（MIT OR Apache-2.0）自行安装。本项目为独立社区适配 Fork，与 FigCraft / ArtCraft (Storytold)、Figma, Inc.、Apple Inc.、Microsoft Corporation 或 Google LLC 无任何隶属、赞助或官方背书关系；文中提及的所有商标均归各自权利人所有。
