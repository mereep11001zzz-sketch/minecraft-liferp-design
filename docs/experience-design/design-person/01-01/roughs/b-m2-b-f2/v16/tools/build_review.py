#!/usr/bin/env python3
"""Build v16 review from saved models, integer UV ledger and rendered PNGs."""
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
SOURCE_COMMIT='a50db0b7861843d8cea28abb2317787bfb6942ed'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def num(x):return f'{x:.3f}'.rstrip('0').rstrip('.')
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
 d=Layout()
 metrics=json.loads((V/'geometry-metrics.json').read_text())
 audit=json.loads((V/'proof/numeric-audit.json').read_text())
 d.start('男女の胴の奥行きだけ調整 / v16','LifeRP 01-01  |  2026-12-11 JST  |  採用前の比較')
 d.wrap(MARGIN,118,'胸郭と腰の間にある胴を、\n腰より0.2u浅くする。',PAGE_W-2*MARGIN,27,True,leading=1.5)
 d.table(242,[180,200,200,193.89],[
  ['対象','胴・修正前','胴・修正後','腰・保持'],
  ['男性 B-M2','奥行き 2.8u','奥行き 2.2u','奥行き 2.4u'],
  ['女性 B-F2','奥行き 2.6u','奥行き 2.0u','奥行き 2.2u']],row_height=59,size=17)
 d.text(MARGIN,455,'前後の中心は固定。腹側・背中側を各0.3u内側へ。',19,True,color=ACCENT)
 y=d.wrap(MARGIN,500,'胴の横幅・高さ・支点・回転、腰の寸法と位置はv15を保持。男性の掌、女性の胸郭と胸パーツ、腕・脚・顔8×8px枠も、修正元の形を引き継ぐ。',PAGE_W-2*MARGIN,17)
 d.text(MARGIN,y+29,'最初は 2頁 → 3頁',26,True,color=ACCENT)
 y+=88
 for line in ['2頁：男性の真横・斜め。3頁：女性の同じ比較。',
              '4頁：男女の全身。5頁：接合の中央断面。',
              '6頁：チェック・1px線。7頁：変更8面のUVと原本案内。']:
  y=d.wrap(MARGIN,y,line,PAGE_W-2*MARGIN,17)+13
 d.rect((MARGIN,970,PAGE_W-MARGIN,1120),PALE)
 d.wrap(MARGIN+18,985,'修正元：GitHub main a50db0b のv15編集原本12点。\n1ブロック = 1m = 16u。1u = 6.25cm。\n比較は同じカメラ・縮尺・照明の無地グレー。形状の採用はレビュー待ち。',PAGE_W-2*MARGIN-36,15.5)

 figpage(d,'B-M2 / 胴 2.8 → 2.2u、腰 2.4uを保持',
  'B-M2-torso-depth-comparison.png',
  '左v15・右v16。上は真横、下は斜め。胴は幅5.3u・高さ3.2uを維持し、奥行きだけ0.6u縮小。頭と手足を表示から外した部位比較。原本の箱・支点・回転はそのまま。',
  section='02 / V15 BEFORE - V16 CANDIDATE')
 figpage(d,'B-F2 / 胴 2.6 → 2.0u、腰 2.2uを保持',
  'B-F2-torso-depth-comparison.png',
  '左v15・右v16。男性と同じカメラ・縮尺。胴は幅4.9u・高さ3.0uを維持し、奥行きだけ0.6u縮小。胸郭・胸パーツの大きさ、位置、回転はv15と一致する。',
  section='03 / V15 BEFORE - V16 CANDIDATE')

 d.start('全身 / 同じ姿勢と縮尺でつながりを確認','04 / FULL BODY CONTEXT')
 d.wrap(MARGIN,107,'上は男性、下は女性。左2列が真横、右2列が斜め。各組の左v15・右v16。頭・手・脚を含む全要素を描画。胴の奥行き以外の形状は保持した。',PAGE_W-2*MARGIN,14.2)
 d.image(V/'figures/full-body-depth-comparison.png',(MARGIN,185,PAGE_W-MARGIN,935))
 d.table(966,[200,190,190,193.89],[['対象','胴の横幅','胴の高さ','全高'],['B-M2 / 保持','5.3u','3.2u','29.6u'],['B-F2 / 保持','4.9u','3.0u','28.4u']],row_height=44,size=14)

 figpage(d,'胸郭 → 胴 → 腰 / 接合の隙間は0u',
  'torso-joint-sections.png',
  '保存原本のX=0中央断面。前は右。青緑線が接触範囲で、寸法表記は奥行き。男性の接合Yは19.0 / 15.8u、女性は18.2 / 15.2u。上下位置は固定。v16では胴の接合面全体が隣接面の範囲に収まる。',
  section='05 / EXACT MODEL SECTION - STATIC CONTACT')

 d.start('UV / 胴の左右・上下4面だけ調整','06 / EXACT SAVED UV AND TEXTURES')
 d.wrap(MARGIN,108,'左右面の横方向、上下面の縦方向に割り当てる奥行き分を3pxから2pxへ。48×96pxの既存配置内で縮め、胴の正面・背面、ほかの箱のUV座標は保持する。',PAGE_W-2*MARGIN,15)
 d.image(V/'figures/abdomen-uv-comparison.png',(MARGIN,200,PAGE_W-MARGIN,765))
 d.text(MARGIN,800,'画像6枚と、モデル内のPNGはv15と同じバイト列。',18,True,color=ACCENT)
 y=d.wrap(MARGIN,842,'上は男性、下は女性。左2列は1pxチェック、右2列は1px線。各組の左v15・右v16。旧画像の同じ島の一部を使い、描き込みやアトラス全体の再配置は行っていない。',PAGE_W-2*MARGIN,14.5)
 y=d.wrap(MARGIN,y+20,'奥行き方向の1pxの実寸は、男性1.1u、女性1.0u。整数UVは画素密度が完全に一様という意味ではない。チェック位相はUVの切断境界で変わり得る。',PAGE_W-2*MARGIN,14.5)
 d.wrap(MARGIN,y+20,'顔の正面UV [8, 8, 16, 16] は8×8pxのまま。無地グレーで、顔・髪・服・肌の描き込みは加えていない。',PAGE_W-2*MARGIN,14.5)

 d.start('変更面の実測値 / 原本と確認範囲','07 / DIMENSIONS, UV LEDGER AND EDITABLE SOURCES')
 d.wrap(MARGIN,107,'重複を除く全336面のうち変更は男女各4面、計8面。N/S（正面・背面）は保持。UV端点の向きと既存スロットの最小座標を維持する。',PAGE_W-2*MARGIN,13.4)
 table=[['対象 / 面','実寸u：前 → 後','枠px：前 → 後','UV端点：前 → 後']]
 for row in json.loads((V/'uv-changed-faces.json').read_text()):
  face={'east':'右 E','west':'左 W','up':'上 U','down':'下 D'}[row['face']]
  old=row['source_uv'];new=row['uv']
  table.append([row['code']+' / '+face,
   pair([row['source_width_u'],row['source_height_u']])+' → '+pair([row['width_u'],row['height_u']]),
   pair([abs(old[2]-old[0]),abs(old[3]-old[1])])+' → '+pair([row['width_px'],row['height_px']]),
   ','.join(map(str,old))+' → '+','.join(map(str,new))])
 d.table(175,[122,192,138,321.89],table,row_height=36,size=11.8)
 d.text(MARGIN,535,'静止原本の独立確認',18,True)
 d.table(570,[190,583.89],[['対象','結果'],['形状・保存内容','12原本、320確認項目、失敗0件'],['接合・接触面積','上下とも隙間0u。男性11.66u² / 女性9.8u²'],['UV・保持部位','整数・画像内・非重複・1px以上の余白。顔枠・他要素を保持']],row_height=39,size=13.6)
 d.text(MARGIN,755,'編集原本：男女 × 2姿勢 × 無地・チェック・1px線 = 12点',17,True)
 d.wrap(MARGIN,794,'同じ保存点の models/README.md から選ぶ。\n姿勢：開き手は open、腕を下ろした姿勢は relaxed_down。無地表示は plain。\n各原本に3種の診断画像を内蔵し、UUID・階層・支点を保持している。',PAGE_W-2*MARGIN,14.2)
 y=890
 d.text(MARGIN,y,'修正元の固定コミット / a50db0b（v15）',14.5,True,color=ACCENT)
 d.link((MARGIN,y-2,PAGE_W-MARGIN,y+26),uri=f'{REPO}/tree/{SOURCE_COMMIT}/{BASE}/v15/models')
 d.text(MARGIN,936,'原本一覧 / v16 models/README.md',14.5,True,color=ACCENT)
 d.link((MARGIN,934,PAGE_W-MARGIN,963),uri=f'{REPO}/blob/main/{BASE}/v16/models/README.md')
 d.rect((MARGIN,995,PAGE_W-MARGIN,1117),PALE)
 d.wrap(MARGIN+15,1009,'静止形状・保存データ・原本由来の比較画像を確認。Blockbench GUI実開き、可動、MOD実機は未検証。採用前の比較であり、Codex起動・MOD実装・採用確定は行っていない。刊行・固定版再取得の記録は publication-audit.md を参照。',PAGE_W-2*MARGIN-30,13.8)
 for i,ops in enumerate(d.pages,1):
  ops.append({'kind':'line','start':(MARGIN,1140),'end':(PAGE_W-MARGIN,1140),'color':LINE,'width':.7})
  footer=f'LifeRP 01-01 / v16 / design comparison / {i:02d} / {len(d.pages):02d}'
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
        doc.set_metadata({'title':'LifeRP 01-01 v16 | 男女の胴の奥行きだけ調整','author':'LifeRP design','subject':'v15から胴の奥行きだけ変更。真横・斜め・全身・接合断面と必要な8面UVを比較する採用前資料。'})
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
    result={'edition':'v16','pdf_sha256':digest(output),'pages':len(layout.pages),'page_format':'A3 portrait','size_bytes':output.stat().st_size,'all_pages_rendered':True,'text_bounds_failures':bounds,'images':embeddings,'page_coverage':coverage,'visual_review':'required after generation','first_review_pages':[2,3],'dimensions_page':1,'changed_uv_ledger_page':7}
    (V/'proof/pdf-generation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['pages','size_bytes','pdf_sha256']}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--proof-dir',type=Path,required=True);a=p.parse_args()
    publish_pdf(build(),a.proof_dir)


