"""Compose exact render panels into v13 review figures without image retouching."""
import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[2]
V13=ROOT/'v13'
FONT=os.environ.get('LIFERP_FONT_REGULAR','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD=os.environ.get('LIFERP_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
BG,INK,SECOND,LINE,ACCENT,PALE='#f7f9fb','#20313f','#546572','#ccd6df','#246d83','#e8eff4'
parser=argparse.ArgumentParser()
parser.add_argument('--input',type=Path,required=True)
args=parser.parse_args()
RENDER=args.input
MANIFEST=json.loads((RENDER/'manifest.json').read_text())
ROWS={(r['code'],r['variant'],r['pose']):r for r in MANIFEST['models']}
RECORDS=[]

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def font(size,bold=False): return ImageFont.truetype(BOLD if bold else FONT,round(size))
def text(d,xy,value,size=30,color=INK,bold=False,anchor=None):
    d.text(xy,str(value),font=font(size,bold),fill=color,anchor=anchor)
def fit(d,xy,value,width,size=30,color=SECOND,bold=False,anchor=None):
    while d.textlength(str(value),font=font(size,bold))>width and size>18:size-=1
    assert d.textlength(str(value),font=font(size,bold))<=width,(value,width)
    text(d,xy,value,size,color,bold,anchor)
def canvas(w,h,title,subtitle):
    im=Image.new('RGBA',(w,h),BG);d=ImageDraw.Draw(im)
    text(d,(60,30),'LifeRP 01-01 / v13 / 胴幅・UV検証',28,SECOND,True)
    fit(d,(60,82),title,w-120,46,INK,True)
    fit(d,(60,156),subtitle,w-120,28)
    d.line((60,218,w-60,218),fill=LINE,width=2)
    return im
def footer(im,lines):
    d=ImageDraw.Draw(im);w,h=im.size
    y=h-145
    d.line((60,y,w-60,y),fill=LINE,width=2)
    for i,line in enumerate(lines):fit(d,(60,y+16+i*40),line,w-120,27)
    text(d,(60,h-42),'保存した実箱・実UVから描画 / 16u=1m / 静止レビュー',23,SECOND)
    text(d,(w-60,h-42),'採用未確定',23,SECOND,True,'ra')
def row(code,variant,pose='relaxed_down'):
    r=ROWS[(code,variant,pose)]
    assert sha(ROOT/r['model'])==r['sha256']
    return r
def elements(r):return {e['name']:e for e in json.loads((ROOT/r['model']).read_text())['elements']}
def matching(a,b,key):
    for k in ('width','height','span','center','right','up'):
        assert np.allclose(a['views'][key][k],b['views'][key][k],atol=1e-8),(key,k)
def paste(im,r,key,x,y,scale=1,floor=False):
    v=r['views'][key];p=RENDER/v['image'];assert sha(p)==v['image_sha256']
    src=Image.open(p).convert('RGBA');assert src.size==(v['width'],v['height'])
    if scale!=1:src=src.resize((round(src.width*scale),round(src.height*scale)),Image.Resampling.LANCZOS)
    x,y=round(x),round(y)
    assert x>=0 and y>=0 and x+src.width<=im.width and y+src.height<=im.height
    if floor:
        yy=y+v['floor_line_y_px']*scale
        ImageDraw.Draw(im).line((x+15,yy,x+src.width-15,yy),fill=LINE,width=2)
    im.alpha_composite(src,(x,y))
    return {'model':r['model'],'model_sha256':r['sha256'],'view':key,'image':v['image'],'image_sha256':v['image_sha256'],'position':[x,y],'scale':scale,'floor_line':floor}
def save(im,name,panels):
    p=V13/'figures'/name
    im.convert('RGB').save(p,optimize=True)
    RECORDS.append({'path':str(p.relative_to(V13)),'sha256':sha(p),'width':im.width,'height':im.height,'panels':panels})
def fmt(n):return f'{float(n):.6f}'.rstrip('0').rstrip('.')
def size(e):return [b-a for a,b in zip(e['from'],e['to'])]
def labelbar(d,y,w,value):
    d.rounded_rectangle((60,y,w-60,y+58),radius=7,fill=PALE)
    text(d,(80,y+7),value,32,ACCENT,True)
def project(r,key,p,x,y,scale=1):
    v=r['views'][key];p=np.array(p)-np.array(v['center']);ppu=v['height']/v['span']
    return x+scale*(v['width']/2+p@np.array(v['right'])*ppu),y+scale*(v['height']/2-p@np.array(v['up'])*ppu)
def boxlabel(d,xy,value,size=28):
    f=font(size,True);bb=d.textbbox(xy,value,font=f,anchor='mm')
    d.rounded_rectangle((bb[0]-10,bb[1]-6,bb[2]+10,bb[3]+6),radius=7,fill=BG,outline=LINE,width=1)
    d.text(xy,value,font=f,fill=ACCENT,anchor='mm')
def width_marker(d,r,key,e,x,y,label):
    yy=(e['from'][1]+e['to'][1])/2
    a=project(r,key,(e['from'][0],yy,0),x,y)
    b=project(r,key,(e['to'][0],yy,0),x,y)
    d.line((a,b),fill=ACCENT,width=3)
    for xx,zz in (a,b):d.line((xx,zz-10,xx,zz+10),fill=ACCENT,width=3)
    boxlabel(d,((a[0]+b[0])/2,a[1]-35),label,27)

def torso_plate(code,kind):
    width,height=2160,2700
    is_width=kind=='width'
    variants=('v12_plain','v13_plain') if is_width else ('v13_plain','v13_checker')
    title=f'{code}｜'+('胴の横幅だけを修正' if is_width else '無地と1pxチェックで胴・腰を照合')
    subtitle=('列：正面・真横 / 段：v12・v13 / 胴と腰は上下位置・高さ・奥行きを保持' if is_width else
              '同じv13の形とUV / 列：正面・真横 / 段：無地・1pxチェック')
    im=canvas(width,height,title,subtitle);d=ImageDraw.Draw(im);panels=[]
    for c,label in enumerate(('正面','真横')):text(d,(580+c*1000,239),label,34,SECOND,True,'ma')
    for i,variant in enumerate(variants):
        r=row(code,variant);es=elements(r);yy=345+i*1110
        if is_width:
            title2=('v12 修正元' if i==0 else 'v13 修正後')+f"  胴 {fmt(size(es['abdomen'])[0])}u / 腰 {fmt(size(es['pelvis'])[0])}u"
        else:title2='無地：形の段差' if i==0 else '1pxチェック：実UVの画素幅'
        labelbar(d,yy-67,width,title2)
        for c,key in enumerate(('torso_front','torso_side')):
            matching(row(code,variants[0]),row(code,variants[1]),key)
            xx=60+c*1040
            panels.append(paste(im,r,key,xx,yy))
            if is_width and key=='torso_front':
                width_marker(d,r,key,es['abdomen'],xx,yy,'胴 '+fmt(size(es['abdomen'])[0])+'u')
                width_marker(d,r,key,es['pelvis'],xx,yy,'腰 '+fmt(size(es['pelvis'])[0])+'u')
    if is_width:
        footer(im,['v13の腰は胴より左右各0.1u外側。腰・太ももを広げず、女性のくびれも控えめ。',
                   '真横のY・Z形状はv12のまま。比較のため胸郭・胴・腰のみ表示（女性は胸2箱も表示）。'])
    else:
        footer(im,['腰の高さ1.5uは1.5pxのUV幅。端の部分画素を残し、2pxへ丸めない。',
                   'チェックの1マス=1px。斜め投影や部分画素の見かけと、UV上の実寸を区別する。'])
    save(im,f'{code}-'+('width-comparison' if is_width else 'torso-plain-checker')+'.png',panels)

def full_plate(code):
    width,height=2640,2910
    im=canvas(width,height,f'{code}｜同じ原本の無地・1pxチェック',
              '列：正面・真横・斜め前 / 段：無地・1pxチェック / 同じ縮尺・姿勢・床線・照明')
    d=ImageDraw.Draw(im);panels=[]
    for c,label in enumerate(('正面','真横','斜め前')):text(d,(460+c*860,241),label,34,SECOND,True,'ma')
    for i,variant in enumerate(('v13_plain','v13_checker')):
        r=row(code,variant);yy=353+i*1225
        labelbar(d,yy-66,width,'無地：全身のシルエット' if i==0 else '1pxチェック：同じ形・同じUVの確認用テクスチャ')
        for c,key in enumerate(('full_front','full_side','full_oblique')):
            matching(row(code,'v13_plain'),row(code,'v13_checker'),key)
            panels.append(paste(im,r,key,60+c*860,yy,floor=True))
    footer(im,['胴幅以外の形はv12から保持。胸・手・腕の長さ比・膝・すね・足裏・全高を変更しない。',
               'テクスチャを切り替えた検証図。顔・服の仕上げや局所的な高解像度化は行っていない。'])
    save(im,f'{code}-full-body-plain-checker.png',panels)

def hand_plate(code):
    width,height=2160,2990
    im=canvas(width,height,f'{code}｜1u未満の指も丸めず確認',
              '列：無地・1pxチェック / 行：右手正面・左手正面・右手斜め前 / 各行のカメラは共通')
    d=ImageDraw.Draw(im);panels=[]
    for c,label in enumerate(('無地','1pxチェック')):text(d,(570+c*1040,239),label,34,SECOND,True,'ma')
    keys=('hand_R_front','hand_L_front','hand_R_oblique')
    for i,key in enumerate(keys):
        yy=345+i*815
        labelbar(d,yy-65,width,('右手・正面','左手・正面','右手・斜め前')[i])
        for c,variant in enumerate(('v13_plain','v13_checker')):
            a,b=row(code,'v13_plain','open'),row(code,'v13_checker','open');matching(a,b,key)
            panels.append(paste(im,row(code,variant,'open'),key,60+c*1040,yy,scale=.95))
    cross='0.42×0.60u、親指0.49×0.60u' if code=='B-M2' else '0.38×0.55u、親指0.45×0.55u'
    footer(im,[f'4指の断面は{cross}。形・長さ・向き・5指の隙間はv12を保持。',
               '1u未満の軸には完全な1画素が入らない。色は表示されるが、独立した1pxの描き込み領域とは数えない。'])
    save(im,f'{code}-hands-plain-checker.png',panels)

for code in ('B-M2','B-F2'):
    torso_plate(code,'width')
    full_plate(code)
    torso_plate(code,'checker')
    hand_plate(code)
MANIFEST['figure_composition']={'method':'Source render alpha composited without retouching; only panel labels and measured dimension annotations added.','figures':RECORDS}
(V13/'render-manifest.json').write_text(json.dumps(MANIFEST,ensure_ascii=False,indent=2)+'\n')
print(json.dumps([{'path':r['path'],'size':[r['width'],r['height']]} for r in RECORDS],ensure_ascii=False,indent=2))
