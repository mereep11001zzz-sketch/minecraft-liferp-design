#!/usr/bin/env python3
"""Create the one requested small-bust cube study from the fixed BODY-R5 file.

This script changes only breast_R / breast_L and document identification.
It does not regenerate any catalog, posture, standard body, or PDF.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
P01 = STUDY.parent.parent
SOURCE = P01 / 'body-r5/models/F-bust-small__measurement.bbmodel'
OUTPUT = STUDY / 'models/F-small-cube__measurement.bbmodel'
SOURCE_SHA256 = 'd4b1d098386311edc0f8689dfacd1f462a9783f8c011873eff0e0481128f6f7f'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rect(mesh, face):
    values = list(mesh['faces'][face]['uv'].values())
    return [min(v[0] for v in values), min(v[1] for v in values),
            max(v[0] for v in values), max(v[1] for v in values)]


def cube(mesh, side):
    x0, x1, pivot_x = (0.2, 2.6, 1.4) if side == 'R' else (-2.6, -0.2, -1.4)
    # Six distinct 2 x 2 px patches in the existing embedded plain atlas.
    # The four existing 1 x 1 collar patches together supply one square.
    collar = [rect(mesh, f) for f in ('collar_bottom', 'collar_xhigh', 'collar_top', 'collar_xlow')]
    uv = {
        'north': rect(mesh, 'upper_a'),
        'east': rect(mesh, 'side_xhigh'),
        'south': rect(mesh, 'back'),
        'west': rect(mesh, 'side_xlow'),
        'up': rect(mesh, 'lower_a'),
        'down': [min(r[0] for r in collar), min(r[1] for r in collar),
                 max(r[2] for r in collar), max(r[3] for r in collar)],
    }
    return {
        'name': mesh['name'], 'type': 'cube', 'uuid': mesh['uuid'],
        'from': [x0, 18.22, -2.24], 'to': [x1, 20.62, 0.16],
        'origin': [pivot_x, 20.62, -2.24], 'rotation': [-15.0, 0.0, 0.0],
        'autouv': 0, 'box_uv': False, 'color': mesh.get('color', 0),
        'inflate': 0, 'stretch': [1, 1, 1], 'rescale': False,
        'visibility': True, 'export': True, 'shade': True,
        'faces': {name: {'uv': values, 'texture': 0} for name, values in uv.items()},
    }


def main():
    assert sha(SOURCE) == SOURCE_SHA256, 'The fixed R5 source has changed'
    source = json.loads(SOURCE.read_text())
    result = copy.deepcopy(source)
    result['name'] = 'LifeRP SMALL-CUBE-01 F standard thorax small measurement'
    result['model_identifier'] = 'liferp_small_cube_01_f_measurement'
    for index, element in enumerate(result['elements']):
        if element['name'] in ('breast_R', 'breast_L'):
            result['elements'][index] = cube(element, element['name'][-1])

    # Confirm that the newly assigned faces sample existing opaque neutral pixels.
    texture = source['textures'][0]
    image = Image.open(io.BytesIO(base64.b64decode(texture['source'].split(',', 1)[1]))).convert('RGBA')
    samples = set()
    for element in result['elements']:
        if element['name'] not in ('breast_R', 'breast_L'):
            continue
        for face in element['faces'].values():
            u0, v0, u1, v1 = face['uv']
            assert (u1 - u0, v1 - v0) == (2, 2)
            for pixel in image.crop((u0, v0, u1, v1)).getdata():
                assert pixel[3] == 255, 'A cube face would sample transparent pixels'
                samples.add(pixel)
    assert len(samples) == 1, 'Cube faces must have the same plain material'

    changed = [a['name'] for a, b in zip(source['elements'], result['elements']) if a != b]
    assert changed == ['breast_R', 'breast_L']
    assert result['textures'] == source['textures']
    assert result['outliner'] == source['outliner']
    assert len(result['elements']) == 29
    assert all(e.get('type', 'cube') == 'cube' for e in result['elements'])
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    assert sha(SOURCE) == SOURCE_SHA256
    print(json.dumps({'output': str(OUTPUT), 'sha256': sha(OUTPUT),
                      'changed_elements': changed, 'element_count': 29,
                      'plain_color_rgba': list(samples)[0]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
