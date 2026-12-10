"""Exact SVG technical UV diagrams from saved UV data; PNGs are print previews.

SVG coordinate values retain the original fractional UV endpoints. Pixel grids
are the atlas's global integer grid, not a local rescaled checker pattern.
"""
from pathlib import Path
import html, json, math, subprocess
try:
    import cairosvg
except ImportError:
    cairosvg=None
from PIL import Image

V=Path(__file__).resolve().parents[1]
OUT=V/'uv'
COLORS={'north':'#82b8e5','east':'#9bcea7','south':'#ebd66d','west':'#e2a0c3','up':'#f4f6f8','down':'#a7b0bd'}
LABEL={'north':'N','east':'E','south':'S','west':'W','up':'U','down':'D'}
ORDER=('north','east','south','west','up','down')
def f(x): return f'{x:.9f}'.rstrip('0').rstrip('.') if isinstance(x,float) else str(x)
def wh(vals): return ' × '.join(f(v) for v in vals)
def txt(x,y,s,size=24,fill='#203343',weight='normal',anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(s))}</text>'
def rect(x,y,w,h,fill,stroke='none',sw=1,opacity=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>'
def line(x,y,a,b,stroke='#647789',sw=1): return f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{stroke}" stroke-width="{sw}"/>'
def doc(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Noto Sans CJK JP, DejaVu Sans, sans-serif">'+rect(0,0,w,h,'#ffffff')+''.join(body)+'</svg>'
def save(stem,w,h,body,png=True):
    path=OUT/(stem+'.svg');path.parent.mkdir(parents=True,exist_ok=True)
    source=doc(w,h,body);path.write_text(source)
    if png:
        target=OUT/(stem+'.png')
        if cairosvg:
            cairosvg.svg2png(bytestring=source.encode(),write_to=str(target))
        else:
            subprocess.run(['inkscape',str(path),'--export-type=png','--export-filename='+str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return path

def face_grid(uv,x,y,s,origin,face,labels=True):
    u0,v0,u1,v1=uv; a,b=sorted((u0,u1)); c,d=sorted((v0,v1)); U,T=origin
    X=lambda v:x+(v-U)*s;Y=lambda v:y+(v-T)*s
    res=[rect(X(a),Y(c),(b-a)*s,(d-c)*s,COLORS[face])]
    for j in range(math.floor(c+1e-8),math.ceil(d-1e-8)):
        for i in range(math.floor(a+1e-8),math.ceil(b-1e-8)):
            p,q=max(a,i),min(b,i+1);r,t=max(c,j),min(d,j+1)
            if p<q and r<t and (i+j)%2:
                res.append(rect(X(p),Y(r),(q-p)*s,(t-r)*s,'#314557',opacity=.20))
    for i in range(math.ceil(a-1e-8),math.floor(b+1e-8)+1):res.append(line(X(i),Y(c),X(i),Y(d),'#718493',.6))
    for j in range(math.ceil(c-1e-8),math.floor(d+1e-8)+1):res.append(line(X(a),Y(j),X(b),Y(j),'#718493',.6))
    res.append(rect(X(a),Y(c),(b-a)*s,(d-c)*s,'none','#263c4d',1.5))
    if labels and min((b-a)*s,(d-c)*s)>16:
        fontsize=min(26,max(13,min((b-a)*s,(d-c)*s)*.35))
        res.append(txt(X((a+b)/2),Y((c+d)/2)+fontsize*.35,LABEL[face],fontsize,weight='bold',anchor='middle'))
    return res

def make_net(code,box,rows):
    body=[txt(55,62,f'{code}  /  {box["number"]:02d}  {box["name"]}',35,weight='bold'),
          txt(55,109,f'箱の幅 × 高さ × 奥行き = {wh(box["dimensions"])} u',25),
          txt(55,148,f'Box配置 / 面別UV   1u = 1px   基準点 ({f(box["origin"][0])}, {f(box["origin"][1])})',22)]
    nw,nh=box['net_dimensions'];s=min(175,1080/nw,370/nh);x=(1200-nw*s)/2;y=190+(370-nh*s)/2
    for face in ORDER:body+=face_grid(box['faces'][face],x,y,s,box['origin'],face)
    body+=[txt(55,602,'面',22,weight='bold'),txt(130,602,'実寸 u = UV占有 px',22,weight='bold'),
           txt(456,602,'保存UV [u0, v0, u1, v1]',22,weight='bold'),txt(940,602,'完全 / 交差',22,weight='bold')]
    for n,face in enumerate(ORDER):
        r=next(r for r in rows if r['element']==box['name'] and r['face']==face)
        yy=642+n*42
        body+=[rect(50,yy-29,1100,39,'#f1f5f8' if n%2==0 else '#ffffff'),
               txt(66,yy,LABEL[face],23,weight='bold'),txt(130,yy,wh(r['dimensions']),23),
               txt(456,yy,'['+', '.join(f(v) for v in r['uv'])+']',22),
               txt(940,yy,wh(r['complete_cells'])+' / '+wh(r['touched_cells']),21)]
    body+=[txt(55,928,'完全 = 面の中に丸ごと入る1pxセル数（横 × 縦）。交差 = 一部でも触れるセル数。',19),
           txt(55,957,'端で切れるマスは1pxの一部。面の寸法・密度は変更していない。',19)]
    return save('nets/'+code+'-'+box['name'],1200,980,body,png=box['name'] in ('pelvis','hand_R_index'))

def make_atlas(code,model):
    w,h=1800,2120;s=20;x=58;y=185
    body=[txt(58,65,f'{code}  /  Box配置のUV展開図',43,weight='bold'),
          txt(58,115,'64 × 64pxアトラス / 全面 1u = 1px / 小数の面寸法をそのまま保持',27),
          txt(58,153,'塗り分けは面の識別用。原本には無地と1pxチェック柄を同梱。',22)]
    body.append(rect(x,y,64*s,64*s,'#f6f8fa','#8494a2'))
    for i in range(65):
        stroke='#c4cfd7' if i%8 else '#9cabb7'
        body+=[line(x+i*s,y,x+i*s,y+64*s,stroke,.5 if i%8 else 1),line(x,y+i*s,x+64*s,y+i*s,stroke,.5 if i%8 else 1)]
        if i%8==0: body.append(txt(x+i*s,y-9,str(i),16,anchor='middle'))
    for box in model['boxes']:
        for face in ORDER:body+=face_grid(box['faces'][face],x,y,s,(0,0),face,labels=True)
        sx,sy,sw,sh=box['slot']
        body.append(txt(x+sx*s+3,y+sy*s+16,f'{box["number"]:02d}',14,weight='bold'))
    body.append(txt(1380,207,'番号 / 箱名 / 幅×高×奥行き(u)',19,weight='bold'))
    for i,box in enumerate(model['boxes']):
        yy=246+i*47
        body.append(txt(1380,yy,f'{box["number"]:02d}  {box["name"]}',20,weight='bold'))
        body.append(txt(1421,yy+22,wh(box['dimensions']),18))
    yy=1640
    for i,face in enumerate(ORDER):
        xx=70+i*270
        body+=[rect(xx,yy-26,32,32,COLORS[face],'#263c4d'),txt(xx+44,yy,LABEL[face]+' '+face,22)]
    body += [txt(65,1715,'展開の順番：E | N | W | S。UとDは上段。正面はN（-Z）。',27,weight='bold'),
             txt(65,1765,'各箱のN面の左上を整数グリッドへ合わせ、UVの使える面積を確認しやすくした。',25),
             txt(65,1815,'隣の箱との空き領域だけを整数幅で確保。各面の幅・高さには丸めをかけていない。',25),
             txt(65,1875,'原本の方式：Generic / box_uv=false / autouv=0 / 各面UVを明示保存。',25),
             txt(65,1925,'自動Box UVモードに切り替えると小数寸法が切り捨てられるため、切り替えない。',25),
             txt(65,1995,'全箱の個別SVGと全336面の数値表を同梱。指・腰の部分拡大は次の図を参照。',25),
             txt(65,2045,'64pxはアトラスの大きさ。1ブロックあたりの密度は16pxのまま。',25)]
    return save(code+'-atlas',w,h,body)

def make_pixel_budget(rows):
    body=[txt(55,65,'1pxの占有範囲と、完全な1pxセルを区別する',36,weight='bold'),
          txt(55,112,'モデルの寸法とUVの長さは同じ。途中で切れる画素を独立した画素として数えない。',22)]
    tests=[('B-M2','pelvis','腰：高さ1.5u = 1.5px。完全な1行 + 端の0.5px。'),
           ('B-M2','hand_R_index','男性の4指：断面0.42u × 0.60u。1px未満を保持。'),
           ('B-F2','hand_R_index','女性の4指：断面0.38u × 0.55u。1px未満を保持。')]
    for i,(code,element,title) in enumerate(tests):
        yy=180+i*380
        r=next(r for r in rows if r['code']==code and r['element']==element and r['face']=='north')
        body.append(txt(55,yy,title,26,weight='bold'))
        body.append(txt(55,yy+43,'N面 '+wh(r['dimensions'])+'u = '+wh(r['uv_footprint'])+'px',24))
        a,c,b,d=r['uv_range'];s=110
        for j in range(math.ceil(d-c-1e-8)):
            for k in range(math.ceil(b-a-1e-8)):
                body.append(rect(70+k*s,yy+75+j*s,s,s,'#f1f5f7','#d2dce3'))
        body+=face_grid(r['uv'],70,yy+75,s,(a,c),'north',labels=False)
        body.append(txt(770,yy+115,'完全 '+wh(r['complete_cells'])+' セル',25,weight='bold'))
        body.append(txt(770,yy+160,'交差 '+wh(r['touched_cells'])+' セル',25))
        body.append(txt(770,yy+205,'完全セル合計 '+str(r['complete_cell_count']),25))
        body.append(txt(55,yy+330,'UV '+str(r['uv'])+' / 端のマスを含むが、解像度は上げていない。',21))
    body += [txt(55,1375,'完全セル = 横の完全区間数 × 縦の完全区間数。短辺が1u未満なら0。',24),
             txt(55,1425,'指に色は付くが、短辺方向へ独立した1px模様を追加できることを意味しない。',23),
             txt(55,1475,'指・首などの1u未満の形は既存造形の明記済み例外。顔・服の仕上げは未実施。',23)]
    return save('pixel-budget',1200,1520,body)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    layout=json.loads((V/'uv-layout.json').read_text());rows=json.loads((V/'uv-faces.json').read_text())
    for code,model in layout['models'].items():
        subset=[r for r in rows if r['code']==code]
        for b in model['boxes']:make_net(code,b,subset)
        make_atlas(code,model)
        ims=[Image.open(OUT/'nets'/f'{code}-{name}.png').convert('RGB') for name in ('pelvis','hand_R_index')]
        composite=Image.new('RGB',(1200,1980),'white');composite.paste(ims[0],(0,0));composite.paste(ims[1],(0,1000))
        composite.save(OUT/f'{code}-special-nets.png',optimize=True)
    make_pixel_budget(rows)
    print(json.dumps({'individual_svg_nets':sum(len(m['boxes']) for m in layout['models'].values()),'atlas_pngs':2,'special_pngs':2,'pixel_budget_png':1}))

if __name__=='__main__':main()
