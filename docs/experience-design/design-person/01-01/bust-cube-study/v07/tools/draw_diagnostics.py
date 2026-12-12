#!/usr/bin/env python3
"""Exact v07 face masks and planar sections of the saved source cuboids.

Only proof drawings are generated. Model geometry is never modified. Section
polygons come from intersections of the twelve saved cuboid edges with the
declared plane; the highlighted north-face line uses its four saved edges.
"""
from pathlib import Path
import hashlib, itertools, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import ConvexHull
import audit_tip_face as audit

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
OUT=HERE/'figures/diagnostics'
REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
INK='#243741';MUTED='#536c79';TEAL='#086c78';RED='#ba3c35';PURPLE='#8c398f'
STYLE={'chest':('#cee4ec','#32758f'),'abdomen':('#dfe5e8','#71818b'),
       'breast_R':('#e9c388','#9e651d'),'breast_L':('#f1dab6','#ad7b36')}
PATHS={'D-before':HERE/'references/D-standard-v06.bbmodel',
       'D-after':HERE/'models/D-standard.bbmodel',
       'U-reference':HERE/'references/U-standard-v06.bbmodel'}
LABELS={'D-before':'下向き・修正前 v06','D-after':'下向き・配置修正 v07',
        'U-reference':'上向き原本・変更なし'}
RECORDS=[]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def font(n,b=False):return ImageFont.truetype(BOLD if b else REG,n)
def txt(draw,xy,s,n=28,color=INK,b=False,anchor=None):
    draw.text(xy,str(s),fill=color,font=font(n,b),anchor=anchor)

def wrapped(draw,xy,s,width,n=25,color=INK,b=False,leading=None):
    x,y=xy;line='';leading=leading or n*1.5
    for c in str(s)+'\n':
        if c=='\n':txt(draw,(x,y),line,n,color,b);line='';y+=leading
        elif draw.textlength(line+c,font=font(n,b))>width:
            txt(draw,(x,y),line,n,color,b);line=c;y+=leading
        else:line+=c
    return y

def model(ident):
    p=PATHS[ident]
    return {e['name']:e for e in json.loads(p.read_text())['elements']}

def world_vertices(e):
    g=audit.cube(e)
    return np.array([g['pivot']+g['R']@(np.asarray(p)-g['pivot'])
                     for p in itertools.product(*zip(g['lo'],g['hi']))])

def slice_polygon(e,axis,coordinate):
    vv=world_vertices(e);points=[]
    for i,p in enumerate(vv):
        if abs(p[axis]-coordinate)<1e-9:points.append(np.delete(p,axis))
        for j in range(i+1,len(vv)):
            if i^j not in [1,2,4]:continue
            q=vv[j];a=p[axis]-coordinate;b=q[axis]-coordinate
            if a*b<0:points.append(np.delete(p+(q-p)*(-a)/(b-a),axis))
    if not points:return np.empty((0,2))
    pts=np.unique(np.round(points,12),axis=0)
    if len(pts)<3 or np.linalg.matrix_rank(pts-pts.mean(0),tol=1e-10)<2:return pts
    return pts[ConvexHull(pts).vertices]

def north_slice(e,axis,coordinate):
    g=audit.cube(e);face=audit.face_of(g)
    pp=np.array([face['center']+face['basis']@p for p in face['polygon']])
    points=[]
    for p,q in zip(pp,np.roll(pp,-1,axis=0)):
        if abs(p[axis]-coordinate)<1e-9:points.append(np.delete(p,axis))
        a,b=p[axis]-coordinate,q[axis]-coordinate
        if a*b<0:points.append(np.delete(p+(q-p)*(-a)/(b-a),axis))
    if not points:return np.empty((0,2))
    return np.unique(np.round(points,12),axis=0)

def interval(g,axis,pair):
    p=np.zeros(3);other=[i for i in range(3) if i!=axis];p[other]=pair
    low,high=-math.inf,math.inf
    for a,b in zip(g['A'],g['b']):
        rem=float(b-a@p)
        if abs(a[axis])<1e-13:
            if rem< -1e-9:return None
        elif a[axis]>0:high=min(high,rem/a[axis])
        else:low=max(low,rem/a[axis])
    if low>high+1e-8:return None
    return float(low),float(high)

def filled_polygon(im,points,fill,outline,width=4,alpha=190,hatch=False,clip_box=None):
    if len(points)<3:
        if len(points)==2:ImageDraw.Draw(im).line(points,fill=outline,width=width)
        return
    layer=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(layer)
    rgb=tuple(int(fill.lstrip('#')[i:i+2],16) for i in (0,2,4))
    d.polygon(points,fill=rgb+(alpha,))
    if hatch:
        mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).polygon(points,fill=255)
        stripes=Image.new('RGBA',im.size,(0,0,0,0));sd=ImageDraw.Draw(stripes)
        for k in range(-im.height,im.width,25):sd.line((k,im.height,k+im.height,0),fill=rgb+(100,),width=2)
        stripes.putalpha(Image.composite(stripes.getchannel('A'),Image.new('L',im.size,0),mask))
        layer=Image.alpha_composite(layer,stripes)
    if clip_box:
        mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).rectangle(clip_box,fill=255)
        layer.putalpha(Image.composite(layer.getchannel('A'),Image.new('L',im.size,0),mask))
    im.alpha_composite(layer)
    # Outline is separately masked to the declared viewport.
    ol=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(ol).line(points+[points[0]],fill=outline,width=width)
    if clip_box:
        ol.putalpha(Image.composite(ol.getchannel('A'),Image.new('L',im.size,0),mask))
    im.alpha_composite(ol)

def save(im,name,record):
    path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True)
    im.convert('RGB').save(path,optimize=True)
    RECORDS.append({'figure':str(path.relative_to(HERE)),'image_sha256':sha(path),
        'pixel_size':list(im.size),**record})

def face_map(ident,report):
    side=report['sides']['breast_R'];rr=side['physical_torso_intersection']
    im=Image.new('RGBA',(1000,1060),'white');d=ImageDraw.Draw(im)
    txt(d,(30,20),LABELS[ident]+' / トップ面全体',37,TEAL,True)
    txt(d,(30,77),'右箱 north 面を正対して展開。透視の印象で判定しない。',25,MUTED)
    xy=lambda u,v:(500+u*178,409-v*178)
    uv=np.array([c['face_uv_u'] for c in rr['corners']]);square=[xy(*p) for p in uv]
    filled_polygon(im,square,'#f8e9c5','#a27232',5,255)
    for name in ['chest','abdomen']:
        p=rr['occluder_polygons_uv'][name]
        if len(p)>=3:filled_polygon(im,[xy(*q) for q in p],*STYLE[name],4,240,hatch=True)
    d=ImageDraw.Draw(im)
    # Mark physically clear/hidden portions of all four edges.
    for i,edge in enumerate(rr['edges']):
        p,q=uv[i],uv[(i+1)%4]
        d.line([xy(*p),xy(*q)],fill='#309069',width=7)
        for a,b in edge['occluded_intervals']:
            d.line([xy(*(p+a*(q-p))),xy(*(p+b*(q-p)))],fill=RED,width=9)
    for c in rr['corners']:
        pos=np.array(xy(*c['face_uv_u']));blocked=bool(c['occluding_objects'])
        d.ellipse([pos[0]-10,pos[1]-10,pos[0]+10,pos[1]+10],fill=RED if blocked else '#27855e',outline='white',width=2)
        vec=np.array([-1 if c['face_uv_u'][0]<0 else 1,1 if c['face_uv_u'][1]<0 else -1])
        label=pos+vec*35
        txt(d,tuple(label),c['corner'],31,RED if blocked else '#237553',True,anchor='mm')
    txt(d,(500,128),'CD',25,MUTED,anchor='mm')
    txt(d,(500,701),'AB',25,MUTED,anchor='mm')
    txt(d,(205,410),'DA',25,MUTED,anchor='mm')
    txt(d,(795,410),'BC',25,MUTED,anchor='mm')
    # Keys and exact full-surface measure.
    keys=[('#f8e9c5','露出'),(STYLE['chest'][0],'胸郭に隠れる'),(STYLE['abdomen'][0],'胴に隠れる')]
    for x,(color,label) in zip([75,320,650],keys):
        d.rectangle([x,747,x+26,773],fill=color,outline='#526976',width=1);txt(d,(x+37,742),label,25)
    txt(d,(35,795),f"露出 {rr['visible_area_u2']:.6f} / {side['face_area_u2']:.2f} u²  ({100*rr['visible_fraction']:.3f}%)",30,TEAL,True)
    txt(d,(35,842),f"四隅：{sum(not c['occluding_objects'] for c in rr['corners'])}/4 点露出。辺と内部も別に確認。",26,INK)
    for i,e in enumerate(rr['edges']):
        x=35+(i%2)*485;y=885+(i//2)*43
        visible=e['length_u']-e['occluded_length_u']
        txt(d,(x,y),f"{e['edge']} 露出 {visible:.6f} / {e['length_u']:.2f} u",25,RED if e['occluded_length_u']>1e-8 else '#237553')
    txt(d,(35,1000),'黄は面全体。赤線は隠れた辺。左右は鏡像として別々に数値検査。',23,MUTED)
    save(im,f'{ident}__tip-face-uv.png',{'kind':'whole-tip-face-uv','id':ident,
        'source':str(PATHS[ident].relative_to(REPO)),'source_sha256':sha(PATHS[ident]),
        'face':'breast_R/north','corner_order':side['corner_order'],
        'exposure':rr,'geometry_unchanged':True})

def dashed(draw,p,q,color,width=4,dash=12,gap=8):
    p,q=np.asarray(p,float),np.asarray(q,float);length=float(np.linalg.norm(q-p))
    if length<1e-8:return
    direction=(q-p)/length
    for start in np.arange(0,length,dash+gap):
        draw.line([tuple(p+direction*start),tuple(p+direction*min(length,start+dash))],fill=color,width=width)

def visible_intervals(hidden):
    out=[];end=0.
    for a,b in hidden:
        if a>end:out.append([end,a])
        end=max(end,b)
    if end<1.:out.append([end,1.])
    return out

def projected_face(ident,report):
    """Separate explanatory overlay from exact 3D projection; gray render retained."""
    view_name='tip_under';rp=HERE/'renders'/f'{ident}__{view_name}.png'
    render=json.loads(rp.with_suffix('.json').read_text());view=render['inputs']['view']
    assert render['inputs']['model_sha256']==sha(PATHS[ident])==report['model_sha256']
    assert render['render']['image_sha256']==sha(rp)
    direction=np.asarray(view['direction'],float);direction/=np.linalg.norm(direction)
    right=np.cross([0.,1.,0.],direction);right/=np.linalg.norm(right)
    up=np.cross(direction,right);center=np.asarray(view['center'])
    width,height=view['width'],view['height'];scale=height/view['span']
    im=Image.new('RGBA',(1000,1100),'white');d=ImageDraw.Draw(im)
    txt(d,(30,18),LABELS[ident]+' / 四辺と四隅の位置',36,TEAL,True)
    txt(d,(30,75),'診断用の色と線を追加。無地の見た目評価は別図で行う。',25,MUTED)
    x0,y0=100,120
    base=Image.open(rp).convert('RGBA')
    # Keep original pixel sampling and placement, no model or gray-image alteration.
    d.rectangle([x0,y0,x0+width,y0+height],fill='#edf2f5')
    im.alpha_composite(base,(x0,y0))
    def project(p):
        rel=np.asarray(p)-center
        return np.array([x0+width/2+float(rel@right)*scale,
                         y0+height/2-float(rel@up)*scale])
    projected={}
    for name in ['breast_R','breast_L']:
        s=report['sides'][name];rr=s['views'][view_name]
        basis=np.asarray(s['UV_basis_columns_world']);fc=np.asarray(s['face_center_world_u'])
        uv=np.asarray([c['face_uv_u'] for c in rr['corners']]);pp=np.asarray([project(fc+basis@p) for p in uv])
        # Alpha only on truly visible portions; occluded polygons are removed.
        mask=Image.new('L',im.size,0);md=ImageDraw.Draw(mask)
        md.polygon([tuple(p) for p in pp],fill=56)
        for hidden in rr['occluder_polygons_uv'].values():
            if len(hidden)>=3:md.polygon([tuple(project(fc+basis@np.asarray(p))) for p in hidden],fill=0)
        tint=Image.new('RGBA',im.size,'#15b7c4');tint.putalpha(mask);im.alpha_composite(tint)
        d=ImageDraw.Draw(im)
        for i,e in enumerate(rr['edges']):
            p,q=pp[i],pp[(i+1)%4]
            for a,b in visible_intervals(e['occluded_intervals']):
                d.line([tuple(p+a*(q-p)),tuple(p+b*(q-p))],fill='#007d8b',width=5)
            for a,b in e['occluded_intervals']:
                dashed(d,p+a*(q-p),p+b*(q-p),RED,5)
        centroid=pp.mean(0)
        for i,c in enumerate(rr['corners']):
            p=pp[i];blocked=bool(c['occluding_objects']);color=RED if blocked else '#006876'
            d.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6],fill='white',outline=color,width=3)
            dv=p-centroid;dv/=np.linalg.norm(dv);label=p+dv*21
            label_text=c['corner']
            if (name,c['corner']) in [('breast_R','A'),('breast_L','B')]:
                # The inner lower vertices are close together. Route the two
                # leaders outwards on their own halves without moving points.
                side=-1 if name=='breast_R' else 1
                label=p+np.array([side*62.,49.])
                elbow=p+np.array([side*35.,31.])
                d.line([tuple(p+np.array([0.,7.])),tuple(elbow),tuple(label+np.array([0.,-16.]))],fill=color,width=2)
                label_text=('R-' if name=='breast_R' else 'L-')+c['corner']
            d.text(tuple(label),label_text,font=font(26,True),fill=color,anchor='mm',stroke_width=3,stroke_fill='white')
        # Box letters are placed on the face interior; the four vertex labels are A-D.
        d.text(tuple(centroid),'R' if name=='breast_R' else 'L',font=font(26,True),
               fill='#006876',anchor='mm',stroke_width=3,stroke_fill='white')
        projected[name]={'corner_pixels_canvas':pp.tolist(),'view_audit':rr,
            'annotation':'Cyan alpha only on visible face area; solid cyan visible edges; red dashed hidden edges.'}
    d=ImageDraw.Draw(im)
    txt(d,(35,944),'水色：見えているトップ面　実線：見える辺　破線：隠れる辺',26,INK,True)
    txt(d,(35,986),'A〜Dは各箱の四隅。R=+X側、L=-X側（画面上では左右が反転）。',25,MUTED)
    if ident=='D-after':
        txt(d,(35,1031),'面の露出は合格。付け根の空き・見た目の合格とは分けて判断する。',25,RED,True)
    else:
        txt(d,(35,1031),'破線を面の露出として数えない。隠れている輪郭の位置を示す診断図。',25,RED,True)
    save(im,f'{ident}__tip-projection.png',{'kind':'exact-projection-annotation','id':ident,
        'source':str(PATHS[ident].relative_to(REPO)),'source_sha256':sha(PATHS[ident]),
        'gray_render':str(rp.relative_to(HERE)),'gray_render_sha256':sha(rp),
        'camera':view,'projection':'right=normalize(cross(worldY,d)); up=cross(d,right); px=x0+W/2+dot(P-C,right)*H/span; py=y0+H/2-dot(P-C,up)*H/span',
        'canvas_image_offset_px':[x0,y0],'sides':projected,'geometry_unchanged':True,
        'original_gray_render_unchanged':True,'role':'diagnostic only, not appearance acceptance'})

def section_plot(ident,axis,coordinate,suffix,title=None,subtitle=None,bounds=None,step=1.,gap=None,notes=None):
    es=model(ident);im=Image.new('RGBA',(1000,1050),'white');d=ImageDraw.Draw(im)
    txt(d,(30,18),title or LABELS[ident],37,TEAL,True)
    txt(d,(30,74),subtitle or ('見た目の基準。全サイズの接続合格・正式採用は未確認。' if ident=='U-reference' else '左右各1立方体。一辺 2.80u / 開き 8° / 下向き 65°。'),24,MUTED)
    if axis==0:
        # Plot horizontal coordinate is -Z; vertical coordinate is +Y.
        xmin,xmax,ymin,ymax=bounds or (-2.,4.4,15.0,22.3)
        to_plot=lambda p:(-p[1],p[0])
        axis_label='右が前 (-Z)／上が +Y'
        def world_pair(x,y):return [y,-x]
    else:
        xmin,xmax,ymin,ymax=bounds or (-3.65,3.65,-2.0,4.4)
        to_plot=lambda p:(p[0],-p[1])
        axis_label='上が前 (-Z)／横が X'
        def world_pair(x,y):return [x,-y]
    top=160.;bottom=835.;left=115.;right=930.
    scale=min((right-left)/(xmax-xmin),(bottom-top)/(ymax-ymin))
    pw=(xmax-xmin)*scale;ph=(ymax-ymin)*scale
    px=left+(right-left-pw)/2;py=top+(bottom-top-ph)/2
    def xy(p):
        x,y=to_plot(p);return (px+(x-xmin)*scale,py+(ymax-y)*scale)
    box=[px,py,px+pw,py+ph]
    txt(d,(30,117),f"{'側面断面 X' if axis==0 else '水平断面 Y'} = {coordinate:.9f} u",28,INK,True)
    for x in np.arange(math.ceil(xmin/step)*step,xmax+step*1e-7,step):
        p1,p2=xy(world_pair(x,ymin)),xy(world_pair(x,ymax))
        d.line([p1,p2],fill='#e4eaed',width=1)
        label=-x if axis==0 else x
        txt(d,(p1[0],py+ph+9),f'{label:g}',21,MUTED,anchor='mt')
    for y in np.arange(math.ceil(ymin/step)*step,ymax+step*1e-7,step):
        p1,p2=xy(world_pair(xmin,y)),xy(world_pair(xmax,y))
        d.line([p1,p2],fill='#e4eaed',width=1)
        label=y if axis==0 else -y
        txt(d,(px-13,p1[1]),f'{label:g}',21,MUTED,anchor='rm')
    polygons={};north_segments={}
    for name in ['abdomen','chest','breast_L','breast_R']:
        poly=slice_polygon(es[name],axis,coordinate);polygons[name]=poly.tolist()
        pts=[xy(p) for p in poly]
        if len(pts):filled_polygon(im,pts,*STYLE[name],3,185 if name.startswith('breast') else 225,hatch=name.startswith('breast'),clip_box=box)
    # Support outlines remain readable through the embedded cube drawing.
    d=ImageDraw.Draw(im)
    overlay=Image.new('RGBA',im.size,(0,0,0,0));od=ImageDraw.Draw(overlay)
    for name in ['abdomen','chest']:
        pts=[xy(p) for p in polygons[name]]
        if len(pts)>=3:od.line(pts+[pts[0]],fill=STYLE[name][1],width=5)
    for name in ['breast_R','breast_L']:
        line=north_slice(es[name],axis,coordinate);north_segments[name]=line.tolist()
        if len(line)>=2:od.line([xy(p) for p in line],fill=PURPLE,width=6)
    mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).rectangle(box,fill=255)
    overlay.putalpha(Image.composite(overlay.getchannel('A'),Image.new('L',im.size,0),mask));im.alpha_composite(overlay)
    d=ImageDraw.Draw(im)
    gap_record=None
    if gap:
        g=audit.cube(es['breast_R'])
        if gap['axis']==2:
            yy=gap['at'];iv=interval(g,2,[coordinate,yy]);assert iv is not None
            value=gap['boundary']-iv[1]
            p,q=[yy,iv[1]],[yy,gap['boundary']]
            world_p=[coordinate,yy,iv[1]];world_q=[coordinate,yy,gap['boundary']]
        else:
            zz=gap['at'];iv=interval(g,0,[coordinate,zz]);assert iv is not None
            value=iv[0]-gap['boundary']
            p,q=[gap['boundary'],zz],[iv[0],zz]
            world_p=[gap['boundary'],coordinate,zz];world_q=[iv[0],coordinate,zz]
        assert value>0,('Expected a positive measured air interval',ident,suffix,value)
        a,b=xy(p),xy(q);d.line([a,b],fill=RED,width=8)
        for v in [a,b]:d.ellipse([v[0]-7,v[1]-7,v[0]+7,v[1]+7],fill='white',outline=RED,width=3)
        txt(d,(35,881),f"赤線：{gap['name']} {value:.9f} u",29,RED,True)
        gap_record={'direction_axis':'XYZ'[gap['axis']],'ray_interval_u':list(iv),
            'support_boundary_u':gap['boundary'],'air_gap_u':value,'world_endpoints_u':[world_p,world_q]}
    else:
        txt(d,(35,881),axis_label+'／目盛り '+f'{step:g}'+'u',25,MUTED)
    txt(d,(35,925),'青：胸郭　灰：胴　黄：立方体の断面（埋没部分も表示）',24,MUTED)
    txt(d,(35,961),'紫：トップ面の切り口。線の補間や穴埋めは行わない。',24,MUTED)
    if notes:wrapped(d,(35,997),notes,930,21,MUTED,leading=25)
    save(im,f'{ident}__{suffix}.png',{'kind':'saved-cube-section','id':ident,
        'source':str(PATHS[ident].relative_to(REPO)),'source_sha256':sha(PATHS[ident]),
        'section_axis':'XYZ'[axis],'section_coordinate_u':coordinate,
        'polygons_axes':['XYZ'[i] for i in range(3) if i!=axis],
        'section_polygons_u':polygons,'north_face_segments_u':north_segments,
        'plot_world_bounds_xy':[xmin,xmax,ymin,ymax],'plot_orientation':axis_label,
        'gap':gap_record,'geometry_unchanged':True,'explicit_viewport_crop':bool(bounds)})

def main():
    data=json.loads((HERE/'data/tip-face-audit.json').read_text())
    reports={Path(m['model_path']).name:m for m in data['models']}
    for ident,name in [('D-before','D-standard-v06.bbmodel'),('D-after','D-standard.bbmodel')]:
        report=reports[name];assert report['model_sha256']==sha(PATHS[ident])
        face_map(ident,report)
        projected_face(ident,report)
    center_x=1.5546936409448708
    for ident in PATHS:
        section_plot(ident,0,center_x,'side-section')
        section_plot(ident,1,20.0,'horizontal-section')
    section_plot('D-after',0,3.1,'root-gap-boundary',title='付け根の空き / 胸郭の外側境界',
        subtitle='X=3.10u。胸郭前面と箱の間の空きを赤線で示す。',
        gap={'axis':2,'at':18.741950963384046,'boundary':-1.6,'name':'胸郭前面への空き'},
        notes='胸郭との重なりが他の位置にあっても、この付け根の空きは消えない。')
    section_plot('D-after',0,3.05,'root-gap-interior',title='付け根の空き / 境界から内側へ',
        subtitle='X=3.05u。同じY位置を調べ、境界1点だけの現象でないことを確認。',
        gap={'axis':2,'at':18.741950963384046,'boundary':-1.6,'name':'胸郭前面への空き'},
        notes='X=3.10uより0.05u内側。箱に幅がある断面でも、胸郭前面まで空気が残る。')
    section_plot('D-after',0,.07407514511439744,'lower-front-gap',title='下側の空き / 胴前面への戻り',
        subtitle='局所A角を通る拡大断面。箱の低い側と胴前面の間を測る。',
        bounds=(.45,1.8,17.45,18.75),step=.25,
        gap={'axis':2,'at':17.89367571051725,'boundary':-1.,'name':'胴前面への空き'},
        notes='拡大範囲：Y=17.45〜18.75u、Z=-1.80〜-0.45u。モデルの形は変えていない。')
    section_plot('D-after',1,17.936987354872997,'lower-side-gap',title='脇下の空き / 胴側面への戻り',
        subtitle='胴前面Z=-1.00uの位置で、胴側面から箱までの距離を測る。',
        bounds=(1.8,3.35,.5,1.7),step=.25,
        gap={'axis':0,'at':-1.,'boundary':2.45,'name':'胴側面への空き'},
        notes='右側の拡大水平断面。Yは胸郭下端18.20uより低い。赤線は実際の空気区間。')
    out={'method':'Exact cuboid edge/plane intersection and audited full-face UV masks; no geometry edits',
         'shared_comparison_planes_u':{'side_X':center_x,'horizontal_Y':20.0},
         'source_script_sha256':sha(Path(__file__)),'figures':RECORDS}
    audit.dump(HERE/'data/diagnostic-figures.json',out)
    print(json.dumps({'figures':len(RECORDS),'output':str(OUT)}))

if __name__=='__main__':main()
