#!/usr/bin/env python3
"""Exact saved-model renders and plane intersections, with Japanese labels."""
from pathlib import Path
import json,math,itertools,hashlib
import numpy as np
from scipy.spatial import ConvexHull
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parents[1]
W=2480
BG='#eff3f4';INK='#20323d';MUTED='#536774';ACC='#0d7482';RED='#a23f38'
REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
KEYS=['v03','front','outward','downward']
NAMES=['v03｜不採用の比較元','A｜正面向き','B｜左右に8°外向き','C｜15°下向き']
TEXT=[]
def font(n,b=False):return ImageFont.truetype(BOLD if b else REG,n)
def text(im,xy,s,n=28,col=INK,b=False):
    d=ImageDraw.Draw(im);bb=d.textbbox(xy,s,font=font(n,b))
    assert 0<=bb[0] and 0<=bb[1] and bb[2]<=im.width and bb[3]<=im.height,(s,bb,im.size)
    d.text(xy,s,font=font(n,b),fill=col);TEXT.append({'text':s,'bbox':bb})
def wrap(im,xy,s,width,n=28,col=INK,b=False,line=40):
    d=ImageDraw.Draw(im);x,y=xy;row=''
    for c in s+'\n':
        if c=='\n' or d.textlength(row+c,font=font(n,b))>width:
            text(im,(x,y),row,n,col,b);y+=line;row='' if c=='\n' else c
        else:row+=c
    return y
def save(im,name):
    out=HERE/'figures'/name;out.parent.mkdir(parents=True,exist_ok=True);im.save(out,optimize=True)
    return {'file':'figures/'+name,'size_bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'width':im.width,'height':im.height}
def mat(e):
    x,y,z=np.radians(e.get('rotation',[0,0,0]));cx,sx=np.cos(x),np.sin(x);cy,sy=np.cos(y),np.sin(y);cz,sz=np.cos(z),np.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def verts(e):
    p=np.array(e['origin']);v=np.array(list(itertools.product(*zip(e['from'],e['to']))));return (v-p)@mat(e).T+p
def section(e,axis,value):
    v=verts(e);pts=[]
    for i in range(8):
        if abs(v[i,axis]-value)<1e-10:pts.append(np.delete(v[i],axis))
        for j in range(i+1,8):
            if i^j not in [1,2,4]:continue
            a,b=v[i],v[j];da,db=a[axis]-value,b[axis]-value
            if da*db<0:pts.append(np.delete(a+(b-a)*(-da)/(db-da),axis))
    if len(pts)<3:return []
    u=np.unique(np.round(pts,12),axis=0)
    return u[ConvexHull(u).vertices].tolist() if len(u)>2 else []
def get_models():
    out={'v03':json.loads((HERE.parent/'v03/models/F-attachment-candidate__measurement.bbmodel').read_text())}
    for k in KEYS[1:]:out[k]=json.loads((HERE/'working-models'/f'F-{k}__measurement.bbmodel').read_text())
    return {k:{e['name']:e for e in m['elements']} for k,m in out.items()}
def sec_panel(elements,axis,val,w=580,h=540):
    im=Image.new('RGB',(w,h),'white');d=ImageDraw.Draw(im)
    if axis==0:
        ppu=75
        def xy(a,b):return (w*.60-b*ppu,48+(22.3-a)*ppu)
        relevant=['abdomen','chest','breast_R']
        for y in [17,18,19,20,21,22]:
            a=xy(y,-2.8);b=xy(y,1.9);d.line((*a,*b),fill='#e4e9ec');text(im,(8,a[1]-11),str(y),20,MUTED)
        for z in [-2,-1,0,1]:
            a=xy(16.6,z);b=xy(22.4,z);d.line((*a,*b),fill='#edf0f2');text(im,(b[0]-10,10),str(z),19,MUTED)
        text(im,(w-105,8),'＋Z＝奥',20,MUTED)
        text(im,(20,h-36),'真横断面 X＝1.60u',24,ACC,True)
    else:
        ppu=67
        def xy(a,b):return (w/2+a*ppu,60+(b+2.8)*ppu)
        relevant=['chest','breast_R','breast_L']
        for x in [-3,-2,-1,0,1,2,3]:
            a=xy(x,-2.8);b=xy(x,2);d.line((*a,*b),fill='#edf0f2');text(im,(a[0]-7,28),str(x),18,MUTED)
        for z in [-2,-1,0,1]:
            a=xy(-3.6,z);b=xy(3.6,z);d.line((*a,*b),fill='#e4e9ec')
        text(im,(22,415),'上側が前（−Z）／中央の奥は胸郭',21,MUTED)
        text(im,(20,h-36),'水平断面 Y＝19.80u',24,ACC,True)
    colors={'chest':('#d1e6ed','#4085a0'),'abdomen':('#dce3e6','#8799a3'),'breast_R':('#ecd3ab','#af8039'),'breast_L':('#e4c8a4','#af8039')}
    for n in relevant:
        p=section(elements[n],axis,val)
        if p:
            pts=[xy(*q) for q in p];d.polygon(pts,fill=colors[n][0]);d.line(pts+pts[:1],fill=colors[n][1],width=3)
    # Draw chest outline again so overlap and backdrop are explicit.
    p=section(elements['chest'],axis,val)
    if p:
        pts=[xy(*q) for q in p];d.line(pts+pts[:1],fill=colors['chest'][1],width=2)
    return im
def main():
    render_dir=HERE/'analytic-renders'
    manifest=json.loads((render_dir/'render-manifest.json').read_text());renders={r['id']:r for r in manifest['models']}
    rows=json.loads((HERE/'data/orientation-input.json').read_text())['models'];params={r['id']:r for r in rows}
    qa={r['id']:r for r in json.loads((HERE/'data/independent-geometry.json').read_text())['models']}
    im=Image.new('RGB',(W,2380),'white')
    text(im,(40,22),'LifeRP 01-01｜トップ面の向き比較 v04',43,INK,True)
    text(im,(40,90),'A・B・C：胸郭幅5.80u／立方体2.80u／中心間隔3.20u／前への最大出幅0.64u',29,ACC,True)
    text(im,(40,137),'v03は旧寸法の比較元。カメラ・照明・無地材質は全4体で共通。原本の立方体をそのまま描画。',27,MUTED)
    x0=100;cw=585;gap=10
    for i,k in enumerate(KEYS):
        x=x0+i*(cw+gap);text(im,(x+5,194),NAMES[i],29,RED if i==0 else INK,True)
        if k=='v03':subtitle='胸郭6.20／箱3.10／中心3.10'
        else:subtitle='胸郭5.80／箱2.80／中心3.20'
        text(im,(x+5,239),subtitle,24,MUTED)
        for j,v in enumerate(['front','side','under']):
            y=294+j*605;p=render_dir/renders[k]['views'][v]['image']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==renders[k]['views'][v]['image_sha256']
            src=Image.open(p).convert('RGBA').resize((cw,cw),Image.Resampling.LANCZOS)
            panel=Image.new('RGBA',(cw,cw),BG);panel.alpha_composite(src);im.paste(panel.convert('RGB'),(x,y))
        if k=='v03':a='トップ面間0.000／露出間0.000u';b='外端の張り出し 0.000u'
        else:a=f"トップ面間{params[k]['projected_front_face_gap_u']:.3f}／露出間{qa[k]['exposed_bust_silhouette_gap']['all_y_gap_u']:.3f}u";b=f"片側の張り出し {params[k]['outboard_each_side_u']:.3f}u"
        text(im,(x+8,2126),a,24,ACC,True);text(im,(x+8,2172),b,25,MUTED)
    for j,lab in enumerate(['正面','真横','斜め下']):text(im,(15,300+j*605),lab,25,ACC,True)
    text(im,(40,2250),'観察：左右の面は分離したが、大きい四角い面が胸郭の前に貼り付いた見え方が残る。',30,RED,True)
    text(im,(40,2304),'中心間隔は固定。トップ面と胸郭前へ露出した輪郭の間隔を別記録。外観合格・サイズ展開は未成立。',27,MUTED)
    outputs=[save(im,'01-orientation-comparison.png')]
    elems=get_models();im=Image.new('RGB',(W,1440),'white')
    text(im,(40,22),'LifeRP 01-01｜試作立方体の断面 v04',42,INK,True)
    text(im,(40,88),'青＝胸郭／灰＝胴／黄＝バスト。断面は8頂点から算出。面の加工や隙間の塗り潰しは行わない。',27,MUTED)
    for i,k in enumerate(KEYS):
        x=70+i*600;text(im,(x,162),NAMES[i],27,INK,True)
        im.paste(sec_panel(elems[k],0,1.6),(x,225))
        im.paste(sec_panel(elems[k],1,19.8),(x,815))
    text(im,(40,1380),'断面の接続が成立しても、無地の外観が自然につながるかは別に判定する。',28,RED,True)
    outputs.append(save(im,'02-sections.png'))
    im=Image.new('RGB',(2400,1120),'white')
    text(im,(40,24),'LifeRP 01-01｜外観で止める理由 v04',43,INK,True)
    text(im,(40,88),'形の輪郭を変えずに拡大。赤い囲みは診断用の注釈。3案とも外観不合格。',28,RED,True)
    panels=[
      ('front','front',(120,90,780,470),'① 正面の大きい四角い面',
       '左右には分かれたが、胸郭の前に2枚のパネルを貼ったように見える。',[(190,190,710,435)]),
      ('outward','under',(100,30,800,470),'② 下側の横一続きの段',
       '中央に胸郭は残る一方、2箱の下を横に結ぶ台座のような段が強い。',[(170,290,755,455)]),
      ('downward','side',(260,70,690,490),'③ 脇に露出する四角い側面',
       '下向き回転は成立。側面は傾いた四角いパーツとして読めてしまう。',[(375,155,660,440)]),
    ]
    for i,(k,v,crop,heading,caption,rects) in enumerate(panels):
        x=40+i*790;y=205;pw,ph=740,650
        src=Image.open(render_dir/renders[k]['views'][v]['image']).convert('RGBA').crop(crop)
        scale=min(pw/src.width,ph/src.height);sz=(round(src.width*scale),round(src.height*scale))
        src=src.resize(sz,Image.Resampling.LANCZOS);dx=(pw-sz[0])//2;dy=(ph-sz[1])//2
        panel=Image.new('RGBA',(pw,ph),BG);panel.alpha_composite(src,(dx,dy));im.paste(panel.convert('RGB'),(x,y))
        text(im,(x,153),heading,29,INK,True)
        d=ImageDraw.Draw(im)
        for rx0,ry0,rx1,ry1 in rects:
            rr=(x+dx+(rx0-crop[0])*scale,y+dy+(ry0-crop[1])*scale,
                x+dx+(rx1-crop[0])*scale,y+dy+(ry1-crop[1])*scale)
            d.rounded_rectangle(rr,radius=15,outline=RED,width=5)
        wrap(im,(x,892),caption,pw,29,INK,line=42)
    text(im,(40,1033),'接続の空隙・背面貫通は今回の静止形状で解消。外観が通っていないため、間隔・大小・PDFへ進まない。',29,RED,True)
    outputs.append(save(im,'03-failure-locations.png'))
    (HERE/'data/figure-audit.json').write_text(json.dumps({'figures':outputs,'text_boxes':TEXT},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(outputs,ensure_ascii=False))
if __name__=='__main__':main()
