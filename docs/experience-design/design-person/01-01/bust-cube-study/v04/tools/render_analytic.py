#!/usr/bin/env python3
"""Exact opaque cuboid visibility and direct-light comparison, no mesh edits.

Reads the original six selected BBModel cube solids. Orthographic primary
rays intersect their unchanged local axis-aligned bounds using inverse rigid
transforms. The closest intersection is displayed with its actual planar
normal. Coplanar surfaces have one common material and therefore no duplicate
self-shadow. No boolean, mesh generation, bevel, outline, fill geometry,
surface displacement or appearance retouching is performed.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
EPSILON = 1e-5
CLAY_LINEAR = np.array([0.57, 0.59, 0.60])
AMBIENT = 0.38


def disk_samples(count, radius):
    """Fixed equal-area spiral quadrature over a directional light disk."""
    golden_angle = math.pi * (3 - math.sqrt(5))
    return [[radius * math.sqrt((i + 0.5) / count) * math.cos(i * golden_angle),
             radius * math.sqrt((i + 0.5) / count) * math.sin(i * golden_angle)]
            for i in range(count)]


LIGHTS = [
    {'name': 'Key', 'direction': [-35, 39.8, -44.9], 'strength': 0.57,
     'samples_disk': disk_samples(32, 0.16)},
    {'name': 'Fill', 'direction': [45, 7.8, -14.9], 'strength': 0.20,
     'samples_disk': disk_samples(8, 0.18)},
    {'name': 'Rim', 'direction': [10, 26.8, 42.1], 'strength': 0.23,
     'samples_disk': disk_samples(8, 0.18)},
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalized(v):
    a = np.asarray(v, dtype=np.float64)
    return a / np.linalg.norm(a)


def rotation(values):
    x, y, z = np.radians(values)
    rx = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return rz @ ry @ rx


def cubes_for(model, selected):
    assert not model.get('groups'), 'Group transforms must not be silently omitted'
    elements = {e['name']: e for e in model['elements']}
    result = []
    for name in selected:
        e = elements[name]
        assert e.get('type', 'cube') == 'cube'
        assert e.get('inflate', 0) == 0 and e.get('stretch', [1, 1, 1]) == [1, 1, 1]
        assert e.get('visibility', True)
        assert len(e['faces']) == 6
        result.append({'name': name, 'low': np.array(e['from'], dtype=np.float64),
                       'high': np.array(e['to'], dtype=np.float64),
                       'pivot': np.array(e['origin'], dtype=np.float64),
                       'rotation': rotation(e.get('rotation', [0, 0, 0]))})
    return result


def slab_intersection(origins, direction, cube, return_normal=False):
    """Exact inverse-transform slab intersection for a batch of parallel rays."""
    mat = cube['rotation']
    local_origins = (origins - cube['pivot']) @ mat + cube['pivot']
    local_direction = direction @ mat
    near = np.full(len(origins), -np.inf)
    far = np.full(len(origins), np.inf)
    axes = np.zeros(len(origins), dtype=np.int8)
    valid = np.ones(len(origins), dtype=bool)
    for k in range(3):
        d = local_direction[k]
        if abs(d) < 1e-13:
            valid &= ((local_origins[:, k] >= cube['low'][k] - 1e-12) &
                      (local_origins[:, k] <= cube['high'][k] + 1e-12))
            continue
        a = (cube['low'][k] - local_origins[:, k]) / d
        b = (cube['high'][k] - local_origins[:, k]) / d
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        closer = lo > near
        axes[closer] = k
        near = np.maximum(near, lo)
        far = np.minimum(far, hi)
    valid &= (far >= np.maximum(near, 0)) & (far > EPSILON / 10)
    if not return_normal:
        return valid
    # Primary rays begin outside all source cubes, so entry is always positive.
    valid &= near >= 0
    local_normals = np.zeros((len(origins), 3), dtype=np.float64)
    local_normals[np.arange(len(origins)), axes] = -np.sign(local_direction[axes])
    normals = local_normals @ mat.T
    return np.where(valid, near, np.inf), normals


def light_samples(light):
    normal = normalized(light['direction'])
    ref = np.array([0., 1., 0.]) if abs(normal[1]) < 0.99 else np.array([1., 0., 0.])
    right = normalized(np.cross(ref, normal))
    up = np.cross(normal, right)
    return [normalized(normal + x * right + y * up) for x, y in light['samples_disk']]


def color_for(points, normals, cubes):
    brightness = np.full(len(points), AMBIENT, dtype=np.float64)
    shadow_origins = points + normals * EPSILON
    for light in LIGHTS:
        samples = light_samples(light)
        for toward_light in samples:
            cosine = np.maximum(normals @ toward_light, 0)
            eligible = cosine > 0
            if not eligible.any():
                continue
            subset = shadow_origins[eligible]
            blocked = np.zeros(len(subset), dtype=bool)
            for cube in cubes:
                blocked |= slab_intersection(subset, toward_light, cube)
            contribution = np.zeros(len(points))
            contribution[eligible] = cosine[eligible] * (~blocked)
            brightness += contribution * light['strength'] / len(samples)
    linear = np.clip(brightness[:, None] * CLAY_LINEAR, 0, 1)
    srgb = np.where(linear <= 0.0031308, linear * 12.92,
                    1.055 * np.power(linear, 1 / 2.4) - 0.055)
    return np.round(255 * srgb).astype(np.uint8)


def render(cubes, view, path, supersample=2):
    start = time.monotonic()
    width, height = int(view['width']), int(view['height'])
    rw, rh = width * supersample, height * supersample
    direction_from_target = normalized(view['direction'])
    right = normalized(np.cross([0., 1., 0.], direction_from_target))
    up = np.cross(direction_from_target, right)
    center = np.asarray(view['center'], dtype=np.float64)
    camera = center + 100 * direction_from_target
    ray_direction = -direction_from_target
    span = view['span']
    frame = np.zeros((rh * rw, 4), dtype=np.uint8)
    visible_count = 0
    for start_i in range(0, rh * rw, 100000):
        index = np.arange(start_i, min(start_i + 100000, rh * rw))
        sx = ((index % rw + 0.5) / rw - 0.5) * span * width / height
        sy = (0.5 - (index // rw + 0.5) / rh) * span
        origins = camera + sx[:, None] * right + sy[:, None] * up
        distance = np.full(len(origins), np.inf)
        normals = np.zeros((len(origins), 3), dtype=np.float64)
        for cube in cubes:
            hit_distance, hit_normal = slab_intersection(origins, ray_direction, cube, True)
            # Stable source ordering resolves equal-distance coplanar hits.
            nearer = hit_distance < distance - 1e-10
            distance[nearer] = hit_distance[nearer]
            normals[nearer] = hit_normal[nearer]
        visible = np.isfinite(distance)
        if visible.any():
            points = origins[visible] + distance[visible, None] * ray_direction
            target = index[visible]
            frame[target, :3] = color_for(points, normals[visible], cubes)
            frame[target, 3] = 255
            visible_count += int(visible.sum())
    im = Image.fromarray(frame.reshape((rh, rw, 4)), 'RGBA')
    if supersample != 1:
        # Area averaging preserves the silhouette without ringing/halo pixels.
        im = im.resize((width, height), Image.Resampling.BOX)
    im.save(path, optimize=True)
    return {'name': view['name'], 'projection': 'orthographic',
            'width': width, 'height': height, 'direction': view['direction'],
            'center': view['center'], 'span': span, 'ground': False,
            'selected_names': view['selected_names'], 'image': path.name,
            'image_sha256': sha(path), 'camera_position_u': camera.tolist(),
            'pixels_per_u_vertical': height / span, 'supersample': supersample,
            'visible_subpixels': visible_count, 'render_seconds': round(time.monotonic() - start, 3)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, default=HERE / 'data/render-jobs.json')
    parser.add_argument('--output', type=Path, default=HERE / 'analytic-renders')
    parser.add_argument('--supersample', type=int, default=2)
    args = parser.parse_args()
    data = json.loads(args.input.read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {'edition': data['edition'],
                'renderer': {'application': 'NumPy exact cuboid ray tracer',
                             'script_sha256': sha(Path(__file__)),
                             'primary': 'Closest of six unmodified rigid cuboid ray/slab intersections',
                             'shadows': 'Exact cube intersections, fixed deterministic directional-light samples',
                             'shadow_origin_epsilon_u': EPSILON,
                             'coplanar_tie_rule': 'Stable source order; shared material and normal, no geometric modification',
                             'supersample': args.supersample,
                             'antialiasing': '2x2 primary samples averaged by exact area BOX filter; no ringing or outline'},
                'source_geometry': 'Original six cubes, all six source faces unchanged; no boolean, mesh construction, bevel, smoothing, fillers, outline or retouching',
                'coordinate_system': {'up': '+Y', 'front': '-Z', 'unit': '1 block = 1 m = 16 u'},
                'material': {'name': 'one uniform neutral clay', 'base_color_linear': CLAY_LINEAR.tolist()},
                'light_rig': LIGHTS, 'ambient_linear': AMBIENT,
                'camera_rule': 'All four models use the same three cameras from render-jobs.json',
                'models': []}
    for job in data['jobs']:
        source = REPO / job['model_path']
        source_hash = sha(source)
        model = json.loads(source.read_text())
        record = {'id': job['id'], 'model_path': job['model_path'],
                  'source_sha256': source_hash, 'element_count': len(model['elements']), 'views': {}}
        for view in job['views']:
            output = args.output / (job['id'] + '__' + view['name'] + '.png')
            cubes = cubes_for(model, view['selected_names'])
            record['views'][view['name']] = render(cubes, view, output, args.supersample)
            print(json.dumps({'image': str(output), 'seconds': record['views'][view['name']]['render_seconds']}), flush=True)
        assert sha(source) == source_hash, 'Renderer changed a model source'
        manifest['models'].append(record)
        (args.output / 'render-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
