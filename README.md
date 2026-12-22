<div align="center">

<h1>Paper Figure to FigCraft</h1>

### Rebuild AI-generated drafts (NanoBanana) and paper screenshots into native, offline-editable FigCraft vector figures on macOS.

[![License: MIT](https://img.shields.io/badge/license-MIT-236d4c?style=flat-square)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.3.0--figcraft.1-236d4c?style=flat-square)](CHANGELOG.md)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-FigCraft-1f2328?style=flat-square)](.agents/skills/paper-figure-to-figcraft/SKILL.md)
[![FigCraft](https://img.shields.io/badge/FigCraft-native%20Rust%20%C2%B7%20offline-0EA5C6?style=flat-square)](https://github.com/storytold/figcraft)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon%20%26%20Intel-111111?style=flat-square)](docs/CODEX_QUICKSTART.md)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](docs/DEVELOPMENT.md)

**English** · [简体中文](README.zh-CN.md)

[Why FigCraft](#-why-figcraft) • [Quick Start](#-quick-start) • [How It Works](#-how-it-works) • [Live MCP](#-optional-live-figcraft-mcp) • [Examples](#-examples) • [FAQ](#-faq)

<br>

<a href="examples/agentthink/README.md"><img src="assets/agentthink-reconstruction.png" alt="Reference, screenshot reconstruction and source-assisted reconstruction" width="100%"></a>

<sub>Reference · From a screenshot · With original source assets · <a href="examples/agentthink/README.md">Example and files</a> · <a href="assets/agentthink-reconstruction-details.png">Enlarged details</a></sub>

</div>

<br>

**Paper Figure to FigCraft** is an agent skill (forked from [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma)) adapted for [**FigCraft**](https://github.com/storytold/figcraft) — the open-source, offline-first Rust design tool — with first-class **macOS** support.

Give your AI assistant a research figure image (such as a NanoBanana concept draft or a paper screenshot) and optional paper source. It reconstructs every label, container, gradient, Bézier arrow, and vector icon as a **native, editable `.figcraft` document**, renders a real 2× FigCraft preview, inspects whole-figure and detail quality, fixes discrepancies, and exports publication-ready **vector PDF / SVG** (for LaTeX `\includegraphics`) or **`.fig`**.

## 🦀 Why FigCraft?

| Capability | Cloud Figma MCP | **FigCraft (this skill)** |
| --- | --- | --- |
| Account & Cloud Upload | Cloud account + OAuth required | **100% offline local `.figcraft` files** (safe for unpublished/under-review papers) |
| Payload Size Limit | 50,000-character MCP bundle cap | **Unlimited** via atomic `figcraft-cli run` |
| macOS Native Support | Browser / Electron + MCP auth | **Auto-discovers `/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`** & macOS Core Text fonts |
| LaTeX Vector Export | Manual export from canvas | **One-command `--export-pdf` (selectable vector text), `--export-svg`, `--export-fig`** |
| Visual QA Loop | Remote screenshot/export calls | **Instant local 2× PNG render** via `figcraft-cli export --scale 2` |
| Live GUI Editing | Cloud canvas | **Native Rust `FigCraft.app` (`--open`) + optional live `figcraft-cli mcp`** |

## ✨ Features

- **Native editable `.figcraft` layers** — labels stay real text (`Times New Roman` by default), boxes/arrows/icons stay pure vectors, gradients stay real linear gradients (with stop opacities), and only approved input/output photos may be image layers (`image.place`).
- **Atomic builds & strict raster audit** — `tools/figcraft_import.py` executes the entire build as one atomic undo step, checks `missingFonts`, and audits the full layer subtree to reject unexpected bitmaps before writing the output file.
- **Safe in-place & partial revisions** — update an existing `.figcraft` file (`--in figure.figcraft --in-place`) across the whole figure or a single panel (`--panel a`), staging writes atomically while preserving unrelated manual layers.
- **Built-in whole-figure & detail QA loop** — compares actual FigCraft 2× PNG renders against the reference image, fixing content and connection errors first, then typography/readability, then visual details.
- **macOS zero-friction setup** — auto-locates `figcraft-cli` inside `FigCraft.app`, works with macOS system Python 3.9+, verifies `Times New Roman` and `Comic Sans MS` via `--check-env`, and opens results directly via `--open` (`open -a FigCraft`).
- **No extra API key or generation prompt** — runs inside your existing coding/agent assistant (Codex, Claude Code, Antigravity / T3 Code, etc.).
- **Source-assisted & screenshot routes** — recovers matching originals from a supplied paper/PDF/repo when available, or reconstructs cleanly from a screenshot alone.
- **Optional legacy destinations retained** — still bundles optional Figma cloud MCP (`tools/bundle_figma.py`) and Windows PowerPoint (`tools/ppt_native.py`) routes if explicitly requested.

## 🚀 Quick Start

### 1. Prerequisites (macOS / Linux / Windows)

- [**FigCraft**](https://github.com/storytold/figcraft) installed locally. On macOS (Apple Silicon & Intel):
  ```bash
  brew install --cask figcraft
  ```
  (Linux/Windows builds are available on [FigCraft Releases](https://github.com/storytold/figcraft/releases/latest).)
- **Python 3.9+** (macOS system `python3` works out of the box). Optional dependencies: `Pillow` (crop preparation), `Pillow + vtracer` (organic contour tracing), `Pillow + PyMuPDF` (PDF bitmap extraction).
- An AI assistant that can view images, load skills, and run Python scripts.

### 2. Clone, check environment & install the skill

```bash
git clone https://github.com/buptweixin/paper-figure-to-figcraft.git
cd paper-figure-to-figcraft

# Verify figcraft-cli discovery (inside FigCraft.app on macOS) and fonts
python3 tools/figcraft_import.py --check-env

# Install for your assistant (global or project-level)
python3 tools/install_skill.py                  # Codex (~/.codex/skills/paper-figure-to-figcraft)
python3 tools/install_skill.py --target claude  # Claude Code (~/.claude/skills/...)
python3 tools/install_skill.py --target agents  # Agents (~/.agents/skills/...)
python3 tools/install_skill.py --target gemini  # Gemini (~/.gemini/config/skills/...)
# Or install as a project-level skill inside a specific paper repository:
python3 tools/install_skill.py --dest /path/to/your-paper/.agents/skills/paper-figure-to-figcraft
```

Use `--update` to upgrade an existing installation (previous copies are backed up automatically), or `--package skill.zip` to build a portable skill archive.

### 3. Reconstruct a figure with your assistant

Attach a reference image (e.g. a NanoBanana draft or paper screenshot) and send:

```text
Use $paper-figure-to-figcraft to reconstruct this image as an editable FigCraft (.figcraft) file.
Keep all text, boxes, arrows, gradients, and icons natively editable,
review the actual FigCraft 2x preview at whole-figure and detail scales,
then deliver the .figcraft file, preview PNG, and vector PDF for LaTeX.
Source (optional): <paper link, PDF, or original asset location>
```

### 4. Test the local FigCraft CLI pipeline directly

Run directly on any bundled scene (verified on macOS with `figcraft-cli 0.21.0`):

```bash
python3 tools/figcraft_import.py examples/planwam/planwam.scene.json \
  local-outputs/planwam.figcraft \
  --render local-outputs/planwam.png --scale 2 \
  --export-svg local-outputs/planwam.svg \
  --export-pdf local-outputs/planwam.pdf \
  --strict-fonts --open
```

To revise an existing `.figcraft` file in place (full or single panel):

```bash
python3 tools/figcraft_import.py revised.scene.json \
  --in local-outputs/planwam.figcraft --in-place \
  --panel d --render local-outputs/planwam-v2.png --scale 2
```

Full installation & macOS guide: [docs/CODEX_QUICKSTART.md](docs/CODEX_QUICKSTART.md) · FigCraft workflow details: [prompts/06-figcraft.md](prompts/06-figcraft.md)

## 🔄 How It Works

```mermaid
flowchart LR
    A[NanoBanana / Paper Figure + optional source] --> B{Matching source available?}
    B -->|Yes| C[Retrieve & verify original assets]
    B -->|No| D[Inspect screenshot structure & details]
    C --> E[Author version-1 .scene.json]
    D --> E
    E --> F[figcraft_import.py -> figcraft-cli run]
    F --> G[Atomic .figcraft + Raster/Font Audit + 2x PNG Preview]
    G --> H[Whole-Figure & Detail Visual Review]
    H -->|Fix content, layout & style| E
    H --> I[Deliver .figcraft + Vector PDF / SVG / .fig]
```

1. **Inspect & author scene JSON** ([prompts/01-reconstruct.md](prompts/01-reconstruct.md)): captures canvas size, panels, native text (`Times New Roman`, editor size ≥16), linear gradients, translucent text backplates, Bézier curves, vector icons ([prompts/03-vector-assets.md](prompts/03-vector-assets.md)), and optional approved RGB crops ([prompts/04-source-routing.md](prompts/04-source-routing.md)).
2. **Build & audit natively in FigCraft** ([prompts/06-figcraft.md](prompts/06-figcraft.md)): `tools/figcraft_import.py` translates the validated scene into an atomic `figcraft-cli run` script, verifies zero missing fonts and zero unexpected bitmaps, and exports a 2× native PNG preview.
3. **Visual QA & targeted revision** ([prompts/02-review.md](prompts/02-review.md)): inspects the actual FigCraft render at whole-figure and enlarged detail scales, fixes discrepancies in place, and exports LaTeX-ready vector PDF/SVG on request.

## 🔌 Optional: Live FigCraft MCP

Local CLI builds require zero MCP configuration. If you also want your assistant to inspect or tweak layers live inside an open `FigCraft.app` window on macOS:

1. Enable **FigCraft ▸ Preferences ▸ Integrations ▸ AI agents**.
2. Register FigCraft's built-in MCP server in your assistant:
   ```bash
   /Applications/FigCraft.app/Contents/MacOS/figcraft-cli mcp \
     --automation-read-root /path/to/your/workspace \
     --automation-write-root /path/to/your/workspace
   ```
   (Add `--headless` to run MCP without opening a GUI window.)
3. You can also emit raw FigCraft command scripts for MCP `batch` without invoking the CLI:
   ```bash
   python3 tools/figcraft_import.py examples/minimal.scene.json \
     --emit-script-only --script-out local-outputs/commands.json
   ```

## 🎨 Bundled Examples & Offline Demo

All upstream example scenes work directly with `tools/figcraft_import.py` to generate native `.figcraft` files, 2× PNG renders, and vector PDFs locally:

| Example | Scene File | Highlights | Try in FigCraft |
| --- | --- | --- | --- |
| **PlanWAM** | [planwam.scene.json](examples/planwam/planwam.scene.json) | 4 panels · 43 text layers · 334 vector objects · 8 gradients · RGB video stacks | `python3 tools/figcraft_import.py examples/planwam/planwam.scene.json local-outputs/planwam.figcraft --render local-outputs/planwam.png --open` |
| **AgentThink** | [agentthink.scene.json](examples/agentthink/agentthink.scene.json) | Multi-stage training/inference diagram · curved branches · vector icons | `python3 tools/figcraft_import.py examples/agentthink/agentthink.scene.json local-outputs/agentthink.figcraft --render local-outputs/agentthink.png --open` |
| **P-GenRM** | [pgenrm.scene.json](examples/pgenrm/pgenrm.scene.json) | Complex flowchart with rotated annotations & native shapes | `python3 tools/figcraft_import.py examples/pgenrm/pgenrm.scene.json local-outputs/pgenrm.figcraft --render local-outputs/pgenrm.png --open` |
| **Minimal** | [minimal.scene.json](examples/minimal.scene.json) | 5-node starter scene for smoke testing | `python3 tools/figcraft_import.py examples/minimal.scene.json local-outputs/minimal.figcraft --render local-outputs/minimal.png` |

<table>
  <tr>
    <th width="50%">AgentThink</th>
    <th width="50%">PlanWAM</th>
  </tr>
  <tr>
    <td><a href="examples/agentthink/README.md"><img src="assets/agentthink-comparison.png" alt="AgentThink reference and reconstruction"></a></td>
    <td><a href="examples/planwam/README.md"><img src="assets/planwam-comparison.png" alt="PlanWAM reference and reconstruction"></a></td>
  </tr>
  <tr>
    <td><a href="https://arxiv.org/abs/2505.15298">Paper</a> · <a href="examples/agentthink/README.md">Case study</a> · <a href="examples/agentthink/agentthink.scene.json">Scene</a></td>
    <td><a href="https://arxiv.org/abs/2610.11382">Paper</a> · <a href="examples/planwam/README.md">Case study</a> · <a href="examples/planwam/planwam.scene.json">Scene</a></td>
  </tr>
</table>

**Offline browser demo:** open `demo/index.html` locally to inspect and edit the pre-built PlanWAM SVG comparison in any browser without installing anything.

## 🚧 Limitations

- **Not pixel-identical.** Fidelity is verified through whole-figure and enlarged-detail visual review against the reference and paper notation, not a universal pixel score.
- **FigCraft is in early alpha.** Core frames, shapes, gradients, text, SVG import, PNG/SVG/PDF export work end-to-end; experimental `.fig` export is best-effort.
- **Full reimports overwrite manual edits to managed nodes.** Duplicate hand-edited `.figcraft` files before a full rebuild, or use `--panel` / live FigCraft MCP for targeted updates.
- **Check final paper-size readability** once placed in your LaTeX two-column or single-column layout (`\includegraphics[width=\textwidth]{...}`).
- **Optional Windows PowerPoint route** (`tools/ppt_native.py`) remains Windows + desktop PowerPoint + `pywin32` only; on macOS, use FigCraft (default) and export vector PDF/SVG/PNG.

## ❓ FAQ

<details>
<summary><b>Do I need a Figma account, plugin, or extra VLM API key?</b></summary>

No. The default FigCraft workflow runs 100% locally and offline using your assistant plus `figcraft-cli` inside `FigCraft.app`. No cloud login, OAuth token, custom plugin, or extra API key is required.

</details>

<details>
<summary><b>Which AI assistants and platforms are supported?</b></summary>

Verified on macOS (Apple Silicon) with `FigCraft.app` (`figcraft-cli 0.21.0`) and system Python 3.9+. Works with Codex, Claude Code, Antigravity / T3 Code, and any assistant that supports image viewing, local skills, and Python script execution. Linux and Windows are also supported whenever `figcraft-cli` is installed.

</details>

<details>
<summary><b>How do I edit the generated figure manually after reconstruction?</b></summary>

Open the `.figcraft` file directly in `FigCraft.app` (`open -a FigCraft figure.figcraft`) to move, recolor, or retype any layer. You can also ask your assistant to revise specific panels (`--in figure.figcraft --in-place --panel ...`) while listing protected elements that must stay unchanged.

</details>

<details>
<summary><b>Can I still export to Figma or PowerPoint?</b></summary>

Yes. You can export directly from `.figcraft` to `.fig` (experimental) via `--export-fig`, or explicitly invoke the retained legacy Figma MCP bundler (`tools/bundle_figma.py`) or Windows PowerPoint renderer (`tools/ppt_native.py`).

</details>

## 🧪 Development & Verification

```bash
python3 -m unittest discover -s tools -p "test_*.py" -v
node --test tools/test_figma_import.cjs
node --check demo/app.js
node --check web/app.js
python3 tools/build_demo.py --check
```

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for architecture and packaging details.

## 🙏 Acknowledgements

- Upstream project: [**`sidiangongyuan/paper-figure-to-figma`**](https://github.com/sidiangongyuan/paper-figure-to-figma) (MIT License) — original scene contract, visual review methodology, icon catalog, and research figure case studies.
- Design engine: [**`storytold/figcraft`**](https://github.com/storytold/figcraft) (MIT OR Apache-2.0) — native Rust interface design tool with agent-first CLI and MCP support.
- Upstream also acknowledges the [**LINUX DO community**](https://linux.do/), [Image To Slice](https://github.com/50kg/image-to-slice), and [ScanSci SVG](https://github.com/Rimagination/scansci-svg); bundled icon sources and licenses are recorded in [assets/icons/catalog.json](assets/icons/catalog.json).

## 📄 License & Compliance

Code is released under the [MIT License](LICENSE), retaining full upstream copyright and attribution to [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma). Reference figures, paper content, and figure-derived example assets retain their original authors' rights; see the source attribution in each example. Bundled icons retain the source licenses recorded in the [asset catalog](assets/icons/catalog.json) and each provider's `LICENSE` file.

This repository does **not** redistribute FigCraft source code or binaries; users install [FigCraft](https://github.com/storytold/figcraft) (MIT OR Apache-2.0) separately from its official releases. This is an independent community fork and is not affiliated with, sponsored by, or endorsed by FigCraft / ArtCraft (Storytold), Figma, Inc., Apple Inc., Microsoft Corporation, or Google LLC. All trademarks belong to their respective owners.
