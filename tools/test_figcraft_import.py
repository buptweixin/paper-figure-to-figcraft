import base64
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

import figcraft_import as fc

ROOT = Path(__file__).resolve().parents[1]


def _make_1x1_png_b64() -> str:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        return struct.pack('>I', len(data)) + ctype + data + struct.pack('>I', zlib.crc32(ctype + data) & 0xFFFFFFFF)
    raw = (
        b'\x89PNG\r\n\x1a\n'
        + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
        + chunk(b'IDAT', zlib.compress(b'\x00\x33\x66\x99'))
        + chunk(b'IEND', b'')
    )
    return base64.b64encode(raw).decode('ascii')


TINY_PNG_B64 = _make_1x1_png_b64()


def _has_figcraft_cli() -> bool:
    try:
        fc.find_figcraft_cli()
        return True
    except FileNotFoundError:
        return False


class FigCraftCommandUnitTests(unittest.TestCase):
    def test_parse_node_id_variants(self):
        self.assertEqual(fc.parse_node_id(12), 12)
        self.assertEqual(fc.parse_node_id('12'), 12)
        self.assertEqual(fc.parse_node_id('0:12'), 12)
        self.assertEqual(fc.parse_node_id('figcraft://node/42'), 42)
        with self.assertRaises(ValueError):
            fc.parse_node_id('not-an-id')

    def test_linear_gradient_vertical_and_horizontal_paints(self):
        vert = fc.to_paints({
            'type': 'linear',
            'direction': 'vertical',
            'stops': [
                {'offset': 0, 'color': '#aa9bd0', 'opacity': 0.8},
                {'offset': 1, 'color': '#ffffff', 'opacity': 0.2},
            ],
        })
        self.assertEqual(vert[0]['from'], [0.5, 0.0])
        self.assertEqual(vert[0]['to'], [0.5, 1.0])
        self.assertEqual(vert[0]['width'], [-0.5, 0.0])
        self.assertAlmostEqual(vert[0]['stops'][0]['color']['a'], 0.8)
        self.assertAlmostEqual(vert[0]['stops'][1]['color']['a'], 0.2)

        horiz = fc.to_paints({
            'type': 'linear',
            'direction': 'horizontal',
            'stops': [
                {'offset': 0, 'color': '#112233'},
                {'offset': 1, 'color': '#445566'},
            ],
        })
        self.assertEqual(horiz[0]['from'], [0.0, 0.5])
        self.assertEqual(horiz[0]['to'], [1.0, 0.5])
        self.assertEqual(horiz[0]['width'], [0.0, 1.5])

    def test_svg_viewport_normalization_overrides_dimensions(self):
        raw = '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24"><path d="M0 0 L24 24"/></svg>'
        normalized = fc.normalize_svg_viewport(raw, 48.5, 32)
        self.assertIn('width="48.5" height="32"', normalized)
        self.assertNotIn('width="12"', normalized)
        self.assertIn('viewBox="0 0 24 24"', normalized)

    def test_unresolved_image_crop_is_rejected_before_commands(self):
        scene = {
            'version': 1,
            'name': 'crop test',
            'width': 100,
            'height': 100,
            'assets': {'img': {'role': 'input_rgb', 'crop': [0, 0, 10, 10]}},
            'nodes': [
                {'id': 'rgb-1', 'name': 'RGB', 'type': 'image', 'role': 'input_rgb', 'asset': 'img', 'x': 0, 'y': 0, 'w': 20, 'h': 20}
            ],
        }
        with self.assertRaisesRegex(ValueError, 'prepare_scene.py'):
            fc.build_figcraft_commands(scene)

    def test_raster_audit_rejects_unexpected_bitmaps(self):
        doc = {
            'current_page': 1,
            'pages': [1],
            'nodes': {
                '1': {'id': 1, 'name': 'Page 1', 'type': 'page', 'children': [2]},
                '2': {'id': 2, 'name': '[figure:p1] Test', 'type': 'frame', 'width': 100, 'height': 100, 'children': [3]},
                '3': {'id': 3, 'name': 'Panel (a)', 'type': 'frame', 'children': [4, 5]},
                '4': {'id': 4, 'name': 'rgb-1 · Allowed RGB', 'type': 'rectangle', 'fills': [{'type': 'image', 'image': 'abc'}]},
                '5': {'id': 5, 'name': 'icon-1 · Sneaky bitmap', 'type': 'rectangle', 'fills': [{'type': 'image', 'image': 'def'}]},
            },
        }
        with self.assertRaisesRegex(RuntimeError, 'Unexpected bitmap'):
            fc.audit_figcraft_document(doc, 2, {'rgb-1'})
        ok = fc.audit_figcraft_document(doc, 2, {'rgb-1', 'icon-1'})
        self.assertEqual(ok['audit']['bitmapNodes'], 2)
        self.assertEqual(ok['audit']['unexpectedBitmaps'], [])

    def test_panel_filtering_preserves_matching_visual_features(self):
        scene = {
            'version': 1,
            'name': 'panel filter',
            'width': 100,
            'height': 100,
            'assets': {},
            'nodes': [
                {'id': 'a1', 'panel': 'a', 'name': 'A', 'type': 'rect', 'x': 0, 'y': 0, 'w': 10, 'h': 10,
                 'fill': {'type': 'linear', 'stops': [{'offset': 0, 'color': '#000000'}, {'offset': 1, 'color': '#ffffff'}]}},
                {'id': 'b1', 'panel': 'b', 'name': 'B', 'type': 'rect', 'x': 20, 'y': 0, 'w': 10, 'h': 10,
                 'fill': {'type': 'linear', 'stops': [{'offset': 0, 'color': '#000000'}, {'offset': 1, 'color': '#ffffff'}]}},
            ],
            'visualFeatures': [{'kind': 'linear_gradient', 'nodeIds': ['a1', 'b1']}],
        }
        filtered, partial = fc.filter_scene(scene, panels=['a'])
        self.assertTrue(partial)
        self.assertEqual([n['id'] for n in filtered['nodes']], ['a1'])
        self.assertEqual(filtered['visualFeatures'][0]['nodeIds'], ['a1'])


@unittest.skipUnless(_has_figcraft_cli(), 'figcraft-cli is not installed in this environment')
class FigCraftLiveIntegrationTests(unittest.TestCase):
    def test_minimal_scene_builds_renders_and_exports_cleanly(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            out_fc = td / 'minimal.figcraft'
            out_png = td / 'minimal.png'
            out_svg = td / 'minimal.svg'
            out_pdf = td / 'minimal.pdf'
            res = fc.run_figcraft_import(
                ROOT / 'examples/minimal.scene.json',
                out_fc,
                render_path=out_png,
                scale=2.0,
                export_svg=out_svg,
                export_pdf=out_pdf,
            )
            self.assertEqual(res['status'], 'created')
            self.assertEqual(res['audit']['texts'], 2)
            self.assertEqual(res['audit']['bitmapNodes'], 0)
            self.assertEqual(res['audit']['unexpectedBitmaps'], [])
            self.assertTrue(out_fc.is_file() and out_fc.stat().st_size > 0)
            self.assertTrue(out_png.is_file() and out_png.stat().st_size > 0)
            self.assertTrue(out_svg.is_file() and '<svg' in out_svg.read_text(encoding='utf-8'))
            self.assertTrue(out_pdf.is_file() and out_pdf.read_bytes().startswith(b'%PDF'))

    def test_planwam_scene_with_images_gradients_and_curves_builds_cleanly(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            out_fc = td / 'planwam.figcraft'
            out_png = td / 'planwam.png'
            res = fc.run_figcraft_import(
                ROOT / 'examples/planwam/planwam.scene.json',
                out_fc,
                render_path=out_png,
                scale=1.0,
            )
            self.assertEqual(res['status'], 'created')
            self.assertEqual(res['audit']['texts'], 43)
            self.assertGreater(res['audit']['bitmapNodes'], 0)
            self.assertEqual(res['audit']['unexpectedBitmaps'], [])
            self.assertTrue(out_png.is_file() and out_png.stat().st_size > 10000)

    def test_inplace_full_and_partial_updates_preserve_unmanaged_layers(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            base_scene = {
                'version': 1,
                'projectId': 'rev-test',
                'name': 'Revision test',
                'width': 300,
                'height': 140,
                'background': '#ffffff',
                'assets': {'photo': {'role': 'input_rgb', 'mime': 'image/png', 'data': TINY_PNG_B64}},
                'nodes': [
                    {'id': 'a-box', 'panel': 'a', 'name': 'Box A', 'type': 'rect', 'x': 10, 'y': 10, 'w': 100, 'h': 50, 'fill': '#eef4ff', 'stroke': '#3366aa', 'sw': 1.5, 'r': 6},
                    {'id': 'a-txt', 'panel': 'a', 'name': 'Label A', 'type': 'text', 'x': 15, 'y': 22, 'w': 90, 'h': 24, 'text': 'Original A', 'size': 16, 'family': 'Times New Roman', 'weight': 'Regular'},
                    {'id': 'b-img', 'panel': 'b', 'name': 'RGB B', 'type': 'image', 'role': 'input_rgb', 'asset': 'photo', 'x': 150, 'y': 10, 'w': 60, 'h': 40},
                    {'id': 'b-txt', 'panel': 'b', 'name': 'Label B', 'type': 'text', 'x': 150, 'y': 60, 'w': 120, 'h': 24, 'text': 'Keep B', 'size': 16, 'family': 'Times New Roman', 'weight': 'Regular'},
                ],
            }
            s1 = td / 's1.json'
            s1.write_text(json.dumps(base_scene), encoding='utf-8')
            out_fc = td / 'figure.figcraft'
            r1 = fc.run_figcraft_import(s1, out_fc)
            root_id = r1['rootNodeId']

            # Add an unrelated manual layer inside the root frame via figcraft-cli run.
            cli = fc.find_figcraft_cli()
            manual_script = td / 'manual.json'
            manual_script.write_text(json.dumps([
                {'command': 'node.create', 'params': {'type': 'rectangle', 'parent': root_id, 'name': 'User manual note', 'x': 250, 'y': 100, 'width': 30, 'height': 20}}
            ]), encoding='utf-8')
            subprocess.run([str(cli), 'run', str(manual_script), '--in', str(out_fc), '--out', str(out_fc), '--in-place'], check=True, capture_output=True)

            # Partial update on panel 'a': modify text; panel 'b' and manual note must remain intact.
            partial_scene = json.loads(json.dumps(base_scene))
            partial_scene['nodes'][1]['text'] = 'Updated A'
            s2 = td / 's2.json'
            s2.write_text(json.dumps(partial_scene), encoding='utf-8')
            r2 = fc.run_figcraft_import(s2, None, input_path=out_fc, in_place=True, panels=['a'])
            self.assertEqual(r2['status'], 'updated')
            self.assertEqual(r2['rootNodeId'], root_id)
            doc = fc.load_existing_document(cli, out_fc)
            names = {n.get('name') for n in doc['nodes'].values()}
            self.assertIn('User manual note', names)
            self.assertIn('b-img · RGB B', names)
            self.assertIn('b-txt · Label B', names)
            self.assertEqual(r2['audit']['bitmapNodes'], 1)

            # Full update removing b-txt: obsolete managed node removed, manual note still preserved.
            full_scene = json.loads(json.dumps(partial_scene))
            full_scene['nodes'] = [n for n in full_scene['nodes'] if n['id'] != 'b-txt']
            s3 = td / 's3.json'
            s3.write_text(json.dumps(full_scene), encoding='utf-8')
            r3 = fc.run_figcraft_import(s3, None, input_path=out_fc, in_place=True)
            self.assertEqual(r3['status'], 'updated')
            doc3 = fc.load_existing_document(cli, out_fc)
            names3 = {n.get('name') for n in doc3['nodes'].values()}
            self.assertIn('User manual note', names3)
            self.assertNotIn('b-txt · Label B', names3)

            # Failed update must leave existing .figcraft untouched.
            before_bytes = out_fc.read_bytes()
            bad_scene = td / 'bad.json'
            bad_scene.write_text(json.dumps({'version': 1, 'width': -10, 'height': 10, 'nodes': []}), encoding='utf-8')
            with self.assertRaises(ValueError):
                fc.run_figcraft_import(bad_scene, None, input_path=out_fc, in_place=True)
            self.assertEqual(out_fc.read_bytes(), before_bytes)


if __name__ == '__main__':
    unittest.main()
