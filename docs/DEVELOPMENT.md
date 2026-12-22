# Development

## Layout

- `.agents/skills/paper-figure-to-figcraft/`: repository skill entrypoint.
- `prompts/`: reconstruction contract, FigCraft execution guide (`06-figcraft.md`), review instructions, vector assets, source routing, and optional PowerPoint guide.
- `tools/`: scene validation, SVG rendering, native FigCraft builder/updater/auditor (`figcraft_import.py`), legacy Figma MCP bundler (`bundle_figma.py`), optional Windows PowerPoint renderer (`ppt_native.py`), and skill packaging (`install_skill.py`).
- `examples/`: attributed reference images, portable scenes, and reviewed native exports.
- `demo/`: offline comparison and editing demonstration.
- `web/`: optional prompt builder.

Python 3.9+ runs the core tools (verified on macOS system Python 3.9.6 and Python 3.10+). Pillow is optional for image preparation and showcase assets; Node runs the JavaScript checks; `figcraft-cli` runs live FigCraft integration tests when installed.

## Checks

```bash
python3 -m unittest discover -s tools -p "test_*.py" -v
node --test tools/test_figma_import.cjs
node --check demo/app.js
node --check web/app.js
python3 tools/build_demo.py --check
```

The Python and JavaScript tests cover scene contracts, gradients, curves, text, raster boundaries, FigCraft CLI command generation, live `.figcraft` creation/in-place updates/partial updates/raster audits (when `figcraft-cli` is present), portable installation, and backups. Tests and node counts check execution correctness; visual fidelity is assessed through the whole-figure and detail review in [prompts/02-review.md](../prompts/02-review.md).

## Package

```bash
python3 tools/install_skill.py --package local-outputs/paper-figure-to-figcraft-0.3.0.zip
```

The ZIP contains one self-contained skill directory, its runtime (including `tools/figcraft_import.py` and `prompts/06-figcraft.md`), MIT license, and version. It excludes working outputs and reference-image collections. A fresh installation can validate, render SVG, emit FigCraft scripts, and build `.figcraft` files from an unrelated working directory.

## FigCraft execution (default, macOS / Linux / Windows)

```bash
python3 tools/figcraft_import.py --check-env
python3 tools/scene_to_svg.py examples/minimal.scene.json local-outputs/example.svg
python3 tools/figcraft_import.py examples/minimal.scene.json local-outputs/example.figcraft \
  --render local-outputs/example.png --scale 2 --export-pdf local-outputs/example.pdf --strict-fonts
```

Update an existing `.figcraft` safely in place (full or partial):

```bash
python3 tools/figcraft_import.py revised.scene.json \
  --in local-outputs/example.figcraft --in-place \
  --panel d --render local-outputs/example-revised.png --scale 2
```

Emit a FigCraft JSON command script without invoking `figcraft-cli` (for inspection or MCP `batch`):

```bash
python3 tools/figcraft_import.py examples/minimal.scene.json \
  --emit-script-only --script-out local-outputs/example.figcraft.commands.json
```

## Legacy Figma MCP & PowerPoint routes

- **Figma cloud MCP:** `python3 tools/bundle_figma.py examples/minimal.scene.json local-outputs/example.figma.js` (upload allowed RGB assets first; split large scenes with `--panel` or `--node-range`).
- **Windows PowerPoint:** `python tools/ppt_native.py examples/pgenrm/pgenrm.scene.json local-outputs/pgenrm.pptx` (requires Windows, desktop PowerPoint, and `pywin32`).

## Vector assets & Source recovery

- Offline icon catalog: `python3 tools/icon_assets.py search frozen` and `python3 tools/icon_assets.py prepare --icon lucide:snowflake --output local-outputs/frozen.svg`.
- Local tracing: `python3 tools/trace_icon.py local-inputs/reference.png local-outputs/object.svg --crop LEFT TOP RIGHT BOTTOM` (requires optional Pillow and VTracer).
- PDF bitmap extraction: `python3 tools/extract_pdf_assets.py paper.pdf local-outputs/pdf-assets --page 4 --source-url URL` (requires optional PyMuPDF and Pillow).
