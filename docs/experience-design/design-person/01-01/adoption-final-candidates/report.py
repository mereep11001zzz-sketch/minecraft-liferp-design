from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import ConvexHull
from PIL import Image,ImageDraw,ImageFont
import fitz
from build import O,D,REPO,R,g,core,ca
import render_final as ren, render_review as rr
F=O/'figures';F.mkdir(exist_ok=True)
W,H=1600,1130
f=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s)
ink='#12303e'; light='#f0f4f5'; accent='#006d68'; muted='#4c626e'
HANDS=g.load(O/'hand.json'); LARGE=g.load(O/'large.json'); APP=g.load(O/'roundtrip.json')
def tx(d,x,y,t,s=25,c=ink): d.text((x,y),t,font=f(s),fill=c)
def page(i,title,desc):
    im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,12),fill=accent);tx(d,54,42,'LifeRP   /   01-01  素体と体格差　　最終差分',26,accent)
    tx(d,1480,40,f'{i:02}',27,accent);tx(d,54,98,title,49);tx(d,54,170,desc,25,muted)
    d.line((54,220,1546,220),fill='#bed0d4',width=2)
    return im,d
def put(im,path,view,x,y,n=320):
    view={**view,'width':n,'height':n}
    tmp=F/'.render.png';ren.render_model(path,tmp,view);a=Image.open(tmp).convert('RGBA');im.paste(a,(x,y),a)
def handview(p,k):
    m=g.load(p);e=g.elems(m);center=g.points(e['hand_R_palm']).mean(0)
    ids=[n for n in e if n.startswith('hand_R_')]+['arm_R_lower']
    return dict(name=k,direction=({'top':[0,1,0]}.get(k) or ren.DIRECTIONS[k]),center=center.tolist(),span=7.0,selected_names=ids)
def tile(d,x,y,w,h): d.rounded_rectangle((x,y,x+w,y+h),radius=12,fill=light)
def save(im,i):im.save(F/f'p{i:02}.png',optimize=True)
im,d=page(1,'女性の掌｜手首の接続面を揃える','前腕・掌の長さ・指の形は据え置き。掌の付け根の幅と厚みだけを合わせる。')
r=HANDS[0]; p=REPO/r['source']; q=O/r['model']
for i,k in enumerate(('front','top')):
    y=281+i*348
    for j,(name,a) in enumerate((('修正前',p),('修正候補',q))):
        x=108+j*410;tx(d,x,y-41,f'{name}  /  '+('正面' if i==0 else '上面'),26,accent)
        tile(d,x,y,350,306);put(im,a,handview(p,k),x+25,y+1,300)
tx(d,950,313,'右手の接続断面',34,accent);tx(d,950,385,'前腕の手首側    1.905 × 1.810u');tx(d,950,439,'旧の掌                 1.550 × 1.450u')
tx(d,950,493,'新しい掌             1.905 × 1.810u',25,accent)
tx(d,950,603,'肘側の太さ、前腕の長さは変更なし。')
tx(d,950,652,'親指の支点と、5本指のつながりを維持。')
tx(d,950,712,'標準T／腕下ろし・体格差・姿勢にも確認。')
tx(d,54,1042,'既存の女性・男性標準は別の原本として保持。修正候補は女性自身の前腕寸法に合わせた。',23,muted)
save(im,1)
entries=g.load(R/'data/current-inputs.json')['entries']
std=[next(REPO/x['model'] for x in entries if x['id']==k) for k in ('R2-M0310','standard-junction','R2-M0094')]+[O/LARGE[0]['model']]
def footprint(p):
    m=g.load(p);e=g.elems(m);z=e['chest']['from'][2]; ex=[ca.clipped_vertices(ca.world_vertices(e[n]),z,False) for n in ('breast_R','breast_L')]
    return max(core(m)['projections']),float(np.ptp(np.vstack(ex)[:,0])),float(sum(ConvexHull(v[:,:2]).volume for v in ex))
im,d=page(2,'大きめ｜横の出幅と正面の見え方','同じ成人標準胸郭、姿勢、縮尺。左右各1立方体を維持。')
for i,(p,label) in enumerate(zip(std,('承認済み小さめ','標準A','現行大きめ','新しい大きめ'))):
    x=60+i*380;tx(d,x,248,label,30,accent if i==3 else ink)
    for j,k in enumerate(('front','side','under')):
        y=300+j*209
        if k not in ren.DIRECTIONS:k='oblique'
        tile(d,x,y,342,200)
        v=rr.close_view(g.load(std[1]),k);put(im,p,v,x+70,y,198)
    field=footprint(p)
    tx(d,x,938,f'前への出幅 {field[0]:.3f}u',26,accent)
    tx(d,x,981,f'正面の幅 {field[1]:.2f}u ／ 面積 {field[2]:.2f}u²',21)
tx(d,54,1050,'新案は横に単純拡大せず、前への出幅と正面の投影面積を増やした。小さめD134は未変更。',23,muted)
save(im,2)
im,d=page(3,'大きめ｜標準・Lean・薄い胸郭','新しい大きめの入力を体格ごとに検証。下・脇・背面の露出と腕の外部交差を確認。')
for i,r in enumerate(LARGE):
    x=63+i*507;tx(d,x,247,('成人標準','Lean','薄い胸郭')[i],32,accent)
    for j,(k,p) in enumerate((('front',O/r['model']),('side',O/r['model']),('oblique',O/next(y['model'] for y in r['poses'] if y['model'].endswith('braced.bbmodel'))))):
        y=308+j*216;tile(d,x,y,459,200);put(im,p,rr.close_view(g.load(p),k),x+120,y,198)
        tx(d,x+10,y+17,('正面','真横','身構え')[j],22,muted)
    tx(d,x,978,f'出幅 {max(r["geometry"]["projections"]):.2f}u　／　静止6姿勢',25)
tx(d,54,1054,'記録範囲は3体格×6静止姿勢。全入力の上限や動作中の接触を保証するものではない。',22,muted)
save(im,3)
im,d=page(4,'01-01｜確認済みと残る判断','標準原本・v09・D134を保持。旧309件のアプリ記録はそのまま引き継ぐ。')
rows=[
('新規・差分の編集原本','掌21件、成人の大きめ21件。前回の年齢・姿勢16件は別原本として保持。'),
('今回のBlockbench 5.2.4',f'開く → 別名で保存 → 再読込。アプリ往復照合 {APP["passed"]} / {APP["expected"]} 件。図・ログを索引に記録。'),
('年齢・身長と入力範囲','低身長4候補は出幅を維持。25・70・100歳は一辺・開きが変わる別入力。'),
('既存の不成立条件','固定開きの不成立6入力、探索未発見1入力は元条件を合格としない。'),
('採否と後工程','外観の最終判断、正式採用、mainへのマージ、01-02はこの差分に含めない。')]
for j,(a,b) in enumerate(rows):
    y=255+j*148;tile(d,54,y,1492,124);tx(d,78,y+12,a,29,accent);tx(d,78,y+62,b,25)
save(im,4)
for item in (F/'.render.png',F/'.render.json'):item.unlink(missing_ok=True)
with fitz.open() as pdf:
    for i in range(1,5):
        p=pdf.new_page(width=842,height=595);p.insert_image(p.rect,filename=str(F/f'p{i:02}.png'))
    pdf.save(O/'review.pdf',deflate=True)
with fitz.open(O/'review.pdf') as pdf:
    assert len(pdf)==4
    for i,p in enumerate(pdf):
        assert fitz.Pixmap(pdf,p.get_images()[0][0]).samples==fitz.Pixmap(str(F/f'p{i+1:02}.png')).samples
g.save(O/'comparison.json',[dict(model=str(p.relative_to(REPO)),projection_u=x,frontal_width_u=w,frontal_area_u2=a) for p,(x,w,a) in zip(std,map(footprint,std))])
