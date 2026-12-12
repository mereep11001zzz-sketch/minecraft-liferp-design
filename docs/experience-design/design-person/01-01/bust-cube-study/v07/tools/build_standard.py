#!/usr/bin/env python3
"""v07 single downward standard placement study; old sources never written.

This builds one fixed-size, fixed-yaw, fixed-pitch diagnostic candidate.
It is not a certified continuous solution and has no size-sweep operation.
"""
from pathlib import Path
import copy, hashlib, itertools, json, math
import numpy as np

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
OLD=HERE.parent/'v06'
BASE='02c1a698b8fe58d67ee79fdfc08a5811d5a0f416'
CLEARANCE=.02

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def rotation(angles):
    x,y,z=np.radians(angles)
    rx=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]])
    ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
    rz=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
    return rz@ry@rx

def main():
    src=OLD/'models/D-standard.bbmodel';original=json.loads(src.read_text());model=copy.deepcopy(original)
    es={e['name']:e for e in model['elements']}
    chest,abdomen=es['chest'],es['abdomen']
    assert chest.get('rotation',[0,0,0])==[0,0,0]
    assert abdomen.get('rotation',[0,0,0])==[0,0,0]
    clo,chi=np.array(chest['from']),np.array(chest['to'])
    chest_vertices=np.array(list(itertools.product(*zip(clo,chi))))
    records={}
    for name in ['breast_R','breast_L']:
        e=es[name];lo,hi,p=[np.array(e[k],dtype=float) for k in ['from','to','origin']]
        edge=hi-lo;assert np.allclose(edge,[2.8]*3,atol=1e-10)
        assert e['rotation']==[-65.0,-8.0 if name=='breast_R' else 8.0,0.0]
        r=rotation(e['rotation']);c0=p+r@((lo+hi)/2-p)
        local=np.array([[lo[0],lo[1],lo[2]],[hi[0],lo[1],lo[2]],
                        [hi[0],hi[1],lo[2]],[lo[0],hi[1],lo[2]]])
        face=(local-p)@r.T+p;offsets=face-c0;n=-r[:,2]
        c=c0.copy()
        c[2]=abdomen['from'][2]-CLEARANCE-offsets[:,2].max()
        support=float(max(chest_vertices@n))
        c[1]=(support+CLEARANCE-edge[0]/2-n[0]*c[0]-n[2]*c[2])/n[1]
        # Choose a pivot strictly inside the chest/cube centerline intersection.
        line_half=edge[0]/(2*np.max(np.abs(r[2,:])))
        z0,z1=max(clo[2],c[2]-line_half),min(chi[2],c[2]+line_half)
        assert z0<z1 and clo[0]<c[0]<chi[0] and clo[1]<c[1]<chi[1]
        newp=np.array([c[0],c[1],(z0+z1)/2]);q=newp+r.T@(c-newp)
        e['from']=(q-edge/2).tolist();e['to']=(q+edge/2).tolist();e['origin']=newp.tolist()
        # Faces, cube count, angles, UV, texture, and all other element fields retained.
        records[name]={'old_world_center_u':c0.tolist(),'world_center_u':c.tolist(),
          'translation_u':(c-c0).tolist(),'origin_u':newp.tolist(),'unrotated_center_u':q.tolist(),
          'centerline_chest_overlap_z_u':[float(z0),float(z1)],'north_normal':n.tolist(),
          'chest_support_along_north_normal_u':support,'north_plane_clearance_u':float(n@c+edge[0]/2-support)}
    changed=[e['name'] for e,b in zip(model['elements'],original['elements']) if e!=b]
    assert changed==['breast_R','breast_L'],changed
    model['name']='LifeRP v07 D-standard / full-face exposure trial, connection failed'
    model['model_identifier']='liferp_bust_downward_v07_D_standard'
    path=HERE/'models/D-standard.bbmodel';dump(path,model)
    refs=[]
    for ident in ['D-standard','U-standard']:
        p=OLD/'models'/f'{ident}.bbmodel';target=HERE/'references'/f'{ident}-v06.bbmodel'
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
        refs.append({'id':ident+'-v06','path':str(target.relative_to(REPO)),'sha256':sha(target),
                     'original':str(p.relative_to(REPO)),'byte_identical':True})
    dump(HERE/'data/cases.json',{'edition':'LifeRP BUST DOWNWARD v07','base_commit':BASE,
        'coordinate_system':'+Y up, -Z front; 1 block = 1 m = 16 u',
        'new_edited_case_count':1,'references':refs,'cases':[{'id':'D-standard','path':str(path.relative_to(REPO)),
         'sha256':sha(path),'source':str(src.relative_to(REPO)),'source_sha256':sha(src),
         'input':{'edge_u':2.8,'opening_deg':8.0,'downward_deg':65.0},
         'fixed_rotation':True,'unchanged_body':True,'clearance_design_value_u':CLEARANCE,'sides':records}],
        'placement_formula':['Cx = original world Cx','Cz = abdomen.front - 0.02 - max(north vertex relative Z)',
        'Cy = (chest support along n + 0.02 - S/2 - nx*Cx - nz*Cz)/ny'],
        'scope':'One standard placement trial only. No size/angle/Lean/thin propagation; attachment gate failed.',
        'upward_status':'User-approved appearance reference; all-size attachment and formal adoption not approved.'})
    print(json.dumps({'saved':str(path),'edited_cases':1,'source_sha256':sha(src),'sides':records},ensure_ascii=False))

if __name__=='__main__':main()
