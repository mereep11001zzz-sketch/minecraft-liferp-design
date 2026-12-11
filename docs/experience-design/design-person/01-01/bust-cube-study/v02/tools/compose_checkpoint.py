#!/usr/bin/env python3
"""Reuse verified v01 appearances; draw new exact sections and under views."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import build_models as g
from visuals import *

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--v01-renders',type=Path,required=True);ap.add_argument('--new-renders',type=Path,required=True);args=ap.parse_args()
    old=g.read(args.v01_renders/'render-manifest.json');oldrows={r['id']:r for r in old['models']}
    new=g.read(args.new_renders/'render-manifest.json');newrows={r['id']:r for r in new['models']}
    metrics=g.read(STUDY/'data/pivot-checkpoint.json')['cases'][0]
    pivot=STUDY/'models/F-pivot-preserved__measurement.bbmodel'
    before=g.read(g.V01);after=g.read(pivot)
    for name in ['breast_R','breast_L']:
        assert np.max(np.abs(g.vertices(g.elements(before)[name])-g.vertices(g.elements(after)[name])))<1e-10
    w,h=3200,1910
    im=banner(w,h,'小さめ1体：輪郭を保った支点移設とR5比較','出幅0.64u。外観は同じ無地材質・カメラ・照明。支点を移しただけでは輪郭も陰影も変わらない。')
    d=ImageDraw.Draw(im)
    titles=['正面：最前辺の水平','真横：上・下の面','斜め：脇の接続','下から：下端の空き','実断面：胸郭内の支点']
    xs=[45+i*624 for i in range(5)]
    for x,t in zip(xs,titles):center(d,x+300,210,t,28,INK,True)
    provenance=[]
    for top,ident,oldid,path,label in [(310,'r5','R5-reference',P01/'body-r5/models/F-bust-small__measurement.bbmodel','比較元 BODY-R5'),(1070,'pivot-preserved','small-cube-study',pivot,'今回 基準・支点だけ移設')]:
        d.rounded_rectangle((45,top-55,w-45,top-6),7,fill='#eaf2f4')
        text(d,(65,top-53),label,30,TEAL,True)
        rec={'id':ident,'model_sha256':g.sha(path),'views':{}}
        if ident=='r5':assert oldrows[oldid]['source_sha256']==g.sha(path)
        else:assert oldrows[oldid]['source_sha256']==g.sha(g.V01)
        for i,view in enumerate(['front','side','oblique']):
            vr=oldrows[oldid]['views'][view];p=args.v01_renders/vr['image'];assert g.sha(p)==vr['image_sha256']
            bg=Image.new('RGBA',(600,600),BG);bg.alpha_composite(Image.open(p).convert('RGBA').resize((600,600),Image.Resampling.LANCZOS))
            im.paste(bg.convert('RGB'),(xs[i],top));rec['views'][view]={'reused_v01':True,**vr}
        vr=newrows[ident]['views']['under'];p=args.new_renders/vr['image'];assert g.sha(p)==vr['image_sha256']
        bg=Image.new('RGBA',(600,600),BG);bg.alpha_composite(Image.open(p).convert('RGBA').resize((600,600),Image.Resampling.LANCZOS));im.paste(bg.convert('RGB'),(xs[3],top));rec['views']['under']=vr
        sec,sdata=section(path,size=600);im.paste(sec.convert('RGB'),(xs[4],top));rec['section']=sdata
        d=ImageDraw.Draw(im)
        if ident=='r5':
            paragraph(d,(55,top+615),'見る箇所：胸郭を広く覆う面と、外側へ上がる最前辺。保存R5は比較元であり、今回の水平辺条件には通らない。',w-110,28,MUTED)
        else:
            paragraph(d,(55,top+615),'P=(±1.40, 20.20, −1.35)u / X軸 −15° / 箱2.40u / 出幅0.64u。数値は成立。広い前向き平面と側面の段差が残り、外観は不採用。',w-110,28,RED,True)
        provenance.append(rec)
    d=ImageDraw.Draw(im)
    paragraph(d,(48,1790),'v01の正面・真横・斜め6画像をハッシュ照合して再利用。下から2画像と支点を示す実断面を追加。図のみ頭・腕・脚を省略し、原本は全身29箱を保持。',w-96,25,MUTED)
    dest=STUDY/'figures/checkpoint-R5-vs-pivot.png';im.save(dest,optimize=True)
    g.save(STUDY/'data/checkpoint-figure-manifest.json',{'edition':g.EDITION,'figure':str(dest.relative_to(STUDY)),'sha256':g.sha(dest),'geometry_identity_max_error_u':max(v['max_world_vertex_displacement_u'] for v in metrics['repivot'].values()),'reuse_source_commit':'744a28c4ea47c4e8d810d9d87fa2bb280452db1f','records':provenance})
    print(dest)
if __name__=='__main__':main()
