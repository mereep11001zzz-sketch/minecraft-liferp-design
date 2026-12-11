#!/usr/bin/env python3
"""Build v17 review from saved models, integer UV ledger and rendered PNGs."""
from pathlib import Path
import argparse,base64,hashlib,io,json,math,tempfile
import fitz
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont
V=Path(__file__).resolve().parents[1]
ROOT=V.parent
PAGE_W,PAGE_H,MARGIN=841.89,1190.551,34
INK,SECOND,ACCENT=(.12,.19,.24),(.31,.38,.43),(.12,.39,.47)
LINE,PALE,BG=(.80,.84,.87),(.91,.95,.97),(.98,.985,.99)
WARM=(1,.951,.881)
REGULAR=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
CODES=('B-M2','B-F2')
FACES=('north','east','south','west','up','down')
REPO='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design'
BASE='docs/experience-design/design-person/01-01/roughs/b-m2-b-f2'
SOURCE_COMMIT='b42f7be1ed75e7387c18abb28658470c83c97e14'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def num(x):return f'{x:.6f}'.rstrip('0').rstrip('.')
def pair(x):return ' x '.join(num(float(v)) for v in x)

class Layout:
    def __init__(self):
        self.pages,self.titles,self.texts=[],[],[]
        self.fonts={'regular':fitz.Font(fontfile=str(REGULAR)),'bold':fitz.Font(fontfile=str(BOLD))}

    @property
    def page(self):return self.pages[-1]

    def rect(self,box,fill=None,stroke=None,width=1):
        self.page.append({'kind':'rect','box':list(box),'fill':fill,'stroke':stroke,'width':width})

    def line(self,start,end,color=LINE,width=1):
        self.page.append({'kind':'line','start':start,'end':end,'color':color,'width':width})

    def text(self,x,y,text,size=15,bold=False,color=INK,max_width=None):
        text=str(text); font=self.fonts['bold' if bold else 'regular']
        if max_width is not None:
            while font.text_length(text,fontsize=size)>max_width and size>8.5:size-=.25
        assert x+font.text_length(text,fontsize=size)<=PAGE_W-15,(text,x,size)
        assert 0<=y<=PAGE_H-12,(text,y)
        self.page.append({'kind':'text','x':x,'y':y,'text':text,'size':size,'font':'bold' if bold else 'regular','color':color})
        self.texts.append(text)

    def wrap(self,x,y,text,width,size=15,bold=False,color=INK,leading=1.55):
        font=self.fonts['bold' if bold else 'regular'];lines=[]
        for para in text.split('\n'):
            line=''
            for char in para:
                if line and char not in '。、，．！？）」』】' and font.text_length(line+char,fontsize=size)>width:
                    lines.append(line);line=char
                else:line+=char
            lines.append(line)
        for i,line in enumerate(lines):self.text(x,y+i*size*leading,line,size,bold,color)
        return y+len(lines)*size*leading

    def image(self,path,box):self.page.append({'kind':'image','path':str(path),'box':list(box)})

    def link(self,box,page=None,uri=None):self.page.append({'kind':'link','box':list(box),'page':page,'uri':uri})

    def start(self,title,section):
        self.pages.append([]);self.titles.append(title)
        self.rect((0,0,PAGE_W,PAGE_H),BG)
        self.text(MARGIN,21,section,11.3,True,ACCENT,max_width=PAGE_W-2*MARGIN)
        self.text(MARGIN,47,title,24,True,max_width=PAGE_W-2*MARGIN)
        self.line((MARGIN,88),(PAGE_W-MARGIN,88))

    def table(self,y,widths,rows,row_height=38,size=13):
        assert math.isclose(sum(widths),PAGE_W-2*MARGIN,abs_tol=.1)
        for row_i,row in enumerate(rows):
            top=y+row_i*row_height
            self.rect((MARGIN,top,PAGE_W-MARGIN,top+row_height),PALE if row_i==0 else ((1,1,1) if row_i%2 else (.95,.965,.975)),LINE,.6)
            x=MARGIN
            for col,w in zip(row,widths):
                self.text(x+9,top+10,col,size,row_i==0,max_width=w-18);x+=w
        return y+len(rows)*row_height


def pixels(d,path,x,y,size,grid=True):
    im=Image.open(path).convert('RGBA');scale=size/max(im.size)
    for py in range(im.height):
        for px in range(im.width):
            rgb=im.getpixel((px,py))
            bg=(.92,.94,.95) if (px+py)%2==0 else (.80,.84,.86)
            fill=tuple(c/255 for c in rgb[:3]) if rgb[3] else bg
            d.rect((x+px*scale,y+py*scale,x+(px+1)*scale,y+(py+1)*scale),fill)
    if grid:
        for px in range(im.width+1):d.line((x+px*scale,y),(x+px*scale,y+im.height*scale),(.57,.64,.67),.35)
        for py in range(im.height+1):d.line((x,y+py*scale),(x+im.width*scale,y+py*scale),(.57,.64,.67),.35)
    return im.width*scale,im.height*scale


def figpage(d,title,file,body,section='比較 / EDITABLE SOURCE RENDER'):
    d.start(title,section)
    y=d.wrap(MARGIN,106,body,PAGE_W-2*MARGIN,13.2,leading=1.45)
    d.image(V/'figures'/file,(MARGIN,y+14,PAGE_W-MARGIN,1080))



def build():
 d=Layout();audit=json.loads((V/'proof/numeric-audit.json').read_text())
 assert audit['all_checks_passed'] and audit['failure_count']==0
 d.start('女性の前腕の太さだけ調整 / v17','LifeRP 01-01  |  2026-12-11 JST  |  採用前の比較')
 d.wrap(MARGIN,107,'修正元：main b42f7be のv16。男性の前腕÷上腕を、女性の上腕寸法に掛ける。\n幅：2.0÷2.1=20/21。厚み：1.9÷2.1=19/21。女性の上腕は左右とも2.0×2.0u。',PAGE_W-2*MARGIN,14.6)
 table=[['対象','上腕 幅×厚みu','前腕 幅×厚みu','前腕÷上腕：幅 / 厚み'],
  ['男性R / 参照','2.1 × 2.1','2.0 × 1.9','95.238095% / 90.476190%'],
  ['男性L / 参照','2.1 × 2.1','2.0 × 1.9','95.238095% / 90.476190%'],
  ['女性R / v16','2.0 × 2.0','1.55 × 1.45','77.5% / 72.5%'],
  ['女性L / v16','2.0 × 2.0','1.55 × 1.45','77.5% / 72.5%'],
  ['女性R / v17','2.0 × 2.0','1.904762 × 1.809524','95.238095% / 90.476190%'],
  ['女性L / v17','2.0 × 2.0','1.904762 × 1.809524','95.238095% / 90.476190%']]
 d.table(179,[128,164,218,263.89],table,row_height=39,size=12.7)
 d.wrap(MARGIN,477,'男性は比率の参照のみ。下図は変更していない男性の右腕。左右の実寸は上表で確認する。',PAGE_W-2*MARGIN,13.4)
 d.image(V/'figures/male-arm-ratio-reference.png',(MARGIN,518,PAGE_W-MARGIN,1013))
 d.text(MARGIN,1040,'最初は 2頁（女性右腕）→3頁（女性左腕）',21,True,color=ACCENT)
 d.wrap(MARGIN,1083,'寸法は回転前の局所X＝幅、局所Z＝厚み。女性の算出値は40/21 × 38/21u。\n端点は小数12桁で保存。1ブロック=1m=16u、1u=6.25cm。',PAGE_W-2*MARGIN,12.6)

 figpage(d,'B-F2 右腕 / 前腕の断面だけ調整',
  'B-F2-right-arm-comparison.png',
  '上v16・下v17。左から正面・真横（外側）・斜め。前腕は1.55×1.45uから1.904762×1.809524uへ。上腕、前腕の長さ4.0u、肘と手首の支点、掌と指を保持。同じ姿勢・カメラ・縮尺・照明で比較する。',
  section='02 / FEMALE RIGHT ARM - V16 BEFORE / V17 CANDIDATE')
 figpage(d,'B-F2 左腕 / 右腕と同じ比率を適用',
  'B-F2-left-arm-comparison.png',
  '上v16・下v17。左から正面・真横（外側）・斜め。左前腕も1.904762×1.809524u。前腕の中心を保ち、左右で同じ断面と比率にする。掌を固定したため手首の段差は残り、肘・手首の接触は維持する。',
  section='03 / FEMALE LEFT ARM - V16 BEFORE / V17 CANDIDATE')
 figpage(d,'女性の全身 / 前腕以外の形を保持',
  'B-F2-full-body-comparison.png',
  '上v16・下v17。正面・真横・斜め。腕の長さ、上腕、手、胸郭・胸パーツ、胴の奥行き2.0u、腰、脚、頭と顔8×8枠は変更しない。全身表示でも、前腕だけの差分になっていることを確認する。',
  section='04 / FULL BODY - SAME SCALE, POSE AND LIGHTING')

 d.start('肘と手首 / 接触を保ち、掌の寸法を維持','05 / EXACT CONTACT CROSS-SECTIONS')
 d.wrap(MARGIN,107,'接合面を中心にそろえて比べた寸法図。上段は肘、下段は手首。上腕・掌は固定。\n両姿勢・左右の接触は公称隙間0u。既存の座標丸めを含め、許容差1×10^-8u内で照合した。',PAGE_W-2*MARGIN,14)
 d.image(V/'figures/B-F2-joint-contacts.png',(MARGIN,177,PAGE_W-MARGIN,967))
 d.table(987,[118,220,260,175.89],[['v17接合','接触面積','片側段差：幅 / 厚み','隙間'],
  ['肘','約3.446712u²','0.047619 / 0.095238u','公称0u'],
  ['手首','2.2475u²','0.177381 / 0.179762u','公称0u']],row_height=41,size=12.4)

 d.start('UV / 前腕で必要になった範囲だけ補う','06 / CHECKER AND ONE-PIXEL LINE DIAGNOSTICS')
 d.wrap(MARGIN,107,'左右前腕の東西・上下面だけ、厚み方向の割当を1pxから2pxへ。上は右腕、下は左腕。\n各組の左v16・右v17。アトラス48×96pxの既存配置を保ち、他の箱のUVは変更していない。',PAGE_W-2*MARGIN,14)
 d.image(V/'figures/B-F2-forearm-uv-comparison.png',(MARGIN,186,PAGE_W-MARGIN,891))
 d.text(MARGIN,919,'追加は各画像24画素。以前から使っていた画素は保持。',17.5,True,color=ACCENT)
 y=d.wrap(MARGIN,957,'広がる面が読む透明部分だけを埋めた。無地は同じグレー、チェックは隣の画素から交互に、1px線は同じ行へ延長。正面・背面の2×4px枠はそのまま使う。',PAGE_W-2*MARGIN,13.6)
 d.wrap(MARGIN,y+16,'顔8×8枠と他の描画内容は保持。整数UVは一律の画素密度を意味しない。UV切断部や異なる箱の境界で、チェックや診断線の完全な連続を保証するものではない。',PAGE_W-2*MARGIN,13.4)

 d.start('変更UV・実測値 / 編集原本と確認範囲','07 / MINIMAL UV CHANGES AND EDITABLE SOURCES')
 d.wrap(MARGIN,107,'全336面のうちUV座標を変更したのは女性前腕8面。実寸は左右各6面、計12面で変化。\nN/S面のUVは2×4pxを保持し、幅の実寸だけ1.55→1.904762uとなる。',PAGE_W-2*MARGIN,13.3)
 table=[['腕 / 面','実寸u：前 → 後','枠px：前 → 後','UV端点：前 → 後']]
 for row in json.loads((V/'uv-changed-faces.json').read_text()):
  face={'east':'E','west':'W','up':'UP','down':'DN'}[row['face']];side='R' if '_R_' in row['element'] else 'L'
  old=row['source_uv'];new=row['uv']
  table.append([side+' / '+face,pair([row['source_width_u'],row['source_height_u']])+' → '+pair([row['width_u'],row['height_u']]),
   pair([row['source_width_px'],row['source_height_px']])+' → '+pair([row['width_px'],row['height_px']]),
   ','.join(map(str,old))+' → '+','.join(map(str,new))])
 d.table(177,[80,235,112,346.89],table,row_height=35,size=11.8)
 d.wrap(MARGIN,511,'保存寸法：左右前腕とも幅1.904761904762 × 長さ4.0 × 厚み1.809523809524u。\n中心・支点・回転はv16を保持。表の表示値は小数6桁に丸めている。',PAGE_W-2*MARGIN,12.7)
 d.table(574,[192,581.89],[['確認','結果'],
  ['独立数値検査',f"女性6原本・男性参照6原本、{audit['check_count']}項目、失敗0件"],
  ['保持','男性は原本のまま。女性の他27箱、掌・上腕・胴・顔枠も一致'],
  ['接合とUV','左右・両姿勢で接触を確認。UVの整数・画像内・非重複・余白を確認']],row_height=39,size=13)
 d.text(MARGIN,756,'女性6原本：2姿勢 × 無地・チェック・1px線',18,True)
 d.wrap(MARGIN,795,'開き手は open、腕を下ろした姿勢は relaxed_down。無地表示は plain。\n各モデルに3種のPNGを内蔵。男性はv16の原本を参照し、作り直していない。',PAGE_W-2*MARGIN,13.8)
 d.text(MARGIN,874,'女性v17 / models/README.md',14.8,True,color=ACCENT)
 d.link((MARGIN,871,PAGE_W-MARGIN,900),uri=f'{REPO}/blob/main/{BASE}/v17/models/README.md')
 d.text(MARGIN,922,'男性の固定参照 / b42f7be のv16原本',14.8,True,color=ACCENT)
 d.link((MARGIN,919,PAGE_W-MARGIN,948),uri=f'{REPO}/blob/{SOURCE_COMMIT}/{BASE}/v16/models/README.md')
 d.rect((MARGIN,992,PAGE_W-MARGIN,1120),PALE)
 d.wrap(MARGIN+15,1008,'保存原本の静止形状・接触・UVと原本由来の描画を確認。Blockbench GUI実開き、可動、MOD実機は未検証。採用前の比較で、Codex起動・MOD実装・採用確定は行っていない。保存後の再取得確認は publication-audit.md を参照。',PAGE_W-2*MARGIN-30,13.8)
 for i,ops in enumerate(d.pages,1):
  ops.append({'kind':'line','start':(MARGIN,1140),'end':(PAGE_W-MARGIN,1140),'color':LINE,'width':.7})
  footer=f'LifeRP 01-01 / v17 / design comparison / {i:02d} / {len(d.pages):02d}'
  ops.append({'kind':'text','x':MARGIN,'y':1154,'text':footer,'size':10,'font':'regular','color':SECOND});d.texts.append(footer)
 return d

def publish_pdf(layout,proof):
    proof.mkdir(parents=True,exist_ok=True);doc=fitz.open();embeddings=[]
    with tempfile.TemporaryDirectory() as td:
        fonts={}
        for name,path in [('regular',REGULAR),('bold',BOLD)]:
            face=TTFont(path,fontNumber=0);sub=subset.Subsetter(options=subset.Options(retain_gids=True))
            sub.populate(text='\n'.join(layout.texts));sub.subset(face);target=Path(td)/(name+'.otf');face.save(target);face.close();fonts[name]=target
        for number,ops in enumerate(layout.pages,1):
            p=doc.new_page(width=PAGE_W,height=PAGE_H)
            for name,path in fonts.items():p.insert_font(fontname='CJK'+name,fontfile=str(path))
            for op in ops:
                kind=op['kind']
                if kind=='rect':p.draw_rect(fitz.Rect(op['box']),color=op['stroke'],fill=op['fill'],width=op['width'])
                elif kind=='line':p.draw_line(op['start'],op['end'],color=op['color'],width=op['width'])
                elif kind=='text':p.insert_text((op['x'],op['y']+op['size']*.92),op['text'],fontname='CJK'+op['font'],fontsize=op['size'],color=op['color'])
                elif kind=='image':
                    path=Path(op['path']);p.insert_image(fitz.Rect(op['box']),filename=str(path),keep_proportion=True)
                    embeddings.append({'page':number,'path':str(path.relative_to(V)),'sha256':digest(path)})
        for p,ops in zip(doc,layout.pages):
            for op in ops:
                if op['kind']=='link':p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(op['box']),'uri':op['uri']})
        doc.set_metadata({'title':'LifeRP 01-01 v17 | 女性の前腕の太さだけ調整','author':'LifeRP design','subject':'v16の男性の前腕対上腕比率を女性へ適用。女性左右前腕の断面だけを変更し、正面・真横・斜めと接合・UVを比較。'})
        doc.set_toc([[1,t,i+1] for i,t in enumerate(layout.titles)])
        output=V/'review.pdf';doc.save(output,garbage=4,deflate=True,use_objstms=1);doc.close()
    bounds=[];coverage=[]
    with fitz.open(output) as doc:
        for i,p in enumerate(doc):
            p.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(proof/f'page-{i+1:02d}.png')
            for b in p.get_text('dict')['blocks']:
                for l in b.get('lines',[]):
                    for s in l['spans']:
                        r=fitz.Rect(s['bbox'])
                        if not(0<=r.x0 and 0<=r.y0 and r.x1<=PAGE_W and r.y1<=PAGE_H):bounds.append({'page':i+1,'text':s['text'],'bbox':list(r)})
            coverage.append({'page':i+1,'title':layout.titles[i],'image_count':len(p.get_images()),'text_characters':len(p.get_text()),'render_sha256':digest(proof/f'page-{i+1:02d}.png')})
    assert not bounds,bounds
    for start in range(0,len(layout.pages),4):
        im=Image.new('RGB',(1000,1414),'#ccd5da')
        for j in range(min(4,len(layout.pages)-start)):
            p=Image.open(proof/f'page-{start+j+1:02d}.png').convert('RGB');p.thumbnail((500,707),Image.Resampling.LANCZOS);im.paste(p,((j%2)*500,(j//2)*707))
        im.save(proof/f'contact-{start+1:02d}-{min(start+4,len(layout.pages)):02d}.png')
    result={'edition':'v17','pdf_sha256':digest(output),'pages':len(layout.pages),'page_format':'A3 portrait','size_bytes':output.stat().st_size,'all_pages_rendered':True,'text_bounds_failures':bounds,'images':embeddings,'page_coverage':coverage,'visual_review':'required after generation','first_review_pages':[2,3],'dimensions_page':1,'changed_uv_ledger_page':7}
    (V/'proof/pdf-generation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['pages','size_bytes','pdf_sha256']}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--proof-dir',type=Path,required=True);a=p.parse_args()
    publish_pdf(build(),a.proof_dir)


