#!/usr/bin/env python3
"""Exact orthographic setting sheets, not a Blockbench/mesh/rig exporter.

All silhouettes, occlusion and chest slopes come from geometry.json.
Pillow handles layout; numpy intersects parallel rays with the declared boxes.
Run: python tools/draw_sheets.py (from this directory, or any cwd).
"""
from pathlib import Path
import json, math, hashlib, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'geometry.json').read_text())
CS = {c['id']: c for c in DATA['candidates']}
SHA = hashlib.sha256((ROOT / 'geometry.json').read_bytes()).hexdigest()
OUT = ROOT / 'images'
OUT.mkdir(exist_ok=True)
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG = '#F4F3EF'; PAPER='#FFFFFF'; INK='#203137'; MUTED='#67757A'; RULE='#CFD8D7'
COL = {'HD':'#C9C4BB','NK':'#B7CBC6','RC':'#9BC6CA','AB':'#E6BE8C','PV':'#BFB1CC',
       'UA':'#A7C5D7','EC':'#DD9C6E','FA':'#C5D9E6','HP':'#C6CDB7','TH':'#E3CB9C',
       'TG':'#B9C5D3','SH':'#D2DCE6','FT':'#B6C4B5','BR':'#D7A2AF'}
TEXT_BOUNDS=[]

def rgb(s):
    return np.array(tuple(int(s[i:i+2],16) for i in (1,3,5)),dtype=float)
def font(n,bold=False): return ImageFont.truetype(BOLD if bold else FONT,n,index=0)
def text(im,xy,t,size=26,fill=INK,bold=False,anchor='la'):
    d=ImageDraw.Draw(im); f=font(size,bold); d.text(xy,t,font=f,fill=fill,anchor=anchor)
    box=d.textbbox(xy,t,font=f,anchor=anchor)
    TEXT_BOUNDS.append({'image':getattr(im,'sheet_name','unknown'),'text':t,'bbox':box,'canvas':im.size})
def wrap(im,xy,t,width,size=25,fill=INK,bold=False,line=1.55):
    d=ImageDraw.Draw(im);f=font(size,bold);s='';yy=xy[1]
    for ch in t:
        if ch=='\n' or (s and d.textlength(s+ch,font=f)>width):
            text(im,(xy[0],yy),s,size,fill,bold);yy+=size*line;s=''
            if ch=='\n':continue
        s+=ch
    if s:text(im,(xy[0],yy),s,size,fill,bold);yy+=size*line
    return yy
def line(im,p1,p2,fill=RULE,width=2,dash=None):
    d=ImageDraw.Draw(im)
    if not dash:d.line([p1,p2],fill=fill,width=width);return
    a=np.array(p1,float);b=np.array(p2,float);v=b-a;l=float(np.linalg.norm(v))
    if l==0:return
    v/=l;k=0
    while k<l:
        d.line([tuple(a+v*k),tuple(a+v*min(k+dash[0],l))],fill=fill,width=width);k+=sum(dash)
def rect(im,box,fill,outline=None,width=1,radius=0):
    d=ImageDraw.Draw(im)
    if radius:d.rounded_rectangle(box,radius=radius,fill=fill,outline=outline,width=width)
    else:d.rectangle(box,fill=fill,outline=outline,width=width)
def arrow(im,a,b,fill=MUTED,width=2):
    line(im,a,b,fill,width)
    a=np.array(a,float);b=np.array(b,float);v=b-a;l=np.linalg.norm(v)
    if l<1:return
    v/=l;n=np.array([-v[1],v[0]])
    for p,sgn in [(a,1),(b,-1)]:
        ImageDraw.Draw(im).polygon([tuple(p),tuple(p+sgn*v*10+n*4),tuple(p+sgn*v*10-n*4)],fill=fill)
def fmt(x): return str(int(x)) if float(x).is_integer() else f'{x:g}'
def mat(p):
    a=math.radians(p['rotation_deg'][0]);c=math.cos(a);s=math.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def corners(p):
    a=np.array(list(itertools.product(*zip(p['from'],p['to']))),float)
    pivot=np.array(p['pivot']);return (a-pivot)@mat(p).T+pivot
def project(v,view):
    v=np.asarray(v)
    if view=='front':return v[...,0],v[...,1]
    if view=='back':return -v[...,0],v[...,1]
    if view=='side':return v[...,2],v[...,1]
    # Auxiliary orthographic axonometric view, explicitly not one of the three views.
    right=np.array([.8660254,0,.5]);up=np.array([-.1294095,.9659258,.2241439])
    return v@right,v@up
def hull(points):
    pts=sorted(set(tuple(p) for p in points))
    if len(pts)<=2:return pts
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];hi=[]
    for p in pts:
        while len(lo)>1 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi)>1 and cross(hi[-2],hi[-1],p)<=0:hi.pop()
        hi.append(p)
    return lo[:-1]+hi[:-1]

def render(c,view,scale,mode='finish'):
    w=round(16*scale);h=round(31*scale);ground=round(30*scale)
    sx=(np.arange(w)+.5-w/2)/scale;sy=(ground-np.arange(h)-.5)/scale
    xx,yy=np.meshgrid(sx,sy)
    if view=='front':
        origin=np.stack([xx,yy,np.full_like(xx,-80)],axis=-1);direction=np.array([0.,0.,1.])
    elif view=='back':
        origin=np.stack([-xx,yy,np.full_like(xx,80)],axis=-1);direction=np.array([0.,0.,-1.])
    elif view=='side':
        origin=np.stack([np.full_like(xx,80),yy,xx],axis=-1);direction=np.array([-1.,0.,0.])
    else:
        right=np.array([.8660254,0,.5]);up=np.array([-.1294095,.9659258,.2241439])
        direction=np.cross(right,up);direction/=np.linalg.norm(direction)
        origin=xx[...,None]*right+yy[...,None]*up-direction*80
    near=np.full((h,w),np.inf);ids=np.full((h,w),-1,int)
    normals=np.zeros((h,w,3));hits=np.zeros((h,w,3))
    for k,p in enumerate(c['parts']):
        if p['hidden_at_rest']:continue
        if mode=='structure' and view=='side' and p['group'] in ['arm','hand']:continue
        R=mat(p);pivot=np.array(p['pivot']);o=(origin-pivot)@R+pivot;v=direction@R
        lo=np.array(p['from']);hi=np.array(p['to']);low=[];high=[];signs=[]
        for ax in range(3):
            if abs(v[ax])<1e-8:
                good=(o[...,ax]>=lo[ax])&(o[...,ax]<=hi[ax])
                low.append(np.where(good,-np.inf,np.inf));high.append(np.where(good,np.inf,-np.inf));signs.append(0)
            else:
                a=(lo[ax]-o[...,ax])/v[ax];b=(hi[ax]-o[...,ax])/v[ax]
                low.append(np.minimum(a,b));high.append(np.maximum(a,b));signs.append(-1 if v[ax]>0 else 1)
        lows=np.stack(low,axis=-1);tn=lows.max(axis=-1);tf=np.stack(high,axis=-1).min(axis=-1)
        good=(tn<=tf)&(tn<near-1e-6);axis=np.argmax(lows,axis=-1)
        near[good]=tn[good];ids[good]=k
        nn=np.zeros_like(normals)
        for ax in range(3):nn[...,ax]=np.where(axis==ax,signs[ax],0)
        normals[good]=(nn@R.T)[good]
        ph=origin+np.where(np.isfinite(tn),tn,0)[...,None]*direction
        hits[good]=ph[good]
    mask=ids>=0;arr=np.zeros((h,w,4),dtype=np.uint8)
    light=np.array([-.45,.72,-.62]);light/=np.linalg.norm(light)
    lum=.78+.22*np.maximum(0,normals@light)
    for k,p in enumerate(c['parts']):
        use=ids==k
        base=rgb(COL[p['id'].split('_')[0]]) if mode=='structure' else np.array([210,173,147.])
        if mode=='finish':
            if p['group']=='head':
                # 1u squares on the existing head faces; these do not change geometry.
                hair=use&((hits[...,1]>=26)|((hits[...,2]>=2.999)&(hits[...,1]>=24)))
                arr[hair,:3]=np.clip(np.array([86,70,61])*lum[hair,None],0,255).astype('uint8')
                use=use&~hair
            if p['id']=='PV' or (p['id'].startswith('TG') and mode=='finish'):
                cloth=use&(hits[...,1]>=11)
                arr[cloth,:3]=np.clip(np.array([106,124,125])*lum[cloth,None],0,255).astype('uint8');use=use&~cloth
            if p['group']=='chest':base=np.array([117,138,139.])
        arr[use,:3]=np.clip(base*lum[use,None],0,255).astype('uint8')
    if mode=='finish':
        # Identical small face marks across all candidates. No makeup or anatomy shading.
        x=hits[...,0];y=hits[...,1];z=hits[...,2]
        face=mask&(np.abs(z+3)<1e-5)&(y>=22)&(y<=26)
        eyes=face&(y>=24)&(y<25)&(((x>=-2)&(x<-1))|((x>=1)&(x<2)))
        mouth=face&(y>=23)&(y<24)&(x>=-1)&(x<1)
        arr[eyes,:3]=[51,57,58];arr[mouth,:3]=[144,106,87]
    arr[mask,3]=255
    # Only outer silhouette gets a line. Internal part joins are not darkened in finish.
    m=Image.fromarray((mask*255).astype('uint8'))
    eroded=np.array(m.filter(ImageFilter.MinFilter(3)))>0
    edge=mask&~eroded
    arr[edge,:3]=(arr[edge,:3]*.70).astype('uint8')
    return Image.fromarray(arr),ground

def place_body(im,c,view,cx,ground,scale,mode='finish',labels=False):
    body,g=render(c,view,scale,mode);im.paste(body,(round(cx-body.width/2),round(ground-g)),body)
    if mode=='structure':
        for p in c['parts']:
            uv=np.column_stack(project(corners(p),view));pts=[(cx+x*scale,ground-y*scale) for x,y in hull(uv)]
            hidden=p['hidden_at_rest'] or (view=='side' and p['group'] in ['arm','hand']) or (view=='back' and p['group']=='chest')
            color='#7D8688' if hidden else '#4E656B'
            for a,b in zip(pts,pts[1:]+pts[:1]):line(im,a,b,color,1 if hidden else 2,(5,5) if hidden else None)
        if labels:
            for key in ['HD','NK','RC','AB','PV','UA_L','FA_L','TG_L','SH_L','FT_L']:
                p=next(p for p in c['parts'] if p['id']==key)
                if view=='side' and p['group'] in ['arm','hand']:continue
                v=np.array([(a+b)/2 for a,b in zip(p['from'],p['to'])]);x,y=project(v,view)
                txt=key.split('_')[0]
                # Waist label uses the actual visible band, not buried cube centre.
                if key=='AB':
                    rib=next(p for p in c['parts'] if p['id']=='RC');pel=next(p for p in c['parts'] if p['id']=='PV')
                    y=(rib['from'][1]+pel['to'][1])/2
                if key=='NK':y=21.5
                if key=='RC' and c['sex']=='女性' and view=='front':y=20.73
                text(im,(cx+float(x)*scale,ground-float(y)*scale-11),txt,18,INK,True,'ma')
            if c['sex']=='女性' and view=='front':
                for x,t in [(-1.5,'BR_R'),(1.5,'BR_L')]:
                    text(im,(cx+x*scale,ground-18.6*scale-11),t,15,'#65434F',True,'ma')

def guides(im,x1,x2,ground,scale,labels=True):
    for y,label in [(28,'頭頂 28'),(21,'肩 21'),(15,'腰 15'),(7,'膝 7'),(0,'足裏 0')]:
        yy=ground-y*scale;line(im,(x1,yy),(x2,yy),'#DEE5E3',2,(7,8) if y else None)
        if labels:text(im,(x1+6,yy-29),label,20,MUTED)

def header(im,kicker,title,subtitle):
    text(im,(74,45),kicker,24,'#637477',True)
    text(im,(70,91),title,51,INK,True)
    text(im,(74,171),subtitle,26,MUTED)

def footer(im,filename,note):
    line(im,(70,im.height-89),(im.width-70,im.height-89),RULE,2)
    text(im,(74,im.height-73),note,22,MUTED)
    text(im,(74,im.height-38),f'P01-01-S2 · 未採用 · 2026-12-10 JST · geometry {SHA[:12]} · {filename}',17,MUTED)

def save(im,name):
    im.save(OUT/name,optimize=True)
    print(name,im.size)

def table(im,x,y,w,rows,title):
    text(im,(x,y),title,29,INK,True);y+=51
    rh=40;cols=[x,x+w*.31,x+w*.56,x+w*.79]
    for i,row in enumerate([['部品','幅 × 高 × 奥行 u','Y 下端 → 上端','Z 前 → 後']]+rows):
        rect(im,(x,y+i*rh,x+w,y+(i+1)*rh),'#E7ECE9' if i==0 else ('#F4F6F4' if i%2 else '#FFFFFF'))
        for j,s in enumerate(row):text(im,(cols[j]+12,y+i*rh+4),s,21,INK,i==0)

def individual(cid,n):
    c=CS[cid];im=Image.new('RGB',(3000,1840),BG);im.sheet_name=f'{n:02d}-{cid}.png'
    header(im,'LifeRP 01-01  /  成人の標準素体候補',f'{cid}  {c["sex"]}｜{c["title"]}',
           '全4案：28u = 1.75m（比較用の仮身長）／ 1u = 6.25cm ／ 平行投影・直立 P0 ／ 正面は −Z')
    rect(im,(60,235,1465,1215),PAPER,radius=18);rect(im,(1535,235,2940,1215),PAPER,radius=18)
    text(im,(90,250),'完成イメージ',31,INK,True)
    text(im,(1565,250),'同じ数値原本の構造図',31,INK,True)
    text(im,(900,259),'仮色は厚みなし',22,MUTED)
    text(im,(2210,259),'外枠を透視／破線＝内芯・腕・背面の胸',20,MUTED)
    scale=26;ground=1135
    guides(im,90,1430,ground,scale);guides(im,1565,2905,ground,scale)
    for x,v,lab in [(330,'front','正面'),(760,'side','左側面  ← 前'),(1190,'back','背面'),(1805,'front','正面'),(2235,'side','左側面  ← 前'),(2665,'back','背面')]:
        text(im,(x,312),lab,26,INK,True,'ma')
        place_body(im,c,v,x,ground,scale,'finish' if x<1500 else 'structure',x>1500)
    text(im,(1590,1165),'側面の腕・手は同じ位置で透視。腰15は共通基準線。胸郭・背中・骨盤を確認。',21,MUTED)
    # Width and thickness annotations at actual dimensions.
    rc=next(p for p in c['parts'] if p['id']=='RC');pv=next(p for p in c['parts'] if p['id']=='PV')
    y=ground-29.3*scale
    arrow(im,(1805+rc['from'][0]*scale,y),(1805+rc['to'][0]*scale,y),c['accent'])
    for xx in [rc['from'][0],rc['to'][0]]:line(im,(1805+xx*scale,y+8),(1805+xx*scale,ground-21*scale),'#B7C4C3',1,(5,7))
    text(im,(1805,y-34),f'胸郭 W {fmt(rc["size"][0])}u',20,c['accent'],True,'ma')
    y=ground-11*scale
    arrow(im,(2235+pv['from'][2]*scale,y),(2235+pv['to'][2]*scale,y),c['accent'])
    for zz in [pv['from'][2],pv['to'][2]]:line(im,(2235+zz*scale,ground-12*scale),(2235+zz*scale,y),'#B7C4C3',1)
    text(im,(2340,y-14),f'骨盤 D {fmt(pv["size"][2])}u',20,c['accent'],True)
    text(im,(75,1240),c['difference'],25,c['accent'],True)
    def row(p,label=None):return [p['id'].split('_')[0]+' '+(label or p['label_ja']), ' × '.join(fmt(v) for v in p['size']),f'{fmt(p["from"][1])} → {fmt(p["to"][1])}',f'{fmt(p["from"][2])} → {fmt(p["to"][2])}']
    torso=[row(p) for p in c['parts'] if p['id'] in ['HD','NK','RC','AB','PV','BR_L']]
    limbs=[row(next(p for p in c['parts'] if p['id']==key),label) for key,label in [('UA_L','上腕'),('EC_L','肘内芯（内包）'),('FA_L','前腕'),('HP_L','手の箱'),('TH_L','親指'),('TG_L','大腿'),('SH_L','下腿'),('FT_L','足')]]
    table(im,75,1295,1370,torso,'胴体の仮寸法（胸箱は回転前）')
    table(im,1560,1295,1370,limbs,'左右共通の仮寸法（位置は parts.csv）')
    if cid.startswith('F'):
        br=next(p for p in c['parts'] if p['id']=='BR_L')
        text(im,(90,1642),f'胸：左右各 3×3×2u ／ X +8° ／ 支点 (±1.5, 20, {fmt(br["pivot"][2])})',24,c['accent'],True)
        text(im,(90,1680),'上後辺を軸に回転。回転後の実寸と埋込みは 06-chest-pivot を参照。',22,MUTED)
    else:
        text(im,(90,1642),'胸の形は胸郭 RC の大箱で取る。腹筋・鎖骨は追加の箱にしない。',24,c['accent'],True)
        text(im,(90,1680),'上腕・前腕の外形は同じ 2×3u。肘の別色帯・細い節を表へ出さない。',22,MUTED)
    footer(im,im.sheet_name,('完成正面で腕・手と腰脚が接する箇所は構造図で境目を確認。全身図26px/u。可動時・実アプリは未検証。' if cid.startswith('F') else '完成図と構造図は同一部品・同一姿勢・同一縮尺26px/u。可動域／服の追従／Blockbench実再現は次の工程。'))
    save(im,im.sheet_name)

def overview():
    im=Image.new('RGB',(3000,1880),BG);im.sheet_name='00-comparison.png'
    header(im,'LifeRP 01-01  /  P01-01-S2', '男性2案・女性2案｜標準のつながりを選ぶ',
           '同一縮尺・直立 P0・28u（仮）／ 胸郭・腰・骨盤から脚への配分を比較 ／ 全案未採用')
    for cid,x,y in [('M1',65,250),('M2',1535,250),('F1',65,1010),('F2',1535,1010)]:
        c=CS[cid];rect(im,(x,y,x+1400,y+720),PAPER,radius=20)
        rect(im,(x,y,x+9,y+720),c['accent'])
        text(im,(x+32,y+18),f'{cid}  {c["sex"]}  {c["title"]}',32,c['accent'],True)
        scale=16;ground=y+600
        for dx,v,lab in [(210,'front','正面'),(540,'side','左側面'),(870,'back','背面'),(1190,'oblique','補助：斜め')]:
            text(im,(x+dx,y+89),lab,23,MUTED,False,'ma')
            place_body(im,c,v,x+dx,ground,scale,'finish')
        line(im,(x+35,ground),(x+1365,ground),'#C3CECC',2)
        # Keep a compact exact numeric summary with meaningful shape changes.
        rc=next(p for p in c['parts'] if p['id']=='RC');ab=next(p for p in c['parts'] if p['id']=='AB');pv=next(p for p in c['parts'] if p['id']=='PV')
        text(im,(x+35,y+625),f'胸郭 {"×".join(fmt(v) for v in rc["size"])}  →  腰幅 {fmt(ab["size"][0])}  →  骨盤 {"×".join(fmt(v) for v in pv["size"])} u',25,INK,True)
        text(im,(x+35,y+667),'形状・寸法の判断：個別設定画の右半分と、接続／胸支点の拡大図へ。',22,MUTED)
    footer(im,im.sheet_name,'同じ男女2案の肩幅・四肢寸法は共通。差は胴の配分と大腿の前後位置。髪・顔・仮色で体型差を作らない。')
    save(im,im.sheet_name)

def draw_section(im,c,keys,cx,ground,scale,view='side',filled=True):
    outlines=[]
    for key in keys:
        p=next(p for p in c['parts'] if p['id']==key)
        pts=np.column_stack(project(corners(p),view));pts=[(cx+x*scale,ground-y*scale) for x,y in hull(pts)]
        if filled:ImageDraw.Draw(im).polygon(pts,fill=COL[key.split('_')[0]])
        outlines.append((p,pts))
    for p,pts in outlines:
        for a,b in zip(pts,pts[1:]+pts[:1]):line(im,a,b,'#415960',3,(8,6) if p['hidden_at_rest'] else None)
    return lambda x,y:(cx+x*scale,ground-y*scale)

def clipped_section(im,c,keys,x,y,w,h,cx,ground,scale,view):
    layer=Image.new('RGB',(w,h),PAPER)
    draw_section(layer,c,keys,cx-x,ground-y,scale,view)
    im.paste(layer,(x,y))
    return lambda xx,yy:(cx+xx*scale,ground-yy*scale)

def connections():
    im=Image.new('RGB',(3000,1840),BG);im.sheet_name='05-connections.png'
    header(im,'LifeRP 01-01  /  共通接続', '箱を分けても、静止時の輪郭を切らない',
           '拡大図は geometry.json の実座標。部品を離した分解図ではない。表示色・破線は説明用。')
    panels=[(70,250,940,900),(1065,250,1935,900),(2060,250,2930,900),
            (70,960,940,1695),(1065,960,1935,1695),(2060,960,2930,1695)]
    for p in panels:rect(im,p,PAPER,radius=16)
    c=CS['M1']
    # 1 neck, side
    x=70;y=250;text(im,(x+30,y+20),'01  首 → 頭・胸郭',31,INK,True)
    text(im,(x+30,y+70),'側面・46px/u（頭上部・胸郭下部は省略）',20,MUTED)
    fn=clipped_section(im,c,['HD','RC','NK'],x+35,y+110,800,340,x+430,y+110+25*46,46,'side')
    for yy,label in [(23,'首上端 23'),(22,'頭下端 22'),(21,'胸郭上端 21'),(20,'首下端 20')]:
        xx,py=fn(1,yy);line(im,(xx,py),(x+685,py),MUTED,2);text(im,(x+695,py-15),label,20,MUTED)
    wrap(im,(x+30,y+490),'首 2×3×2u。上へ1u・下へ1uを内包し、見える首は1u。黒い首輪線を描かない。',800,24)
    # 2 elbow, front relative local crop x offset
    x=1065;y=250;text(im,(x+30,y+20),'02  上腕 → 肘内芯 → 前腕',31,INK,True)
    text(im,(x+30,y+70),'正面・42px/u（上腕と前腕の端は省略）',20,MUTED)
    scale=42;cx=x+430-5*scale;g=y+110+19*scale
    fn=clipped_section(im,c,['UA_L','FA_L','EC_L'],x+35,y+110,800,340,cx,g,scale,'front')
    for yy,label in [(16,'内芯上端 16'),(15,'外面の継ぎ 15'),(14,'内芯下端 14')]:
        _,py=fn(6,yy);line(im,fn(6,yy),(x+640,py),MUTED,2);text(im,(x+655,py-16),label,22,MUTED)
    wrap(im,(x+30,y+490),'外面は上下とも幅2・奥行3u。内芯1×2×1uを各1u埋める。内芯の色や細い帯は完成図に出さない。',800,24)
    # 3 waist side M1 detail
    x=2060;y=250;text(im,(x+30,y+20),'03  胸郭 → 腰 → 骨盤',31,INK,True)
    text(im,(x+30,y+70),'M1 正面・33px/u（重なりを透視）',20,MUTED)
    fn=draw_section(im,c,['RC','PV','AB'],x+360,y+125+21*33,33,view='front')
    for yy,lab in [(17,'腰上端 17'),(16,'胸郭下端 16'),(15,'骨盤上端 15'),(14,'腰下端 14')]:
        _,py=fn(4,yy);line(im,fn(4,yy),(x+660,py),MUTED,2);text(im,(x+675,py-14),lab,20,MUTED)
    wrap(im,(x+30,y+490),'M1の例。腰の上下を各1u重ねる。完成外形で見える腰帯はY15→16。接合を全周の黒線にしない。',800,24)
    # 4 pelvis/legs front M1
    x=70;y=960;text(im,(x+30,y+20),'04  骨盤 → 左右の大腿',31,INK,True)
    text(im,(x+30,y+70),'M1 正面・50px/u（大腿下部は省略）',20,MUTED)
    fn=clipped_section(im,c,['TG_L','TG_R','PV'],x+35,y+125,800,335,x+400,y+125+16*50,50,'front')
    _,py=fn(4,13.5);line(im,fn(3.5,13.5),(x+650,py),MUTED,2);text(im,(x+665,py-15),'大腿上端 13.5',21,MUTED)
    _,py=fn(4,12);line(im,fn(3.5,12),(x+650,py),MUTED,2);text(im,(x+665,py-15),'骨盤下端 12',21,MUTED)
    wrap(im,(x+30,y+510),'大腿を1.5u差し込む。左右の脚の間隔1u。F1/F2では前腕と骨盤が側面で接するが、食い込まない。',800,24)
    # 5 knee/foot side
    x=1065;y=960;text(im,(x+30,y+20),'05  大腿 → 下腿 → 足',31,INK,True)
    # cropped per explicit image clip
    text(im,(x+30,y+70),'M1 側面・35px/u（大腿上部は省略）',20,MUTED)
    fn=clipped_section(im,c,['TG_L','SH_L','FT_L'],x+40,y+125,780,365,x+370,y+125+10*35,35,'side')
    for yy,label in [(7.5,'下腿上端 7.5'),(6.5,'大腿下端 6.5'),(2,'足上端 2'),(1.5,'下腿下端 1.5')]:
        py=y+125+350-yy*35
        endy=py+(30 if yy==1.5 else (-10 if yy==2 else 0))
        line(im,(x+450,py),(x+585,endy),MUTED,2);line(im,(x+585,endy),(x+620,endy),MUTED,2)
        text(im,(x+635,endy-14),label,19,MUTED)
    wrap(im,(x+30,y+510),'膝はY6.5→7.5を1u重ね、支点は7。足首は0.5u重ねる。膝蓋骨・球関節の別箱は作らない。',800,24)
    # 6 hand in front and side
    x=2060;y=960;text(im,(x+30,y+20),'06  手の箱 ＋ 親指',31,INK,True)
    text(im,(x+30,y+70),'左右の例は左手・70px/u（原本と同じ位置）',20,MUTED)
    for v,cc in [('front',x+260),('side',x+650)]:
        xx=cc-(5*70 if v=='front' else 0);gg=y+160+11*70
        draw_section(im,c,['HP_L','TH_L'],xx,gg,70,view=v)
        text(im,(cc,y+110),'正面' if v=='front' else '左側面 ←前',23,MUTED,False,'ma')
    wrap(im,(x+30,y+510),'手2×3×2u ＋ 親指1×2×1u。親指は前面へ0.5u出し、手へ0.5u埋める。残りの指はテクスチャ。',800,24)
    footer(im,im.sheet_name,'接続の確認は静止 P0 の幾何まで。曲げた時の隙間・貫通、制御方式、可動域は未検証。')
    save(im,im.sheet_name)

def chest_pivot():
    im=Image.new('RGB',(3000,1770),BG);im.sheet_name='06-chest-pivot.png'
    header(im,'LifeRP 01-01  /  女性の胸だけに使う回転', '胸の上後辺を支点に、同じ箱を +8° 回す',
           '左右各 3×3×2u ／ 胸郭へ1u埋込 ／ 側面は −Z（前）が左 ／ X軸回転 ／ 拡大図125px/u')
    for cid,x in [('F1',65),('F2',1535)]:
        c=CS[cid];br=next(p for p in c['parts'] if p['id']=='BR_L');rc=next(p for p in c['parts'] if p['id']=='RC')
        rect(im,(x,250,x+1400,1415),PAPER,radius=20)
        text(im,(x+35,270),f'{cid}  {c["title"]}',34,c['accent'],True)
        scale=125;cx=x+720;ground=365+22*scale
        # Only rib cage and chest; other body parts are deliberately omitted, not moved.
        fn=draw_section(im,c,['RC'],cx,ground,scale,'side')
        # before-rotation rectangle
        pts=[fn(z,y) for z,y in [(br['from'][2],17),(br['to'][2],17),(br['to'][2],20),(br['from'][2],20)]]
        for a,b in zip(pts,pts[1:]+pts[:1]):line(im,a,b,'#798D92',3,(12,10))
        draw_section(im,c,['BR_L'],cx,ground,scale,'side')
        # re-overlay the unrotated reference only where useful
        for a,b in zip(pts,pts[1:]+pts[:1]):line(im,a,b,'#667D83',2,(10,10))
        p=br['pivot'];px,py=fn(p[2],p[1]);ImageDraw.Draw(im).ellipse((px-11,py-11,px+11,py+11),fill='#BD554B')
        line(im,(px,py),(x+1060,py-88),'#BD554B',3)
        text(im,(x+1070,py-121),'回転支点 P',26,'#BD554B',True)
        text(im,(x+1070,py-79),f'(±1.5,20,{fmt(p[2])})',23,'#BD554B')
        # Exact rotation angle arc from downward to forward-downward in side projection.
        r=175;arc=[]
        for a in np.linspace(0,math.radians(8),32):arc.append((px-r*math.sin(a),py+r*math.cos(a)))
        ImageDraw.Draw(im).line(arc,fill='#BD554B',width=6)
        text(im,(px+18,py+155),'+8°',29,'#BD554B',True)
        line(im,(px,py),(px,py+228),'#BD554B',2,(6,8))
        line(im,(px,py),(px-228*math.sin(math.radians(8)),py+228*math.cos(math.radians(8))),'#BD554B',2)
        # Embed width at the upper rear reference.
        yy=ground-20.8*scale
        arrow(im,(cx+rc['from'][2]*scale,yy),(cx+br['to'][2]*scale,yy),c['accent'],3)
        text(im,((2*cx+(rc['from'][2]+br['to'][2])*scale)/2,yy-43),'回転前の埋込 1u',24,c['accent'],True,'ma')
        # Front/back labels and projected resulting corner positions.
        text(im,(x+130,1080),'← 前 −Z',27,MUTED,True)
        text(im,(x+1100,1080),'後 +Z →',27,MUTED,True)
        cs=corners(br);zmin=cs[:,2].min();ymin=cs[:,1].min();ymax=cs[:,1].max()
        rear=p[2]-3*math.sin(math.radians(8));embed=rear-rc['from'][2]
        text(im,(x+35,1150),f'回転後：Y {ymin:.3f} → {ymax:.3f}u ／ 前端 Z {zmin:.3f}u',26,INK,True)
        text(im,(x+35,1203),f'下後端の埋込 = 1 − 3 sin8° = {embed:.3f}u',27,c['accent'],True)
        text(im,(x+35,1260),'破線＝回転前　実線＝回転後　赤点＝左右に通る回転軸',24,MUTED)
        text(im,(x+35,1310),'胸の後面は胸郭内に残る。下面・上前端も同じ回転式で算出。',24,MUTED)
    text(im,(80,1460),'形のルール',29,INK,True)
    wrap(im,(80,1510),'胸を複数の細い斜面で丸めない。左右1箱ずつ、同じX角度。正面の中央に隙間を作らず、胸郭側へ埋める。F1/F2の胸箱寸法・角度は共通で、位置は胸郭の奥行きに合わせる。',2820,27)
    footer(im,im.sheet_name,'回転後の値は小数3桁表示。再現時は geometry.json の回転前座標・支点・8°を入力し、角を手で合わせない。')
    save(im,im.sheet_name)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--only',default='all');args=ap.parse_args()
    if args.only in ['all','overview']:overview()
    for n,cid in enumerate(CS,1):
        if args.only in ['all',cid]:individual(cid,n)
    if args.only in ['all','connections']:connections()
    if args.only in ['all','chest']:chest_pivot()
    bad=[b for b in TEXT_BOUNDS if b['bbox'][0]<0 or b['bbox'][1]<0 or b['bbox'][2]>b['canvas'][0] or b['bbox'][3]>b['canvas'][1]]
    (ROOT/'layout-check.json').write_text(json.dumps({'geometry_sha256':SHA,'text_items':len(TEXT_BOUNDS),'out_of_canvas':bad,'font':FONT,'rendering':'parallel-ray intersection of exact declared cuboids; no separately drawn body shapes','images':[p.name for p in sorted(OUT.glob('*.png'))]},ensure_ascii=False,indent=2)+'\n')
    print('out_of_canvas:',len(bad))
