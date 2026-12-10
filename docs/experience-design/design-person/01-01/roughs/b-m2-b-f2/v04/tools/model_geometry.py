"""Read cuboid geometry in the saved T-pose; no pose transformation.
Euler convention: Rz @ Ry @ Rx.
"""
import itertools
import math
import numpy as np


def clean(values):
    return [round(float(x), 9) for x in values]


def rotation_matrix(rotation):
    x, y, z = np.radians(rotation)
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    return rz @ ry @ rx


def world_vertices(element):
    origin = np.array(element['origin'], dtype=float)
    rotation = rotation_matrix(element.get('rotation', [0, 0, 0]))
    return np.array([origin + rotation @ (np.array(p) - origin)
                     for p in itertools.product(*zip(element['from'], element['to']))])


def dimensions(element):
    return clean(np.array(element['to']) - np.array(element['from']))


def move(element, delta):
    for key in ('from', 'to', 'origin'):
        element[key] = clean(np.array(element[key]) + np.array(delta))


def palm_local_hand(model, side='R'):
    elements = {e['name']: e for e in model['elements']}
    palm = elements[f'hand_{side}_palm']
    origin = np.array(palm['origin'], float)
    inv = rotation_matrix(palm['rotation']).T
    parts = {}
    for name in ('palm', 'index', 'middle', 'ring', 'little', 'thumb'):
        e = elements[f'hand_{side}_{name}']
        local = (inv @ (world_vertices(e) - origin).T).T
        pivot = inv @ (np.array(e['origin']) - origin)
        direction = inv @ rotation_matrix(e['rotation']) @ np.array([0, -1, 0])
        parts[name] = {'pivot': clean(pivot), 'center': clean(local.mean(axis=0)),
                       'min': clean(local.min(axis=0)), 'max': clean(local.max(axis=0)),
                       'vertices': [clean(p) for p in local], 'direction': clean(direction),
                       'length': dimensions(e)[1]}
    return {'reference': 'palm wrist origin; palm-local axes before any presentation rotation',
            'palm_size': dimensions(palm), 'parts': parts,
            'thumb_root_distance_from_wrist': round(-parts['thumb']['pivot'][1], 9)}


def measure_model(model):
    elements = {e['name']: e for e in model['elements']}
    all_vertices = np.concatenate([world_vertices(e) for e in model['elements']])
    arms = {}
    for side in ('R', 'L'):
        s = np.array(elements[f'arm_{side}_upper']['origin'])
        e = np.array(elements[f'arm_{side}_lower']['origin'])
        w = np.array(elements[f'hand_{side}_palm']['origin'])
        a = float(np.linalg.norm(e-s)); b = float(np.linalg.norm(w-e))
        arms[side] = {'shoulder': clean(s), 'elbow': clean(e), 'wrist': clean(w),
                      'upper': round(a, 9), 'forearm': round(b, 9), 'total': round(a+b, 9),
                      'upper_fraction': round(a/(a+b), 9),
                      'upper_box': dimensions(elements[f'arm_{side}_upper']),
                      'forearm_box': dimensions(elements[f'arm_{side}_lower'])}
    return {'cube_count': len(elements), 'height': round(float(all_vertices[:,1].max()-all_vertices[:,1].min()),9),
            'bounds': [clean(all_vertices.min(axis=0)), clean(all_vertices.max(axis=0))],
            **{name: dimensions(elements[name]) for name in ('head', 'neck', 'chest', 'abdomen', 'pelvis')},
            'arms': arms,
            'legs': {side: {part: {'size': dimensions(elements[f'leg_{side}_{part}']),
                                   'from_y': elements[f'leg_{side}_{part}']['from'][1],
                                   'to_y': elements[f'leg_{side}_{part}']['to'][1]}
                              for part in ('thigh', 'shin', 'foot')} for side in ('R','L')},
            'hands': {side: palm_local_hand(model, side) for side in ('R', 'L')},
            'breasts': [{key: e[key] for key in ('name','from','to','origin','rotation')}
                        for e in model['elements'] if e['name'].startswith('breast_')]}
