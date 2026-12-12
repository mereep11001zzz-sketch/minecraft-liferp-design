#!/usr/bin/env python3
"""Save real UV diagnostic BBModels and exact comparison figures from standards."""
from pathlib import Path
import base64,hashlib,io,json
from PIL import Image,ImageDraw,ImageFont
from uv_audit import diagnostic_model,audit_model
from render_final import render_model

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
COLORS={'bg':'#f4f6f7','ink':'#243640','muted':'#516a76','border':'#d9e1e5'}
def font(n,bold=False):return ImageFont.truetype(BOLD if bold else FONT,n,index=0)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def dump(p,j):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
def relative(p):return str(Path(p).relative_to(REPO))
def put_image(canvas,p,box):
    im=Image.open(p).convert('RGBA');x,y,w,h=box;s=min(w/im.width,h/im.height);im=im.resize((round(im.width*s),round(im.height*s)),Image.Resampling.LANCZOS)
    canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2),im)
def panel_figure(path,title,subtitle,rows,labels,footnote,width=2100,height=1500):
    canvas=Image.new('RGB',(width,height),'white');d=ImageDraw.Draw(canvas)
    d.text((45,24),title,font=font(40,True),fill=COLORS['ink']);d.text((45,83),subtitle,font=font(24),fill=COLORS['muted'])
    cols=len(labels);nr=len(rows);top=142;bottom=height-100;pw=(width-90)//cols;ph=(bottom-top)//nr
    for ri,(rowlabel,images) in enumerate(rows):
        for ci,(label,image) in enumerate(zip(labels,images)):
            x=45+ci*pw;y=top+ri*ph;d.rectangle([x+5,y+5,x+pw-8,y+ph-8],fill=COLORS['bg'],outline=COLORS['border'],width=2)
            d.text((x+22,y+16),f'{rowlabel}｜{label}',font=font(25,True),fill=COLORS['ink']);put_image(canvas,image,(x+15,y+55,pw-30,ph-76))
    d.text((45,height-65),footnote,font=font(22),fill=COLORS['muted']);canvas.save(path,optimize=True)

def main():
    cases={c['id']:c for c in load(HERE/'data/body-cases.json')['cases']};out=HERE/'models/uv';figs=HERE/'figures';renders=HERE/'renders/uv'
    out.mkdir(parents=True,exist_ok=True);figs.mkdir(parents=True,exist_ok=True);renders.mkdir(parents=True,exist_ok=True)
    diagnostics=[];rr=[];models={}
    chosen=('M-standard','F-standard')+tuple(k for k in ('F-cube-small','F-cube-large') if k in cases)
    for ident in chosen:
        source=(HERE/cases[ident]['models']['measurement']).resolve();j=load(source)
        for variant in ('checker','line'):
            new=diagnostic_model(j,variant);p=out/(ident+'__'+variant+'.bbmodel');dump(p,new);models[ident,variant]=p
            assert new['elements']==j['elements'],'Diagnostic changes must be image-only'
            audit=audit_model(p,allow_diagnostic=True);assert audit['pass'],audit['issues']
            diagnostics.append({'id':ident+'-'+variant,'variant':variant,'source':relative(source),'source_sha256':sha(source),
              'path':relative(p),'sha256':sha(p),'geometry_uv_unchanged':True,'numeric_uv_pass':audit['pass']})
    # Standard full-body diagnostic samples all share 25 pixels per u.
    body_rows=[]
    for ident,label in [('M-standard','男性標準'),('F-standard','女性標準')]:
        row=[]
        for variant,view in [('checker','front'),('checker','oblique'),('line','front'),('line','oblique')]:
            p=renders/(ident+'-'+variant+'-'+view+'.png');r=render_model(models[ident,variant],p,{'name':view,'width':600,'height':900,'center':[0,16,0],'span':36},'texture',1)
            assert r['clipped_vertex_count']==0;rr.append(r);row.append(p)
        body_rows.append((label,row))
    panel_figure(figs/'uv-body-panels.png','全身の実UV｜チェック柄と1px線','同じ測定直立・光・縮尺。診断原本の内蔵PNGを最近傍で描画。',body_rows,
      ['チェック 正面','チェック 斜め','1px線 正面','1px線 斜め'],'顔は診断格子のみ。目・口・肌・服の描き込みなし。',width=2100,height=2220)
    torso_rows=[];isolated_rows=[]
    for variant,label in [('checker','1pxチェック'),('line','1px線')]:
        tr=[];ir=[]
        for view in ('front','side','oblique'):
            p=renders/('F-torso-'+variant+'-'+view+'.png');r=render_model(models['F-standard',variant],p,
              {'name':view,'width':640,'height':640,'center':[0,18.7,-.55],'span':10.8,'selected_names':['neck','chest','abdomen','pelvis','breast_R','breast_L']},'texture',1)
            rr.append(r);tr.append(p)
        for view in ('front','back','under'):
            p=renders/('F-isolated-'+variant+'-'+view+'.png');r=render_model(models['F-standard',variant],p,
              {'name':view,'width':640,'height':640,'center':[0,20.0,-.4],'span':7.5,'selected_names':['breast_R','breast_L']},'texture',1)
            rr.append(r);ir.append(p)
        torso_rows.append((label,tr));isolated_rows.append((label,ir))
    panel_figure(figs/'uv-torso-panels.png','標準胸のUV｜身体と合わせて読む','一辺2.8u／各面3×3px。形状は固定し、表示画像だけを切り替え。',torso_rows,
      ['正面','真横','斜め'],'胸以外のUV・元画像は保持。胸専用16×32px画像を追加。')
    panel_figure(figs/'uv-chest-isolated-panels.png','標準胸の内包面｜胸だけの診断表示','胸郭を非表示にして、通常は内部へ埋まる面も確認する。外観の露出図ではない。',isolated_rows,
      ['正面側','背面側','斜め下'],'保存原本の2立方体のみ。表示切り替えで位置・回転・面を変更しない。')
    extra_figures=[]
    if all(k in cases for k in ('F-cube-small','F-cube-large')):
        size_rows=[]
        for variant,label in [('checker','1pxチェック'),('line','1px線')]:
            row=[]
            for ident in ('F-cube-small','F-standard','F-cube-large'):
                p=renders/(ident+'-'+variant+'-torso.png');r=render_model(models[ident,variant],p,
                  {'name':'oblique','width':640,'height':640,'center':[0,18.7,-.55],'span':10.8,'selected_names':['neck','chest','abdomen','pelvis','breast_R','breast_L']},'texture',1)
                rr.append(r);row.append(p)
            size_rows.append((label,row))
        panel_figure(figs/'uv-size-panels.png','大小のUV｜同じ縮尺と光で確認','立方体の一辺と面の向きは保存値。画像は各面の実UVへ割り当てる。',size_rows,
          ['小さめ S=2.2u／2px','標準 S=2.8u／3px','大きめ S=2.6u／3px'],
          '「大小」は前への出幅の区分。一辺だけを同倍率で拡大したものではない。')
        extra_figures=[relative(figs/'uv-size-panels.png')]
    # Enlarged real texture bytes; no invented atlas or hand-drawn UV islands.
    j=load(models['F-standard','checker']);can=Image.new('RGB',(1900,1300),'white');d=ImageDraw.Draw(can)
    d.text((45,25),'女性標準｜内蔵アトラスと空顔8×8の割当',font=font(40,True),fill=COLORS['ink'])
    d.text((45,91),'身体48×96px＋胸16×32px。画像ごとのUV寸法を使う。',font=font(26),fill=COLORS['muted'])
    used_ids=sorted({f['texture'] for e in j['elements'] for f in e['faces'].values()})
    assert len(used_ids)==2,'Atlas figure shows the two actively assigned texture images'
    for column,idx in enumerate(used_ids):
        t=j['textures'][idx]
        im=Image.open(io.BytesIO(base64.b64decode(t['source'].split(',',1)[1]))).convert('RGBA')
        scale=10 if column==0 else 24;large=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST);x=80 if column==0 else 860;y=200
        d.rectangle([x-3,y-3,x+large.width+3,y+large.height+3],fill='#e6ebee');can.paste(large,(x,y),large)
        d.text((x,150),f'画像 {idx}｜{im.width}×{im.height}px',font=font(27,True),fill=COLORS['ink'])
    head=next(e for e in j['elements'] if e['name']=='head')['faces']['north'];u0,v0,u1,v1=head['uv']
    d.rectangle([80+u0*10,200+v0*10,80+u1*10,200+v1*10],outline='#b34b38',width=4)
    d.text((860,1010),'胸12面：3×3px／面',font=font(29,True),fill=COLORS['ink'])
    d.text((860,1060),'最小余白1px・整数UV・重なりなし',font=font(25),fill=COLORS['muted'])
    d.text((45,1230),'赤枠は顔正面8×8px。無地原本では均一な灰色で、顔立ちは作らない。',font=font(25),fill=COLORS['muted'])
    can.save(figs/'uv-atlas.png',optimize=True)
    dump(HERE/'data/uv-diagnostics.json',{'edition':'P01-01-FINAL-REVIEW-R1','models':diagnostics,'render_records':rr,
      'figures':[relative(figs/f) for f in ('uv-body-panels.png','uv-torso-panels.png','uv-chest-isolated-panels.png','uv-atlas.png')]+extra_figures,
      'geometry_edited_by_diagnostic':False,'skin_face_clothing_created':False})
    print(json.dumps({'diagnostic_models':len(diagnostics),'renders':len(rr),'figures':4+len(extra_figures)}))

if __name__=='__main__':main()
