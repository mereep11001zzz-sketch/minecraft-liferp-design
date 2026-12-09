#!/usr/bin/env python3
"""LifeRP 01-01 numerical design proposals, not a MOD or Blockbench capture.

Units: 16 u = 1 m. North (-Z) is the front, +Y is up.
The plain and textured .bbmodel exports share identical mesh vertices and faces.
Run: python tools/model_build.py [--render] [--ids N0,E1] [--quick]
"""
from __future__ import annotations
import argparse, base64, copy, hashlib, io, json, math, pathlib, uuid
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'proposal-r1'
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BASE = np.array([114,155,145], dtype=float)
PALETTE = {'base':[114,155,145], 'shadow':[91,135,128], 'highlight':[140,174,162]}
BASE_PARAMS = dict(height=28.0, head_width=6.0, head_height=6.0, head_depth=5.5,
 shoulder_span=7.2, chest_width=6.0, chest_depth=3.6, pelvis_width=5.6,
 pelvis_depth=3.8, waist_width=4.6, waist_depth=3.2, hip_y=13.0, knee_y=6.5,
 ankle_y=1.5, shoulder_y=20.5, elbow_y=16.3, wrist_y=12.2,
 hip_span=2.9, upper_arm_width=2.4, upper_arm_depth=2.5,
 forearm_width=2.0, forearm_depth=2.0, thigh_width=2.5, thigh_depth=3.1,
 calf_width=2.0, calf_depth=2.2, hand_width=1.8, hand_height=1.7,
 hand_depth=1.8, foot_width=2.4, foot_height=1.5, foot_depth=4.2)

SPECS = [
 ('N0','比較の基準','reference',{},'比較専用の中間例。全案の固定基準。'),
 ('A1','肩幅だけ広げる','axis',{'shoulder_span':8.4},'肩中心間距離のみ +1.2 u。胸郭・骨盤・肉付きはN0と同じ。'),
 ('A2','胸の奥行きだけ増す','axis',{'chest_depth':4.8},'胸郭前後厚のみ +1.2 u。肩・骨盤・身長はN0と同じ。'),
 ('A3','骨盤幅だけ広げる','axis',{'pelvis_width':6.8},'骨盤外形の幅のみ +1.2 u。股関節中心は移動しない。'),
 ('A4','脚の配分を長くする','axis',{'hip_y':14.5,'knee_y':7.25},'身長固定。股関節 +1.5 u、膝 +0.75 u。胴の配分を短くする。'),
 ('E1','男性的に読む例','combined',{'shoulder_span':8.2,'chest_width':6.4,'chest_depth':4.0,'pelvis_width':5.2},'広い肩と比較的狭い骨盤の組合せ。性別の必須比率ではない。'),
 ('E2','女性的に読む例','combined',{'shoulder_span':6.6,'chest_width':5.8,'chest_depth':4.2,'pelvis_width':6.4,'waist_width':4.3},'狭めの肩・胸の厚み・広めの骨盤を組合せる。筋肉量はN0と同じ。'),
 ('E3','肩も骨盤も広い例','combined',{'shoulder_span':8.2,'chest_width':6.4,'pelvis_width':6.8},'肩幅と骨盤幅を両方広げる。中間や幅のある読み取りを確認。'),
 ('V1','細身','volume',{'upper_arm_width':1.8,'upper_arm_depth':2.0,'forearm_width':1.7,'forearm_depth':1.8,'thigh_width':2.1,'thigh_depth':2.6,'calf_width':1.8,'calf_depth':1.9,'chest_width':5.6,'chest_depth':3.2,'waist_width':4.2,'waist_depth':2.8},'骨格中心と身長はN0。外形の量感だけを減らす。'),
 ('V2','引き締まった量感','volume',{'upper_arm_width':2.9,'upper_arm_depth':3.0,'forearm_width':2.2,'forearm_depth':2.3,'thigh_width':2.9,'thigh_depth':3.5,'calf_width':2.3,'calf_depth':2.5,'chest_width':6.5,'chest_depth':4.1,'waist_width':4.6,'waist_depth':3.2},'骨格中心と身長はN0。腕・胸・太腿の量感を形で増やす。'),
 ('V3','肉付きの量感','volume',{'upper_arm_width':3.0,'upper_arm_depth':3.1,'forearm_width':2.4,'forearm_depth':2.5,'thigh_width':3.4,'thigh_depth':3.8,'calf_width':2.4,'calf_depth':2.6,'chest_width':6.5,'chest_depth':4.4,'waist_width':6.3,'waist_depth':4.6,'pelvis_width':6.8,'pelvis_depth':4.6},'骨格中心と身長はN0。腹・骨盤表面・四肢の肉付きを増やす。'),
 ('X1','E2骨格 × 筋肉量','cross',{},'E2の骨格にV2と同じ量感差分。女性的な輪郭と筋肉量を分離。'),
 ('X2','E1骨格 × 肉付き','cross',{},'E1の骨格にV3と同じ量感差分。男性的な輪郭と肉付きを分離。'),
 ('H1','低い身長の成人例','height',{'height':26.0,'hip_y':12.0,'knee_y':6.0,'shoulder_y':18.5,'elbow_y':14.9,'wrist_y':11.3},'H26 u。頭・手・足の寸法を保ち、胴と四肢の長さを配分。'),
 ('H2','高い身長の成人例','height',{'height':30.0,'hip_y':14.0,'knee_y':7.0,'shoulder_y':22.5,'elbow_y':17.7,'wrist_y':13.1},'H30 u。頭・手・足の寸法を保ち、胴と四肢の長さを配分。'),
]

CAMERAS = {
 'front':dict(projection='orthographic',eye=[0,15,-100],target=[0,15,0],up=[0,1,0],vertical_span_u=34,resolution=[700,800]),
 'side':dict(projection='orthographic',eye=[100,15,0],target=[0,15,0],up=[0,1,0],vertical_span_u=34,resolution=[700,800]),
 'back':dict(projection='orthographic',eye=[0,15,100],target=[0,15,0],up=[0,1,0],vertical_span_u=34,resolution=[700,800]),
 'top':dict(projection='orthographic',eye=[0,100,0],target=[0,0,0],up=[0,0,1],vertical_span_u=34,resolution=[700,800]),
 'oblique':dict(projection='orthographic',eye=[42,31,-72],target=[0,14,0],up=[0,1,0],vertical_span_u=34,resolution=[700,800]),
 'play4':dict(projection='perspective',eye=[0,26.4,-64],target=[0,26.4,0],up=[0,1,0],vertical_fov_deg=55,resolution=[1280,720],distance_m=4.0),
 'play8':dict(projection='perspective',eye=[0,26.4,-128],target=[0,26.4,0],up=[0,1,0],vertical_fov_deg=55,resolution=[1280,720],distance_m=8.0),
}

def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'liferp/01-01/'+s))
def rounded(x): return np.round(x,8).tolist() if isinstance(x,np.ndarray) else round(x,8)
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def write_json(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')

def prism(name, rings, center_x=0, center_z=0, role='body'):
    """Four-corner rings (y,width,depth[,z offset]); each quad remains planar."""
    verts=[]
    for r in rings:
        y,w,d=r[:3]; z=center_z+(r[3] if len(r)>3 else 0)
        verts += [[center_x-w/2,y,z-d/2],[center_x+w/2,y,z-d/2],
                  [center_x+w/2,y,z+d/2],[center_x-w/2,y,z+d/2]]
    faces=[]
    # Bottom and top, then outward normals on each ring side.
    faces.append([3,2,1,0])
    for j in range(len(rings)-1):
        b=j*4;t=b+4
        for i in range(4): faces.append([b+i,b+(i+1)%4,t+(i+1)%4,t+i])
    faces.append(list(range(4*(len(rings)-1),4*len(rings))))
    return dict(name=name,role=role,vertices=verts,faces=[list(reversed(f)) for f in faces])

def box(name,lo,hi,role='fixture'):
    return prism(name,[(lo[1],hi[0]-lo[0],hi[2]-lo[2]),(hi[1],hi[0]-lo[0],hi[2]-lo[2])],(lo[0]+hi[0])/2,(lo[2]+hi[2])/2,role)

def body(params):
    p=params; h=p['height'];hy=p['hip_y'];sy=p['shoulder_y']; k=p['knee_y'];ay=p['ankle_y']
    head_bottom=h-p['head_height'];necktop=head_bottom
    # The pelvis/chest transition follows hip_y. A4 changes only vertical allocation.
    torso_span=sy-hy
    rings=[(hy-1,p['pelvis_width']*.82,p['pelvis_depth']*.90),
           (hy+1,p['pelvis_width'],p['pelvis_depth']),
           (hy+torso_span*.43,p['waist_width'],p['waist_depth']),
           (hy+torso_span*.77,p['chest_width'],p['chest_depth']),
           (sy,p['shoulder_span'],p['chest_depth']*.90),
           (head_bottom-1,2.5,2.5)]
    parts=[prism('torso',rings,role='torso'),
           prism('neck',[(head_bottom-1,2.5,2.5),(head_bottom,2.5,2.5)],role='neck'),
           prism('head',[(head_bottom,p['head_width'],p['head_depth']),(h,p['head_width'],p['head_depth'])],role='head')]
    for s,sgn in [('L',-1),('R',1)]:
        x=sgn*p['shoulder_span']/2
        ua=p['upper_arm_width'];ud=p['upper_arm_depth'];fa=p['forearm_width'];fd=p['forearm_depth']
        # No unmodelled joint gap: rings meet on elbow and wrist planes.
        parts += [prism('upper_arm_'+s,[(p['elbow_y'],fa,fd),(sy-1,ua,ud),(sy,ua*.92,ud*.92)],x,role='upper_arm'),
                  prism('forearm_'+s,[(p['wrist_y'],p['hand_width']*.90,p['hand_depth']*.90),(p['elbow_y'],fa,fd)],x,role='forearm'),
                  prism('hand_'+s,[(p['wrist_y']-p['hand_height'],p['hand_width'],p['hand_depth']),(p['wrist_y'],p['hand_width'],p['hand_depth'])],x,role='hand')]
        lx=sgn*p['hip_span']/2
        tw,td=p['thigh_width'],p['thigh_depth'];cw,cd=p['calf_width'],p['calf_depth']
        parts += [prism('thigh_'+s,[(k,cw,cd),(hy-.5,tw,td),(hy+.5,tw*.94,td*.94)],lx,role='thigh'),
                  prism('calf_'+s,[(ay,p['foot_width']*.75,1.9),(k*.62,cw,cd),(k,cw,cd)],lx,role='calf'),
                  prism('foot_'+s,[(0,p['foot_width'],p['foot_depth']),(p['foot_height'],p['foot_width'],p['foot_depth'])],lx,-.7,role='foot')]
    return parts

def face_uv(vertices):
    v=np.array(vertices,dtype=float);e=v[1]-v[0];e/=np.linalg.norm(e)
    n=np.cross(v[1]-v[0],v[2]-v[0]);n/=np.linalg.norm(n)
    f=np.cross(n,e)
    uv=np.column_stack(((v-v[0])@e,(v-v[0])@f))
    uv-=uv.min(axis=0)
    return uv,n

def prepare_atlas(parts):
    # Each planar face gets metric UVs: 1 u on surface = 1 texture pixel.
    atlas=Image.new('RGB',(256,256),tuple(PALETTE['base']));draw=ImageDraw.Draw(atlas)
    x=y=1;row=0;meta=[]
    for part in parts:
        uv_faces=[]
        for fi,inds in enumerate(part['faces']):
            verts=[part['vertices'][i] for i in inds];uv,n=face_uv(verts)
            w,h=np.ceil(uv.max(axis=0)).astype(int)+2
            if x+w>=255: x=1;y+=row+1;row=0
            if y+h>=255: raise ValueError('texture atlas overflow')
            u=uv+np.array([x+.5,y+.5]);uv_faces.append(rounded(u))
            if n[2]<-.5:
                # Paint in physical face coordinates, not arbitrary atlas corners.
                # Two pectoral-boundary clusters + one elbow/knee marker only.
                vv=np.array(verts,float)
                edge=vv[1]-vv[0];edge/=np.linalg.norm(edge)
                ortho=np.cross(n,edge)
                v0uv=uv[0]
                center_x=float(np.array(part['vertices'])[:,0].mean())
                ymin=float(np.array(part['vertices'])[:,1].min())
                levels=sorted(set(round(v[1],6) for v in part['vertices']))
                chest_y=levels[3] if part['role']=='torso' else 0
                for iy in range(h-1):
                    for ix in range(w-1):
                        q=np.array([ix,iy],float)-v0uv
                        world=vv[0]+q[0]*edge+q[1]*ortho
                        paint=False
                        if part['role']=='torso':
                            paint=(chest_y-.9<=world[1]<chest_y+.1 and .7<=abs(world[0])<2.3)
                        elif part['role'] in ('upper_arm','thigh'):
                            paint=(ymin<=world[1]<ymin+.85 and abs(world[0]-center_x)<.7)
                        if paint: draw.point((x+ix,y+iy),fill=tuple(PALETTE['shadow']))
            meta.append(dict(part=part['name'],face=fi,rect=[x,y,w,h]))
            x+=w+1;row=max(row,h)
        part['uv']=uv_faces
    return atlas,meta

def bbmodel(cid,parts,atlas,textured):
    im=atlas if textured else Image.new('RGB',atlas.size,tuple(PALETTE['base']))
    b=io.BytesIO();im.save(b,format='PNG')
    elements=[]
    for part in parts:
        v={f'v{i}':p for i,p in enumerate(part['vertices'])};faces={}
        for j,inds in enumerate(part['faces']):
            faces[f'f{j}']={'vertices':[f'v{i}' for i in inds],
                'uv':{f'v{k}':uv for k,uv in zip(inds,part['uv'][j])},'texture':0}
        elements.append(dict(name=part['name'],uuid=uid(cid+'/'+part['name']),type='mesh',
             origin=[0,0,0],rotation=[0,0,0],vertices=v,faces=faces,color=3,visibility=True,export=True))
    rid=uid(cid+'/root')
    return dict(meta=dict(format_version='5.0',model_format='free',box_uv=False),name=f'LRP-01-01-{cid}-{VERSION}-'+('texture' if textured else 'plain'),
        model_identifier=f'proposal.{cid.lower()}',resolution={'width':256,'height':256},
        elements=elements,groups=[dict(name='PROPOSAL_UNVERIFIED_BB',uuid=rid,origin=[0,0,0])],
        outliner=[dict(uuid=rid,children=[e['uuid'] for e in elements])],
        textures=[dict(path=f'../textures/{cid}-'+('texture' if textured else 'plain')+'.png',name='16px_per_m',uuid=uid(cid+'/texture'),id='0',mode='bitmap',visible=True,
                       width=256,height=256,uv_width=256,uv_height=256,source='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode())],
        liferp_status='PROPOSAL / Blockbench未確認 / not a Minecraft capture',liferp_unit='16 u = 1 m',liferp_geometry_sha256=digest([{'name':p['name'],'vertices':p['vertices'],'faces':p['faces']} for p in parts]))

def candidate_data():
    table={};out=[]
    for cid,title,group,delta,note in SPECS:
        p=copy.deepcopy(BASE_PARAMS)
        if cid=='X1':
            p=copy.deepcopy(table['E2']['parameters_u'])
            for k,v in table['V2']['parameters_u'].items(): p[k]+=v-BASE_PARAMS[k]
        elif cid=='X2':
            p=copy.deepcopy(table['E1']['parameters_u'])
            for k,v in table['V3']['parameters_u'].items(): p[k]+=v-BASE_PARAMS[k]
        else: p.update(delta)
        delta={k:round(v-BASE_PARAMS[k],8) for k,v in p.items() if abs(v-BASE_PARAMS[k])>1e-8}
        hand_tip=p['wrist_y']-p['hand_height'];arm_len=p['shoulder_y']-hand_tip
        metrics={'height':p['height'],'eye_height':p['height']-2.2,'sole_y':0.,
            'head_width':p['head_width'],'head_depth':p['head_depth'],
            'shoulder_center_span':p['shoulder_span'],'shoulder_outer_width':p['shoulder_span']+p['upper_arm_width'],
            'shoulder_joint_plane_outer_width':p['shoulder_span']+p['upper_arm_width']*.92,
            'chest_width':p['chest_width'],'chest_depth':p['chest_depth'],
            'pelvis_width':p['pelvis_width'],'pelvis_depth':p['pelvis_depth'],
            'waist_width':p['waist_width'],'waist_depth':p['waist_depth'],
            'hip_y':p['hip_y'],'knee_y':p['knee_y'],'ankle_y':p['ankle_y'],
            'upper_arm_length':p['shoulder_y']-p['elbow_y'],
            'forearm_length':p['elbow_y']-p['wrist_y'],'arm_to_fingertip':arm_len,
            'standing_hand_tip_y':hand_tip,'geometric_overhead_tip_y':p['shoulder_y']+arm_len,
            'seated_lower_leg_to_sole':p['knee_y'],'thigh_center_length':p['hip_y']-p['knee_y'],
            'upper_arm_width':p['upper_arm_width'],'thigh_width':p['thigh_width']}
        anchors={'floor':[0,0,0],'eye':[0,p['height']-2.2,-p['head_depth']/2],
             'hip_L':[-p['hip_span']/2,p['hip_y'],0],'hip_R':[p['hip_span']/2,p['hip_y'],0],
             'knee_L':[-p['hip_span']/2,p['knee_y'],0],'knee_R':[p['hip_span']/2,p['knee_y'],0],
             'shoulder_L':[-p['shoulder_span']/2,p['shoulder_y'],0],
             'shoulder_R':[p['shoulder_span']/2,p['shoulder_y'],0],
             'elbow_L':[-p['shoulder_span']/2,p['elbow_y'],0],
             'elbow_R':[p['shoulder_span']/2,p['elbow_y'],0],
             'wrist_L':[-p['shoulder_span']/2,p['wrist_y'],0],
             'wrist_R':[p['shoulder_span']/2,p['wrist_y'],0],
             'sole_L':[-p['hip_span']/2,0,-.7],'sole_R':[p['hip_span']/2,0,-.7]}
        c=dict(id=cid,body_definition_id=f'LRP-01-01-{cid}-{VERSION}',title=title,group=group,
              status='比較提案・未採用・Blockbench未確認',person_id=None,version=VERSION,
              note=note,parameters_u=p,delta_from_N0_u=delta,
              metrics_u=metrics,metrics_m={k:round(v/16,8) for k,v in metrics.items()},
              anchors_u=anchors,leg_to_height_ratio=p['hip_y']/p['height'],
              sources={'parameters':'new numerical proposal','adopted_person_reference':None},
              limitations=['目線・関節位置は寸法比較の目印。共通可動域は未決。','筋肉・脂肪の量は外形の比較ラベル。生理計測や体脂肪率ではない。'])
        table[cid]=c;out.append(c)
    return out

def model_vertices(parts): return np.concatenate([np.array(p['vertices'],float) for p in parts])

def basis(camera):
    e=np.array(camera['eye'],float);t=np.array(camera['target'],float)
    forward=(t-e);forward/=np.linalg.norm(forward)
    right=np.cross(forward,np.array(camera['up'],float));right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    return e,right,up,forward

def project(v,camera):
    e,right,up,fwd=basis(camera);q=np.array(v,float)-e
    cx=q@right;cy=q@up;cz=q@fwd;w,h=camera['resolution']
    if camera['projection']=='orthographic':
        scale=h/camera['vertical_span_u'];sx=w/2+cx*scale;sy=h/2-cy*scale
    else:
        scale=h/(2*math.tan(math.radians(camera['vertical_fov_deg'])/2))
        sx=w/2+cx*scale/cz;sy=h/2-cy*scale/cz
    return np.column_stack((sx,sy,cz))

def raster_triangle(rgb,zbuf,screen,uv,texture,shade,persp):
    H,W=zbuf.shape
    xmin=max(0,int(np.floor(screen[:,0].min())));xmax=min(W-1,int(np.ceil(screen[:,0].max())))
    ymin=max(0,int(np.floor(screen[:,1].min())));ymax=min(H-1,int(np.ceil(screen[:,1].max())))
    if xmin>xmax or ymin>ymax:return
    a,b,c=screen;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-9:return
    xx,yy=np.meshgrid(np.arange(xmin,xmax+1)+.5,np.arange(ymin,ymax+1)+.5)
    wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
    wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;wc=1-wa-wb
    inside=(wa>=-1e-6)&(wb>=-1e-6)&(wc>=-1e-6)
    if persp:
        inv=wa/a[2]+wb/b[2]+wc/c[2];zz=1/np.maximum(inv,1e-12)
        uu=(wa*uv[0,0]/a[2]+wb*uv[1,0]/b[2]+wc*uv[2,0]/c[2])*zz
        vv=(wa*uv[0,1]/a[2]+wb*uv[1,1]/b[2]+wc*uv[2,1]/c[2])*zz
    else:
        zz=wa*a[2]+wb*b[2]+wc*c[2]
        uu=wa*uv[0,0]+wb*uv[1,0]+wc*uv[2,0];vv=wa*uv[0,1]+wb*uv[1,1]+wc*uv[2,1]
    sub=zbuf[ymin:ymax+1,xmin:xmax+1];mask=inside&(zz<sub)&(zz>0)
    if not mask.any():return
    th,tw=texture.shape[:2];ui=np.clip(np.floor(uu).astype(int),0,tw-1);vi=np.clip(np.floor(vv).astype(int),0,th-1)
    col=np.clip(texture[vi,ui]*shade,0,255).astype(np.uint8)
    rgb[ymin:ymax+1,xmin:xmax+1][mask]=col[mask];sub[mask]=zz[mask]

def render(parts,atlas,camera,textured=False,annotations=False,markers=None):
    w,h=camera['resolution'];rgb=np.zeros((h,w,3),dtype=np.uint8);rgb[:]=[240,242,237]
    zbuf=np.full((h,w),np.inf);tex=np.array(atlas if textured else Image.new('RGB',atlas.size,tuple(PALETTE['base'])),float)
    light=np.array([-0.4,.82,-.42]);light/=np.linalg.norm(light)
    eye=np.array(camera['eye'],float)
    for part in parts:
        verts=np.array(part['vertices'],float);screen=project(verts,camera)
        for fi,ind in enumerate(part['faces']):
            vv=verts[ind];n=np.cross(vv[1]-vv[0],vv[2]-vv[0]);ln=np.linalg.norm(n)
            if ln<1e-9:continue
            n/=ln
            # Mesh ring ordering gives inward side normals; use geometric centre correction.
            centre=verts.mean(axis=0)
            if np.dot(n,vv.mean(axis=0)-centre)<0:n=-n
            if np.dot(n,eye-vv.mean(axis=0))<=0:continue
            shade=.68+.32*max(0,np.dot(n,light))
            uv=np.array(part.get('uv',[[]]*len(part['faces']))[fi],float)
            if len(uv)!=len(ind):uv=np.zeros((len(ind),2))
            face_tex=tex
            if part.get('role')=='fixture':
                col=part.get('color',[180,155,114]);face_tex=np.tile(np.array(col,float),(2,2,1));uv=np.zeros((len(ind),2))
            for j in range(1,len(ind)-1):
                sel=[0,j,j+1];raster_triangle(rgb,zbuf,screen[ind][sel],uv[sel],face_tex,shade,camera['projection']=='perspective')
    im=Image.fromarray(rgb)
    d=ImageDraw.Draw(im)
    # 1 m floor witness, no perspective-independent fake scale.
    if annotations:
        try:f=ImageFont.truetype(FONT,20)
        except:f=ImageFont.load_default()
        if camera['projection']=='orthographic' and camera!=CAMERAS['top']:
            floor=project([[-7.2,0,0],[7.2,0,0]],camera)
            d.line(tuple(map(tuple,floor[:,:2])),fill=(155,168,160),width=2)
    if markers:
        for name,p in markers.items():
            q=project([p],camera)[0]
            if 0<q[0]<w and 0<q[1]<h:
                d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),fill=(216,121,55),outline=(255,255,255),width=1)
    return im

def build_all(render_images=False,ids=None,quick=False):
    candidates=candidate_data();checks=[]
    for c in candidates:
        cid=c['id'];parts=body(c['parameters_u']);atlas,uvmeta=prepare_atlas(parts)
        geom=[dict(name=p['name'],vertices=p['vertices'],faces=p['faces']) for p in parts]
        c['geometry_sha256']=digest(geom);c['part_count']=len(parts);c['face_count']=sum(len(p['faces']) for p in parts)
        c['files']={k:f'figures/{cid}-{k}-plain.png' for k in CAMERAS}
        c['files'].update(model_plain=f'models/{cid}-plain.bbmodel',model_textured=f'models/{cid}-texture.bbmodel',geometry=f'models/{cid}.json',texture=f'textures/{cid}-texture.png')
        write_json(ROOT/f'models/{cid}.json',dict(candidate_id=cid,version=VERSION,status='Blockbench未確認',parameters_u=c['parameters_u'],anchors_u=c['anchors_u'],parts=parts,texture='16px/m',geometry_sha256=c['geometry_sha256']))
        for mode in ('plain','texture'):
            write_json(ROOT/f'models/{cid}-{mode}.bbmodel',bbmodel(cid,parts,atlas,mode=='texture'))
            (atlas if mode=='texture' else Image.new('RGB',(256,256),tuple(PALETTE['base']))).save(ROOT/f'textures/{cid}-{mode}.png')
        vv=model_vertices(parts)
        checks.append(dict(id=cid,geometry_sha256=c['geometry_sha256'],min_y=float(vv[:,1].min()),max_y=float(vv[:,1].max()),declared_height_u=c['parameters_u']['height'],plain_texture_geometry_identical=True,
            pixel_density='metric planar UV: 1 texel/u',uv_max=float(max(np.max(np.array(u)) for p in parts for u in p['uv'])),
            part_count=len(parts),face_count=c['face_count'],blockbench_opened=False))
        if render_images and (ids is None or cid in ids):
            views=['front','oblique'] if quick else list(CAMERAS)
            for view in views:
                cam=CAMERAS[view]
                scene_parts=parts
                if view.startswith('play'):
                    ref=box('reference_1m_cube',[-30,0,-8],[-14,16,8]);ref['color']=[183,190,177]
                    scene_parts=parts+[ref]
                for textured in [False,True] if view in ['front','side','back','oblique','play4'] else [False]:
                    im=render(scene_parts,atlas,cam,textured,True)
                    if view.startswith('play'):
                        d=ImageDraw.Draw(im);f=ImageFont.truetype(FONT,18)
                        q=project([[-22,17,0]],cam)[0]
                        d.text((q[0]-44,q[1]-22),'1 m / 16 u',font=f,fill=(66,83,74))
                    im.save(ROOT/f"figures/{cid}-{view}-{'texture' if textured else 'plain'}.png")
            print('rendered',cid,flush=True)
    write_json(ROOT/'candidates.json',dict(schema='liferp-person-01-01-v1',version=VERSION,status='comparison_proposals_not_adopted',unit='16 u = 1 m',pixel_density_px_per_m=16,all_candidates=candidates))
    write_json(ROOT/'cameras.json',dict(cameras=CAMERAS,light_direction=[-.4,.82,-.42],background_rgb=[240,242,237],material_palette=PALETTE,reference_cube_play_views={'from_u':[-30,0,-8],'to_u':[-14,16,8],'size_m':[1,1,1]},pose='parallel stance; arms down; no assigned joint range',view_note='4m/8m perspective images retain full 1280x720 viewport. Orthographic views share 34u vertical span including top.'))
    write_json(ROOT/'geometry-checks.json',dict(checks=checks,all_numeric_heights_match=all(abs(x['max_y']-x['declared_height_u'])<1e-6 and x['min_y']==0 for x in checks),blockbench_verified=False,game_verified=False))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--render',action='store_true');a.add_argument('--ids');a.add_argument('--quick',action='store_true');args=a.parse_args()
    build_all(args.render,args.ids.split(',') if args.ids else None,args.quick)
