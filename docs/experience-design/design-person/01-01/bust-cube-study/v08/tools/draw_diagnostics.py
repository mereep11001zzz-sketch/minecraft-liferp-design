#!/usr/bin/env python3
"""Exact v08 technical sections of saved BBModel solids.

The drawings are X-ray proofs, not appearance renders. Source photos and model
geometry are never edited. Every polygon is intersected from the twelve saved
cube edges. P is the section/edge intersection, not an invented cube vertex.
"""
from pathlib import Path
import hashlib, importlib.util, itertools, json, math
import numpy as np
from scipy.spatial import ConvexHull
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
OUT=HERE/'figures/diagnostics'
spec=importlib.util.spec_from_file_location('v06_saved_geometry',HERE.parent/'v06/tools/verify_saved.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
INK='#263944';MUTED='#506873';TEAL='#086f7c';RED='#c04135';PURPLE='#904b99';NORTH='#b3630d'
STYLE={'chest':('#cce4ed','#337c94'),'abdomen':('#e0e6e9','#788b96'),
       'breast_R':('#eacb95','#a16a24'),'breast_L':('#f1dcb8','#b3813e')}
X_COMMON=1.5546936409448706
RECORDS=[]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def font(size,bold=False):return ImageFont.truetype(BOLD if bold else REG,size)
def txt(d,xy,value,size=25,color=INK,bold=False,anchor=None):
    d.text(xy,str(value),fill=color,font=font(size,bold),anchor=anchor)
def wrap(d,xy,value,width,size=24,color=INK,bold=False,leading=None):
    x,y=xy;line='';leading=leading or int(size*1.45)
    for c in str(value)+'\n':
        if c=='\n':txt(d,(x,y),line,size,color,bold);line='';y+=leading
        elif d.textlength(line+c,font=font(size,bold))>width:
            txt(d,(x,y),line,size,color,bold);line=c;y+=leading
        else:line+=c
    return y
def load(path):return {e['name']:e for e in json.loads(Path(path).read_text())['elements']}
def world(e,local):
    g=G.geometry(e)
    return g['origin']+(np.asarray(local)-g['origin'])@g['r'].T
def vertices(e):return G.geometry(e)['vertices']
def face(e,name):
    lo,hi=np.array(e['from']),np.array(e['to'])
    if name in ['north','south']:
        z=lo[2] if name=='north' else hi[2]
        pp=[[lo[0],lo[1],z],[hi[0],lo[1],z],[hi[0],hi[1],z],[lo[0],hi[1],z]]
    elif name in ['up','down']:
        y=hi[1] if name=='up' else lo[1]
        pp=[[lo[0],y,lo[2]],[hi[0],y,lo[2]],[hi[0],y,hi[2]],[lo[0],y,hi[2]]]
    else:
        x=hi[0] if name=='east' else lo[0]
        pp=[[x,lo[1],lo[2]],[x,hi[1],lo[2]],[x,hi[1],hi[2]],[x,lo[1],hi[2]]]
    return world(e,pp)
def up_south_edge(e):
    lo,hi=np.array(e['from']),np.array(e['to'])
    pp=world(e,[[lo[0],hi[1],hi[2]],[hi[0],hi[1],hi[2]]])
    return pp if e['name']=='breast_R' else pp[::-1]
def section(e,axis,coordinate):
    vv=vertices(e);pp=[]
    for i,p in enumerate(vv):
        if abs(p[axis]-coordinate)<1e-9:pp.append(np.delete(p,axis))
        for j in range(i+1,8):
            if i^j not in [1,2,4]:continue
            q=vv[j];a,b=p[axis]-coordinate,q[axis]-coordinate
            if a*b<0:pp.append(np.delete(p+(q-p)*(-a)/(b-a),axis))
    if not pp:return np.empty((0,2))
    pp=np.unique(np.round(pp,12),axis=0)
    if len(pp)<3 or np.linalg.matrix_rank(pp-pp.mean(0),tol=1e-10)<2:return pp
    return pp[ConvexHull(pp).vertices]
def face_section(e,name,axis,coordinate):
    pp=face(e,name);cuts=[]
    for p,q in zip(pp,np.roll(pp,-1,axis=0)):
        if abs(p[axis]-coordinate)<1e-9:cuts.append(np.delete(p,axis))
        a,b=p[axis]-coordinate,q[axis]-coordinate
        if a*b<0:cuts.append(np.delete(p+(q-p)*(-a)/(b-a),axis))
    return np.unique(np.round(cuts,12),axis=0) if cuts else np.empty((0,2))
def point_on_edge(e,axis,coordinate):
    a,b=up_south_edge(e)
    if abs(b[axis]-a[axis])<1e-12:return None
    t=(coordinate-a[axis])/(b[axis]-a[axis])
    return a+t*(b-a) if -1e-9<=t<=1+1e-9 else None
def fill_poly(im,points,fill,outline,alpha=180,width=3):
    if len(points)<2:return
    if len(points)==2:ImageDraw.Draw(im).line(points,fill=outline,width=width);return
    layer=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(layer)
    rgb=tuple(int(fill.lstrip('#')[i:i+2],16) for i in (0,2,4))
    d.polygon(points,fill=rgb+(alpha,));im.alpha_composite(layer)
    ImageDraw.Draw(im).line(points+[points[0]],fill=outline,width=width,joint='curve')
def dashed(d,a,b,color,width=2,dash=10):
    a,b=np.array(a,float),np.array(b,float);length=np.linalg.norm(b-a)
    if length<1e-8:return
    u=(b-a)/length
    for q in np.arange(0,length,dash*2):d.line([tuple(a+u*q),tuple(a+u*min(q+dash,length))],fill=color,width=width)
def arrow(d,a,b,color,width=4):
    a,b=np.array(a,float),np.array(b,float);v=b-a
    if np.linalg.norm(v)<1e-8:return
    v/=np.linalg.norm(v);u=np.array([-v[1],v[0]])
    d.line([tuple(a),tuple(b)],fill=color,width=width)
    d.polygon([tuple(b),tuple(b-v*15+u*7),tuple(b-v*15-u*7)],fill=color)
def save(im,path,record):
    path.parent.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(path,optimize=True)
    RECORDS.append({**record,'figure':str(path.relative_to(HERE)),'image_sha256':sha(path)})
    return path
def legend(d,y=742):
    txt(d,(30,y),'青：胸郭　灰：胴　黄：立方体（埋没部も表示）',23,MUTED)
    txt(d,(30,y+34),'紫：south面（付け根）　橙：north面（先端）',23,MUTED)

def section_figure(case,axis,coordinate,suffix,title=None):
    path=REPO/case['path'];es=load(path);im=Image.new('RGBA',(1000,820),'white');d=ImageDraw.Draw(im)
    label=case.get('label_ja',case['id'])
    txt(d,(28,14),title or label,30,TEAL,True)
    plane=f'側面断面 X={coordinate:.6f}u' if axis==0 else f'水平断面 Y={coordinate:.2f}u'
    txt(d,(28,58),plane+' / 保存した箱の正確な切断',23,MUTED)
    if axis==0:
        xy=lambda y,z:(212+(2.2-z)*76,116+(22.4-y)*76)
        for y in range(15,23):
            a,b=xy(y,2.2),xy(y,-4.2);d.line([a,b],fill='#e6ecee',width=1);txt(d,(175,a[1]-12),y,21,MUTED,anchor='ra')
        for z in range(-4,3):
            a,b=xy(15,z),xy(22.4,z);d.line([a,b],fill='#e6ecee',width=1);txt(d,(b[0],89),z,20,MUTED,anchor='ma')
        txt(d,(35,106),'Y',23,MUTED,True);txt(d,(745,606),'右が前 (-Z)',23,MUTED)
    else:
        xy=lambda x,z:(500+x*94,112+(z+4.2)*94)
        for x in range(-4,5):
            a,b=xy(x,-4.2),xy(x,2);d.line([a,b],fill='#e6ecee',width=1);txt(d,(a[0],85),x,21,MUTED,anchor='ma')
        for z in range(-4,3):
            a,b=xy(-4.2,z),xy(4.2,z);d.line([a,b],fill='#e6ecee',width=1);txt(d,(88,a[1]-12),z,21,MUTED,anchor='ra')
        txt(d,(900,88),'X',21,MUTED,True);txt(d,(765,58),'上が前 (-Z)',22,MUTED)
    polygons={};fsegments={}
    for name in ['abdomen','chest','breast_L','breast_R']:
        poly=section(es[name],axis,coordinate);polygons[name]=poly.tolist()
        fill_poly(im,[xy(*p) for p in poly],*STYLE[name])
    d=ImageDraw.Draw(im)
    for name in ['chest','abdomen']:
        pp=polygons[name]
        if len(pp)>=3:
            points=[xy(*p) for p in pp];d.line(points+[points[0]],fill=STYLE[name][1],width=4)
    for name in ['breast_L','breast_R']:
        for fn,color in [('south',PURPLE),('north',NORTH)]:
            seg=face_section(es[name],fn,axis,coordinate);fsegments[name+'_'+fn]=seg.tolist()
            if len(seg)>=2:
                points=[xy(*p) for p in seg];d.line(points,fill=color,width=6)
    record={'id':case['id'],'source_path':case['path'],'source_sha256':sha(path),'axis':'XYZ'[axis],
            'coordinate_u':coordinate,'polygons_u':polygons,'face_section_segments_u':fsegments,'xray_not_appearance':True}
    if axis==0:
        p=point_on_edge(es['breast_R'],axis,coordinate);record['marked_P_u']=None if p is None else p.tolist()
        if p is not None:
            q=xy(*p[[1,2]]);d.ellipse([q[0]-13,q[1]-13,q[0]+13,q[1]+13],fill='white',outline=RED,width=4)
            d.line([q,(735,155)],fill=RED,width=2);txt(d,(745,130),'P：白丸の箇所',24,RED,True)
            wrap(d,(745,165),'up / south 辺と\nこの断面の交点',230,22,RED)
            clearance=float(p[2]-es['chest']['from'][2])
            txt(d,(745,253),'胸郭前面との差',21,MUTED)
            txt(d,(745,287),f'{clearance:+.6f}u',24,RED if clearance<0 else TEAL,True)
            wrap(d,(745,330),'正：胸郭内側\n負：前への突出',235,21,MUTED)
            edge=up_south_edge(es['breast_R']);front_margin=float(edge[:,2].min()-es['chest']['from'][2])
            body=G.geometry(es['chest']);cg=G.geometry(es['breast_R'])
            band=G.clipped_vertices(cg,G.band_constraints(body['lo'][1],body['hi'][1]))
            back_margin=float(body['hi'][2]-band[:,2].max()) if len(band) else None
            txt(d,(745,422),'辺全体の前余裕',21,MUTED)
            txt(d,(745,454),f'{front_margin:+.6f}u',24,RED if front_margin<0 else TEAL,True)
            txt(d,(745,503),'背面余裕（胸郭帯）',20,MUTED)
            txt(d,(745,535),'対象なし' if back_margin is None else f'{back_margin:+.6f}u',24,
                RED if back_margin is not None and back_margin<0 else TEAL,True)
            record['whole_up_south_front_margin_u']=front_margin
            record['back_margin_in_chest_y_band_u']=back_margin
        else:wrap(d,(744,160),'このX断面は\n上側の辺と\n交差しない',230,23,MUTED)
    elif coordinate>18.2:
        for name in ['breast_R','breast_L']:
            g=G.geometry(es[name]);c=g['center'];v=-g['r'][:,2];a=np.array([c[0],c[2]]);v=v[[0,2]];v/=np.linalg.norm(v)
            arrow(d,xy(*a),xy(*(a+v*.7)),'#82551e',3)
        txt(d,(28,700),'矢印：north面法線の水平成分。中央の奥に胸郭が残るか確認。',23,MUTED)
    else:
        has_bust=any(len(polygons[n])>=3 for n in ['breast_R','breast_L'])
        note='胸郭はこの高さにない。黄は胸郭下へ出た先端側の部分。' if has_bust else 'この高さにバストの断面なし。胴だけを表示（空隙0の証明ではない）。'
        wrap(d,(28,695),note,945,23,RED if has_bust else TEAL)
    legend(d)
    return save(im,OUT/f'{case["id"]}__{suffix}.png',record)

def lower_detail(case):
    path=REPO/case['path'];es=load(path);im=Image.new('RGBA',(1000,820),'white');d=ImageDraw.Draw(im)
    txt(d,(28,14),case.get('label_ja',case['id']),30,TEAL,True)
    txt(d,(28,57),'下側の拡大 / 水平断面 Y=18.10u、+X側',25,MUTED)
    xy=lambda x,z:(200+(x-2.15)*300,114+(z+.55)*300)
    for x in np.arange(2.2,3.51,.2):
        a,b=xy(x,-.55),xy(x,1.3);d.line([a,b],fill='#e6ecee',width=1);txt(d,(a[0],84),f'{x:.1f}',20,MUTED,anchor='ma')
    for z in np.arange(-.5,1.31,.25):
        a,b=xy(2.15,z),xy(3.5,z);d.line([a,b],fill='#e6ecee',width=1);txt(d,(176,a[1]-12),f'{z:.2f}',20,MUTED,anchor='ra')
    polys={}
    for name in ['abdomen','breast_R']:
        poly=section(es[name],1,18.10);polys[name]=poly.tolist()
        # Clip only to the displayed viewport, never alter the source geometry.
        pp=[np.array(p) for p in poly]
        for axis,value,above in [(0,2.15,True),(0,3.5,False),(1,-.55,True),(1,1.3,False)]:
            if pp:pp=G.clip(pp,axis,value,above)
        fill_poly(im,[xy(*p) for p in pp],*STYLE[name])
    d=ImageDraw.Draw(im)
    pp=np.asarray(polys['breast_R'])
    record={'id':case['id'],'source_path':case['path'],'source_sha256':sha(path),'axis':'Y','coordinate_u':18.1,
            'polygons_u':polys,'viewport_xz_u':[[2.15,-.55],[3.5,1.3]],'xray_not_appearance':True}
    if len(pp)>=3:
        edge=es['abdomen']['to'][0];cg=G.geometry(es['breast_R'])
        zlo,zhi=max(-1.,float(pp[:,1].min())),min(1.,float(pp[:,1].max()))
        samples=[]
        for zprobe in np.linspace(zlo,zhi,201)[1:-1]:
            hit=G.ray_interval(cg,0,[18.1,zprobe])
            if hit and hit[1]-hit[0]>.001:samples.append((hit[0]-edge,float(zprobe),hit))
        pick=max(samples,key=lambda x:x[0]) if samples else None
        if pick and pick[0]>1e-8:
            gap,z,interval=pick;a,b=xy(edge,z),xy(interval[0],z)
            d.line([a,b],fill=RED,width=6)
            for q in [a,b]:d.ellipse([q[0]-5,q[1]-5,q[0]+5,q[1]+5],fill='white',outline=RED,width=3)
            txt(d,(640,225),'この高さの離隔',23,RED,True);txt(d,(640,263),f'{gap:.6f}u',27,RED,True)
            wrap(d,(640,320),'赤線は胴側面から\n先端側の断面まで。\n付け根面の位置とは\n別に記録する。',325,23,MUTED)
            record['illustrated_air_interval']={'y_u':18.1,'z_u':z,'x_interval_u':[float(edge),float(interval[0])],'air_gap_u':gap}
        else:
            wrap(d,(640,225),'このY断面の\n胴側面方向では\n正の離隔なし。\n他の高さは別検査。',325,23,TEAL,True)
        wrap(d,(35,692),'胸郭下に先端側の張り出しがある。「下側の全空間がゼロ」とは判定しない。',930,23,RED,True)
    else:
        wrap(d,(640,225),'このY断面に\nバストはない。\n判定は対象なし。',320,25,TEAL,True)
        wrap(d,(35,692),'この高さでは胴のみ。モデル全域の接続は、付け根面と別の断面で確認する。',930,23,MUTED)
    legend(d)
    return save(im,OUT/f'{case["id"]}__lower-detail.png',record)

def root_failure_detail(case):
    """Show a genuine interior air interval near the worst anterior corner."""
    path=REPO/case['path'];es=load(path);cg=G.geometry(es['breast_R']);ch=G.geometry(es['chest'])
    root=G.root_gap(cg,ch,2,ch['lo'][2],-1)
    if root['maximum_air_gap_u']<=1e-8:return
    worst=max(root['evaluations'],key=lambda p:p['air_gap_u'])
    bx,by=worst['projection_coordinates_u'];cx=float(cg['center'][0])
    x=float(bx+math.copysign(min(.025,abs(bx-cx)*.05),cx-bx))
    poly=section(es['breast_R'],0,x)
    if len(poly)<3:return
    ymin=max(ch['lo'][1],float(poly[:,0].min()));ymax=min(ch['hi'][1],float(poly[:,0].max()))
    probes=[]
    for y in np.linspace(ymin,ymax,301)[1:-1]:
        hit=G.ray_interval(cg,2,[x,y])
        if hit and hit[1]-hit[0]>.001 and hit[0]<ch['lo'][2]:
            probes.append((ch['lo'][2]-hit[1],float(y),hit))
    if not probes:return
    gap,y,interval=max(probes,key=lambda p:p[0])
    if gap<=1e-8:return
    # Adaptive equal-scale window encloses the complete cube cross-section.
    zlow=min(float(poly[:,1].min())-.18,ch['lo'][2]-.3);zhigh=max(float(poly[:,1].max())+.18,ch['lo'][2]+.4)
    lowy=max(17.5,float(poly[:,0].min())-.25);highy=min(22.1,float(poly[:,0].max())+.25)
    highy=max(highy,lowy+1.8);zhigh=max(zhigh,zlow+1.8)
    scale=min(530/(highy-lowy),500/(zhigh-zlow))
    xy=lambda yy,zz:(145+(zhigh-zz)*scale,132+(highy-yy)*scale)
    im=Image.new('RGBA',(1000,820),'white');d=ImageDraw.Draw(im)
    txt(d,(28,14),case.get('label_ja',case['id']),29,TEAL,True)
    txt(d,(28,58),f'付け根の空き / X={x:.6f}u（最大箇所から箱中心側へ0.025u）',23,MUTED)
    for yy in np.arange(math.ceil(lowy*2)/2,highy+.01,.5):
        a,b=xy(yy,zhigh),xy(yy,zlow);d.line([a,b],fill='#e6ecee',width=1);txt(d,(125,a[1]-12),f'{yy:.1f}',20,MUTED,anchor='ra')
    for zz in np.arange(math.ceil(zlow*2)/2,zhigh+.01,.5):
        a,b=xy(lowy,zz),xy(highy,zz);d.line([a,b],fill='#e6ecee',width=1);txt(d,(b[0],102),f'{zz:.1f}',20,MUTED,anchor='ma')
    pp=[np.array(p) for p in section(es['chest'],0,x)]
    for axis,value,above in [(0,lowy,True),(0,highy,False),(1,zlow,True),(1,zhigh,False)]:
        if pp:pp=G.clip(pp,axis,value,above)
    fill_poly(im,[xy(*p) for p in pp],*STYLE['chest'])
    fill_poly(im,[xy(*p) for p in poly],*STYLE['breast_R'])
    d=ImageDraw.Draw(im);a,b=xy(y,interval[1]),xy(y,ch['lo'][2]);d.line([a,b],fill=RED,width=7)
    for p in [a,b]:d.ellipse([p[0]-5,p[1]-5,p[0]+5,p[1]+5],fill='white',outline=RED,width=3)
    txt(d,(680,160),'境界の内側でも空き',25,RED,True)
    txt(d,(680,202),f'{gap:.6f}u',28,RED,True)
    txt(d,(680,260),f'Y={y:.6f}u',22,MUTED)
    txt(d,(680,310),'全域の最大値',23,MUTED)
    txt(d,(680,348),f'{root["maximum_air_gap_u"]:.6f}u',27,RED,True)
    wrap(d,(680,409),'全域最大は正確な\n凸領域検査。赤線は\n内側断面に実在する\n空気区間の1例。',285,23,MUTED)
    wrap(d,(30,695),'胸郭前面との空気区間。入力値を変えず、不合格図として保存する。',930,23,RED,True)
    legend(d)
    return save(im,OUT/f'{case["id"]}__root-gap-detail.png',{'id':case['id'],'source_path':case['path'],'source_sha256':sha(path),
        'axis':'X','coordinate_u':x,'polygons_u':{'breast_R':poly.tolist()},'whole_anterior_root_check':root,
        'illustrated_air_interval':{'y_u':y,'z_interval_u':[float(interval[1]),float(ch['lo'][2])],'air_gap_u':float(gap)},
        'maximum_is_exact_in_whole_domain':True,'interior_interval_is_measured_example_not_exact_maximum':True,
        'viewport_yz_u':[[lowy,zlow],[highy,zhigh]],'xray_not_appearance':True})

def limit_projection(case):
    path=REPO/case['path'];es=load(path);ch=G.geometry(es['chest']);cg=G.geometry(es['breast_R'])
    edge=up_south_edge(es['breast_R']);front=float(edge[:,2].min()-ch['lo'][2])
    band=G.clipped_vertices(cg,G.band_constraints(ch['lo'][1],ch['hi'][1]))
    if not len(band):return
    rear=band[int(np.argmax(band[:,2]))];back=float(ch['hi'][2]-rear[2])
    if front>=-1e-8 and back>=-1e-8:return
    im=Image.new('RGBA',(1200,900),'white');d=ImageDraw.Draw(im)
    txt(d,(28,14),case.get('label_ja',case['id']),31,TEAL,True)
    txt(d,(28,60),'真上の投影 / 全頂点を投影した診断図。水平断面ではない。',24,MUTED)
    xy=lambda x,z:(460+x*95,126+(z+3.1)*95)
    for x in range(-4,5):
        a,b=xy(x,-3.1),xy(x,2);d.line([a,b],fill='#e6ecee',width=1);txt(d,(a[0],97),x,20,MUTED,anchor='ma')
    for z in range(-3,3):
        a,b=xy(-4.2,z),xy(4.2,z);d.line([a,b],fill='#e6ecee',width=1);txt(d,(48,a[1]-12),z,20,MUTED,anchor='ra')
    chestpoly=[[ch['lo'][0],ch['lo'][2]],[ch['hi'][0],ch['lo'][2]],[ch['hi'][0],ch['hi'][2]],[ch['lo'][0],ch['hi'][2]]]
    fill_poly(im,[xy(*p) for p in chestpoly],*STYLE['chest'])
    for name in ['breast_L','breast_R']:
        pp=vertices(es[name])[:,[0,2]];poly=pp[ConvexHull(pp).vertices]
        fill_poly(im,[xy(*p) for p in poly],*STYLE[name],alpha=125)
    d=ImageDraw.Draw(im);pp=[xy(*p) for p in chestpoly];d.line(pp+[pp[0]],fill=STYLE['chest'][1],width=4)
    for name in ['breast_L','breast_R']:
        ee=up_south_edge(es[name]);p=[xy(*x[[0,2]]) for x in ee];d.line(p,fill=RED,width=7)
        for q in p:d.ellipse([q[0]-7,q[1]-7,q[0]+7,q[1]+7],fill='white',outline=RED,width=3)
    qa=xy(*edge[0,[0,2]]);qb=xy(*rear[[0,2]])
    d.ellipse([qb[0]-10,qb[1]-10,qb[0]+10,qb[1]+10],fill='white',outline=RED,width=4)
    d.line([qa,(900,215)],fill=RED,width=2);txt(d,(910,185),'上側辺の前余裕',24,RED,True);txt(d,(910,224),f'{front:+.6f}u',27,RED if front<0 else TEAL,True)
    d.line([qb,(900,455)],fill=RED,width=2);txt(d,(910,425),'胸郭帯の背面余裕',23,RED,True);txt(d,(910,464),f'{back:+.6f}u',27,RED if back<0 else TEAL,True)
    txt(d,(30,647),'赤線：up/south 共有辺。前の赤丸Aと、背面側の極値を同時に照合。',25,MUTED)
    txt(d,(30,697),f'前側A = ({edge[0,0]:.6f}, {edge[0,1]:.6f}, {edge[0,2]:.6f})u',26,RED,True)
    txt(d,(30,743),f'背面点 = ({rear[0]:.6f}, {rear[1]:.6f}, {rear[2]:.6f})u',26,RED,True)
    wrap(d,(30,802),'負の余裕は胸郭の外への突出。複合値を黙って補正せず、この入力の不成立として残す。',1130,25,RED,True)
    save(im,OUT/f'{case["id"]}__limit-projection.png',{'id':case['id'],'source_path':case['path'],'source_sha256':sha(path),
        'projection':'orthographic X/Z; all vertices, not a planar slice','up_south_edge_u':edge.tolist(),
        'front_edge_margin_u':front,'chest_band_rear_point_u':rear.tolist(),'chest_band_back_margin_u':back,'xray_not_appearance':True})

def correspondence():
    cases=[]
    for version,label in [('v06','v06 D-standard / 見た目の基準'),('v07','v07 D-standard / 配置移動の履歴')]:
        p=HERE.parent/version/'models/D-standard.bbmodel'
        cases.append({'id':version+'-source','label_ja':label,'path':str(p.relative_to(REPO))})
    paths=[section_figure(c,0,X_COMMON,'side-circle') for c in cases]
    im=Image.new('RGBA',(2000,1020),'white');d=ImageDraw.Draw(im)
    txt(d,(35,12),'IMG_0135 の白丸を、保存原本の同じ断面へ対応付ける',40,TEAL,True)
    txt(d,(35,69),'赤丸Pは up/south 共有辺上。図の角に見えるが、立方体の頂点そのものではない。',28,MUTED)
    for i,p in enumerate(paths):im.alpha_composite(Image.open(p).convert('RGBA'),(i*1000,118))
    txt(d,(35,948),'v06：辺全体が胸郭内。　v07：同じ辺が前へ 0.761150〜1.150835u 突出。',30,RED,True)
    txt(d,(35,988),'左右は鏡対称。前方移動による全面露出条件は撤回し、v06の原本名を基準にする。',24,MUTED)
    save(im,OUT/'source-correspondence.png',{'id':'source-correspondence','sources':[c['path'] for c in cases],
        'section_axis':'X','coordinate_u':X_COMMON,'marked_edge':'local up/south shared edge','xray_not_appearance':True})

def edge_identification():
    path=HERE.parent/'v06/models/D-standard.bbmodel';es=load(path);e=es['breast_R'];ch=es['chest'];g=G.geometry(e)
    im=Image.new('RGBA',(1500,1020),'white');d=ImageDraw.Draw(im)
    txt(d,(35,16),'基準となる角・辺 / v06 D-standard の +X側',38,TEAL,True)
    txt(d,(35,74),'透視診断図：埋没部も描く。通常の無地レンダーとは別の確認図。',26,MUTED)
    cam=np.array([.75,.45,-1.]);cam/=np.linalg.norm(cam);right=np.cross([0,1,0],cam);right/=np.linalg.norm(right);up=np.cross(cam,right)
    center=np.array([0,20,0]);scale=100.
    xy=lambda p:tuple(np.array([500,430])+scale*np.array([np.dot(np.asarray(p)-center,right),-np.dot(np.asarray(p)-center,up)]))
    cv=vertices(ch)
    for i,p in enumerate(cv):
        for j in range(i+1,8):
            if i^j in [1,2,4]:dashed(d,xy(p),xy(cv[j]),'#69a2b6',2,9)
    # X-ray face polygons. No source face is cut or deformed.
    ff=[(float(face(e,n).mean(0)@cam),n,face(e,n)) for n in ['north','south','up','down','east','west']]
    for _,n,pp in sorted(ff):
        fill='#d7bbdc' if n=='south' else '#eccb94';outline=PURPLE if n=='south' else '#a57633'
        fill_poly(im,[xy(p) for p in pp],fill,outline,110 if n!='south' else 175,3)
    d=ImageDraw.Draw(im)
    for i,p in enumerate(cv):
        for j in range(i+1,8):
            if i^j in [1,2,4]:dashed(d,xy(p),xy(cv[j]),'#69a2b6',2,9)
    a,b=up_south_edge(e);pa,pb=xy(a),xy(b);d.line([pa,pb],fill=RED,width=9)
    for label,p,offset in [('A',pa,(16,-35)),('B',pb,(-36,-35))]:
        d.ellipse([p[0]-10,p[1]-10,p[0]+10,p[1]+10],fill='white',outline=RED,width=5)
        txt(d,(p[0]+offset[0],p[1]+offset[1]),label,32,RED,True)
    north=face(e,'north');pn=xy(north.mean(0));ps=xy(face(e,'south').mean(0))
    d.line([pn,(765,604)],fill=NORTH,width=3);txt(d,(775,582),'north面：先端側',27,NORTH,True)
    d.line([ps,(760,350)],fill=PURPLE,width=3);txt(d,(770,328),'south面：付け根側',27,PURPLE,True)
    pp=point_on_edge(e,0,X_COMMON);qp=xy(pp);d.ellipse([qp[0]-12,qp[1]-12,qp[0]+12,qp[1]+12],outline=RED,width=3)
    d.line([qp,(790,198)],fill=RED,width=2);txt(d,(805,175),'P：白丸の断面位置',27,RED,True)
    wrap(d,(1100,150),'A = 内側の端点\nB = 外側の端点\n\n白丸PはAとBの\n間にある断面交点。\n\n基準点はA。\nAと面方向から\n箱全体を剛体配置。',360,27,INK)
    txt(d,(35,730),'右A = (0.262562, 21.780000, -1.485418)u',28,RED,True)
    txt(d,(35,775),'右B = (3.035312, 21.780000, -1.095733)u',28,RED,True)
    txt(d,(35,824),'辺全体の最小余裕：前 0.114582u / 上 0.020000u / 脇 0.064688u',29,TEAL,True)
    wrap(d,(35,884),'A・Bがともに胸郭内なので、凸形状である胸郭の中に辺全体が収まる。左右で別に計算し、左側はXを反転。頂点だけを変形したり、角を削ったりしない。',1420,27,MUTED)
    save(im,OUT/'anchor-edge-identification.png',{'id':'anchor-edge-identification','source_path':str(path.relative_to(REPO)),
        'source_sha256':sha(path),'A_u':a.tolist(),'B_u':b.tolist(),'P_u':pp.tolist(),
        'south_face_vertices_u':face(e,'south').tolist(),'north_face_vertices_u':north.tolist(),
        'projection':{'camera_direction':cam.tolist(),'right':right.tolist(),'up':up.tolist(),'center_u':center.tolist(),'pixels_per_u':scale},'xray_not_appearance':True})

def standard_lower_rim():
    path=HERE.parent/'v06/models/D-standard.bbmodel';es=load(path);cube=G.geometry(es['breast_R']);ch=G.geometry(es['chest']);ab=G.geometry(es['abdomen'])
    gap=G.root_gap(cube,ab,0,ab['hi'][0],1);worst=max(gap['evaluations'],key=lambda r:r['air_gap_u'])
    south=face(es['breast_R'],'south');inside=np.all(ch['A']@south.T<=ch['b'][:,None]+1e-8)
    below=G.clipped_vertices(cube,[([0,1,0],ch['lo'][1])])
    local=(below-cube['origin'])@cube['r']+cube['origin'];fraction=(cube['hi'][2]-local[:,2])/(cube['hi'][2]-cube['lo'][2]);first=float(fraction.min())
    im=Image.new('RGBA',(1500,980),'white');d=ImageDraw.Draw(im)
    txt(d,(35,15),'標準の下側 / 埋まった付け根と、先端下の空間を分けて記録',36,TEAL,True)
    txt(d,(35,72),'v06 D-standard を変更せず照合。下側の離隔を「0」へ置き換えない。',26,MUTED)
    case={'id':'D-standard-v06','path':str(path.relative_to(REPO)),'label_ja':'標準 / v06 D原本'}
    side=section_figure(case,0,X_COMMON,'standard-lower-proof')
    detail=lower_detail(case)
    # Each crop is only layout scaling of an exact generated proof, no geometry editing.
    im.alpha_composite(Image.open(side).convert('RGBA').resize((750,615),Image.Resampling.LANCZOS),(0,116))
    im.alpha_composite(Image.open(detail).convert('RGBA').resize((750,615),Image.Resampling.LANCZOS),(750,116))
    txt(d,(35,746),'south面の4隅と面全体：胸郭内。付け根から先端へ連続して接続。',29,PURPLE,True)
    txt(d,(35,791),f'胸郭下へ出るのは先端側の {(1-first)*100:.6f}%（north側の約0.156u）。',28,INK,True)
    txt(d,(35,836),f'下側の最大離隔：胴側面方向 {gap["maximum_air_gap_u"]:.6f}u。下端Y = {cube["vertices"][:,1].min():.6f}u。',28,RED,True)
    wrap(d,(35,885),'これはnorth面の自由な下端にある張り出し。外観で許容できるかは斜め下図で別に判断する。全域の空隙ゼロの証明ではない。胸郭底辺への位置合わせは行わない。',1430,25,MUTED)
    save(im,OUT/'standard-lower-rim.png',{'id':'standard-lower-rim','source_path':str(path.relative_to(REPO)),
        'source_sha256':sha(path),'entire_south_face_inside_chest':bool(inside),
        'below_chest_min_root_to_tip_fraction':first,'below_chest_depth_strip_u':float((1-first)*(cube['hi'][2]-cube['lo'][2])),
        'abdomen_side_gap':gap,'worst_gap_evaluation':worst,'xray_not_appearance':True})

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases=json.loads((HERE/'data/cases.json').read_text())['cases']
    for c in cases:
        section_figure(c,0,X_COMMON,'side-section')
        section_figure(c,1,20.,'horizontal-section')
        section_figure(c,1,18.1,'lower-section')
        lower_detail(c)
        root_failure_detail(c)
        limit_projection(c)
    correspondence();edge_identification();standard_lower_rim()
    p=HERE/'data/section-records.json';p.write_text(json.dumps({'method':'Exact twelve-edge/plane intersections of saved BBModel cubes; transparent diagnostic drawings, not appearance renders.',
        'coordinate_system':'+Y up, -Z front; 1 block = 1 m = 16 u',
        'records':RECORDS},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'figures':len(RECORDS),'output':str(OUT),'cases':len(cases)}))
if __name__=='__main__':main()
