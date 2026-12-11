#!/usr/bin/env python3
"""Build the two-body attachment review without changing any source edition.

Cube solids are derived here, not copied from the reference artwork.  The
editable pivot is the area centroid of the cube/chest intersection in YZ.
The comparison is static; it is not a joint or animation contract.
"""
from __future__ import annotations
import copy, hashlib, itertools, json, math, shutil
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1]
P01 = HERE.parent.parent
REPO = next(p for p in HERE.parents if (p / '.git').exists())
BASE = P01 / 'bust-cube-study/v02/models/F-pivot-preserved__measurement.bbmodel'
STANDARD = P01 / 'roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_relaxed_down_plain_v17.bbmodel'
EDITION = 'P01-01-BUST-CONNECTION-v03'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
def rot_x(angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
def clip(poly, axis, value, keep_greater):
    result = []
    def inside(p): return (p[axis] >= value) if keep_greater else (p[axis] <= value)
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ia, ib = inside(a), inside(b)
        if ia: result.append(a)
        if ia != ib:
            t = (value-a[axis])/(b[axis]-a[axis])
            result.append(a + t*(b-a))
    return result
def centroid(poly):
    a = np.array(poly); b = np.roll(a, -1, axis=0)
    cross = a[:,0]*b[:,1] - b[:,0]*a[:,1]
    signed_area = cross.sum()/2
    return ((a+b)*cross[:,None]).sum(axis=0)/(6*signed_area), abs(signed_area)

def main():
    model = json.loads(BASE.read_text()); standard = json.loads(STANDARD.read_text())
    source_elements = {e['name']:e for e in model['elements']}
    std_elements = {e['name']:e for e in standard['elements']}
    geometry_keys = ['type','from','to','origin','rotation','inflate','stretch']
    assert all(source_elements[n].get(k) == std_elements[n].get(k)
               for n in ['chest','abdomen','pelvis','neck'] for k in geometry_keys)
    assert not model['groups']
    size = 3.10; angle = 15.; maximum_y = 21.70; minimum_z = -2.24
    h = size/2; matrix = rot_x(angle)
    yz_span = size*(math.cos(math.radians(angle)) + math.sin(math.radians(angle)))
    cy = maximum_y - yz_span/2; cz = minimum_z + yz_span/2
    local_cycle = [np.array([0,-h,-h]),np.array([0,h,-h]),np.array([0,h,h]),np.array([0,-h,h])]
    yz = [(matrix@p+np.array([0,cy,cz]))[1:] for p in local_cycle]
    intersection = yz[:]
    chest = source_elements['chest']
    for axis, low, high in [(0,chest['from'][1],chest['to'][1]),(1,chest['from'][2],chest['to'][2])]:
        intersection = clip(intersection, axis, low, True)
        intersection = clip(intersection, axis, high, False)
    center_yz, area = centroid(intersection)
    candidate = copy.deepcopy(model)
    pivots = {}
    for e in candidate['elements']:
        if not e['name'].startswith('breast_'): continue
        sign = 1 if e['name'].endswith('_R') else -1
        p = np.array([sign*h, *center_yz]); center = np.array([sign*h,cy,cz])
        unrotated_center = p + matrix.T@(center-p)
        e['from'] = (unrotated_center-h).tolist()
        e['to'] = (unrotated_center+h).tolist()
        e['origin'] = p.tolist(); e['rotation'] = [angle,0.,0.]
        pivots[e['name']] = p.tolist()
    candidate['name'] = 'LifeRP BUST-CONNECTION v03 attachment candidate / measurement'
    candidate['model_identifier'] = 'liferp_bust_connection_v03_candidate'
    current_path = HERE/'models/F-current__measurement.bbmodel'
    current_path.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(BASE,current_path)
    candidate_path = HERE/'models/F-attachment-candidate__measurement.bbmodel'
    save(candidate_path,candidate)
    changed = [e['name'] for e,b in zip(candidate['elements'],model['elements']) if e != b]
    assert changed == ['breast_R','breast_L']
    record = {
      'edition':EDITION, 'base_commit':'ebe8e344d66fbc4ab3d2b01587f68d6b03373110',
      'source':{'path':str(BASE.relative_to(REPO)),'sha256':sha(BASE)},
      'standard':{'path':str(STANDARD.relative_to(REPO)),'sha256':sha(STANDARD)},
      'coordinate_system':{'up':'+Y','front':'-Z','unit':'1 block = 1 m = 16 u','rotation':'Rz @ Ry @ Rx'},
      'fixed':{'chest':chest,'abdomen':source_elements['abdomen'],'projection_u':.64,'pose':'measurement upright','non_breast_elements':27},
      'candidate_design':{'cube_size_u':size,'rotation_degrees':[angle,0,0],
        'global_y_max_u':maximum_y,'global_z_min_u':minimum_z,'centers_u':[[h,cy,cz],[-h,cy,cz]],
        'pivots_u':pivots,'pivot_rule':'centroid of actual cube/chest intersection in YZ; cube mid-X',
        'chest_intersection_polygon_yz_u':[p.tolist() for p in intersection],
        'chest_intersection_area_u2':area,'chest_intersection_volume_per_side_u3':area*size,
        'changed_elements':changed,'center_seam':'Two separate editable cubes touch at X=0; no center gap.',
        'scope':'Single standard chest; no size, spacing, yaw, or droop variants.'},
      'models':[{'id':'current','path':str(current_path.relative_to(REPO)),'sha256':sha(current_path)},
                {'id':'candidate','path':str(candidate_path.relative_to(REPO)),'sha256':sha(candidate_path)}]
    }
    save(HERE/'data/design-input.json',record)
    selected = ['neck','chest','abdomen','pelvis','breast_R','breast_L']
    views = []
    for name,direction in [('front',[0,0,-1]),('side',[1,0,0]),('under',[.70,-.50,-1]),('oblique',[.65,.18,-1])]:
        views.append({'name':name,'direction':direction,'center':[0,18.2,-.1],'span':10.8,
                      'width':1000,'height':1000,'selected_names':selected})
    for name,direction in [('full-front',[0,0,-1]),('full-side',[1,0,0])]:
        views.append({'name':name,'direction':direction,'center':[0,14.2,0],'span':30.,'width':700,'height':1100})
    jobs = {'edition':EDITION,'jobs':[{'id':m['id'],'model_path':m['path'],'views':views} for m in record['models']]}
    save(HERE/'data/render-jobs.json',jobs)
    print(json.dumps({'models':record['models'],'candidate':record['candidate_design']},ensure_ascii=False))

if __name__ == '__main__': main()
