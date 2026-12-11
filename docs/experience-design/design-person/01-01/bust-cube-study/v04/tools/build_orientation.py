#!/usr/bin/env python3
"""Three controlled front-face orientations. No old model is written."""
from pathlib import Path
import copy, hashlib, json, math
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p/'.git').exists())
SOURCE = HERE.parent/'v03/models/F-attachment-candidate__measurement.bbmodel'
EDITION = 'P01-01-BUST-TOP-FACE-v04'
S = 2.8
D = 3.2
PROJECTION = .64
ROOT_Y = 19.8

def rot(deg):
    x,y,z=np.radians(deg)
    rx=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]])
    ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
    rz=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
    return rz@ry@rx

def vertices(e):
    a,b,c=e['from'];d,f,g=e['to'];p=np.array(e['origin']);r=rot(e.get('rotation',[0,0,0]))
    return np.array([(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)])@r.T+p-p@r.T

def write(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def build(code,pitch,yaw,distance=D,projection=PROJECTION):
    base=json.loads(SOURCE.read_text());m=copy.deepcopy(base)
    record={'id':code,'cube_edge_u':S,'center_spacing_x_u':distance,'projection_u':projection,'sides':{}}
    for e in m['elements']:
        if e['name']=='chest':
            e['from'][0]=-2.9;e['to'][0]=2.9
        if e['name'] not in ['breast_R','breast_L']:continue
        sign=1 if e['name'].endswith('_R') else -1
        angles=[pitch,-sign*yaw,0.]
        r=rot(angles);p=np.array([sign*distance/2,ROOT_Y,-1.6]);h=S/2
        c0=p+np.array([0.,0.,h-projection])
        e['origin']=p.tolist();e['from']=(c0-h).tolist();e['to']=(c0+h).tolist();e['rotation']=angles
        raw=vertices(e);cr=p+r@(c0-p)
        correction=np.array([sign*distance/2-cr[0],0.,-1.6-projection-raw[:,2].min()])
        # Rigid X/Z normalization preserves the chosen root rotation; no Y translation.
        e['origin']=(p+correction).tolist();e['from']=(c0-h+correction).tolist();e['to']=(c0+h+correction).tolist()
        vv=vertices(e);top=vv[[0,3,2,1]]
        record['sides'][e['name']]={'angles_xyz_degrees':angles,'root_before_normalization_u':p.tolist(),
          'normalization_translation_u':correction.tolist(),'editable_root_u':e['origin'],
          'world_center_u':vv.mean(axis=0).tolist(),'bounds_u':[vv.min(axis=0).tolist(),vv.max(axis=0).tolist()],
          'front_face':'north','front_normal':(r@np.array([0.,0.,-1.])).tolist(),
          'front_face_vertices_u':top.tolist(), 'front_face_center_u':top.mean(axis=0).tolist()}
    m['name']=f'LifeRP BUST-TOP-FACE v04 {code} / measurement'
    m['model_identifier']='liferp_bust_top_face_v04_'+code
    path=HERE/'working-models'/f'F-{code}__measurement.bbmodel'
    write(path,m)
    record['path']=str(path.relative_to(REPO));record['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    changed=[e['name'] for e,b in zip(m['elements'],base['elements']) if e!=b]
    assert changed==['chest','breast_R','breast_L'],changed
    rr=record['sides']['breast_R'];ll=record['sides']['breast_L']
    record['projected_front_face_gap_u']=min(v[0] for v in rr['front_face_vertices_u'])-max(v[0] for v in ll['front_face_vertices_u'])
    record['projected_whole_cube_gap_u']=rr['bounds_u'][0][0]-ll['bounds_u'][1][0]
    record['outboard_each_side_u']=rr['bounds_u'][1][0]-2.9
    record['chest_back_clearance_u']=1.6-rr['bounds_u'][1][2]
    return record

def main():
    rows=[build('front',0,0),build('outward',0,8),build('downward',-15,0)]
    write(HERE/'data/orientation-input.json',{'edition':EDITION,'base_commit':'67b4e385270d310d88acd1ab9a346d53a76868f8',
      'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'chest_width_u':5.8,
      'fixed_root_height_u':ROOT_Y,'projection_definition':'chest front Z minus minimum cube Z',
      'pivot_rule':'rotate canonical cube about chest root, then normalize world X-center and extreme Z using only X/Z translation; move pivot together',
      'coordinates':'+Y up; -Z front; 1 block = 1 m = 16 u; rotation Rz@Ry@Rx',
      'models':rows})
    selected=['neck','chest','abdomen','pelvis','breast_R','breast_L']
    views=[{'name':n,'direction':v,'center':[0,18.2,-.1],'span':10.8,'width':900,'height':900,'selected_names':selected}
           for n,v in [('front',[0,0,-1]),('side',[1,0,0]),('under',[.70,-.50,-1])]]
    jobs=[{'id':'v03','model_path':str(SOURCE.relative_to(REPO)),'views':views}]
    jobs.extend({'id':r['id'],'model_path':r['path'],'views':views} for r in rows)
    write(HERE/'data/render-jobs.json',{'edition':EDITION,'jobs':jobs})
    print(json.dumps([{k:r[k] for k in ['id','center_spacing_x_u','projected_front_face_gap_u','projected_whole_cube_gap_u','outboard_each_side_u','chest_back_clearance_u']} for r in rows],ensure_ascii=False))

if __name__=='__main__':main()
