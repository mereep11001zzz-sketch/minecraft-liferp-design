from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import fitz,numpy as np
from build import O,D,BASE,REPO,g,ca
import render_review as rr
import render_final as ren
F=O/'figures';F.mkdir(exist_ok=True)
W,H=1560,1100
f=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s)
ink='#12303e'; muted='#4e6370'; teal='#006c66'; light='#f1f5f6'
def tx(d,x,y,t,s=25,c=ink):d.text((x,y),t,font=f(s),fill=c)
def book(title,sub,i):
    im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,12),fill=teal);tx(d,54,40,f'LifeRP   /   01-01　大きめの高さ比較　　　　　　　　　　　　　　　 {i:02}',25,teal)
    tx(d,54,103,title,47);tx(d,54,175,sub,25,muted)
    d.line((54,226,1505,226),fill='#b9cdd1',width=2)
    return im,d
def tile(im,x,y,p,v,n,ref,line=False):
    draw=ImageDraw.Draw(im);draw.rounded_rectangle((x,y,x+n+60,y+n+6),radius=10,fill=light)
    model=g.load(ref);view=rr.close_view(model,v)
    view['width']=view['height']=n
    file=F/'.tmp.png';ren.render_model(p,file,view)
    tile=Image.open(file).convert('RGBA');im.paste(tile,(x+30,y+3),tile)
    if line:
      bottom=g.elems(model)['chest']['from'][1]
      yy=round(y+3+n/2+(view['center'][1]-bottom)*n/view['span'])
      for xx in range(x+6,x+n+50,12):draw.line((xx,yy,xx+6,yy),fill='#009087',width=2)
def emit(im,i):im.save(F/f'p{i:02d}.png',optimize=True)
a=g.load(O/'height-review.json'); old=g.load(BASE/'large.json')
s=BASE/old[0]['model']; std=[r for r in a if r['id'].startswith('adult-standard-')]
models=[s]+[O/r['model']['path'] if 'model' in r else None for r in std]
im,d=book('前への出幅は固定し、下端だけ比べる','正面・真横・斜め下。緑の点線は胸郭の底。掌・標準素体・小さめD134は変更なし。',1)
for j,(name,p) in enumerate(zip(['現行の大きめ','A｜胸郭の底まで','B｜胴の上部まで'],models)):
    x=60+j*502;tx(d,x,267,name,32,teal if j>0 else ink)
    if not p:tx(d,x,390,'条件を満たす候補なし',25);continue
    z=([
       ('正面','front'),('真横','side'),('斜め下','under')
    ])
    for row,(k,v) in enumerate(z):
        y=331+row*205; tile(im,x,y,p,v,194,s,line=v in ('front','side'))
        tx(d,x+269,y+73,k,24,muted)
    if j:
      v=std[j-1]['model']['audit']['sides'][0]['down_from_chest_bottom_u']
      tx(d,x,965,'下端：'+('底より '+str(round(-v,3))+'u 上' if v<0 else '底より '+str(round(v,3))+'u 下'),25)
    tx(d,x,1009,'前への出幅：1.580u',25,teal)
emit(im,1)
im,d=book('胴の上まで届いても、内側には入れない','Bだけに高さの例外を置く。胸郭内側の接合部、背面や脇の基準は緩めない。',2)
for j,r in enumerate([r for r in a if r['id'].endswith('upper-torso')]):
    x=60+j*500; tx(d,x,265,['成人標準','Lean','薄い胸郭'][j],30,teal)
    fallback='model' not in r
    if fallback:r=next(v for v in a if v['id']=='adult-thorax-low-chest-bottom')
    p=O/r['model']['path']; br=O/next(v['path'] for v in r['poses'] if v['path'].endswith('braced.bbmodel'))
    tile(im,x,342,p,'side',240,p,True);tx(d,x,594,'真横（点線：胸郭の底）',23,muted)
    tile(im,x,658,br,'oblique',240,br,False);tx(d,x,911,'Bなし。薄い胸郭はAを保持' if fallback else '身構えでも胴と腕に食い込まない',23,muted)
    n=r['model']['audit']['sides'][0]['down_from_chest_bottom_u']
    tx(d,x,968,f'下端：胸郭の底より {abs(n):.3f}u '+('上' if n<0 else '下'),24,teal)
tx(d,54,1045,'範囲は成人3体格と各6静止姿勢。動作中の接触と正式採用は対象外。',22,muted)
emit(im,2)
for p in F.glob('.tmp.*'):p.unlink()
with fitz.open() as pdf:
    for i in range(1,3):
        p=pdf.new_page(width=842,height=594);p.insert_image(p.rect,filename=str(F/f'p{i:02}.png'))
    pdf.save(O/'review.pdf',deflate=True)
with fitz.open(O/'review.pdf') as pdf:
    assert len(pdf)==2
    for i,p in enumerate(pdf):
        assert fitz.Pixmap(pdf,p.get_images()[0][0]).samples==fitz.Pixmap(str(F/f'p{i+1:02}.png')).samples
