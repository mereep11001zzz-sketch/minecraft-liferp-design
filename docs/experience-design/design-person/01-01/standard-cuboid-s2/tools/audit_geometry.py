#!/usr/bin/env python3
"""Check the reproduction contract and record inspectable numeric evidence."""
from pathlib import Path
import json, csv, math, hashlib, itertools

ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'geometry.json').read_text())
records=[]

def overlap(a,b):
    return [min(a['to'][i],b['to'][i])-max(a['from'][i],b['from'][i]) for i in range(3)]
def vert(p):
    angle=math.radians(p['rotation_deg'][0]);co=math.cos(angle);si=math.sin(angle)
    px,py,pz=p['pivot'];v=[]
    for x,y,z in itertools.product(*zip(p['from'],p['to'])):
        v.append([x,py+(y-py)*co-(z-pz)*si,pz+(y-py)*si+(z-pz)*co])
    return v

csvrows={(r['candidate'],r['part']):r for r in csv.DictReader((ROOT/'parts.csv').open())}
for c in data['candidates']:
    parts={p['id']:p for p in c['parts']};ids=list(parts)
    assert len(parts)==(21 if c['sex']=='男性' else 23)
    for p in parts.values():
        assert p['size']==[b-a for a,b in zip(p['from'],p['to'])]
        assert all(x>=1 and x==int(x) for x in p['size'])
        assert p['rotation_deg']==([8,0,0] if p['group']=='chest' else [0,0,0])
        row=csvrows[c['id'],p['id']]
        for key,names in [('from',['from_x','from_y','from_z']),('to',['to_x','to_y','to_z']),('size',['width_u','height_u','depth_u']),('pivot',['pivot_x','pivot_y','pivot_z']),('rotation_deg',['rot_x_deg','rot_y_deg','rot_z_deg'])]:
            assert [float(row[k]) for k in names]==p[key]
        if p['id'].endswith('_L'):
            r=parts[p['id'][:-1]+'R']
            assert r['from']==[-p['to'][0],p['from'][1],p['from'][2]]
            assert r['to']==[-p['from'][0],p['to'][1],p['to'][2]]
            assert r['pivot']==[-p['pivot'][0],p['pivot'][1],p['pivot'][2]]
    # Connectivity for all nonrotated boxes, plus an exact embedded rear edge check for breasts.
    edges=[];graph={p:set() for p in ids}
    for a,b in itertools.combinations(parts.values(),2):
        if a['group']=='chest' or b['group']=='chest':continue
        o=overlap(a,b)
        if min(o)>=0:
            graph[a['id']].add(b['id']);graph[b['id']].add(a['id']);edges.append([a['id'],b['id'],o])
    chest=[]
    for p in parts.values():
        if p['group']!='chest':continue
        rc=parts['RC'];v=vert(p)
        bottom_rear=[q for q in v if abs(q[2]-(p['pivot'][2]-3*math.sin(math.radians(8))))<1e-8]
        assert len(bottom_rear)==2
        for q in bottom_rear:assert all(rc['from'][i]<=q[i]<=rc['to'][i] for i in range(3))
        graph[p['id']].add('RC');graph['RC'].add(p['id'])
        chest.append({'part':p['id'],'pivot':p['pivot'],'x_deg':8,'rotated_y_range':[min(q[1] for q in v),max(q[1] for q in v)],'rotated_z_range':[min(q[2] for q in v),max(q[2] for q in v)],'lower_rear_embed_u':bottom_rear[0][2]-rc['from'][2]})
    reached=set();todo=['HD']
    while todo:
        p=todo.pop()
        if p in reached:continue
        reached.add(p);todo.extend(graph[p]-reached)
    assert reached==set(ids)
    bad=[]
    for a,b in itertools.product(parts.values(),repeat=2):
        if a['group'] in ['arm','hand'] and b['group'] in ['torso','leg']:
            if min(overlap(a,b))>0:bad.append([a['id'],b['id']])
    assert not bad
    vertices=[v for p in parts.values() for v in vert(p)]
    assert min(q[1] for q in vertices)==0 and max(q[1] for q in vertices)==28
    assert parts['RC']['to'][1]==21 and parts['UA_L']['to'][1]==21
    assert parts['SH_L']['pivot'][1]==7 and parts['SH_R']['pivot'][1]==7
    records.append({'id':c['id'],'parts':len(parts),'connected_parts':len(reached),'positive_volume_arm_body_collisions':bad,'integer_edge_lengths_min_1u':True,'csv_matches_all_values':True,'left_right_mirror':True,'world_y_bounds':[0,28],'head_shoulder_waist_knee_ground':[28,21,15,7,0],'waist_exposed_height_u':parts['RC']['from'][1]-parts['PV']['to'][1],'breast_rotation':chest,'contacts':edges})
proof={'revision':data['revision'],'geometry_sha256':hashlib.sha256((ROOT/'geometry.json').read_bytes()).hexdigest(),'parts_csv_sha256':hashlib.sha256((ROOT/'parts.csv').read_bytes()).hexdigest(),'total_parts':sum(r['parts'] for r in records),'scope':'Static numeric cuboid configuration and CSV contract only. No Blockbench application, mesh/UV validity, dynamic joint behaviour or game verification.','candidates':records}
(ROOT/'numeric-proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
print('PASS:',proof['total_parts'],'parts;',len(records),'candidates; exact CSV; no disconnected parts or positive-volume arm/body collisions')
