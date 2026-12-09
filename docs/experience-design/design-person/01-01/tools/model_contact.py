#!/usr/bin/env python3
"""Exact rigid transforms of the 01-01 numerical body proposals.

Sitting and reach are dimension-comparison poses, not accepted joint ranges,
comfort predictions, or game tests. No vertex is scaled or stretched to fit.
"""
import copy, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from model_build import ROOT, FONT, CAMERAS, box, render, prepare_atlas, project, write_json, model_vertices, digest

SEAT=dict(top_y=6.0,width=8.0,depth=8.0,back_front_z=4.0,back_top_y=15.0,hip_z=1.5)
HANDLE=dict(center=[3.6,20.0,-10.5],width=2.0,height=1.0,depth=1.0)
SIDE=dict(projection='orthographic',eye=[100,14,-3],target=[0,14,-3],up=[0,1,0],vertical_span_u=34,resolution=[960,800])
FRONT=dict(projection='orthographic',eye=[0,14,-100],target=[0,14,0],up=[0,1,0],vertical_span_u=34,resolution=[700,800])

def rx(deg):
    t=math.radians(deg);c=math.cos(t);s=math.sin(t)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def transform(part,pivot,R,translation):
    out=copy.deepcopy(part);v=np.array(part['vertices'],float)
    out['vertices']=np.round((v-np.array(pivot))@R.T+np.array(pivot)+np.array(translation),8).tolist()
    return out

def chair():
    parts=[box('seat',[-4,5.0,-4],[4,6,4]),box('back',[-4,6,4],[4,15,5])]
    for x in [-3.5,3.5]:
        for z in [-3.5,3.5]:parts.append(box('leg',[x-.5,0,z-.5],[x+.5,5,z+.5]))
    for p in parts:p['color']=[192,164,119]
    return parts

def sitting(parts,p):
    hy=p['hip_y'];ky=p['knee_y'];hipseat=SEAT['top_y']+p['thigh_depth']/2
    dy=hipseat-hy;hz=SEAT['hip_z'];kneez=hz-(hy-ky)
    out=[]
    for part in parts:
        role=part['role'];sgn=-1 if part['name'].endswith('_L') else 1
        if role=='thigh':
            q=transform(part,[sgn*p['hip_span']/2,hy,0],rx(90),[0,dy,hz])
        elif role in ('calf','foot'):
            q=transform(part,[0,0,0],np.eye(3),[0,hipseat-ky,kneez])
        elif role in ('upper_arm','forearm','hand'):
            # Same 30-degree forward arm pose for every seated specimen.
            q=transform(part,[sgn*p['shoulder_span']/2,p['shoulder_y'],0],rx(30),[0,dy,hz])
        else:q=transform(part,[0,0,0],np.eye(3),[0,dy,hz])
        out.append(q)
    feet=np.concatenate([np.array(q['vertices']) for q in out if q['role']=='foot'])
    thighs=np.concatenate([np.array(q['vertices']) for q in out if q['role']=='thigh'])
    torso=np.array(next(q for q in out if q['role']=='torso')['vertices'])
    metrics=dict(hip_axis_y_u=hipseat,knee_axis_y_u=hipseat,knee_z_u=kneez,
        sole_y_u=float(feet[:,1].min()),proximal_thigh_contact_y_u=float(thighs[:,1].min()),
        seat_top_y_u=SEAT['top_y'],seat_contact_error_u=float(thighs[:,1].min()-SEAT['top_y']),
        seat_width_clearance_u=SEAT['width']-p['pelvis_width'],
        torso_back_clearance_u=SEAT['back_front_z']-float(torso[:,2].max()),
        pose_angles_deg={'hip':90,'knee':90,'arm_forward':30},
        contact_meaning='近位太腿下面を支持の目印とした仮座位。臀部変形・快適性・座る動作の成立は未確認。')
    return out,metrics

def handle_pose(parts,p):
    shoulder=np.array([p['shoulder_span']/2,p['shoulder_y'],0])
    target=np.array(HANDLE['center']);diff=target-shoulder;dist=float(np.linalg.norm(diff))
    length=p['shoulder_y']-(p['wrist_y']-p['hand_height'])
    # Current H1/N0/H2 share shoulder x; a rotation around X keeps the arm rigid.
    theta=math.degrees(math.atan2(-diff[2],-diff[1]))
    R=rx(theta);out=[]
    for q in parts:
        if q['name'].endswith('_R') and q['role'] in ('upper_arm','forearm','hand'):
            out.append(transform(q,shoulder,R,[0,0,0]))
        else:out.append(copy.deepcopy(q))
    tip=shoulder+diff/dist*length
    metrics=dict(shoulder_u=shoulder.tolist(),target_u=target.tolist(),fingertip_bound_u=tip.tolist(),
        target_distance_u=dist,straight_arm_bound_u=length,shortfall_u=max(0,dist-length),
        margin_inside_bound_u=max(0,length-dist),illustration_rotation_deg=theta,
        result='中心目標が手先端面中心の直線到達長より外側（接触/把持未判定）' if dist>length else '中心目標が手先端面中心の直線到達長の内側（接触/把持未判定）',
        limitation='肩から手先端面中心までの直線長と取っ手中心の距離を比較。手の角が先に表面へ触れる場合を含め、手掌全表面の接触/到達、可動域、把持、衝突は未判定。')
    return out,metrics

def dot_and_line(im,cam,points,lines=()):
    d=ImageDraw.Draw(im)
    for pts,col in lines:
        p=project(pts,cam);d.line([tuple(x[:2]) for x in p],fill=col,width=3)
    for p,col in points:
        q=project([p],cam)[0];r=6
        d.ellipse((q[0]-r,q[1]-r,q[0]+r,q[1]+r),fill=col,outline='white',width=2)
    return im

def main():
    cs=json.loads((ROOT/'candidates.json').read_text())['all_candidates'];result=[]
    for c in cs:
        cid=c['id']
        if cid not in ['H1','N0','H2','E3','V3']:continue
        model=json.loads((ROOT/f'models/{cid}.json').read_text());parts=model['parts'];p=model['parameters_u']
        atlas=Image.open(ROOT/f'textures/{cid}-texture.png')
        posed,seat=sitting(parts,p);sc=posed+chair()
        seat['numeric_model_geometry_sha256']=model['geometry_sha256']
        seat['sole_y_m']=seat['sole_y_u']/16
        seat['seat_width_clearance_m']=seat['seat_width_clearance_u']/16
        seat['torso_back_clearance_m']=seat['torso_back_clearance_u']/16
        for view,cam in [('side',SIDE),('front',FRONT)]:
            im=render(sc,atlas,cam,False)
            sole=[p['hip_span']/2,seat['sole_y_u'],seat['knee_z_u']-.7]
            contacts=[([p['hip_span']/2,SEAT['top_y'],SEAT['hip_z']-.5],(46,144,112)),(sole,(214,113,43))]
            floor=[[-10,0,0],[10,0,0]] if view=='front' else [[0,0,8],[0,0,-14]]
            lines=[(floor,(141,156,147))]
            if view=='side':lines.append(([sole,[sole[0],0,sole[2]]],(214,113,43)))
            dot_and_line(im,cam,contacts,lines).save(ROOT/f'figures/{cid}-seat-{view}.png')
        write_json(ROOT/f'models/{cid}-seat-pose.json',dict(status='dimension comparison pose / Blockbench未確認',source_geometry_sha256=model['geometry_sha256'],parts=posed,fixture=SEAT,metrics=seat))
        row=dict(id=cid,seat=seat)
        if cid in ['H1','N0','H2']:
            posed,m=handle_pose(parts,p)
            target=np.array(HANDLE['center']);hc=box('handle',(target-[1,.5,.5]).tolist(),(target+[1,.5,.5]).tolist())
            hc['color']=[218,134,60]
            frame=box('handle support',[-6,0,-12],[6,28,-11]);frame['color']=[194,190,172]
            im=render(posed+[frame,hc],atlas,SIDE,False)
            points=[(m['shoulder_u'],(46,144,112)),(m['target_u'],(218,134,60)),(m['fingertip_bound_u'],(61,103,157))]
            lines=[([[0,0,8],[0,0,-14]],(141,156,147)),([m['fingertip_bound_u'],m['target_u']],(218,134,60))]
            dot_and_line(im,SIDE,points,lines).save(ROOT/f'figures/{cid}-handle-side.png')
            m.update(target_distance_m=m['target_distance_u']/16,straight_arm_bound_m=m['straight_arm_bound_u']/16,shortfall_m=m['shortfall_u']/16,margin_inside_bound_m=m['margin_inside_bound_u']/16)
            row['handle']=m
            write_json(ROOT/f'models/{cid}-handle-pose.json',dict(status='geometric reach bound / Blockbench未確認',source_geometry_sha256=model['geometry_sha256'],parts=posed,fixture=HANDLE,metrics=m))
        result.append(row)
        print('contact',cid,flush=True)
    write_json(ROOT/'contact-metrics.json',dict(unit='u / 16 = m',status='proposed dimension comparison only',chair_fixture=SEAT,handle_fixture=HANDLE,cameras={'side':SIDE,'front':FRONT},comparisons=result,
        all_mesh_transforms='rigid rotation + translation only; no scaling; same source vertices',
        cautions=['座位は支持点と足裏の差を見る仮姿勢。実際の座りやすさは未判定。','手の図は幾何学上限だけ。内側でも把持・可動域・衝突は別の採用が必要。','椅子と取っ手は比較治具でありゲーム共通寸法ではない。']))

if __name__=='__main__':main()
