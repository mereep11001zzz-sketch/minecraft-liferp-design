#!/usr/bin/env python3
"""Build v15 review from saved models, integer UV ledger and rendered PNGs."""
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
SOURCE_COMMIT='68ebafc97b6d4024465fd3047a0ca74aae231025'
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
 d.start('男性の掌・女性の胸郭と胴 / v15','LifeRP 01-01  |  2026-12-11 JST  |  採用前の無地比較')
 d.wrap(MARGIN,115,'今の等身を保って、必要な幅だけを調整。\n手首の接続と、胸郭・胴の読みやすさを比べる。',PAGE_W-2*MARGIN,24,True,leading=1.55)
 d.table(255,[230,230,313.89],[['変更箇所','v14 → v15','調整の根拠'],['男性・掌の幅','1.8 → 2.0u','前腕の手首面と一致'],['男性・掌の厚み','1.7 → 1.9u','前腕の手首面と一致'],['女性・胸郭の幅','6.4 → 6.2u','肩との接続を保つ縮小'],['女性・胴の幅','5.1 → 4.9u','腰5.3uより左右各0.2u細い'],['女性・胸の一辺','3.2 → 3.1u','変更後の胸郭幅の半分']],row_height=45,size=14)
 d.text(MARGIN,615,'最初は 2頁 → 5頁 → 6頁',23,True,color=ACCENT)
 y=665
 for line in ['2頁：男性の開き手。掌の幅・厚みと手首の段差を確認。','3・4頁：腕を下ろした手首、左手、全身の保持確認。','5頁：女性の全身。6頁：胸郭・胴の正面／真横／斜め。','7〜10頁：1pxチェック柄と1px線を、前後で比較。','11頁：48×96pxのUVと空の顔8×8。12頁：変更寸法。','13頁：変更した箱の36面。14頁：原本・検証範囲。']:
  y=d.wrap(MARGIN,y,line,PAGE_W-2*MARGIN,16)+14
 d.rect((MARGIN,1030,PAGE_W-MARGIN,1120),PALE)
 d.wrap(MARGIN+16,1045,'修正元：GitHub main 68ebafc のv14。無地グレーで比較し、顔・髪・服・肌の陰影は描かない。基本照明による立体の明暗だけを表示。採用判断はレビュー後。',PAGE_W-2*MARGIN-32,14.5)

 pages=[
 ('B-M2 / 開き手の手首を前後で比較','B-M2-open-wrist-comparison.png','左v14、右v15。上から正面・上面・斜め。掌の断面だけを1.8×1.7uから2.0×1.9uへ。掌の長さ1.25u、5指の寸法・開き・親指の支点は保持。上面図で厚みを比較する。'),
 ('B-M2 / 腕を下ろした姿の手首','B-M2-down-wrist-comparison.png','同じ静止姿勢、カメラ、照明、縮尺。正面・真横・斜めの3方向。掌と前腕の接続面4頂点を原本で照合し、左右とも一致を確認した。手首拡大のため前腕の上側は画角外。'),
 ('B-M2 / 左手と全身の保持確認','B-M2-left-and-context-comparison.png','上から左の開き手、腕を下ろした左手、全身。各行の左右は同じ縮尺。右手と同じ断面変更を左手にも適用。全高、頭、脚、肩位置、腕の長さ、指の並びを保持。'),
 ('B-F2 / 全身の正面・真横・斜め','B-F2-full-body-comparison.png','上v14、下v15。3方向すべて同じ縮尺・床位置・照明。胸郭6.4→6.2u、胴5.1→4.9u。腰5.3u、全高28.4u、頭、腕、脚、手を保持。顔は空のまま。'),
 ('B-F2 / 胸郭・胴の3方向比較','B-F2-torso-comparison.png','上v14、下v15。胸郭と胴は横幅だけを各0.2u縮小。胸は各3.1uの立方体で、下向きX=-35°を維持。左右の胸支点Xだけ各0.05u内側へ。真横・斜めで胸郭とのつながりを確認。'),
 ('B-M2 / 開き手のチェックと1px線','B-M2-open-UV-diagnostics.png','左v14、右v15。上は実UVの1pxチェック、下は1pxの診断帯。掌は同じ整数枠を保ち、実寸と1px当たりの大きさだけが変わる。前腕と掌は別の箱なので、線の位置や全格子の連続を接続条件にはしない。'),
 ('B-M2 / 下ろした手のチェックと1px線','B-M2-down-UV-diagnostics.png','同じ静止姿勢でUVを確認。各面の整数座標、画像内、非重複、最小1px余白を全原本で照合。細い指は短辺1pxのまま。1px線が面全体を占める部分は画素予算によるもので、指を太くした結果ではない。'),
 ('B-F2 / 胸郭・胴の1pxチェック','B-F2-torso-checker.png','上v14、下v15。既存のUV端点・面方向を維持。胸郭の正面は6×4px、胴は5×3px、胸は各面3×3px。整数UVと、モデル上の1pxの実寸は別条件として記録する。'),
 ('B-F2 / 胸郭・胴の1px線','B-F2-torso-lines.png','各箱の側面に置いた1px帯で確認する。同じ箱の側面を一周する高さをそろえ、回転した胸は箱の局所座標に従う。異なる箱同士の帯・チェックが全てつながるという意味ではない。'),
 ('48×96pxのUV / 空の顔8×8を維持','UV-atlas-and-empty-face.png','全身は48×96pxを継承。男性162面、女性174面の整数枠と最小1px余白を保持。顔正面のUVは[8,8,16,16]。下段の8×8格子は資料用の補助線で、無地原本には描かれていない。')]
 for n,(title,file,body) in enumerate(pages,2):figpage(d,title,file,body,section=f'{n:02d} / V14 BEFORE - V15 CANDIDATE')

 d.start('変更寸法と、接続を保つ条件','12 / DIMENSIONS IN MODEL UNITS')
 d.wrap(MARGIN,108,'1ブロック=1m、1m=16u、1u=6.25cm。モデルの小数寸法は保持し、整数化するのはUV座標。下表の幅・長さ・厚みは箱の局所軸で測る。',PAGE_W-2*MARGIN,14.5)
 rows=[['対象','v14','v15','差分'],['男性・掌（長さ×幅×厚み）','1.25×1.8×1.7','1.25×2.0×1.9','幅/厚み 各+0.2u'],['男性・前腕の手首断面','2.0×1.9','2.0×1.9','保持'],['女性・胸郭（幅×高×奥行）','6.4×3.6×3.2','6.2×3.6×3.2','幅-0.2u (-3.125%)'],['女性・胴（幅×高×奥行）','5.1×3.0×2.6','4.9×3.0×2.6','幅-0.2u (-3.922%)'],['女性・腰（幅×高×奥行）','5.3×1.5×2.2','5.3×1.5×2.2','保持'],['女性・胸（各立方体一辺）','3.2','3.1','-0.1u / 胸郭幅÷2'],['女性・左右胸の支点X','±1.70','±1.65','各0.05u内側'],['女性・胸のX回転','-35°','-35°','下向きを保持'],['女性・胴と腰の左右幅差','各0.1','各0.2','深いくびれを避ける幅']]
 end=d.table(195,[238,165,165,205.89],rows,row_height=42,size=13)
 y=end+30
 for title,body in [
  ('男性の手首','左右×2姿勢で接続4頂点の最大誤差は1.57×10^-11u。掌の長さ、指の長さ・太さ・開き方、親指支点を保持。全5指の根元が掌に入ることと立体の交差を確認。'),
  ('女性の胸郭と肩','胸郭幅6.2uは元の開き手姿勢の上腕内端X=±3.1uと面が一致する。肩・腕を移動しない縮小幅として選んだ。下ろした姿勢でも接続を確認。'),
  ('女性の胸と胴','左右胸は3.1u立方体。支点Y=20.318801985u、Z=0.4uを保持。胸郭・胴と交差し、中央の間隔0.2uを維持。胸の奥行きの縮小は立方体条件による。')]:
  d.text(MARGIN,y,title,17,True);y=d.wrap(MARGIN,y+30,body,PAGE_W-2*MARGIN,13.5)+19
 d.wrap(MARGIN,1076,'保持：男女の等身・頭・脚・腕の長さ。男性の胸郭・胴、女性の手。変更する箱は男性2箱・女性4箱だけ。',PAGE_W-2*MARGIN,13)

 d.start('変更6箱の36面 / 実寸と整数UV','13 / CHANGED-BOX FACE LEDGER')
 d.wrap(MARGIN,106,'36面のうち実寸が変わるのは32面。女性の胸郭・胴のE/W計4面は奥行き×高さが同じ。UV座標は全336面で保持。下表のu/pxはv15の横・縦の実寸。全336面の精密値はCSV/JSONへ。',PAGE_W-2*MARGIN,12.5)
 widths=[100,40,115,115,65,165,173.89]
 table=[['部位','面','v14 実寸u','v15 実寸u','枠px','UV端点','v15 u/px']]
 ids={'hand_R_palm':'男 R掌','hand_L_palm':'男 L掌','chest':'女 胸郭','abdomen':'女 胴','breast_R':'女 R胸','breast_L':'女 L胸'}
 for r in json.loads((V/'uv-changed-faces.json').read_text()):
  table.append([ids[r['element']],{'north':'N','east':'E','south':'S','west':'W','up':'UP','down':'DN'}[r['face']],pair([r['source_width_u'],r['source_height_u']]),pair([r['width_u'],r['height_u']]),f"{r['width_px']}x{r['height_px']}",','.join(map(str,r['uv'])),pair(r['u_per_px'])])
 d.table(190,widths,table,row_height=23,size=10.7)
 d.wrap(MARGIN,1070,'例：男性の掌northは1.25×2.0uを1×2pxへ。1pxの実寸は1.25×1.0u。整数座標でも物理的なピクセルは必ずしも正方形ではない。',PAGE_W-2*MARGIN,13)

 d.start('検証範囲・編集原本・修正元','14 / VERIFICATION AND EDITABLE SOURCES')
 d.wrap(MARGIN,110,'指定されたv14と開始時のmainは同一。後続の造形変更はなかった。今回の図版は保存した原本の箱・支点・回転・UVから描画し、変更前後に同じ無地・診断画像を使用した。',PAGE_W-2*MARGIN,15)
 checks=[['対象','保存原本で確認した結果'],['原本','男女×2姿勢×無地/チェック/線 = 12ファイル。形状は4点。'],['指定外の形状','変更なし。男性2箱、女性4箱だけ。UUID・箱構成を維持。'],['男性の接合','手首4接続の4頂点一致。全20指接続で根元と交差を確認。'],['女性の接合','肩の接続、胸と胸郭・胴の交差、胸の立方体条件を確認。'],['UV・画像','全336面が整数・範囲内・重複0・最小1px余白。48×96px。'],['無地・顔','全有効面が灰色。顔正面8×8に描き込み・追加箱なし。'],['診断画像','実UVと内蔵PNGをNearest表示。チェックと1px帯の実画素を照合。']]
 d.table(230,[155,618.89],checks,row_height=44,size=13.5)
 d.text(MARGIN,640,'編集原本と資料',19,True)
 y=681
 for label,url in [
  ('v14 修正元 / 68ebafc の原本',REPO+'/tree/'+SOURCE_COMMIT+'/'+BASE+'/v14/models'),
  ('v15 版別索引 / PDF・編集原本・図版・寸法',REPO+'/blob/main/'+BASE+'/README.md'),
  ('v15 全336面台帳 / uv-faces.csv',REPO+'/blob/main/'+BASE+'/v15/uv-faces.csv'),
  ('v15 検版・保存確認 / publication-audit.md',REPO+'/blob/main/'+BASE+'/v15/publication-audit.md')]:
  d.text(MARGIN,y,label,14.5,True,color=ACCENT);d.link((MARGIN,y,MARGIN+760,y+26),uri=url);y+=40
 d.wrap(MARGIN,870,'再現：build_models.py → verify_models.py → render_comparison.py → compose_figures.py → build_review.py。図版の照明による明暗はあるが、テクスチャに肌の陰影は描かない。v14の原本・PDFは変更しない。',PAGE_W-2*MARGIN,13.5)
 d.wrap(MARGIN,990,'確認範囲は保存JSON・内蔵PNG・静止形状・比較画像。BlockbenchのGUI実開き、アニメーション、MOD実機の確認は行っていない。原本は編集可能なbbmodel形式。採用前の比較版として保存する。',PAGE_W-2*MARGIN,13.5)
 d.wrap(MARGIN,1080,'実装・Codex起動・採用確定は対象外。全頁の検版と固定コミット再取得の結果は、同梱の刊行監査で管理する。',PAGE_W-2*MARGIN,12.5)
 assert len(d.pages)==14
 for i,ops in enumerate(d.pages,1):
  ops.append({'kind':'line','start':(MARGIN,1140),'end':(PAGE_W-MARGIN,1140),'color':LINE,'width':.7})
  footer=f'LifeRP 01-01 / v15 / design comparison / {i:02d} / {len(d.pages):02d}'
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
        doc.set_metadata({'title':'LifeRP 01-01 v15 | 男性の掌・女性の胸郭と胴','author':'LifeRP design','subject':'v14とv15の無地比較、男性手首の断面一致、女性胸郭と胴の控えめな幅調整、整数UVの確認'})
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
    result={'edition':'v15','pdf_sha256':digest(output),'pages':len(layout.pages),'page_format':'A3 portrait','size_bytes':output.stat().st_size,'all_pages_rendered':True,'text_bounds_failures':bounds,'images':embeddings,'page_coverage':coverage,'visual_review':'required after generation','first_review_pages':[2,5,6],'dimensions_page':12,'changed_uv_ledger_page':13}
    (V/'proof/pdf-generation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['pages','size_bytes','pdf_sha256']}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--proof-dir',type=Path,required=True);a=p.parse_args()
    publish_pdf(build(),a.proof_dir)


