<div align="center">

<h1>Paper Figure to FigCraft</h1>

### Rebuild CS research figures (NanoBanana / screenshots / papers) as native, offline-editable FigCraft artwork on macOS.

[![License: MIT](https://img.shields.io/badge/license-MIT-236d4c?style=flat-square)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.3.0--figcraft.1-236d4c?style=flat-square)](CHANGELOG.md)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-FigCraft-1f2328?style=flat-square)](.agents/skills/paper-figure-to-figcraft/SKILL.md)
[![FigCraft](https://img.shields.io/badge/FigCraft-native%20Rust%20%C2%B7%20offline-0EA5C6?style=flat-square)](https://github.com/storytold/figcraft)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon%20%26%20Intel-111111?style=flat-square)](docs/CODEX_QUICKSTART.md)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](docs/DEVELOPMENT.md)

**English** · [简体中文](README.zh-CN.md)

[Quick Start](#-quick-start) • [How it works](#-how-it-works) • [Examples](#-examples) • [Demo](#-demo) • [Updates](#recent-updates) • [FAQ](#-faq)

<br>

<a href="examples/agentthink/README.md"><img src="assets/agentthink-reconstruction.png" alt="Reference, screenshot reconstruction and source-assisted reconstruction" width="100%"></a>

<sub>Reference · From a screenshot · With original source assets · <a href="examples/agentthink/README.md">Example and files</a> · <a href="assets/agentthink-reconstruction-details.png">Enlarged details</a></sub>

</div>

<br>

**Paper Figure to FigCraft** is a macOS- and [FigCraft](https://github.com/storytold/figcraft)-adapted fork of [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma). It is an agent skill that rebuilds AI-generated or paper research figures (such as NanoBanana drafts or paper screenshots) into **native, offline-editable `.figcraft` files** — with zero cloud account, zero Figma OAuth, and zero 50k-character MCP payload limits. Legacy Figma MCP and Windows PowerPoint routes remain available on request.

Provide a screenshot, or add a paper link, PDF or original asset source. The assistant retrieves accessible matching originals when available, builds the `.figcraft` file atomically via `figcraft-cli`, inspects the real FigCraft 2x PNG preview at whole-figure and detail scales, and corrects differences before delivering `.figcraft` (plus optional vector PDF/SVG/`.fig` exports).

## Recent updates

**0.3.0-figcraft.1 · December 22, 2026** — [Full changelog](CHANGELOG.md)

- **Native FigCraft backend (`tools/figcraft_import.py`):** builds `.figcraft` files directly through `figcraft-cli run` in one atomic undo step — native frames, panels, rectangles, solid/linear gradients with stop opacities, dashed strokes, native editable text (`Times New Roman` / `Comic Sans MS`), approved RGB images (`image.place`), and editable inline SVG vector layers (`file.import` + `node.reparent`).
- **macOS first-class support:** auto-discovers `/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`, works on macOS system Python 3.9+, supports `--check-env`, `--strict-fonts`, `--render` (2x PNG), `--export-pdf` (LaTeX-ready vector PDF), `--export-svg`, `--export-fig`, and `--open` (`open -a FigCraft`).
- **Atomic in-place revisions & strict raster audit:** `--in existing.figcraft --in-place` supports full or `--panel`/`--node-range` partial updates while preserving unrelated layers and staging writes until the post-build raster audit passes.
- **Multi-assistant installer:** `python3 tools/install_skill.py --target codex|claude|agents|gemini` (or `--dest`).
- **Optional live FigCraft MCP (`prompts/06-figcraft.md`):** works headless via CLI by default, or live inside an open FigCraft window over MCP.

To upgrade an existing installation, run from your repository folder:

```bash
git pull --ff-only
python3 tools/install_skill.py --update
```

The previous installation is backed up automatically. ZIP users can download the updated repository and run the same installer with `--update`.

## ✨ Features

- **Native, editable layers** — labels stay text, shapes and arrows stay vectors. Only input/output photos are kept as image layers.
- **Details that usually get lost** — gradients, local text backings, transparency, dashed strokes, Bézier curves and stacking order.
- **Built-in review loop** — checks the whole figure, then enlarged details and editability, and revises only the affected elements.
- **Revise without starting over** — follow-up requests update the existing Figma frame and leave the elements you protect untouched.
- **Paper-ready typography** — Times New Roman body text and a clear size hierarchy by default; override any of it.
- **No extra API key** — runs inside your assistant with the selected drawing tools. No VLM API key or original generation prompt needed.
- **Figma or PowerPoint** — editable Figma artwork by default, or a native `.pptx` on request. SVG/PDF exports remain optional.
- **Two reconstruction routes** — source-assisted recovery with version and content checks, or a complete reconstruction from the supplied screenshot.
- **Appearance-aware artwork** — preserve silhouette, color and recognizable parts through matching SVGs, geometric reconstruction or cleaned local tracing.

## 🚀 Quick Start

**Requirements (macOS)**

- [FigCraft](https://github.com/storytold/figcraft) installed locally (`brew install --cask figcraft` on macOS). `figcraft_import.py` automatically finds `/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`.
- An AI assistant that can view images, load local skills, and run Python scripts (Codex, Claude Code, Antigravity / T3 Code, etc.).
- Python 3.9+ (macOS system `python3` works out of the box). Pillow, VTracer, and PyMuPDF are optional task-specific dependencies.
- *(Optional)* Figma cloud MCP connection (if explicitly targeting Figma) or Windows + PowerPoint + `pywin32` (if explicitly targeting `.pptx`).

**1. Install FigCraft and the skill**

```bash
brew install --cask figcraft
git clone https://github.com/buptweixin/paper-figure-to-figcraft.git
cd paper-figure-to-figcraft
python3 tools/figcraft_import.py --check-env
python3 tools/install_skill.py            # Codex (~/.codex/skills/paper-figure-to-figcraft)
# Or for Claude Code / Agents / Gemini:
# python3 tools/install_skill.py --target claude
# python3 tools/install_skill.py --target agents
# python3 tools/install_skill.py --target gemini
```

Use `--update` to upgrade an existing install, or `--dest <skills-dir>/paper-figure-to-figcraft` for another assistant. To skip installation, open the repository in your assistant and ask it to read `.agents/skills/paper-figure-to-figcraft/SKILL.md`.

**2. Rebuild a figure in FigCraft**

Attach the complete reference image (e.g., a NanoBanana draft or paper screenshot) and send:

```text
Use $paper-figure-to-figcraft to reconstruct this image as an editable FigCraft (.figcraft) file,
review the actual FigCraft 2x preview at whole-figure and detail scales,
then deliver the .figcraft file, preview PNG, and vector PDF for LaTeX.
Source (optional): <paper link, PDF or original asset location>
```

You can also test the CLI pipeline directly on an included example:

```bash
python3 tools/figcraft_import.py examples/planwam/planwam.scene.json \
  local-outputs/planwam.figcraft \
  --render local-outputs/planwam.png --scale 2 \
  --export-pdf local-outputs/planwam.pdf --strict-fonts --open
```

Full installation, macOS, and FigCraft MCP guide: [docs/CODEX_QUICKSTART.md](docs/CODEX_QUICKSTART.md) · [prompts/06-figcraft.md](prompts/06-figcraft.md)

## 🔄 How it works

```mermaid
flowchart LR
    A[Figure + optional source] --> B{Matching source available?}
    B -->|Yes| C[Retrieve and inspect original assets]
    B -->|No| D[Inspect screenshot features]
    C --> E[Rebuild text, geometry and local contours]
    D --> E
    E --> T{Output destination}
    T --> F[Editable Figma artwork]
    T --> P[Native PowerPoint objects]
    F --> G[Compare whole figure and details]
    P --> G
    G -->|Correct differences| E
    G --> H[Deliver Figma frame or PPTX]
```

**Source-assisted reconstruction:** retrieve accessible assets from a supplied paper, PDF or project source; verify they match the reference, then extract and reconstruct the relevant objects. An extracted bitmap still needs vector reconstruction.

**Screenshot reconstruction:** preserve visible shapes, colors and component relationships. Rebuild regular parts geometrically, trace irregular contours where useful, and repair noisy results. The method covers the whole figure.

Source information is optional. A title-only lookup is normally limited to about 90 seconds; inaccessible or unmatched sources fall back to the supplied image. Both routes review actual Figma or PowerPoint results at whole-figure and enlarged-detail scales. Content and connection errors are fixed first, then readability, then appearance. [Workflow details](prompts/04-source-routing.md)

<details>
<summary><b>What the review checks</b></summary>

<br>

| Review | What to check | Result |
| --- | --- | --- |
| Whole figure | Missing content, panel arrangement, relative sizes, grouping and cross-panel arrow endpoints | Structural differences located |
| Enlarged details | Text accuracy and fit, spacing, curves, gradients, backings, repeated elements and layer order | Region, observed difference and correction |
| Editability | Editable text, independent vector elements, useful groups and protected content | Result can be revised without disturbing protected elements |

Full instructions: [prompts/02-review.md](prompts/02-review.md)

</details>

## 🎨 Examples

### PowerPoint

Text stays editable. Modules, arrows and curves are native shapes; complex illustrations remain independent SVG objects. The screenshots below show real PowerPoint objects selected on the slide.

![Native PowerPoint figures with editable objects selected](assets/powerpoint-showcase.png)

| Aurora | P-GenRM |
| --- | --- |
| [**Download PPTX**](examples/aurora/Aurora.pptx) · [Case study](examples/aurora/README.md#powerpoint) | [**Download PPTX**](examples/pgenrm/P-GenRM.pptx) · [Case study](examples/pgenrm/README.md) |
| 83 text boxes · 64 native shapes · 27 SVG objects | 69 text boxes · 122 native shapes · 13 SVG objects |
| [Clean PowerPoint preview](examples/aurora/powerpoint.png) · [Selected objects](examples/aurora/powerpoint-selected.png) | [Clean PowerPoint preview](examples/pgenrm/powerpoint.png) · [Selected objects](examples/pgenrm/powerpoint-selected.png) |

<details>
<summary><b>Compare the references and native PowerPoint results</b></summary>

![Aurora reference and PowerPoint result](assets/aurora-powerpoint.png)

![P-GenRM reference and PowerPoint result](assets/pgenrm-powerpoint.png)

</details>

PPT generation and verification currently require Windows with desktop PowerPoint. Paper sources and reconstruction conditions are documented beside each example. [PowerPoint setup](docs/CODEX_QUICKSTART.md#powerpoint)


### AgentThink

Rebuild the text, modules, illustrations and connections in a screenshot as editable layers. A matching paper or original asset source can provide additional detail.

![Reference and screenshot reconstruction details](assets/agentthink-v2-focus.png)

<details>
<summary><b>Compare details from both reconstruction routes</b></summary>

![Reference, screenshot reconstruction and source-assisted details](assets/agentthink-reconstruction-details.png)

The comparison covers training illustrations, maps and vehicles, frozen/trainable symbols, evaluation icons and character contours.

</details>

[Example files and attribution](examples/agentthink/README.md) · [Version history comparison](examples/agentthink-v2/README.md)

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
    <td>Data generation, two-stage training, inference and evaluation pipeline.<br>Editable text, illustrations and connections</td>
    <td>Four-panel comparison of world-model planning approaches.<br><b>43</b> text layers · <b>334</b> vector objects · <b>8</b> gradients</td>
  </tr>
  <tr>
    <td><a href="https://arxiv.org/abs/2505.15298">Paper</a> · <a href="examples/agentthink/reference.png">Reference</a> · <a href="examples/agentthink/reconstruction.svg">SVG</a> · <a href="examples/agentthink/agentthink.scene.json">Scene</a></td>
    <td><a href="https://arxiv.org/abs/2610.11382">Paper</a> · <a href="examples/planwam/reference.png">Reference</a> · <a href="examples/planwam/reconstruction.svg">SVG</a> · <a href="examples/planwam/planwam.scene.json">Scene</a></td>
  </tr>
</table>

<details>
<summary><b>Detail comparisons</b></summary>

<br>

**AgentThink** — model blocks, curved branches and reward layers

![AgentThink detail comparison](assets/agentthink-details.png)

**PlanWAM** — curved connections, gradients and text backings

![PlanWAM detail comparison](assets/planwam-details.png)

</details>

### Aurora

The same time-series figure rebuilt from a screenshot and from its matching paper PDF. Compare the curved labels, series strokes, domain illustrations and modality symbols across all three images.

![Aurora reference, screenshot reconstruction and source-assisted reconstruction](assets/aurora-reconstruction.png)

<details>
<summary><b>Compare Aurora details</b></summary>

![Aurora enlarged detail comparisons](assets/aurora-reconstruction-details.png)

</details>

Source: Wu et al., *[Aurora: Towards Universal Generative Multimodal Time Series Forecasting](https://arxiv.org/abs/2509.22295)*, Figure 1, PDF page 2 (arXiv v6). Both results use editable text and vectors, with no image layers. Body text uses Times New Roman.

[Case study and citation](examples/aurora/README.md) · [Screenshot result](examples/aurora/screenshot.png) · [Source-assisted result](examples/aurora/source-assisted.png)

Reference figures belong to their original authors; see each example's notes for sources and approximations.

## 🎮 Demo

Download the repository and open **`demo/index.html`** in a browser — no install, works offline. Drag the divider to compare the reference with the reconstruction, edit text, fills and curves, then download the edited SVG.

![Comparing the reference and editing the SVG in the offline demo](assets/workflow.gif)

The demo uses a pre-built PlanWAM reconstruction to show the editable result; it does not run the AI reconstruction. [Demo controls](docs/SHOWCASE.md)

## 🧭 Roadmap

- [x] Agent skill with connected Figma drawing, review and export
- [x] PlanWAM and AgentThink examples with editable files and visual comparisons
- [x] ~~Aurora screenshot and source-assisted reconstructions with whole-figure and detail comparisons~~
- [x] Prompt Builder and offline demo
- [x] ~~Source-assisted retrieval, PDF image extraction and screenshot reconstruction~~
- [x] ~~Complete AgentThink redraw with whole-figure and multi-region detail comparisons~~
- [x] ~~Offline SVG catalog with colored and outline assets, provenance and licenses~~
- [ ] Improve low-resolution character contours, small accessories and background cleanup
- [ ] Extract reusable native vector and text objects from source PDFs
- [ ] Check font size, line width and spacing at the final paper dimensions
- [ ] Better selective updates that preserve manual Figma edits
- [ ] Better mathematical notation and formula reconstruction
- [ ] Style transfer for colors, typography and appearance while keeping content and structure
- [x] ~~Native PowerPoint figures with automatic rendering and editability checks~~
- [x] ~~Aurora and P-GenRM PPTX examples with selected-object screenshots~~
- [ ] PowerPoint generation and verification on additional platforms
- [ ] Editable import/export with draw.io and other drawing tools
- [ ] More examples and reproducible fidelity evaluations
- [ ] Compatibility testing across more assistants and operating systems

## 🚧 Limitations

- **Not pixel-identical.** Fidelity is judged through the whole-figure and detail review, not a universal accuracy score.
- **Small illustrations are approximations.** Library substitutions and local tracing can differ from the reference; unreadable source text is flagged rather than guessed.
- **Photo crops follow the reference resolution.** Use original dataset images for final layouts when available.
- **Full reimports can overwrite manual edits** to managed layers. Duplicate hand-edited artwork before a full rebuild.
- **Verified with Codex** using connected Figma tools, and on Windows with desktop PowerPoint. Other assistants and PPT platforms are not yet fully tested.
- **PPT illustrations remain SVG objects.** They can be moved, resized and replaced; internal path conversion is not guaranteed.
- **Check readability at the final paper size** once the physical dimensions are known.

## ❓ FAQ

<details>
<summary><b>Do I need an API key or the original generation prompt?</b></summary>

No. The skill runs inside your AI assistant and works from the image alone. A paper link, PDF or original source is optional and can help recover clearer assets.

</details>

<details>
<summary><b>Which AI assistants are supported?</b></summary>

It is verified with Codex. Other assistants need image input, local skill and script execution, and external tool calls; install with `--dest` pointing to their skill directory.

</details>

<details>
<summary><b>Do I need a Figma plugin?</b></summary>

No custom plugin is required. The skill uses the Figma tools connected to your assistant and needs edit access to the target Design file.

</details>

<details>
<summary><b>What happens if Figma is not connected?</b></summary>

The skill prepares the scene file and SVG locally, tells you which step is missing — no connection, expired authorization, read-only access or no file access — and continues writing to Figma once it is fixed.

</details>

<details>
<summary><b>Can I keep editing after the first version?</b></summary>

Yes. Edit directly in Figma, or send the assistant the same Figma link with your changes and list the elements that must stay unchanged.

</details>

## 🤝 Contributing

Issues, ideas and new examples are welcome.

- **Bug or unexpected result** — open an issue with the reference image (if shareable), your request and the assistant you used.
- **New example** — include the source paper, a reference image you may redistribute, the `.scene.json` and the exported SVG.
- **Code changes** — run the checks in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) before opening a pull request.

## 🙏 Acknowledgements

**This open-source project acknowledges and links to the [LINUX DO community](https://linux.do/).** Thank you to the community for sharing ideas and practical experience with AI and design workflows.

The workflow draws on [Image To Slice](https://github.com/50kg/image-to-slice) and the [Linux.do discussion on AI and design workflows](https://linux.do/t/topic/2314994/53). Local-tracing guidance also draws on [ScanSci SVG](https://github.com/Rimagination/scansci-svg); icon sources and licenses are recorded in the [asset catalog](assets/icons/catalog.json).

## 📄 License & Compliance

Code is released under the [MIT License](LICENSE), retaining full upstream copyright and attribution to [`sidiangongyuan/paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma). Reference figures, paper content and figure-derived example assets retain their original authors' rights; see the source attribution in each example. Bundled icons retain the source licenses recorded in the [asset catalog](assets/icons/catalog.json) and each provider's `LICENSE` file.

This repository does **not** redistribute FigCraft source code or binaries; users install [FigCraft](https://github.com/storytold/figcraft) (MIT OR Apache-2.0) separately from its official releases. This is an independent community fork and is not affiliated with, sponsored by, or endorsed by FigCraft / ArtCraft (Storytold), Figma, Inc., Apple Inc., Microsoft Corporation, or Google LLC. All trademarks belong to their respective owners.
