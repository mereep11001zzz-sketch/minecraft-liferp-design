"""Exact section drawing and common Japanese document styling."""
from __future__ import annotations
import importlib.util, math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
STUDY=Path(__file__).resolve().parents[1]
P01=STUDY.parent.parent
spec=importlib.util.spec_from_file_location('legacy_section',P01/'bust-cube-study/v01/tools/compose_comparison.py')
legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
BG='#f2f5f7';INK='#19313d';MUTED='#526771';TEAL='#176f78';AMBER='#a55b2b';RED='#aa3d37'
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(s,b=False):return ImageFont.truetype(BOLD if b else FONT,s)
def text(d,xy,s,size=26,fill=INK,b=False):d.text(xy,s,font=font(size,b),fill=fill)
def center(d,x,y,s,size=26,fill=INK,b=False):
    f=font(size,b);d.text((x-d.textlength(s,font=f)/2,y),s,font=f,fill=fill)
def wrap(s,limit,size=26,b=False):
    d=ImageDraw.Draw(Image.new('RGB',(10,10)));f=font(size,b);out=[];line=''
    for c in s:
        if c=='\n':out.append(line);line='';continue
        if line and d.textlength(line+c,font=f)>limit:out.append(line);line=c
        else:line+=c
    if line:out.append(line)
    return out
def paragraph(d,xy,s,width,size=26,fill=INK,b=False,leading=None):
    x,y=xy;leading=leading or size+9
    for line in wrap(s,width,size,b):text(d,(x,y),line,size,fill,b);y+=leading
    return y
def section(model,side='R',size=720,pivot_label='P'):
    m=legacy.read(model);es={e['name']:e for e in m['elements']};e=es['breast_'+side]
    # The current pivot's X plane always intersects the associated cube.
    x=e['origin'][0] if e.get('type')!='mesh' else (1.4 if side=='R' else -1.4)
    polys={n:legacy.exact_section(es[n],x) for n in ['chest','abdomen','breast_'+side]}
    im=Image.new('RGBA',(720,720),BG);d=ImageDraw.Draw(im)
    ppu=90.;ox=330.;cy=19.2
    def xy(y,z):return (ox-(z+.3)*ppu,360-(y-cy)*ppu)
    for yy in range(16,24):
        yy_px=xy(yy,0)[1];d.line((35,yy_px,690,yy_px),fill='#dfe7ea',width=1)
        text(d,(8,yy_px-12),str(yy),18,MUTED)
    for zz in range(-3,4):
        xx=xy(0,zz)[0];d.line((xx,30,xx,690),fill='#e3eaec',width=1)
    layer=Image.new('RGBA',im.size);dl=ImageDraw.Draw(layer)
    for n,col,alpha in [('abdomen',(144,158,168),70),('chest',(51,140,162),70),('breast_'+side,(219,141,68),110)]:
        p=[xy(*q) for q in polys[n]]
        if p:dl.polygon(p,fill=(*col,alpha))
    im=Image.alpha_composite(im,layer);d=ImageDraw.Draw(im)
    for n,col in [('abdomen','#718591'),('chest','#268397'),('breast_'+side,AMBER)]:
        p=[xy(*q) for q in polys[n]]
        if p:d.line(p+[p[0]],fill=col,width=3)
    chest=es['chest'];front=chest['from'][2]
    for zz in [front,chest['to'][2]]:
        xx=xy(0,zz)[0]
        for y0 in range(40,680,20):d.line((xx,y0,xx,y0+9),fill=TEAL,width=2)
    center(d,360,15,f'実断面 X={x:.2f}u',27,INK,True)
    p=xy(e['origin'][1],e['origin'][2]);d.ellipse((p[0]-7,p[1]-7,p[0]+7,p[1]+7),fill=TEAL)
    text(d,(p[0]-5,p[1]+8),pivot_label,24,TEAL,True)
    edge=min(polys['breast_'+side],key=lambda q:q[1]);q=xy(*edge)
    d.ellipse((q[0]-6,q[1]-6,q[0]+6,q[1]+6),fill=AMBER)
    text(d,(q[0]+9,q[1]-13),'断面内最前',21,AMBER,True)
    center(d,360,653,f'青＝胸郭  橙＝胸  {pivot_label}＝支点',23,MUTED)
    center(d,360,685,'前（−Z）→   1目盛＝1u',21,MUTED)
    return im.resize((size,size),Image.Resampling.LANCZOS),{'plane_x_u':x,'polygons_yz_u':polys}

def banner(w,h,title,subtitle,edition='BUST-PIVOT v02'):
    im=Image.new('RGB',(w,h),'white');d=ImageDraw.Draw(im)
    text(d,(48,24),'LifeRP 01-01 / '+edition,27,TEAL,True)
    text(d,(48,70),title,48,INK,True)
    paragraph(d,(48,140),subtitle,w-96,27,MUTED)
    return im
