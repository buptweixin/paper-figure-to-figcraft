<div align="center">

<h1>Paper Figure to FigCraft</h1>

### 将 NanoBanana 等生图模型草稿与论文截图，高保真重建为 macOS 本地离线可编辑的 FigCraft 矢量科研图。

[![License: MIT](https://img.shields.io/badge/license-MIT-236d4c?style=flat-square)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.3.0--figcraft.1-236d4c?style=flat-square)](CHANGELOG.md)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-FigCraft-1f2328?style=flat-square)](.agents/skills/paper-figure-to-figcraft/SKILL.md)
[![FigCraft](https://img.shields.io/badge/FigCraft-%E5%BC%80%E6%BA%90%20Rust%20%C2%B7%20%E7%A6%BB%E7%BA%BF-0EA5C6?style=flat-square)](https://github.com/storytold/figcraft)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon%20%26%20Intel-111111?style=flat-square)](docs/CODEX_QUICKSTART.md)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](docs/DEVELOPMENT.md)

[English](README.md) · **简体中文**

[为什么用 FigCraft](#-为什么选择-figcraft) • [快速开始](#-快速开始) • [工作原理](#-工作原理) • [实时 MCP](#-可选连接-figcraft-实时-mcp) • [内置案例](#-内置案例与离线-demo) • [常见问题](#-常见问题)

<br>

<a href="examples/agentthink/README.md"><img src="assets/agentthink-reconstruction.png" alt="原图、截图重建与有来源重建的效果对比" width="100%"></a>

<sub>原图 · 截图重建 · 有来源重建 · <a href="examples/agentthink/README.md">案例与文件</a> · <a href="assets/agentthink-reconstruction-details.png">放大细节</a></sub>

</div>

<br>

**Paper Figure to FigCraft** 是基于 [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma) fork 并深度适配开源 Rust 设计软件 [**FigCraft**](https://github.com/storytold/figcraft) 与 **macOS** 的 Agent Skill。

只需向 AI 助手提供一张科研参考图（例如 NanoBanana 生图草稿或论文截图）以及可选论文来源，助手就会将图中的文字、框线、渐变、贝塞尔箭头和图标重建为**本地完全可编辑的 `.figcraft` 矢量源文件**，调用本机 `figcraft-cli` 渲染 2× 高清真实预览，自动完成整图与局部视觉复核修正，并一键导出可直接用于 LaTeX `\includegraphics` 的**无损矢量 PDF / SVG**（或 `.fig`）。

## 🦀 为什么选择 FigCraft？

| 能力对比 | 云端 Figma MCP | **FigCraft（本 Skill 默认）** |
| --- | --- | --- |
| 账号与隐私 | 需云端账号与 OAuth 授权，图片上传云端 | **100% 本地离线 `.figcraft` 文件**（未投稿/盲审论文绝对安全） |
| 载荷大小限制 | 单次 MCP 脚本上限 50,000 字符，需反复分片 | **无大小限制**，`figcraft-cli run` 一次性原子构建 |
| macOS 原生适配 | 依赖浏览器/Electron 与外置授权 | **自动探测 `/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`** 与 macOS Core Text 字体 |
| LaTeX 投稿导出 | 需在画布中手动导出 | **命令行一键 `--export-pdf`（真文字可选中）、`--export-svg`、`--export-fig`** |
| 视觉自检闭环 | 依赖远程截图/导出接口 | **本机秒级 `figcraft-cli export --scale 2` 2× PNG 预览** |
| 图形界面精修 | 云端画布 | **原生 Rust `FigCraft.app`（`--open` 秒开）+ 可选实时 `figcraft-cli mcp`** |

## ✨ 核心特性

- **原生可编辑 `.figcraft` 图层**：所有标签保持为真文字（正文默认 `Times New Roman`），框线、箭头与图标保持为独立矢量，渐变保留真实线性渐变与色标透明度，仅允许输入/输出照片使用图像层（`image.place`）。
- **原子构建与严格位图审计**：`tools/figcraft_import.py` 以单个原子撤销步执行整图构建，自动检测 `missingFonts` 并遍历完整图层树执行位图边界审计，杜绝模型把图标或文字偷换成位图。
- **安全原地增量修订**：支持 `--in figure.figcraft --in-place` 全量或按分区（`--panel a`）局部更新；先写入临时文件并完成审计，通过后再原子替换原文件，保留用户手动添加的无关图层。
- **内置整图与局部复核闭环**：对比 FigCraft 真实渲染的 2× 预览图与参考图，严格按「内容与连线 → 排版可读性 → 视觉细节」顺序修正。
- **macOS 开箱即用**：自动定位 `FigCraft.app` 内置的 `figcraft-cli`，兼容 macOS 系统自带 Python 3.9+，`--check-env` 一键体检 `Times New Roman` / `Comic Sans MS` 与依赖环境，`--open` 直接在 `FigCraft.app` 打开。
- **零额外 API Key**：直接运行在你现有的 AI 助手中（Codex、Claude Code、Antigravity / T3 Code 等），无需生图提示词或额外 VLM API Key。
- **双重建路径**：提供论文链接/PDF 时自动核对并提取原始清晰素材；仅提供截图时完整按截图重建。
- **保留兼容出口**：如显式需要，仍保留可选的云端 Figma MCP（`tools/bundle_figma.py`）与 Windows PowerPoint（`tools/ppt_native.py`）脚本。

## 🚀 快速开始

### 1. 环境准备（macOS / Linux / Windows）

- 本地安装 [**FigCraft**](https://github.com/storytold/figcraft)。macOS（Apple Silicon / Intel）一行安装：
  ```bash
  brew install --cask figcraft
  ```
  （Linux / Windows 安装包见 [FigCraft Releases](https://github.com/storytold/figcraft/releases/latest)。）
- **Python 3.9+**（直接兼容 macOS 系统自带 `python3`）。按需可选依赖：`Pillow`（图像裁剪）、`Pillow + vtracer`（复杂轮廓局部描摹）、`Pillow + PyMuPDF`（PDF 原图提取）。
- 支持看图、加载 Skill 与执行 Python 脚本的 AI 助手。

### 2. 克隆仓库、环境体检并安装 Skill

```bash
git clone https://github.com/buptweixin/paper-figure-to-figcraft.git
cd paper-figure-to-figcraft

# 自动探测 FigCraft.app 内的 figcraft-cli 与 macOS 字体环境
python3 tools/figcraft_import.py --check-env

# 安装到全局或当前论文项目目录
python3 tools/install_skill.py                  # Codex (~/.codex/skills/paper-figure-to-figcraft)
python3 tools/install_skill.py --target claude  # Claude Code (~/.claude/skills/...)
python3 tools/install_skill.py --target agents  # Agents (~/.agents/skills/...)
python3 tools/install_skill.py --target gemini  # Gemini (~/.gemini/config/skills/...)
# 或作为项目级 skill 安装到指定论文仓库内：
python3 tools/install_skill.py --dest /path/to/your-paper/.agents/skills/paper-figure-to-figcraft
```

已有安装可加 `--update` 自动备份并更新；加 `--package skill.zip` 可打包便携安装包。

### 3. 在 AI 助手中重建论文主图

上传完整参考图（如 NanoBanana 生图稿或论文截图），发送：

```text
使用 $paper-figure-to-figcraft，将附图重建为可编辑的 FigCraft (.figcraft) 矢量文件。
保持所有文字、框线、箭头、渐变和图标均为原生可编辑图层，
用 FigCraft 实际渲染的 2x 预览核对整图与局部细节，
修正后交付 .figcraft 源文件、预览图以及可直接用于 LaTeX 的矢量 PDF。
来源（可选）：<论文链接、PDF 或原始素材位置>
```

### 4. 直接体验本地 FigCraft CLI 流水线

在仓库内直接用内置案例实测（已在 macOS + `figcraft-cli 0.21.0` 验证通过）：

```bash
python3 tools/figcraft_import.py examples/planwam/planwam.scene.json \
  local-outputs/planwam.figcraft \
  --render local-outputs/planwam.png --scale 2 \
  --export-svg local-outputs/planwam.svg \
  --export-pdf local-outputs/planwam.pdf \
  --strict-fonts --open
```

对已有 `.figcraft` 文件做安全原地修订（支持全量或单分区 `--panel`）：

```bash
python3 tools/figcraft_import.py revised.scene.json \
  --in local-outputs/planwam.figcraft --in-place \
  --panel d --render local-outputs/planwam-v2.png --scale 2
```

完整安装与 macOS 配置指南：[docs/CODEX_QUICKSTART.md](docs/CODEX_QUICKSTART.md) · FigCraft 执行细则：[prompts/06-figcraft.md](prompts/06-figcraft.md)

## 🔄 工作原理

```mermaid
flowchart LR
    A[NanoBanana 草稿 / 论文截图 + 可选来源] --> B{是否有匹配原始来源?}
    B -->|有| C[获取并核对原始清晰素材]
    B -->|无| D[识别截图结构、文字与细节]
    C --> E[编写 version-1 .scene.json]
    D --> E
    E --> F[figcraft_import.py -> figcraft-cli run]
    F --> G[原子生成 .figcraft + 字体/位图审计 + 2x PNG 预览]
    G --> H[整图与局部放大视觉复核]
    H -->|修正内容、排版与细节| E
    H --> I[交付 .figcraft + 矢量 PDF / SVG / .fig]
```

1. **审图与编写 Scene JSON**（[prompts/01-reconstruct.md](prompts/01-reconstruct.md)）：结构化描述画板尺寸、分区边界、原生文字（`Times New Roman`、编辑字号 ≥16）、线性渐变、半透明文字打底、贝塞尔曲线、矢量图标（[prompts/03-vector-assets.md](prompts/03-vector-assets.md)）及受控 RGB 裁剪（[prompts/04-source-routing.md](prompts/04-source-routing.md)）。
2. **原生 FigCraft 构建与审计**（[prompts/06-figcraft.md](prompts/06-figcraft.md)）：`tools/figcraft_import.py` 将 scene 转为原子 `figcraft-cli run` 命令脚本，执行零缺字检查与零违规位图审计，并渲染 2× 原生预览图。
3. **视觉复核与按需导出**（[prompts/02-review.md](prompts/02-review.md)）：对照实际渲染图完成整图与局部细节验收，修正偏差后交付 `.figcraft` 以及 LaTeX 投稿用矢量 PDF / SVG。

## 🔌 可选：连接 FigCraft 实时 MCP

默认的本地 CLI 路径无需任何 MCP 配置。如果你希望 AI 助手在打开的 `FigCraft.app` 窗口中实时查看和微调选中图层：

1. 在 macOS 的 **FigCraft ▸ Preferences ▸ Integrations ▸ AI agents** 中开启 AI Agent 访问。
2. 在助手中配置 FigCraft 内置 MCP 服务：
   ```bash
   /Applications/FigCraft.app/Contents/MacOS/figcraft-cli mcp \
     --automation-read-root /path/to/your/workspace \
     --automation-write-root /path/to/your/workspace
   ```
   （加上 `--headless` 可无窗口运行 MCP。）
3. 也可用 `--emit-script-only` 仅导出标准命令脚本供 MCP `batch` 调用：
   ```bash
   python3 tools/figcraft_import.py examples/minimal.scene.json \
     --emit-script-only --script-out local-outputs/commands.json
   ```

## 🎨 内置案例与离线 Demo

上游内置的科研图案例均可直接用 `tools/figcraft_import.py` 在本机生成原生 `.figcraft`、2× 预览与矢量 PDF：

| 案例 | Scene 文件 | 特点 | 本地 FigCraft 一键构建命令 |
| --- | --- | --- | --- |
| **PlanWAM** | [planwam.scene.json](examples/planwam/planwam.scene.json) | 四联分区 · 43 个文字层 · 334 个矢量对象 · 8 处渐变 · RGB 视频叠层 | `python3 tools/figcraft_import.py examples/planwam/planwam.scene.json local-outputs/planwam.figcraft --render local-outputs/planwam.png --open` |
| **AgentThink** | [agentthink.scene.json](examples/agentthink/agentthink.scene.json) | 多阶段训练推理流程图 · 曲线分支 · 矢量图标 | `python3 tools/figcraft_import.py examples/agentthink/agentthink.scene.json local-outputs/agentthink.figcraft --render local-outputs/agentthink.png --open` |
| **P-GenRM** | [pgenrm.scene.json](examples/pgenrm/pgenrm.scene.json) | 含旋转标注与多分支结构的复杂流程图 | `python3 tools/figcraft_import.py examples/pgenrm/pgenrm.scene.json local-outputs/pgenrm.figcraft --render local-outputs/pgenrm.png --open` |
| **Minimal** | [minimal.scene.json](examples/minimal.scene.json) | 5 节点最小冒烟测试样例 | `python3 tools/figcraft_import.py examples/minimal.scene.json local-outputs/minimal.figcraft --render local-outputs/minimal.png` |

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
    <td><a href="https://arxiv.org/abs/2505.15298">论文</a> · <a href="examples/agentthink/README.md">案例说明</a> · <a href="examples/agentthink/agentthink.scene.json">Scene</a></td>
    <td><a href="https://arxiv.org/abs/2610.11382">论文</a> · <a href="examples/planwam/README.md">案例说明</a> · <a href="examples/planwam/planwam.scene.json">Scene</a></td>
  </tr>
</table>

**离线浏览器 Demo**：直接用浏览器打开仓库内的 `demo/index.html`，即可离线拖动对比并体验可编辑 SVG 效果。

## 🚧 局限说明

- **不是像素级复刻**：还原质量以整图与局部放大视觉复核、论文符号一致性和完全可编辑性为准，不承诺通用像素百分比。
- **FigCraft 处于早期 Alpha 阶段**：核心画板、形状、渐变、文字、SVG 导入以及 PNG/SVG/PDF 导出均已端到端验证；实验性 `.fig` 导出为尽力兼容（best-effort）。
- **全量重新导入会覆盖托管图层上的手动修改**：手调过 `.figcraft` 后建议先复制备份，或使用 `--panel` 局部更新 / FigCraft MCP 定点修改。
- **论文终稿需在真实双栏/单栏版面核验可读性**：将导出的 `*.pdf` 放入 LaTeX 编译后，再确认最终印刷字号与边距。
- **可选 PowerPoint 路径（`tools/ppt_native.py`）**仍仅支持 Windows + 本机 PowerPoint + `pywin32`；macOS 下推荐默认走 FigCraft 并导出矢量 PDF / SVG / PNG。

## ❓ 常见问题

<details>
<summary><b>需要 Figma 账号、插件或额外的 VLM API Key 吗？</b></summary>

完全不需要。默认 FigCraft 路线 100% 本地离线运行，只需本机安装 `FigCraft.app` 即可调用其内置 `figcraft-cli`，零云端登录、零 OAuth、零插件、零额外 API Key。

</details>

<details>
<summary><b>支持哪些 AI 助手和操作系统？</b></summary>

已在 macOS（Apple Silicon）+ `FigCraft.app`（`figcraft-cli 0.21.0`）+ 系统自带 Python 3.9+ 上完整实测通过；支持 Codex、Claude Code、Antigravity / T3 Code 及任何支持看图、本地 Skill 和 Python 执行的助手。安装 `figcraft-cli` 后同样支持 Linux 与 Windows。

</details>

<details>
<summary><b>生成之后怎么继续手动微调或让 AI 局部修改？</b></summary>

直接执行 `open -a FigCraft figure.figcraft` 即可在 `FigCraft.app` 中自由编辑每个文字、框、渐变和矢量路径；也可以把已有 `.figcraft` 路径发给助手，指定要修改的区域与保持不变的受保护元素，通过 `--in ... --in-place --panel ...` 做局部修订。

</details>

<details>
<summary><b>如果合作者需要 `.fig` 或 `.pptx` 怎么办？</b></summary>

可以直接在构建时加 `--export-fig out.fig` 导出实验性 `.fig` 归档，或显式调用保留的原版云端 Figma MCP 打包脚本（`tools/bundle_figma.py`）和 Windows PowerPoint 渲染脚本（`tools/ppt_native.py`）。

</details>

## 🧪 开发与验证

```bash
python3 -m unittest discover -s tools -p "test_*.py" -v
node --test tools/test_figma_import.cjs
node --check demo/app.js
node --check web/app.js
python3 tools/build_demo.py --check
```

开发架构与打包规范详见 [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)。

## 🙏 致谢

- 上游项目：[**`sidiangongyuan/paper-figure-to-figma`**](https://github.com/sidiangongyuan/paper-figure-to-figma)（MIT 许可）—— 原创 scene 规范、视觉复核闭环、矢量图标目录与科研图案例。
- 绘图引擎：[**`storytold/figcraft`**](https://github.com/storytold/figcraft)（MIT OR Apache-2.0）—— 面向 AI Agent 的纯 Rust 开源离线设计工具。
- 上游项目同时致谢 [**LINUX DO 社区**](https://linux.do/)、[Image To Slice](https://github.com/50kg/image-to-slice) 与 [ScanSci SVG](https://github.com/Rimagination/scansci-svg)；内置图标来源与许可见 [assets/icons/catalog.json](assets/icons/catalog.json)。

## 📄 许可与合规声明

代码采用 [MIT 许可](LICENSE)，完整保留上游项目 [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma) 的版权与署名声明。参考图片、论文内容及据此重建的示例图保留原作者原有权利，来源见各案例说明；内置图标按 [素材目录](assets/icons/catalog.json) 及各自目录中的 `LICENSE` 文件分发。

本仓库**不包含也不再分发** FigCraft 源码或二进制文件，用户需从 [FigCraft 官方发布页](https://github.com/storytold/figcraft)（MIT OR Apache-2.0）自行安装。本项目为独立社区适配 Fork，与 FigCraft / ArtCraft (Storytold)、Figma, Inc.、Apple Inc.、Microsoft Corporation 或 Google LLC 无任何隶属、赞助或官方背书关系；文中提及的所有商标均归各自权利人所有。
