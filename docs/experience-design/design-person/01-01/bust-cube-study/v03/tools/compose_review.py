#!/usr/bin/env python3
"""Japanese eight-page review, drawn from the two saved models and renders.

All appearance images use the recorded common cameras. Sections come directly
from cube vertices. The reference artwork is linked, never copied or traced.
"""
from __future__ import annotations
import hashlib, io, itertools, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import ConvexHull
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.utils import ImageReader

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
W,H=3200,2263
INK='#203541';MUTED='#536b76';TEAL='#087883';ORANGE='#a66526';RED='#aa433a'
BG='#edf3f5';BLUE='#347e9b';GREY='#87969f';GREEN='#568b74'
REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
PAGES=[];TEXT_RECORDS=[];SECTIONS=[]
MODELS={k:json.loads((HERE/'models'/f).read_text()) for k,f in {
 'current':'F-current__measurement.bbmodel','candidate':'F-attachment-candidate__measurement.bbmodel'}.items()}
ELEMENTS={k:{e['name']:e for e in m['elements']} for k,m in MODELS.items()}
MANIFEST=json.loads((HERE/'renders/render-manifest.json').read_text())
RENDERS={r['id']:r for r in MANIFEST['models']}
INPUT=json.loads((HERE/'data/design-input.json').read_text())

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def font(n,b=False):return ImageFont.truetype(BOLD if b else REG,n)
def text(im,xy,s,n=30,color=INK,b=False):
    d=ImageDraw.Draw(im);f=font(n,b);d.text(xy,s,font=f,fill=color)
    box=d.textbbox(xy,s,font=f)
    if box[0]<0 or box[1]<0 or box[2]>im.width or box[3]>im.height:
        raise ValueError(f'Text outside page/image: {s} / {box}')
    if im.size==(W,H):TEXT_RECORDS.append({'page':len(PAGES)+1,'text':s,'bbox_px':box})
def center(im,x,y,s,n=30,color=INK,b=False):
    width=ImageDraw.Draw(im).textlength(s,font=font(n,b));text(im,(x-width/2,y),s,n,color,b)
def para(im,xy,s,width,n=30,color=INK,b=False,leading=None):
    d=ImageDraw.Draw(im);f=font(n,b);x,y=xy;line='';leading=leading or n+14
    for ch in s+'\n':
        if ch=='\n' or (line and d.textlength(line+ch,font=f)>width):
            text(im,(x,y),line,n,color,b);y+=leading;line='' if ch=='\n' else ch
        else:line+=ch
    return y
def box(im,rect,fill=BG):ImageDraw.Draw(im).rounded_rectangle(rect,14,fill=fill)
def title(head,sub):
    im=Image.new('RGB',(W,H),'white')
    text(im,(55,25),'LifeRP 01-01 / BUST-CONNECTION v03',28,TEAL,True)
    text(im,(55,77),head,50,INK,True)
    para(im,(55,153),sub,W-110,29,MUTED,leading=40)
    return im
def finish(im,slug,head):
    d=ImageDraw.Draw(im);d.line((55,2188,W-55,2188),fill='#cbdade',width=2)
    text(im,(55,2205),'成人女性・測定直立 / 接続の比較候補 / 正式採用なし / 2026-12-12',24,MUTED)
    text(im,(W-180,2201),f'{len(PAGES)+1:02d} / 08',27,TEAL,True)
    path=HERE/'figures'/f'review-{len(PAGES)+1:02d}-{slug}.jpg';path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path,quality=95,subsampling=0,optimize=True)
    PAGES.append({'page':len(PAGES)+1,'title_ja':head,'path':str(path.relative_to(HERE)),'sha256':sha(path)})
def picture(kind,view,size):
    rec=RENDERS[kind]['views'][view];p=HERE/'renders'/rec['image']
    assert sha(p)==rec['image_sha256']
    im=Image.open(p).convert('RGBA').resize(size,Image.Resampling.LANCZOS)
    bg=Image.new('RGBA',size,BG);bg.alpha_composite(im);return bg.convert('RGB')
def image_panel(im,kind,view,xy,size,label=None):
    x,y=xy;im.paste(picture(kind,view,size),(x,y))
    if label:text(im,(x+15,y+12),label,28,TEAL,True)
def matrix(e):
    x,y,z=np.radians(e.get('rotation',[0,0,0]));cx,sx=np.cos(x),np.sin(x);cy,sy=np.cos(y),np.sin(y);cz,sz=np.cos(z),np.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def vertices(e):
    o=np.array(e['origin']);v=np.array(list(itertools.product(*zip(e['from'],e['to']))))
    return (v-o)@matrix(e).T+o
def polygon(e,axis,value):
    v=vertices(e);pts=[]
    for i in range(8):
        if abs(v[i,axis]-value)<1e-10:pts.append(np.delete(v[i],axis))
        for j in range(i+1,8):
            if (i^j) not in [1,2,4]:continue
            a,b=v[i],v[j];da,db=a[axis]-value,b[axis]-value
            if da*db<0:
                p=a+(b-a)*(-da)/(db-da);pts.append(np.delete(p,axis))
    if len(pts)<3:return []
    unique=np.unique(np.round(pts,12),axis=0)
    if len(unique)<3:return []
    return unique[ConvexHull(unique).vertices].tolist()
def clip(poly,axis,value,greater):
    if not poly:return []
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        a,b=np.array(a),np.array(b);ia=a[axis]>=value if greater else a[axis]<=value;ib=b[axis]>=value if greater else b[axis]<=value
        if ia:result.append(a.tolist())
        if ia!=ib:result.append((a+(b-a)*(value-a[axis])/(b[axis]-a[axis])).tolist())
    return result
def section(kind,x=1.55,size=(980,820),labels=True):
    iw,ih=size;im=Image.new('RGBA',size,'white');d=ImageDraw.Draw(im)
    ppu=min((iw-180)/5.6,(ih-145)/5.9);ox=iw*.65;oy=55
    def xy(y,z):return (ox-z*ppu,oy+(22.15-y)*ppu)
    for yy in [17,18,19,20,21,22]:
        a,b=xy(yy,-2.8),xy(yy,2.1);d.line((*a,*b),fill='#e1e8eb',width=1)
        text(im,(30,a[1]-14),str(yy),21,MUTED)
    for zz in [-2,-1,0,1,2]:
        a,b=xy(16.5,zz),xy(22.15,zz);d.line((*a,*b),fill='#e7edf0',width=1)
        text(im,(b[0]-12,20),str(zz),20,MUTED)
    polys={n:polygon(ELEMENTS[kind][n],0,x) for n in ['chest','abdomen','breast_R']}
    layer=Image.new('RGBA',size);dl=ImageDraw.Draw(layer)
    colors={'abdomen':(143,158,166,105),'chest':(62,139,169,88),'breast_R':(224,160,86,130)}
    for n in ['abdomen','chest','breast_R']:
        p=[xy(*q) for q in polys[n]]
        if p:dl.polygon(p,fill=colors[n])
    im=Image.alpha_composite(im,layer);d=ImageDraw.Draw(im)
    for n,col in [('abdomen',GREY),('chest',BLUE),('breast_R',ORANGE)]:
        p=[xy(*q) for q in polys[n]]
        if p:d.line(p+p[:1],fill=col,width=4)
    a,b=xy(18.2,-2.8),xy(18.2,2.1)
    for xx in range(round(b[0]),round(a[0]),20):d.line((xx,a[1],xx+10,a[1]),fill='#b8504a',width=2)
    # Crop only the lower abdomen continuation, leaving a white caption band.
    d.rectangle((0,ih-145,iw,ih),fill='white')
    if labels:
        text(im,(40,ih-133),'胴の下部は省略' if polys['abdomen'] else 'このX断面に胴はない',20,MUTED)
        text(im,(iw-330,ih-100),'破線：胸郭下端 Y=18.20',20,RED)
        text(im,(40,ih-70),'青：胸郭　灰：胴　橙：バスト',23,MUTED)
        text(im,(iw-255,ih-45),'前（-Z）→',22,INK,True)
    if abs(x-1.55)<1e-8:
        p=ELEMENTS[kind]['breast_R']['origin'];q=xy(p[1],p[2]);d.ellipse((q[0]-6,q[1]-6,q[0]+6,q[1]+6),fill=TEAL)
        projected=abs(p[0]-x)>1e-8
        text(im,(q[0]+10,q[1]-34),'投影P' if projected else 'P',18 if projected else 25,TEAL,True)
    text(im,(40,ih-38),f'実断面 X={x:.2f}u / 同縮尺',23,MUTED)
    SECTIONS.append({'kind':kind,'plane_axis':'X','plane_u':x,'polygons_yz_u':polys})
    return im.convert('RGB')
def horizontal(kind,y=18.05,size=(1400,660)):
    iw,ih=size;im=Image.new('RGBA',size,'white');d=ImageDraw.Draw(im);ppu=min((iw-180)/7.5,(ih-150)/4.2)
    def xy(x,z):return (iw/2+x*ppu,ih/2+z*ppu)
    layer=Image.new('RGBA',size);dl=ImageDraw.Draw(layer)
    polys={n:polygon(ELEMENTS[kind][n],1,y) for n in ['abdomen','breast_R','breast_L']}
    for n,col in [('abdomen',(143,158,166,100)),('breast_R',(224,160,86,140)),('breast_L',(224,160,86,140))]:
        p=[xy(*q) for q in polys[n]]
        if p:dl.polygon(p,fill=col)
    im=Image.alpha_composite(im,layer);d=ImageDraw.Draw(im)
    for n,col in [('abdomen',GREY),('breast_R',ORANGE),('breast_L',ORANGE)]:
        p=[xy(*q) for q in polys[n]]
        if p:d.line(p+p[:1],fill=col,width=4)
    for xx in [-3.1,-2.45,0,2.45,3.1]:
        q=xy(xx,1.45);text(im,(q[0]-30,q[1]),f'{xx:g}',21,MUTED)
    center(im,iw/2,30,f'水平実断面 Y={y:.2f}u（胸郭下端18.20uより下）',27,INK,True)
    center(im,iw/2,ih-58,'灰：胴の範囲 / 橙：バスト / 前は上（-Z）',24,MUTED)
    SECTIONS.append({'kind':kind,'plane_axis':'Y','plane_u':y,'polygons_xz_u':polys})
    return im.convert('RGB')
def bullet_block(im,xy,heading,body,width=840,n=30):
    x,y=xy;text(im,(x,y),heading,n+4,TEAL,True)
    return para(im,(x,y+58),body,width,n,INK,leading=n+15)
def table(im,xy,headers,rows,widths,rowh=65,n=27):
    x,y=xy;d=ImageDraw.Draw(im);total=sum(widths)
    d.rectangle((x,y,x+total,y+rowh),fill='#deecef')
    off=x
    for h,w in zip(headers,widths):text(im,(off+15,y+14),h,n,TEAL,True);off+=w
    y+=rowh
    for i,row in enumerate(rows):
        d.rectangle((x,y,x+total,y+rowh),fill='#f2f6f7' if i%2==0 else 'white')
        off=x
        for s,w in zip(row,widths):text(im,(off+15,y+14),str(s),n,INK);off+=w
        y+=rowh
    return y

def page1():
    im=title('胸郭・バスト・胴の接続を、2体で比較する','B-F2 v17の胸郭・胴を固定。出幅0.64u・測定直立・同じカメラと照明。底面と、奥へ抜ける隙間を分けて見る。')
    xs=[60,850,1640,2430]
    for x,h in zip(xs,['正面','真横','斜め下','中央の実断面']):center(im,x+350,235,h,32,INK,True)
    for i,kind in enumerate(['current','candidate']):
        y=300+i*865
        box(im,(55,y,3145,y+70), '#edf3f5' if i==0 else '#e6f2ef')
        text(im,(80,y+14),'現行 v02 / 2.40u立方体・X=-15°' if i==0 else '修正候補 v03 / 3.10u立方体・X=+15°',34,TEAL,True)
        for x,v in zip(xs[:3],['front','side','under']):image_panel(im,kind,v,(x,y+85),(700,700))
        im.paste(section(kind,size=(700,700)),(xs[3],y+85))
        note='小さな矩形が胸郭前に残る。下端付近には最大0.018834uの微小な隙間もある。' if i==0 else '側面の斜面と広い接合が連続。下面は残す。左右が一続きの帯に見えるため、外観はレビュー待ち。'
        para(im,(80,y+793),note,3000,27,INK,leading=34)
    finish(im,'pair','現行と修正候補の4方向比較')

def page2():
    im=title('正面と真横｜出幅を変えず、付け根の取り方を変える','胸郭6.20×3.60×3.20u、胴4.90×3.00×2.00uは共通。正面の最前辺は左右とも水平。')
    for i,kind in enumerate(['current','candidate']):
        y=280+i*900
        image_panel(im,kind,'front',(55,y),(820,820),'現行・正面' if i==0 else '候補・正面')
        image_panel(im,kind,'side',(910,y),(820,820),'現行・真横' if i==0 else '候補・真横')
    x=1800
    table(im,(x,280),['量','現行','候補'],[
      ['左右各立方体の一辺','2.40u','3.10u'],['X回転','-15°','+15°'],['胸郭前面からの出幅','0.640u','0.640u'],
      ['最前辺の高さ Y','20.6200','18.7056'],['胸郭前面の接合幅／片側','2.400u','3.100u'],
      ['胸郭外側の余白／片側','0.500u','0u'],['バスト最下端 Y','18.3018','17.9033'],
      ['胸郭下端・胴上端 Y','18.2000','18.2000']], [650,310,310],rowh=82,n=27)
    bullet_block(im,(x,1080),'変更したのは、左右の胸の箱だけ','現行と候補の胸以外27要素、姿勢、埋め込み無地画像、アウトライナーは同一。B-F2 v17との胸郭・胴の寸法照合も行った。',1260,31)
    bullet_block(im,(x,1365),'小さめを、箱の縮小で作らない','候補では箱を3.10uへ戻し、胸郭の横幅に届かせた。小ささに関わる前方出幅は0.64u（40mm）のまま。最前辺の高さ・見える面の向きは接続変更に伴って変わる。',1260,31)
    bullet_block(im,(x,1695),'下端を揃える旧条件は使わない','候補の最下端は17.9033u、胴の始まりは18.2000u。同じ高さに揃えず、下へ出た部分の接合を断面で検証する。',1260,31)
    finish(im,'front-side','正面と真横の同条件比較')

def page3():
    im=title('斜め下｜見える底面と、接続の隙間を区別する','底面・段差の露出は許容。候補の中央は胴に入り、左右の外側は胸郭へ連続する下面として残る。')
    for i,kind in enumerate(['current','candidate']):
        y=280+i*900
        image_panel(im,kind,'under',(55,y),(820,820),'現行・斜め下' if i==0 else '候補・斜め下')
        image_panel(im,kind,'oblique',(910,y),(820,820),'現行・斜め前' if i==0 else '候補・斜め前')
    x=1800
    bullet_block(im,(x,310),'1｜上側は、胸郭の面へ戻る','候補の上側外面は、最前辺から胸郭前面へ斜めに戻る。胸郭前面での接合は片側3.10×2.56u。狭い一点・一辺だけで接している配置ではない。',1260,32)
    bullet_block(im,(x,680),'2｜底面は消さずに残す','胸の張り出しと、奥へ引いた胴の間に見える下面を維持。下面が見えること自体を不合格にはしていない。',1260,32)
    bullet_block(im,(x,1005),'3｜暗い境界を、空洞と即断しない','画像は同一照明。実際の隙間の有無は4・5頁の原本断面と連続区間で確認する。現行にある微小な下端の隙間も、画像の大きな陰影とは別に記録する。',1260,32)
    bullet_block(im,(x,1400),'4｜左右0.65uの下面を確認する','胴の幅は胸郭より細い。候補の左右外側には、下へ最大0.296709u出る段差が残る。X=2.80uの断面で胸郭への連続を確認する。',1260,32)
    box(im,(1780,1805,3100,2105),'#fff3e6')
    para(im,(1810,1835),'外観の残り：左右の箱がX=0で接するため、無地では中央の溝がなく、横長の一続きの面に見える。接続成立だけで外観を採用しない。',1250,31,ORANGE,True,leading=47)
    finish(im,'under','斜め下と斜め前の底面確認')

def page4():
    im=title('実断面｜中央の埋まりと、外側の段差を確認する','保存したbbmodelの頂点をX平面で切断。青＝胸郭、灰＝胴、橙＝バスト。破線Y=18.20uは胸郭下端・胴上端。')
    for row,kind in enumerate(['current','candidate']):
        yy=295+row*905
        for col,x in enumerate([1.55,2.80]):
            xx=55+col*1030
            center(im,xx+490,yy-50,('現行' if row==0 else '候補')+(' / 中央 X=1.55u' if col==0 else ' / 外側 X=2.80u'),31,TEAL,True)
            im.paste(section(kind,x,size=(980,820)),(xx,yy))
    x=2180
    bullet_block(im,(x,310),'中央：胸郭の下でも胴と重なる','候補の胸郭下端より下の部分は、Z=-0.352963〜+0.833873u。胴のZ=-1〜+1uの内側に全て収まる。',920,31)
    bullet_block(im,(x,660),'外側：下面は胸郭へつながる','現行ではX=2.80uに胸の箱がない。候補では胸の下角が見えるが、上へたどると胸郭に連続する。裏へ抜ける分離した板ではない。',920,31)
    bullet_block(im,(x,1065),'P：重なり断面の面積重心','支点は候補と胸郭の交差多角形から計算した。\n右P=(1.55, 19.870351, -0.217097)u。\n左はXのみ鏡像。作例の隠れた支点を推測していない。',920,31)
    bullet_block(im,(x,1530),'背面への突き抜けなし','候補の最大Zは1.556709u。胸郭背面1.600000uより0.043291u内側。余裕が小さいため、別サイズ・別角度・薄い胸郭へ自動適用しない。',920,31)
    finish(im,'sections','中央と外側の実断面')

def gap_zoom(size=(1430,850)):
    iw,ih=size;im=Image.new('RGBA',size,'white');d=ImageDraw.Draw(im)
    poly=polygon(ELEMENTS['current']['breast_R'],0,1.55)
    ymin=18.294; ymax=18.319; zmin=-1.641; zmax=-1.583
    # One isotropic scale, explicitly much larger than the other sections.
    ppu=min((iw-200)/(zmax-zmin),(ih-230)/(ymax-ymin))
    ox=iw-120;oy=120
    def xy(y,z):return (ox-(z-zmin)*ppu,oy+(ymax-y)*ppu)
    window=poly[:]
    for ax,lo,hi in [(0,ymin,ymax),(1,zmin,zmax)]:window=clip(clip(window,ax,lo,True),ax,hi,False)
    layer=Image.new('RGBA',size);dl=ImageDraw.Draw(layer)
    q1,q2=xy(ymax,-1.6),xy(ymin,zmax)
    dl.rectangle((min(q1[0],q2[0]),min(q1[1],q2[1]),max(q1[0],q2[0]),max(q1[1],q2[1])),fill=(62,139,169,90))
    if window:dl.polygon([xy(*q) for q in window],fill=(224,160,86,130))
    im=Image.alpha_composite(im,layer);d=ImageDraw.Draw(im)
    if window:
        p=[xy(*q) for q in window];d.line(p+p[:1],fill=ORANGE,width=4)
    a,b=xy(ymax,-1.6),xy(ymin,-1.6);d.line((*a,*b),fill=BLUE,width=4)
    yb=18.301778016906233;zb=-1.6188342917539496
    a,b=xy(yb,zb),xy(yb,-1.6);d.line((*a,*b),fill=RED,width=5)
    text(im,(70,25),'現行の下端を拡大（縦横は同じ倍率）',31,INK,True)
    text(im,(70,ih-165),'赤線：最大の前後隙間 0.018834u',29,RED,True)
    text(im,(70,ih-115),'高さの範囲 Y=18.301778〜18.306825u',26,MUTED)
    text(im,(70,ih-68),'拡大図の縮尺は他の断面と異なる。前（-Z）→',25,MUTED)
    return im.convert('RGB')

def page5():
    im=title('下側の検証｜微小な現行の隙間も、丸めずに残す','現行の下端には最大0.018834uの前後隙間。候補は中央の下部が胴に内包され、左右の下面も胸郭へ連続する。')
    im.paste(gap_zoom(),(55,285))
    box(im,(1565,285,3135,1125))
    bullet_block(im,(1600,325),'現行の新しい診断','胸全体が胸郭と交差しているだけでは、局所的な隙間ゼロを保証できない。今回、下端のごく短い区間を別に検出した。0.018834uは約1.18mm、区間の高さ0.005047uは約0.32mm。',1490,32)
    bullet_block(im,(1600,700),'候補は、下面の点列を連続で確認','胸郭の下へ出るY=17.903291〜18.20uについて、下面の直線2辺からZ区間を解析的に計算。中央では全区間が胴内に入り、前後に離れた区間はない。',1490,32)
    im.paste(horizontal('current',size=(1480,680)),(55,1210))
    im.paste(horizontal('candidate',size=(1480,680)),(1645,1210))
    center(im,795,1160,'現行 / この高さに胸の箱はない',31,TEAL,True)
    center(im,2385,1160,'候補 / 中央は胴内、外側は下面の段差',31,TEAL,True)
    para(im,(75,1930),'中央（|X|≤2.45u）：下部は胴の奥行き内に全て含まれる。胴前面に対する余裕0.647037u、胴背面に対する余裕0.166127u。',3000,31,INK,leading=46)
    para(im,(75,2040),'外側（2.45<|X|≤3.10u）：胴は存在しないが、上方向に胸郭へ連続。これは許容された露出下面であり、胸と胴の間を横切る空洞ではない。',3000,31,INK,leading=46)
    finish(im,'lower-join','現行の微小隙間と候補の下側接合')

def page6():
    im=title('編集原本｜2体の全身と、再現する座標','原本は各29箱。左右のバスト以外27箱は同一。単位1m=16u。表示値は丸め、原本JSONは計算精度を保持する。')
    specs=[('current','full-front','現行・全身正面'),('candidate','full-front','候補・全身正面'),('current','full-side','現行・全身真横'),('candidate','full-side','候補・全身真横')]
    for i,(k,v,lab) in enumerate(specs):
        x=55+i*485;image_panel(im,k,v,(x,330),(455,715));center(im,x+227,275,lab,28,TEAL,True)
    x=2060
    bullet_block(im,(x,310),'固定した標準形状','胸郭：X±3.10、Y18.20〜21.80、Z±1.60u。\n胴：X±2.45、Y15.20〜18.20、Z±1.00u。\n腰までの接続と、全身の姿勢も保持。',1060,30)
    bullet_block(im,(x,660),'候補の出幅と下端','胸郭前面Z=-1.60u、最前辺Z=-2.24u。差は0.64u。\n最下端Y=17.903291uは胴上端18.20uと一致しない。',1060,30)
    rows=[]
    for side in ['R','L']:
        e=ELEMENTS['candidate']['breast_'+side]
        for field,lab in [('from','from'),('to','to'),('origin','支点P')]:rows.append([('右' if side=='R' else '左')+' / '+lab]+[f'{v:.9f}' for v in e[field]])
    table(im,(70,1150),['候補の入力','X [u]','Y [u]','Z [u]'],rows,[620,800,800,800],rowh=83,n=29)
    table(im,(70,1800),['共通回転・寸法','値','注意'],[
      ['回転 (X,Y,Z)','(+15, 0, 0)°','Rz @ Ry @ Rx。正面の最前辺は水平。'],
      ['立方体の一辺','左右各3.10u','追加箱・角削り・元原本のメッシュ化なし。'],
      ['保存する原本','現行1体 + 候補1体','標準B-F2 v17、既存BODY-R5、v02は保持。']], [620,800,1600],rowh=82,n=28)
    finish(im,'coordinates','全身と再現用座標')

def page7():
    im=title('判定｜接続は成立。左右の見え方は、まだ採用しない','形状の検証、無地の外観、正式採用、動作中の成立を別に扱う。今回の2体からサイズ・離れ型・下がり型へ広げない。')
    image_panel(im,'candidate','front',(70,300),(1040,1040),'候補・無地の正面')
    image_panel(im,'candidate','under',(70,1370),(720,720),'候補・斜め下')
    x=1200
    table(im,(x,300),['確認した条件','今回の結果'],[
      ['左右各1個の立方体','成立。各3.10u、面・角は削らない。'],
      ['胸郭・胴・出幅・姿勢の固定','成立。標準寸法と他27箱を照合。'],
      ['上側の広い接合・斜面','成立。接合面は片側7.936u²。'],
      ['底面と奥の隙間の区別','候補の隙間0。露出下面は残る。'],
      ['背面への突き抜け','なし。背面余裕0.043291u。'],
      ['最前の辺の水平性','左右とも両端Y差0。'],
      ['左右の膨らみの読み分け','未解決。無地では中央の溝が出ない。'],
      ['サイズ・離れ型・下がり型','未展開。2体の外観レビューを先に行う。']], [770,1110],rowh=85,n=28)
    bullet_block(im,(x,1140),'一続きの帯に見える理由','左右がX=0で接し、Y/Z位置と角度が同じため、外側の輪郭は幅6.20uの一つの回転した直方体と同じになる。数値上の接続成立を、自然な左右の形の合格へ読み替えない。',1840,32)
    bullet_block(im,(x,1515),'表示と原本を区別する','側面では胸郭と胸の面が同一平面で重なる。図版は両モデルとも、6つの胴体固体の正確な和集合を一時的に描画し、内部の重複面だけを除去した。元のbbmodelは29箱のままで、空洞を埋める補助形状は加えていない。',1840,30)
    para(im,(x,1875),'Blockbench GUIでの手動インポート、ゲーム上の共面ちらつき、動作・服の接触は未確認。描画の重複面対策を、実装時の解決済み条件にはしない。',1840,30,ORANGE,True,leading=44)
    finish(im,'decision','条件別の判定と未解決の外観')

def page8():
    im=title('出典・保存・検証｜今回の2体に範囲を限定する','参照動画の見え方を、作例の寸法や支点へ置き換えない。現行の比較原本から差分を保存する。')
    box(im,(60,270,3140,880))
    text(im,(95,300),'見え方の参考：BiNdi_「Halloween-girl」とユーザー添付動画',38,TEAL,True)
    para(im,(95,375),'動画4.0秒：底面・段差が見え、胴は奥にある。7.5秒：上胸部から前の辺へ向かう斜面が読める。腕・髪・衣装で隠れた内部接合は確定できないため、LifeRPの支点と接触は4〜6頁の断面・座標から決めた。',2980,32,INK,leading=47)
    para(im,(95,565),'https://sketchfab.com/3d-models/halloween-girl-def384fa5f564903bc6646b6126509ef',2980,28,TEAL)
    para(im,(95,640),'添付：2026-12-12 00-30-50.mp4 / 15.283333秒 / 1920×1080 / 60fps\nモデル・テクスチャは取り込まず、動画やその画面も本資料へ転載していない。時刻別の観察と動画SHA-256はsources.md・data/reference-observations.jsonに記録。',2980,29,MUTED,leading=43)
    x=85
    bullet_block(im,(x,970),'修正元と保持した版','現行：BUST-PIVOT v02 / ebe8e344d66fbc4ab3d2b01587f68d6b03373110。\n比較元はF-pivot-preserved__measurement.bbmodelの同一バイトコピー。\n標準B-F2 v17と既存BODY-R5、v01・v02の原本・図版・PDFは保持。',3000,31)
    bullet_block(im,(x,1250),'数値検証と図版','生成処理を使わない独立検証で、保存JSONの寸法・回転後頂点・局所隙間・背面余裕・重心支点・非変更要素を確認。図版はBlender 4.3.2 / Cycles CPU / 32 samples / seed 0 / denoiseなし。共通カメラと光源、描画入力のハッシュはrender-manifest.jsonに保存。',3000,31)
    bullet_block(im,(x,1580),'編集・再現するファイル','編集原本：models/内の2つのbbmodel。\n数値台帳：data/parameters.csv、independent-verification.json。\n再現手順：tools/README.md。PDF全頁の描画・目視・配布物ハッシュ・固定版の再取得はpublication-audit.mdに追記する。',3000,31)
    para(im,(85,1930),'現在地：接続検証を済ませた1候補の外観レビュー。中央が一続きに見える点は未解決。サイズ差・離れ型・下がり型、標準への反映、正式採用、01-02、MOD実装には進めていない。',3000,32,ORANGE,True,leading=48)
    finish(im,'sources','出典・保存原本・検証範囲')

def main():
    for k,row in RENDERS.items():
        assert sha(REPO/row['model_path'])==row['source_sha256']
        assert all(v['clipped_vertex_count']==0 for v in row['views'].values())
    for f in [page1,page2,page3,page4,page5,page6,page7,page8]:f()
    pdf=HERE/'review.pdf';c=canvas.Canvas(str(pdf),pagesize=landscape(A3),pageCompression=1)
    c.setTitle('LifeRP 01-01 胸郭・バスト・胴の接続比較 v03');c.setAuthor('LifeRP design review')
    pw,ph=landscape(A3)
    for row in PAGES:
        image=Image.open(HERE/row['path']).resize((2800,1980),Image.Resampling.LANCZOS)
        b=io.BytesIO();image.save(b,format='JPEG',quality=94,subsampling=0,optimize=True);b.seek(0)
        c.drawImage(ImageReader(b),0,0,width=pw,height=ph)
        if row['page']==8:
            c.linkURL('https://sketchfab.com/3d-models/halloween-girl-def384fa5f564903bc6646b6126509ef',(30,ph*(1-620/H),pw-30,ph*(1-560/H)),relative=0)
        c.showPage()
    c.save()
    report={'edition':'P01-01-BUST-CONNECTION-v03','pages':PAGES,'pdf':{'path':'review.pdf','bytes':pdf.stat().st_size,'sha256':sha(pdf)},
      'layout':{'size_px':[W,H],'pdf_page':'A3 landscape','text_extents_checked':True,'text_blocks':len(TEXT_RECORDS)},
      'render_manifest_sha256':sha(HERE/'renders/render-manifest.json')}
    (HERE/'data/page-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    (HERE/'data/section-records.json').write_text(json.dumps(SECTIONS,ensure_ascii=False,indent=2)+'\n')
    (HERE/'data/layout-records.json').write_text(json.dumps(TEXT_RECORDS,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report['pdf']))

if __name__=='__main__':main()
