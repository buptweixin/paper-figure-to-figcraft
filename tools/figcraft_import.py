"""Build, update, audit, and render editable FigCraft (.figcraft) figures from version-1 scenes.

Designed for native offline execution via FigCraft's `figcraft-cli` (macOS, Linux, Windows),
and also emits JSON command scripts compatible with FigCraft's MCP `batch` tool.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

from scene_to_svg import validate_scene

MANAGED_SEP = ' · '
VECTOR_TYPES = {'vector', 'line', 'ellipse', 'polygon', 'star', 'rectangle', 'boolean'}


def find_figcraft_cli(explicit: str | Path | None = None) -> Path:
    """Locate the `figcraft-cli` executable, including macOS app bundle locations."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    env_cli = os.environ.get('FIGCRAFT_CLI')
    if env_cli:
        candidates.append(Path(env_cli).expanduser())
    which = shutil.which('figcraft-cli')
    if which:
        candidates.append(Path(which))
    home = Path.home()
    candidates.extend([
        Path('/Applications/FigCraft.app/Contents/MacOS/figcraft-cli'),
        home / 'Applications/FigCraft.app/Contents/MacOS/figcraft-cli',
        Path('/opt/homebrew/bin/figcraft-cli'),
        Path('/usr/local/bin/figcraft-cli'),
        home / '.cargo/bin/figcraft-cli',
    ])
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate.resolve()
    raise FileNotFoundError(
        'figcraft-cli not found. Install FigCraft on macOS with `brew install --cask figcraft` '
        'or download it from https://github.com/storytold/figcraft/releases, or pass --figcraft-cli / FIGCRAFT_CLI.'
    )


def find_figcraft_app() -> Path | None:
    """Return the macOS FigCraft.app bundle path if installed."""
    for candidate in (Path('/Applications/FigCraft.app'), Path.home() / 'Applications/FigCraft.app'):
        if candidate.exists():
            return candidate
    return None


def check_environment(explicit_cli: str | Path | None = None) -> dict:
    """Report FigCraft, macOS app, font, and optional Python dependency status."""
    cli_path: str | None = None
    cli_version: str | None = None
    cli_error: str | None = None
    try:
        resolved = find_figcraft_cli(explicit_cli)
        cli_path = str(resolved)
        res = subprocess.run([cli_path, '--version'], capture_output=True, text=True, check=False)
        if res.returncode == 0:
            cli_version = res.stdout.strip()
        else:
            cli_error = (res.stderr or res.stdout).strip()
    except FileNotFoundError as exc:
        cli_error = str(exc)

    def has_module(mod: str) -> bool:
        try:
            __import__(mod)
            return True
        except ImportError:
            return False

    mac_fonts: dict[str, bool] = {}
    if platform.system() == 'Darwin':
        font_dirs = [
            Path('/System/Library/Fonts/Supplemental'),
            Path('/System/Library/Fonts'),
            Path('/Library/Fonts'),
            Path.home() / 'Library/Fonts',
        ]
        for family, needle in [('Times New Roman', 'Times New Roman'), ('Comic Sans MS', 'Comic Sans')]:
            found = any(
                d.is_dir() and any(needle.lower() in p.name.lower() for p in d.iterdir())
                for d in font_dirs
            )
            mac_fonts[family] = found

    return {
        'platform': platform.system(),
        'machine': platform.machine(),
        'python': platform.python_version(),
        'figcraftCli': cli_path,
        'figcraftVersion': cli_version,
        'figcraftError': cli_error,
        'figcraftApp': str(find_figcraft_app()) if find_figcraft_app() else None,
        'macosFonts': mac_fonts if platform.system() == 'Darwin' else None,
        'optionalDeps': {
            'Pillow': has_module('PIL'),
            'vtracer': has_module('vtracer'),
            'PyMuPDF': has_module('fitz'),
        },
    }


def _hex_to_rgba(color: str, alpha: float = 1.0) -> dict:
    return {
        'r': int(color[1:3], 16) / 255.0,
        'g': int(color[3:5], 16) / 255.0,
        'b': int(color[5:7], 16) / 255.0,
        'a': float(alpha),
    }


def to_paints(paint) -> list[dict]:
    """Convert a version-1 scene fill/stroke (hex string, 'none', or linear gradient dict) to FigCraft paints."""
    if not paint or paint == 'none':
        return []
    if isinstance(paint, str):
        return [{'type': 'solid', 'color': paint}]
    vertical = paint.get('direction', 'vertical') == 'vertical'
    return [{
        'type': 'gradient',
        'kind': 'linear',
        'from': [0.5, 0.0] if vertical else [0.0, 0.5],
        'to': [0.5, 1.0] if vertical else [1.0, 0.5],
        'width': [-0.5, 0.0] if vertical else [0.0, 1.5],
        'stops': [
            {'position': stop['offset'], 'color': _hex_to_rgba(stop['color'], stop.get('opacity', 1.0))}
            for stop in paint['stops']
        ],
    }]


def normalize_svg_viewport(svg: str, width: float, height: float) -> str:
    """Set explicit width and height on the root <svg> so FigCraft imports at exact scene dimensions."""
    return re.sub(
        r'<svg\b([^>]*)>',
        lambda match: (
            '<svg'
            + re.sub(r'\s(?:width|height)\s*=\s*["\'][^"\']*["\']', '', match.group(1))
            + f' width="{width}" height="{height}">'
        ),
        svg,
        count=1,
    )


def parse_node_id(raw: int | str) -> int:
    """Accept FigCraft node IDs as int, '12', '0:12', or 'figcraft://node/12'."""
    if isinstance(raw, int):
        return raw
    text = str(raw).strip()
    if text.startswith('figcraft://node/'):
        text = text.split('figcraft://node/', 1)[1]
    if ':' in text:
        text = text.split(':')[-1]
    if not text.isdigit():
        raise ValueError(f'Invalid FigCraft node ID: {raw}')
    return int(text)


def filter_scene(scene: dict, panels: list[str] | None = None, node_range: str | None = None) -> tuple[dict, bool]:
    """Return a shallow-copied scene filtered by --panel and/or --node-range, plus partial flag."""
    filtered = dict(scene)
    nodes = list(scene['nodes'])
    partial = False
    if panels:
        panel_set = set(panels)
        nodes = [n for n in nodes if n.get('panel', 'canvas') in panel_set]
        if not nodes:
            raise ValueError('Selected panels contain no nodes')
        partial = True
    if node_range:
        try:
            start_s, end_s = node_range.split(':')
            start, end = int(start_s), int(end_s)
            if start < 0 or end <= start:
                raise ValueError()
        except ValueError as exc:
            raise ValueError('--node-range must be START:END with 0 <= START < END') from exc
        nodes = nodes[start:end]
        if not nodes:
            raise ValueError('Selected node range contains no nodes')
        partial = True
    filtered['nodes'] = nodes
    if partial:
        included = {n['id'] for n in nodes}
        features = []
        for feature in scene.get('visualFeatures', []):
            indices = [
                i for i, key in enumerate(feature['nodeIds'])
                if key in included and (feature['kind'] != 'translucent_backplate' or feature['labelIds'][i] in included)
            ]
            if indices:
                entry = {**feature, 'nodeIds': [feature['nodeIds'][i] for i in indices]}
                if 'labelIds' in feature:
                    entry['labelIds'] = [feature['labelIds'][i] for i in indices]
                features.append(entry)
        filtered['visualFeatures'] = features
    return filtered, partial


def _doc_nodes(doc: dict) -> dict[int, dict]:
    raw = doc.get('nodes', {})
    return {int(k): v for k, v in raw.items()}


def _walk_subtree(nodes: dict[int, dict], root_id: int) -> list[dict]:
    result: list[dict] = []
    stack = [root_id]
    seen: set[int] = set()
    while stack:
        nid = stack.pop()
        if nid in seen or nid not in nodes:
            continue
        seen.add(nid)
        node = nodes[nid]
        result.append(node)
        for child_id in reversed(node.get('children') or []):
            stack.append(int(child_id))
    return result


def find_prior_root(doc: dict, project_id: str | None, root_id: int | str | None = None) -> tuple[int | None, float]:
    """Locate the existing root frame in a FigCraft document JSON, plus x offset for new frames."""
    nodes = _doc_nodes(doc)
    page_id = int(doc.get('current_page') or (doc.get('pages') or [1])[0])
    page = nodes.get(page_id)
    if not page:
        raise ValueError(f'Current page {page_id} not found in FigCraft document')
    top_children = [nodes[int(cid)] for cid in (page.get('children') or []) if int(cid) in nodes]
    next_x = 0.0
    if top_children:
        right_edges = []
        for child in top_children:
            tf = child.get('transform') or [1, 0, 0, 1, 0, 0]
            tx = float(tf[4]) if len(tf) >= 5 else 0.0
            right_edges.append(tx + float(child.get('width', 0.0)))
        next_x = max(0.0, max(right_edges)) + 100.0

    if root_id is not None:
        target = parse_node_id(root_id)
        node = nodes.get(target)
        top_ids = {int(cid) for cid in (page.get('children') or [])}
        if not node or node.get('type') != 'frame' or target not in top_ids:
            raise ValueError(f'Target --root-id {root_id} must be a top-level frame on the current page')
        return target, next_x

    if project_id:
        marker = f'[figure:{project_id}] '
        matches = [c for c in top_children if str(c.get('name', '')).startswith(marker)]
        if len(matches) > 1:
            ids = ', '.join(str(m['id']) for m in matches)
            raise ValueError(f'Multiple frames match projectId "{project_id}" ({ids}); pass --root-id explicitly')
        if len(matches) == 1:
            if matches[0].get('type') != 'frame':
                raise ValueError(f'Matching layer for projectId "{project_id}" is not a frame')
            return int(matches[0]['id']), next_x

    return None, next_x


def build_figcraft_commands(
    scene: dict,
    options: dict | None = None,
    existing_doc: dict | None = None,
) -> tuple[list[dict], dict]:
    """Translate a validated version-1 scene into an atomic FigCraft command script."""
    options = options or {}
    validate_scene(scene)

    asset_files = options.get('assetFiles') or {}
    if not isinstance(asset_files, dict):
        raise ValueError('assetFiles must be a JSON object mapping asset IDs to file paths')

    # Verify every image node has base64 data or an existing local file before emitting commands.
    resolved_assets: dict[str, dict] = {}
    for node in scene['nodes']:
        if node['type'] != 'image':
            continue
        key = node['asset']
        if key in resolved_assets:
            continue
        asset = scene['assets'][key]
        if key in asset_files:
            path = Path(asset_files[key]).expanduser().resolve()
            if not path.is_file():
                raise ValueError(f'Mapped asset file does not exist for {key}: {path}')
            resolved_assets[key] = {'path': str(path)}
        elif isinstance(asset.get('data'), str) and asset['data'].strip():
            resolved_assets[key] = {'data': asset['data']}
        else:
            raise ValueError(
                f'Unresolved image asset "{key}". Run tools/prepare_scene.py with --reference first.'
            )

    title = options.get('name') or scene.get('name') or 'Research figure'
    project_id = scene.get('projectId')
    marker = f'[figure:{project_id}] ' if project_id else ''
    partial = bool(options.get('partial', False))
    root_name = marker + title

    prior_root_id: int | None = None
    new_x = 0.0
    new_y = 0.0
    existing_panels: dict[str, int] = {}
    existing_managed: dict[str, list[int]] = {}

    if existing_doc is not None:
        prior_root_id, new_x = find_prior_root(existing_doc, project_id, options.get('rootId'))
        if prior_root_id is None and new_x > 0:
            new_y = 100.0
        if prior_root_id is not None:
            doc_nodes = _doc_nodes(existing_doc)
            prior_root = doc_nodes[prior_root_id]
            for cid in prior_root.get('children') or []:
                child = doc_nodes.get(int(cid))
                if child and child.get('type') == 'frame':
                    existing_panels[str(child.get('name', ''))] = int(cid)
            # Find top-most managed nodes (whose name has "<logical_id> · ") inside the root.
            # Do not descend into a managed SVG frame's internal vector children.
            stack = list(prior_root.get('children') or [])
            while stack:
                cid = int(stack.pop(0))
                child = doc_nodes.get(cid)
                if not child:
                    continue
                cname = str(child.get('name', ''))
                if MANAGED_SEP in cname:
                    logical = cname.split(MANAGED_SEP, 1)[0]
                    existing_managed.setdefault(logical, []).append(cid)
                else:
                    stack.extend(child.get('children') or [])
    elif options.get('rootId') is not None:
        raise ValueError('--root-id requires --in <existing.figcraft>')

    commands: list[dict] = []
    if prior_root_id is None:
        commands.append({
            'command': 'node.create',
            'as': 'root',
            'params': {
                'type': 'frame',
                'name': root_name,
                'x': new_x,
                'y': new_y,
                'width': scene['width'],
                'height': scene['height'],
                'props': {
                    'fills': to_paints(scene.get('background', '#ffffff')),
                    'clip': False,
                },
                'select': False,
            },
        })
        root_ref: int | dict = {'$ref': 'root'}
    else:
        commands.append({
            'command': 'node.set',
            'params': {
                'ids': [prior_root_id],
                'name': root_name,
                'width': scene['width'],
                'height': scene['height'],
                'fills': to_paints(scene.get('background', '#ffffff')),
                'clip': False,
            },
        })
        root_ref = prior_root_id

    # Delete obsolete or replaced managed nodes before rebuilding so layer order stays exact.
    incoming_ids = {n['id'] for n in scene['nodes']}
    delete_ids: list[int] = []
    for logical, node_ids in existing_managed.items():
        if logical in incoming_ids or not partial:
            delete_ids.extend(node_ids)
    if delete_ids:
        commands.append({
            'command': 'edit.delete',
            'params': {'ids': delete_ids},
        })

    bounds = {'canvas': [0, 0, scene['width'], scene['height']], **(scene.get('panelBounds') or {})}
    panel_refs: dict[str, tuple[int | dict, list[float]]] = {}
    node_step_aliases: dict[str, str] = {}

    for index, node in enumerate(scene['nodes']):
        pkey = node.get('panel') or 'canvas'
        if pkey not in panel_refs:
            pname = 'Panel separators' if pkey == 'canvas' else f'Panel ({pkey})'
            box = list(bounds.get(pkey, bounds['canvas']))
            if pname in existing_panels:
                pid = existing_panels[pname]
                commands.append({
                    'command': 'node.set',
                    'params': {
                        'ids': [pid],
                        'name': pname,
                        'x': box[0],
                        'y': box[1],
                        'width': box[2],
                        'height': box[3],
                        'fills': [],
                        'clip': False,
                    },
                })
                panel_refs[pkey] = (pid, box)
            else:
                palias = f'panel_{len(panel_refs)}'
                commands.append({
                    'command': 'node.create',
                    'as': palias,
                    'params': {
                        'type': 'frame',
                        'parent': root_ref,
                        'name': pname,
                        'x': box[0],
                        'y': box[1],
                        'width': box[2],
                        'height': box[3],
                        'props': {'fills': [], 'clip': False},
                        'select': False,
                    },
                })
                panel_refs[pkey] = ({'$ref': palias}, box)

        parent_ref, (px, py, _pw, _ph) = panel_refs[pkey]
        rx = node['x'] - px
        ry = node['y'] - py
        layer_name = f"{node['id']}{MANAGED_SEP}{node.get('name') or node['id']}"
        nalias = f'node_{index}'
        node_step_aliases[node['id']] = nalias

        if node['type'] == 'rect':
            props: dict = {
                'fills': to_paints(node.get('fill')),
                'strokes': to_paints(node.get('stroke')),
                'strokeWeight': node.get('sw', 1),
                'strokeAlign': 'center',
                'cornerRadius': node.get('r', 0),
                'opacity': node.get('opacity', 1),
            }
            if node.get('dash'):
                props['dashes'] = [float(v) for v in re.split(r'[ ,]+', node['dash'].strip()) if v]
            commands.append({
                'command': 'node.create',
                'as': nalias,
                'params': {
                    'type': 'rectangle',
                    'parent': parent_ref,
                    'name': layer_name,
                    'x': rx,
                    'y': ry,
                    'width': node['w'],
                    'height': node['h'],
                    'props': props,
                    'select': False,
                },
            })
        elif node['type'] == 'image':
            place_params: dict = {
                **resolved_assets[node['asset']],
                'parent': parent_ref,
                'name': layer_name,
                'x': rx,
                'y': ry,
                'width': node['w'],
                'height': node['h'],
                'mode': 'fill',
            }
            commands.append({
                'command': 'image.place',
                'as': nalias,
                'params': place_params,
            })
            img_props: dict = {
                'strokes': to_paints(node.get('stroke')),
                'strokeWeight': node.get('sw', 1),
                'strokeAlign': 'center',
                'cornerRadius': node.get('r', 0),
                'opacity': node.get('opacity', 1),
            }
            if node.get('dash'):
                img_props['dashes'] = [float(v) for v in re.split(r'[ ,]+', node['dash'].strip()) if v]
            commands.append({
                'command': 'node.set',
                'params': {'ids': [{'$ref': nalias}], **img_props},
            })
        elif node['type'] == 'text':
            props = {
                'fontFamily': node.get('family') or 'Times New Roman',
                'fontStyle': node.get('weight') or 'Regular',
                'fontSize': node['size'],
                'lineHeight': node.get('lineHeight') or (node['size'] * 1.12),
                'fills': to_paints(node.get('color') or '#000000'),
                'textAlign': node.get('align') or 'center',
                'textAutoResize': 'height',
                'opacity': node.get('opacity', 1),
            }
            if node.get('angle') is not None:
                props['rotation'] = float(node['angle'])
            commands.append({
                'command': 'node.create',
                'as': nalias,
                'params': {
                    'type': 'text',
                    'parent': parent_ref,
                    'name': layer_name,
                    'x': rx,
                    'y': ry,
                    'width': node['w'],
                    'height': node['h'],
                    'characters': node['text'],
                    'props': props,
                    'select': False,
                },
            })
        elif node['type'] == 'svg':
            svg = normalize_svg_viewport(node['svg'], node['w'], node['h'])
            b64 = base64.b64encode(svg.encode('utf-8')).decode('ascii')
            commands.append({
                'command': 'file.import',
                'as': nalias,
                'params': {
                    'data': b64,
                    'name': f"{node['id']}.svg",
                    'x': node['x'],
                    'y': node['y'],
                },
            })
            commands.append({
                'command': 'node.reparent',
                'params': {
                    'ids': [{'$ref': nalias}],
                    'parent': parent_ref,
                },
            })
            commands.append({
                'command': 'node.set',
                'params': {
                    'ids': [{'$ref': nalias}],
                    'name': layer_name,
                    'x': rx,
                    'y': ry,
                    'opacity': node.get('opacity', 1),
                    'clip': False,
                },
            })

    allowed_raster_ids = sorted(
        set(options.get('allowedRasterIds') or [n['id'] for n in scene['nodes'] if n['type'] == 'image'])
    )
    meta = {
        'status': 'updated' if prior_root_id is not None else 'created',
        'priorRootId': prior_root_id,
        'deletedNodeIds': delete_ids,
        'nodeStepAliases': node_step_aliases,
        'allowedRasterIds': allowed_raster_ids,
        'sceneNodes': len(scene['nodes']),
        'partial': partial,
    }
    return commands, meta


def _parse_run_results(stdout: str, commands: list[dict], meta: dict) -> tuple[int, dict[str, int]]:
    alias_to_step = {cmd['as']: i for i, cmd in enumerate(commands) if 'as' in cmd}
    step_ids: dict[int, int] = {}
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        if not item.get('ok'):
            raise RuntimeError(f"FigCraft step {item.get('step')} ({item.get('command')}) failed: {item.get('error')}")
        res = item.get('result')
        if isinstance(res, dict) and 'id' in res:
            step_ids[int(item['step'])] = parse_node_id(res['id'])
    if meta['priorRootId'] is not None:
        root_id = int(meta['priorRootId'])
    else:
        root_id = step_ids[alias_to_step['root']]
    node_map = {
        logical: step_ids[alias_to_step[alias]]
        for logical, alias in meta['nodeStepAliases'].items()
        if alias in alias_to_step and alias_to_step[alias] in step_ids
    }
    return root_id, node_map


def audit_figcraft_document(
    doc: dict,
    root_id: int,
    allowed_raster_ids: set[str],
    info: dict | None = None,
) -> dict:
    """Audit the built FigCraft root frame for layer types and strict raster boundaries."""
    nodes = _doc_nodes(doc)
    if root_id not in nodes:
        raise RuntimeError(f'Root frame {root_id} missing from built FigCraft document')
    root = nodes[root_id]

    texts = 0
    vector_paths = 0
    bitmap_nodes: list[dict] = []
    unexpected_bitmaps: list[dict] = []
    total_descendants = 0

    def walk(nid: int, managed_logical_id: str | None) -> None:
        nonlocal texts, vector_paths, total_descendants
        node = nodes.get(nid)
        if not node:
            return
        total_descendants += 1
        cname = str(node.get('name', ''))
        current_logical = managed_logical_id
        if MANAGED_SEP in cname:
            current_logical = cname.split(MANAGED_SEP, 1)[0]
        ntype = node.get('type')
        fills = node.get('fills') or []
        has_image = any(isinstance(p, dict) and p.get('type') == 'image' for p in fills)
        if ntype == 'text':
            texts += 1
        elif has_image:
            entry = {'id': nid, 'name': cname, 'logicalId': current_logical}
            bitmap_nodes.append(entry)
            if current_logical not in allowed_raster_ids:
                unexpected_bitmaps.append(entry)
        elif ntype in VECTOR_TYPES:
            vector_paths += 1
        for cid in node.get('children') or []:
            walk(int(cid), current_logical)

    for cid in root.get('children') or []:
        walk(int(cid), None)

    if unexpected_bitmaps:
        names = ', '.join(f"{b['name']} (#{b['id']})" for b in unexpected_bitmaps)
        raise RuntimeError(f'Unexpected bitmap layers outside approved RGB/output roles: {names}')

    missing_fonts = (info or {}).get('missingFonts', [])
    return {
        'bounds': {'width': root.get('width'), 'height': root.get('height')},
        'audit': {
            'totalNodes': total_descendants,
            'texts': texts,
            'vectorPaths': vector_paths,
            'bitmapNodes': len(bitmap_nodes),
            'unexpectedBitmaps': unexpected_bitmaps,
        },
        'missingFonts': missing_fonts,
        'notes': (info or {}).get('notes', []),
    }


def _cli_base_args(cli: Path, no_system_fonts: bool) -> list[str]:
    args = [str(cli)]
    if no_system_fonts:
        args.append('--no-system-fonts')
    return args


def load_existing_document(cli: Path, input_path: Path, no_system_fonts: bool = False) -> dict:
    with tempfile.TemporaryDirectory(prefix='figcraft-inspect-') as tmp:
        dump = Path(tmp) / 'doc.json'
        res = subprocess.run(
            [*_cli_base_args(cli, no_system_fonts), 'convert', str(input_path), str(dump)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f'Failed to inspect existing FigCraft document {input_path}: {res.stderr.strip() or res.stdout.strip()}')
        return json.loads(dump.read_text(encoding='utf-8'))


def run_figcraft_import(
    scene_path: Path,
    output_path: Path | None,
    *,
    input_path: Path | None = None,
    in_place: bool = False,
    root_id: str | None = None,
    panels: list[str] | None = None,
    node_range: str | None = None,
    asset_files_path: Path | None = None,
    name: str | None = None,
    render_path: Path | None = None,
    scale: float = 2.0,
    export_svg: Path | None = None,
    export_pdf: Path | None = None,
    export_fig: Path | None = None,
    script_out: Path | None = None,
    emit_script_only: bool = False,
    strict_fonts: bool = False,
    no_system_fonts: bool = False,
    open_app: bool = False,
    figcraft_cli: str | Path | None = None,
) -> dict:
    scene = json.loads(scene_path.read_text(encoding='utf-8-sig'))
    validate_scene(scene)
    # Record full scene allowed raster IDs before optional partial filtering so preserved
    # approved images from earlier batches still pass the post-build raster audit.
    all_allowed_rasters = {n['id'] for n in scene['nodes'] if n['type'] == 'image'}

    scene.pop('assetSources', None)
    scene.pop('revisionNotes', None)
    for node in scene['nodes']:
        node.pop('iconSource', None)

    filtered_scene, partial = filter_scene(scene, panels=panels, node_range=node_range)
    asset_files = json.loads(asset_files_path.read_text(encoding='utf-8')) if asset_files_path else {}

    options = {
        'name': name or filtered_scene.get('name') or 'Research figure',
        'assetFiles': asset_files,
        'allowedRasterIds': sorted(all_allowed_rasters),
        'partial': partial,
    }
    if root_id is not None:
        options['rootId'] = root_id

    if emit_script_only:
        existing_doc = None
        if input_path is not None:
            cli = find_figcraft_cli(figcraft_cli)
            existing_doc = load_existing_document(cli, input_path, no_system_fonts=no_system_fonts)
        commands, meta = build_figcraft_commands(filtered_scene, options=options, existing_doc=existing_doc)
        if script_out is None:
            raise ValueError('--emit-script-only requires --script-out <commands.json>')
        script_out.parent.mkdir(parents=True, exist_ok=True)
        script_out.write_text(json.dumps(commands, ensure_ascii=False, indent=2), encoding='utf-8')
        return {
            'status': 'script_emitted',
            'commands': len(commands),
            'nodes': len(filtered_scene['nodes']),
            'scriptOut': str(script_out.resolve()),
            'partial': partial,
        }

    if in_place:
        if input_path is None:
            raise ValueError('--in-place requires --in <existing.figcraft>')
        if output_path is not None and output_path.resolve() != input_path.resolve():
            raise ValueError('--in-place cannot be combined with a different output path')
        final_output = input_path.resolve()
    else:
        if output_path is None:
            raise ValueError('Output .figcraft path is required unless --in-place or --emit-script-only is used')
        final_output = output_path.resolve()
        if input_path is not None and final_output == input_path.resolve():
            raise ValueError('Output matches --in; pass --in-place to update it safely')

    cli = find_figcraft_cli(figcraft_cli)
    existing_doc = load_existing_document(cli, input_path, no_system_fonts=no_system_fonts) if input_path else None
    commands, meta = build_figcraft_commands(filtered_scene, options=options, existing_doc=existing_doc)

    if script_out is not None:
        script_out.parent.mkdir(parents=True, exist_ok=True)
        script_out.write_text(json.dumps(commands, ensure_ascii=False, indent=2), encoding='utf-8')

    final_output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.figcraft-build-', dir=final_output.parent) as tmp_dir:
        tmp = Path(tmp_dir)
        run_script = tmp / 'build.json'
        staged_output = tmp / 'staged.figcraft'
        run_script.write_text(json.dumps(commands, ensure_ascii=False), encoding='utf-8')

        run_cmd = [*_cli_base_args(cli, no_system_fonts), 'run', str(run_script), '--out', str(staged_output)]
        if input_path is not None:
            run_cmd.extend(['--in', str(input_path.resolve())])

        res = subprocess.run(run_cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            detail = res.stderr.strip() or res.stdout.strip()
            raise RuntimeError(f'figcraft-cli run failed (exit {res.returncode}): {detail}')

        built_root_id, node_map = _parse_run_results(res.stdout, commands, meta)

        info_res = subprocess.run(
            [*_cli_base_args(cli, no_system_fonts), 'info', str(staged_output), '--json'],
            capture_output=True,
            text=True,
            check=False,
        )
        if info_res.returncode != 0:
            raise RuntimeError(f'figcraft-cli info failed: {info_res.stderr.strip()}')
        info = json.loads(info_res.stdout)

        if strict_fonts and info.get('missingFonts'):
            missing = ', '.join(f.get('family', '?') for f in info['missingFonts'])
            raise RuntimeError(f'Missing fonts detected in FigCraft output: {missing}')

        built_doc = load_existing_document(cli, staged_output, no_system_fonts=no_system_fonts)
        audit_summary = audit_figcraft_document(built_doc, built_root_id, all_allowed_rasters, info=info)

        # Atomic promotion: only replace final_output after build + audit pass.
        os.replace(str(staged_output), str(final_output))

    exports: dict[str, str] = {}
    if render_path is not None:
        render_target = render_path.resolve()
        render_target.parent.mkdir(parents=True, exist_ok=True)
        r_res = subprocess.run(
            [
                *_cli_base_args(cli, no_system_fonts),
                'export',
                str(final_output),
                '--node',
                str(built_root_id),
                '-o',
                str(render_target),
                '--scale',
                str(scale),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if r_res.returncode != 0:
            raise RuntimeError(f'figcraft-cli export PNG failed: {r_res.stderr.strip()}')
        exports['render'] = str(render_target)

    for label, target_opt, fmt in [
        ('svg', export_svg, 'svg'),
        ('pdf', export_pdf, 'pdf'),
        ('fig', export_fig, 'fig'),
    ]:
        if target_opt is None:
            continue
        target = target_opt.resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        ecmd = [*_cli_base_args(cli, no_system_fonts), 'export', str(final_output), '-o', str(target), '--format', fmt]
        if fmt != 'fig':
            ecmd.extend(['--node', str(built_root_id)])
        e_res = subprocess.run(ecmd, capture_output=True, text=True, check=False)
        if e_res.returncode != 0:
            raise RuntimeError(f'figcraft-cli export {fmt} failed: {e_res.stderr.strip()}')
        exports[label] = str(target)

    if open_app:
        if platform.system() == 'Darwin':
            subprocess.run(['open', '-a', 'FigCraft', str(final_output)], check=False)
        else:
            raise RuntimeError('--open is currently supported on macOS via `open -a FigCraft`')

    return {
        'status': meta['status'],
        'output': str(final_output),
        'rootNodeId': built_root_id,
        'rootLink': f'figcraft://node/{built_root_id}',
        'deletedNodeIds': meta['deletedNodeIds'],
        'nodeMap': node_map,
        'commands': len(commands),
        'bounds': audit_summary['bounds'],
        'audit': audit_summary['audit'],
        'missingFonts': audit_summary['missingFonts'],
        'notes': audit_summary['notes'],
        'exports': exports,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene', type=Path, nargs='?', help='Version-1 scene JSON path')
    parser.add_argument('output', type=Path, nargs='?', help='Output .figcraft file path')
    parser.add_argument('--in', dest='input_path', type=Path, help='Existing .figcraft file to update')
    parser.add_argument('--in-place', action='store_true', help='Update --in safely in place after audit')
    parser.add_argument('--root-id', help='Target top-level frame ID when updating an existing file')
    parser.add_argument('--panel', action='append', help='Include only this panel; repeat for several panels')
    parser.add_argument('--node-range', help='Zero-based START:END slice after panel filtering; end is exclusive')
    parser.add_argument('--asset-files', type=Path, help='JSON object mapping asset IDs to local file paths')
    parser.add_argument('--name', help='Override root frame title')
    parser.add_argument('--render', type=Path, help='Export reviewed frame preview image (PNG/JPG/WebP)')
    parser.add_argument('--scale', type=float, default=2.0, help='Raster scale for --render (default: 2)')
    parser.add_argument('--export-svg', type=Path, help='Also export the frame as SVG via figcraft-cli')
    parser.add_argument('--export-pdf', type=Path, help='Also export the frame as PDF via figcraft-cli')
    parser.add_argument('--export-fig', type=Path, help='Also export the document as .fig (experimental) via figcraft-cli')
    parser.add_argument('--script-out', type=Path, help='Write the generated FigCraft JSON command script here')
    parser.add_argument('--emit-script-only', action='store_true', help='Only write --script-out without invoking figcraft-cli')
    parser.add_argument('--strict-fonts', action='store_true', help='Fail if FigCraft reports missing fonts')
    parser.add_argument('--no-system-fonts', action='store_true', help='Use only FigCraft built-in fonts')
    parser.add_argument('--open', dest='open_app', action='store_true', help='Open the result in FigCraft.app on macOS')
    parser.add_argument('--figcraft-cli', type=Path, help='Explicit path to figcraft-cli binary')
    parser.add_argument('--check-env', action='store_true', help='Inspect FigCraft and macOS environment and exit')
    args = parser.parse_args()

    if args.check_env:
        print(json.dumps(check_environment(args.figcraft_cli), ensure_ascii=False, indent=2))
        return

    if args.scene is None:
        parser.error('the following arguments are required: scene (or pass --check-env)')

    try:
        result = run_figcraft_import(
            args.scene,
            args.output,
            input_path=args.input_path,
            in_place=args.in_place,
            root_id=args.root_id,
            panels=args.panel,
            node_range=args.node_range,
            asset_files_path=args.asset_files,
            name=args.name,
            render_path=args.render,
            scale=args.scale,
            export_svg=args.export_svg,
            export_pdf=args.export_pdf,
            export_fig=args.export_fig,
            script_out=args.script_out,
            emit_script_only=args.emit_script_only,
            strict_fonts=args.strict_fonts,
            no_system_fonts=args.no_system_fonts,
            open_app=args.open_app,
            figcraft_cli=args.figcraft_cli,
        )
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        raise SystemExit(1) from exc

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
