from pathlib import Path
import io, json, sys
import fitz
from PIL import Image,ImageDraw,ImageFont
OUT=Path(__file__).resolve().parent
D=OUT.parent
sys.path[:0]=[str(D/p) for p in ('bust-common-rules-r3/tools','final-review-r1/tools')]
import final_geometry as g
import render_final as render
import render_review as rr
F=OUT/'figures'
font=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s)
ink='#12303e'; muted='#4c626e'; accent='#006d68'
W,H=1600,1130
def page(i,title,sub):
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,12),fill=accent)
    d.text((54,35),f'LifeRP  /  01-01　素体と体格差　　差分レビュー　　　　　　　　　　　　　　 {i:02d}',font=font(27),fill=accent)
    d.text((54,94),title,font=font(52),fill=ink)
    d.text((54,168),sub,font=font(25),fill=muted)
    d.line((54,218,W-54,218),fill='#bed0d4',width=2)
    return im,d
def label(d,x,y,t,sz=25,c=ink):d.text((x,y),t,font=font(sz),fill=c)
def draw_tile(im,p,v,x,y,n=206,limit=True,view_override=None):
    m=g.load(p);view=rr.close_view(m,v) if limit else dict(name=v,direction=render.DIRECTIONS[v],span=33)
    if view_override: view=view_override.copy()
    view.update(width=n,height=n)
    tmp=F/'.render.png';render.render_model(p,tmp,view)
    a=Image.open(tmp).convert('RGBA');im.paste(a,(x,y),a)
def emit(im,i):
    im.save(F/f'p{i:02d}.png',optimize=True)
age=json.loads((OUT/'age.json').read_text())
pose=json.loads((OUT/'pose.json').read_text())
im,d=page(1,'01-01｜要修正3項目の差分','基準：採否レビュー d69da24。標準素体、v09、D134、既存レビューは変更しない。')
groups=[
('02　年齢・身長','低身長の4境界で、当初入力と同じ前方出幅を保つ候補を作成。','16歳は一辺・開きを維持。25・70・100歳は一辺・開きも変える別入力。'),
('03　体格差','Aは保存済みの内寄せ候補を使用。体格差の入力範囲は、元入力と別入力を分ける。','開き8°が不成立の6件と、探索で見つからなかった1件を合格に含めない。'),
('04　姿勢・接続','Bは保存済みの位置変更候補を使用。腕＋2°は標準の身構えだけ。','追加12姿勢をモデル化し、幾何・接合・UVの数値確認を実施。')]
for j,(title,*lines) in enumerate(groups):
    y=252+j*240;d.rounded_rectangle((54,y,1546,y+198),radius=12,fill='#f0f6f6')
    label(d,86,y+20,title,34,accent)
    for k,t in enumerate(lines):label(d,86,y+82+k*49,t,26)
label(d,54,1015,'新規候補のBlockbench保存往復は未実施。技術候補であり、正式採用・01-02開始ではない。')
emit(im,1)
for ix,rows in enumerate((age[:2],age[2:]),start=2):
    im,d=page(ix,'低身長の境界｜既定と候補','同じ年齢・身長の骨格を固定。各行は同じカメラ・照明・縮尺。')
    for j,r in enumerate(rows):
        y=262+j*390; b=OUT/r['diagnostic']['file']; a=OUT/r['model']['file']; i=r['settings']
        label(d,54,y,f"{r['age']}歳",38,accent)
        label(d,196,y,'旧：正面／真横',26)
        label(d,700,y,'候補：正面／真横',26)
        for k,(model,v) in enumerate(((b,'front'),(b,'side'),(a,'front'),(a,'side'))):
            cx=[182,405,686,909][k]
            d.rounded_rectangle((cx,y+48,cx+214,y+273),radius=9,fill='#f0f4f5')
            draw_tile(im,model,v,cx+4,y+55,206,view_override=rr.close_view(g.load(b),v))
        label(d,1130,y+62,f"出幅 {r['after']['projection']:.6f}u",24,accent)
        label(d,1130,y+105,f"一辺 {r['input']['edge_u']:.3f} → {i['edge_u']:.3f}u",23)
        label(d,1130,y+149,f"開き {r['input']['yaw_deg']:.2f} → {i['yaw_deg']:.2f}°",23)
        label(d,1130,y+194,'下・脇・背面の露出：0',23)
        label(d,196,y+289,'数値確認済み。新規モデルのBlockbench保存往復と採用は未実施。',23,muted)
    emit(im,ix)
im,d=page(4,'追加12姿勢｜保存済みの立ち方を比較','3入力 × 4姿勢。既存姿勢の骨格を変えず、現在の胸形状を移した。')
kinds=list(dict.fromkeys(r['input'] for r in pose))
names={'natural':'自然立ち','upright':'直立','imposing':'胸張り','weight_shift':'片脚荷重'}
for j,key in enumerate(kinds):
    y=273+j*260; label(d,54,y+75,key,28,accent)
    for k,r in enumerate([p for p in pose if p['input']==key]):
        x=270+300*k; label(d,x+12,y-25,names[r['posture'].removeprefix('posture-F-standard-')],23)
        d.rounded_rectangle((x,y+16,x+265,y+228),radius=9,fill='#f0f4f5')
        draw_tile(im,OUT/r['model']['file'],'front',x+31,y+18,204,limit=False)
label(d,54,1066,'12件とも胸郭外の交差なし・UV合格。物理重心・歩行中の接触・アプリ往復は未検証。',22,muted)
emit(im,4)
tmp=F/'.render.png';tmp.unlink(missing_ok=True)
doc=fitz.open()
for i in range(1,5):
    p=doc.new_page(width=842,height=595)
    p.insert_image(p.rect,filename=str(F/f'p{i:02d}.png'))
doc.save(OUT/'review.pdf',deflate=True);doc.close()
doc=fitz.open(OUT/'review.pdf')
assert len(doc)==4
for i,p in enumerate(doc):
    assert len(p.get_images())==1 and len(set(p.get_pixmap(matrix=fitz.Matrix(.5,.5)).samples))>100
