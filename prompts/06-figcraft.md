# FigCraft execution and macOS workflow

FigCraft is an open-source, offline-first Rust design tool compatible with macOS (Apple Silicon & Intel), Linux, Windows, FreeBSD, and Web. Every UI action runs through one command registry shared by `figcraft-cli run`, `figcraft-cli export`, `figcraft-cli render`, and `figcraft-cli mcp`.

## macOS discovery and preflight

Check the local environment before building:

```bash
python3 tools/figcraft_import.py --check-env
```

`figcraft_import.py` automatically discovers `figcraft-cli` in this order:
1. `--figcraft-cli <path>` or `FIGCRAFT_CLI` environment variable
2. `figcraft-cli` on `PATH`
3. `/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`
4. `~/Applications/FigCraft.app/Contents/MacOS/figcraft-cli`
5. `/opt/homebrew/bin/figcraft-cli`, `/usr/local/bin/figcraft-cli`, `~/.cargo/bin/figcraft-cli`

On macOS, install FigCraft with Homebrew if missing:

```bash
brew install --cask figcraft
```

macOS ships `Times New Roman` and `Comic Sans MS` under `/System/Library/Fonts/Supplemental/`, which FigCraft reads automatically via Core Text. Pass `--strict-fonts` to fail early if a requested font family is missing.

## Build, audit, and preview locally (default route)

```bash
python3 tools/figcraft_import.py local-outputs/<project-id>/scene.resolved.json \
  local-outputs/<project-id>/figure.figcraft \
  --render local-outputs/<project-id>/preview.png --scale 2 \
  --strict-fonts
```

What this does in one atomic transaction:
- Validates the version-1 scene contract (gradients, translucent backplates, Bézier curves, text minimums, raster roles).
- Converts every frame, panel, rectangle, solid/linear-gradient paint, stroke, dash pattern, corner radius, native text layer, approved RGB image (`image.place`), and inline SVG (`file.import` + `node.reparent`) into a single atomic `figcraft-cli run` script.
- Runs `figcraft-cli info --json` and audits the resulting document subtree to guarantee zero unexpected bitmaps and verify text/vector/image counts.
- Atomically writes the `.figcraft` file only after both the command script and audit pass.
- Exports a native FigCraft 2x PNG preview for whole-figure and enlarged-detail visual QA.

Optional exports from the reviewed `.figcraft` frame:
- `--export-svg <out.svg>` — native FigCraft SVG export
- `--export-pdf <out.pdf>` — vector PDF with real selectable text (ideal for LaTeX `\includegraphics`)
- `--export-fig <out.fig>` — experimental `.fig` export for sharing with Figma users
- `--open` — opens the built `.figcraft` file in `FigCraft.app` on macOS (`open -a FigCraft`)

## Incremental revisions without losing manual work

To revise an existing `.figcraft` file in place:

```bash
python3 tools/figcraft_import.py local-outputs/<project-id>/scene.revised.json \
  --in local-outputs/<project-id>/figure.figcraft --in-place \
  --render local-outputs/<project-id>/preview.png --scale 2
```

- Full reimport matches `[figure:<projectId>] ` (or explicit `--root-id`), updates the frame in place, removes obsolete managed nodes (`<id> · ...`), and keeps unrelated unmarked layers intact.
- Partial updates (`--panel <name>` and/or `--node-range START:END`) update only the selected nodes while preserving all absent managed nodes and unrelated artwork.
- Because the updated `.figcraft` is staged to a temporary file and audited before replacing `--in`, a failed build or raster-audit error leaves the existing file untouched.
- Persist the local target metadata (`file`, `rootNodeId`, `rootLink`, `projectId`) in `local-outputs/<project-id>/figcraft-target.json` for follow-up turns.

## Optional live FigCraft MCP route

When the user enables **Preferences ▸ Integrations ▸ AI agents** in `FigCraft.app` and connects FigCraft's MCP server:

```bash
/Applications/FigCraft.app/Contents/MacOS/figcraft-cli mcp \
  --automation-read-root "$PWD" \
  --automation-write-root "$PWD"
```

(Or add `--headless` to serve MCP without a desktop window.)

- For initial full-figure builds, prefer `tools/figcraft_import.py` to generate and audit the `.figcraft` file locally, then open it in FigCraft (`--open` or MCP `open_file`), or pass `--emit-script-only --script-out commands.json` and execute the command list via MCP `batch`.
- For targeted follow-up edits inside an already-open FigCraft window, inspect layers with MCP `inspect_document` / `get_node`, modify only affected nodes in place with `set_properties` / `create_node`, and verify with `export_node` or `compare_design`.
