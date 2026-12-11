#!/usr/bin/env python3
"""Original orthographic outline roughs for the independent shape axes.
These are illustrative 2D definitions, never measured bodies or bbmodel inputs.
No source images are copied. Units are diagram coordinates, not LifeRP u.
"""
from pathlib import Path
import json, math, hashlib
from PIL import Image, ImageDraw, ImageFont

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'figures'; OUT.mkdir(exist_ok=True)
W,H=2400,1780
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG='#f4f5f3'; INK='#22323d'; MUTED='#59666c'; LINE='#bcc5c8'; ROOT='#b36a41'; ACC='#087e8b'; BODY='#e4e8e9'; MOUND='#a6b6bd'; WHITE='#ffffff'
FONTS={}
def font(s,b=False):
    k=(s,b)
    if k not in FONTS:FONTS[k]=ImageFont.truetype(BOLD if b else FONT,s)
    return FONTS[k]
def text(d,xy,t,s=24,fill=INK,b=False,anchor=None):d.text(xy,t,font=font(s,b),fill=fill,anchor=anchor)
def wrap(d,t,x,y,maxw,s=24,fill=INK,lh=1.45):
    curr=''
    for c in t:
        if c=='\n' or d.textlength(curr+c,font=font(s))>maxw:
            text(d,(x,y),curr,s,fill);y+=s*lh;curr='' if c=='\n' else c
        else:curr+=c
    if curr:text(d,(x,y),curr,s,fill)
    return y+s*lh

def bezier(a,b,c,e,n=45):
    out=[]
    for i in range(n+1):
        t=i/n;v=1-t
        out.append((v*v*v*a[0]+3*v*v*t*b[0]+3*v*t*t*c[0]+t*t*t*e[0],v*v*v*a[1]+3*v*v*t*b[1]+3*v*t*t*c[1]+t*t*t*e[1]))
    return out

def dash(d,pts,color=ROOT,width=3,pattern=8):
    # Segment-independent small path samples keep dash positions reproducible.
    q=[]
    for a,b in zip(pts,pts[1:]):
        dist=math.dist(a,b);n=max(1,int(dist/2))
        for i in range(n):q.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
    for j in range(0,len(q),pattern*2):
        seg=q[j:j+pattern]
        if len(seg)>1:d.line(seg,fill=color,width=width)

def cross(d,x,y,size=7,color=ACC):
    d.line((x-size,y,x+size,y),fill=color,width=3);d.line((x,y-size,x,y+size),fill=color,width=3)

def arrow(d,a,b,color=ACC,width=3):
    d.line((a,b),fill=color,width=width)
    ang=math.atan2(b[1]-a[1],b[0]-a[0]);z=9
    p1=(b[0]-z*math.cos(ang-.5),b[1]-z*math.sin(ang-.5));p2=(b[0]-z*math.cos(ang+.5),b[1]-z*math.sin(ang+.5))
    d.polygon([b,p1,p2],fill=color)

DEFAULT=dict(spacing=1.35,root_width=2.0,root_top=2.80,root_bottom=0.0,apex_y=1.5,projection=1.0,upper=.65,lower=.65,sag=0.0,yaw=0.0,asym_height=0.0,asym_projection=0.0,size=1.0)
def parms(v):
    p=DEFAULT.copy();p.update(v.get('parameters',{}));return p

def side_curve(p):
    top=p['root_top'];bot=p['root_bottom'];a=p['apex_y'];pro=p['projection'];u=p['upper'];lo=p['lower'];s=p['sag']
    # Attachment endpoints and the foremost point are invariant except on their own axes.
    p1=bezier((0,top),(.03*pro,top-.35),((.20+.75*u)*pro,a+.55),(pro,a))
    p2=bezier((pro,a),((.3+.7*lo)*pro,a-.55),((.15+.55*lo)*pro,bot-.2-1.7*s),(0,bot))
    return p1+p2[1:]

def front_curve(p,side):
    c=side*p['spacing'];w=p['root_width'];top=p['root_top'];bot=p['root_bottom'];a=DEFAULT['apex_y'];s=p['sag'];shift=side*p['projection']*math.tan(math.radians(p['yaw']))
    # Teardrop-shaped diagram outline, never a circle or a rendered body surface.
    # The root stays in its place; the direction variant displaces the prominence.
    right=c+w/2;left=c-w/2
    points=bezier((c,top),(right,top),(right+shift*.55,a+.55),(right+shift*.55,a-.10))
    points+=bezier(points[-1],(right+shift*.3,bot-.35*s),(c+.32*w,bot-.6*s),(c,bot-.6*s))[1:]
    points+=bezier(points[-1],(c-.32*w,bot-.6*s),(left+shift*.3,bot-.35*s),(left+shift*.55,a-.10))[1:]
    points+=bezier(points[-1],(left+shift*.55,a+.55),(left,top),(c,top))[1:]
    return points

def root_front(p,side):
    q=p.copy();q.update(yaw=0,sag=0)
    return front_curve(q,side)

def panel(d,x,y,cw,ch,v):
    p=parms(v);scale=73.0;cy=y+ch-65;cx=x+232;sx=x+591
    d.rounded_rectangle((x,y,x+cw,y+ch),radius=13,fill=WHITE,outline=LINE,width=2)
    text(d,(x+cw/2,y+13),v['label'],27,b=True,anchor='mt')
    text(d,(x+16,y+15),'正面',20,MUTED);text(d,(x+cw-70,y+15),'真横',20,MUTED)
    F=lambda a:(cx+a[0]*scale,cy-a[1]*scale)
    S=lambda a:(sx-a[0]*scale,cy-a[1]*scale)
    torso=[(-2.95,3.15),(-2.95,.15),(-2.6,-.42),(2.6,-.42),(2.95,.15),(2.95,3.15)]
    d.polygon([F(a) for a in torso],fill=BODY)
    d.line([F(a) for a in torso[:3]],fill=LINE,width=3);d.line([F(a) for a in torso[3:]],fill=LINE,width=3)
    # A shared baseline and centerline clarify what has stayed fixed.
    dash(d,[F((0,-.4)),F((0,3.2))],LINE,2,4)
    dash(d,[F((-2.8,1.5)),F((2.8,1.5))],LINE,2,4)
    for side in [-1,1]:
        z=p.copy()
        if side==1:
            z['apex_y']+=z['asym_height'];z['projection']+=z['asym_projection']
        front=[F(a) for a in front_curve(z,side)]
        d.polygon(front,fill=MOUND);d.line(front,fill=INK,width=3)
        dash(d,[F(a) for a in root_front(z,side)],ROOT,3,5)
        ax=side*z['spacing']+side*z['projection']*math.tan(math.radians(z['yaw']))
        cross(d,*F((ax,z['apex_y'])))
        if p['yaw']:
            arrow(d,F((side*z['spacing'],z['apex_y']+.35)),F((ax,z['apex_y']+.35)))
        d.ellipse((F((side*z['spacing'],1.4))[0]-3,F((side*z['spacing'],1.4))[1]-3,F((side*z['spacing'],1.4))[0]+3,F((side*z['spacing'],1.4))[1]+3),fill=ROOT)
    # Side: exact 90-degree diagram view; no perspective or oblique foreshortening.
    d.polygon([S((0,-.42)),S((0,3.15)),S((-1.1,3.15)),S((-1.1,-.42))],fill=BODY)
    d.line([S((0,-.42)),S((0,3.15))],fill=LINE,width=3)
    d.line([S((-1.1,-.42)),S((-1.1,3.15))],fill=LINE,width=3)
    z=p.copy();z['apex_y']+=z['asym_height'];z['projection']+=z['asym_projection']
    pts=[S(a) for a in side_curve(z)]
    d.polygon(pts+[S((0,z['root_top']))],fill=MOUND);d.line(pts,fill=INK,width=4)
    dash(d,[S((0,0)),S((0,2.8))],ROOT,3,5)
    dash(d,[S((1.6,1.5)),S((-.8,1.5))],LINE,2,5)
    cross(d,*S((z['projection'],z['apex_y'])))
    for yy in [0,2.8]:
        pp=S((0,yy));d.rectangle((pp[0]-4,pp[1]-4,pp[0]+4,pp[1]+4),fill=ROOT)
    # Projection cue is independent of nipple detail: a geometric prominence marker.
    text(d,(x+18,y+ch-38),v.get('note',''),20,MUTED)


def draw_page(index,axes,title,subtitle):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    text(d,(60,38),'LifeRP 01-01 / BUST-CUBE-02',22,ACC,b=True)
    text(d,(60,77),title,44,b=True)
    text(d,(60,142),subtitle,26,MUTED)
    text(d,(60,184),'実線：形のラフ　　橙破線：付け根　　青＋：最前部の目印（身体の細部ではない）',23)
    start=240;rowh=470
    for row,axis in enumerate(axes):
        y=start+row*rowh
        text(d,(60,y),axis['title'],30,b=True)
        text(d,(60,y+45),'固定：'+axis['fixed'],23,MUTED)
        cw=730;gap=40
        for i,v in enumerate(axis['variants']):panel(d,60+i*(cw+gap),y+86,cw,336,v)
        text(d,(70,y+430),'見る箇所：'+axis['look'],22,ACC)
    if len(axes)==2:
        yy=1240
        d.rounded_rectangle((60,yy,2340,1635),radius=15,fill=WHITE,outline=LINE,width=2)
        if index==3:
            notes=[
                ('下側の厚みと垂れを分ける','上の段では、左と中央の青＋の高さ・最大出幅は同じ。中央だけ下側の輪郭が付け根下端より下へ回り込む。'),
                ('トップの高さも分ける','右は下側の垂れにトップ低下を加えた組み合わせ。中央との差が、トップ位置だけの追加になる。'),
                ('立方体へ移す段階','この曲線を立方体の面へ直接写さない。面加工なしの1立方体で独立した差が出なければ、候補表に再現不可として残す。')]
        else:
            notes=[
                ('左右差の指定','右の胸だけを変えた2例。正面図では見る側の右にある図形を変更し、真横はその変更側を示す。ゲーム側の左右名とは別の図上表示。'),
                ('サイズは形の名前に含めない','小・標準・大は造形用の系列。実寸、カップ数、体積の分類ではない。ここでは付け根を保ち、出幅だけを変える。'),
                ('比較ラフとモデルを区別する','曲線のラフは特徴の意味を整理するもの。保存する立方体の可否は、実頂点・断面・同条件レンダリングで別に判定する。')]
        for j,(h,t) in enumerate(notes):
            text(d,(90,yy+26+j*117),h,29,b=True)
            wrap(d,t,90,yy+69+j*117,2220,25,MUTED)
    text(d,(60,1693),'原作図：形態軸の定義用。実物計測・写真のトレース・Blockbench原本の図ではない。全パネル同縮尺。',22,MUTED)
    text(d,(60,1728),'成人・測定直立の模式図。無単位の図上比率で、サイズ／形／位置を別々に比較する。',22,MUTED)
    text(d,(2340,1710),f'{index:02d} / 04',24,MUTED,anchor='ra')
    p=OUT/f'taxonomy-{index:02d}.png';im.save(p,optimize=True)
    return {'file':str(p.relative_to(BASE)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'axis_ids':[a['id'] for a in axes]}

def main():
    data=json.loads((BASE/'data/shape-taxonomy.json').read_text())
    axes={a['id']:a for a in data['axes']}
    pages=[]
    for pg in data['pages']:
        pages.append(draw_page(pg['number'],[axes[a] for a in pg['axes']],pg['title'],pg['subtitle']))
    data['figures']=pages
    (BASE/'data/shape-taxonomy.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(pages,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
