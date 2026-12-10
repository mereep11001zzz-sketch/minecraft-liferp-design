#!/usr/bin/env python3
"""Build v14 review from saved models, integer UV ledger and rendered PNGs."""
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
SOURCE_COMMIT='538d232454dfb7b5f6742d596ea104a00684c9c2'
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
    d=Layout();rows=json.loads((V/'uv-faces.json').read_text())
    meta=json.loads((V/'model-generation.json').read_text());atlas=meta['atlas']
    d.start('顔8×8・全身の整数UV / v14','LifeRP 01-01  |  2026-12-11 JST  |  採用前の設計・比較')
    d.wrap(MARGIN,115,'今の等身・頭の大きさ・箱構成を保ち、顔の正面だけ8×8に。全身の各面には、余白を持つ整数の描画枠を割り当てる。',PAGE_W-2*MARGIN,24,True,leading=1.55)
    y=270
    y=d.table(y,[220,277,276.89],[['確認対象','B-M2 男性','B-F2 女性'],['形状 / 面数','27箱 / 162面','29箱 / 174面'],['頭の実寸','6 × 6 × 6u','5.8 × 5.8 × 5.8u'],['顔 north / UV','8 × 8px / [8,8,16,16]','同じ8×8格子'],['全身画像','48 × 96px','48 × 96px'],['原本','2姿勢 × 3表示 = 6点','2姿勢 × 3表示 = 6点'],['形状変更','なし / v13と一致','なし / v13と一致']],row_height=43,size=14)
    y=d.wrap(MARGIN,y+35,'読み順',700,20,True)
    for s in ['2頁：顔8×8と透過レイヤー。3・4頁：顔を3状態・3方向で比較。',
              '5・6頁：全身の無地・チェック・試し塗り。7・8頁：試し塗りを大きく確認。',
              '9・10頁：2m・4m・8m相当の見え方。11〜13頁：継ぎ目と細い面。',
              '14・15頁：塗れる共通テンプレートと再利用ルール。16〜23頁：全336面の台帳。',
              '24頁：検証範囲と出典。形状はv13の保存確認版538d232から引き継ぐ。']:
        y=d.wrap(MARGIN,y+9,s,PAGE_W-2*MARGIN,15)
    d.rect((MARGIN,1040,PAGE_W-MARGIN,1120),WARM)
    d.wrap(MARGIN+15,1053,'本番の顔・服は未決定。試し塗りの色や表情は、UVを確かめるための仮見本。今回の到達点は設計と比較。',PAGE_W-2*MARGIN-30,14.5)

    d.start('顔正面8×8 / 同じ格子に透過レイヤー','02 / FACE BASE + EYES + BROWS + MOUTH')
    d.wrap(MARGIN,110,'頭の箱は拡大しない。head.northだけを8×8に割り当て、肌ベースの上に目・眉・口を合成する。表情用の箱・面・厚みは追加しない。',PAGE_W-2*MARGIN,15)
    names=[('肌ベース','face-base-8x8.png'),('目 / 透過','eyes-8x8.png'),('眉 / 透過','brows-8x8.png'),('口 / 透過','mouth-8x8.png')]
    for i,(label,name) in enumerate(names):
        x=MARGIN+i*194;d.text(x,216,label,15,True);pixels(d,V/'layers'/name,x,255,172)
    d.text(MARGIN,465,'合成見本 / 8×8',19,True);pixels(d,V/'layers/face-composite-8x8.png',MARGIN,505,320)
    d.wrap(400,515,'全身画像の顔枠は [8,8] から [16,16]。ベース・目・眉・口は全て8×8の原本を持ち、同じ位置・同じ倍率で重なる。',385,17)
    d.wrap(400,685,'外周1pxは肌色でそろえる。顔の描き込みを中央に置くことで、側面との境目に目・口の色が出ないようにする。透明部分を含む全64セルを編集できる。',385,15)
    d.table(870,[220,277,276.89],[['顔正面の換算','B-M2','B-F2'],['実寸 → 描画枠','6 × 6u → 8 × 8px','5.8 × 5.8u → 8 × 8px'],['1pxの実寸','0.75u = 4.6875cm','0.725u = 4.53125cm'],['側面','6 × 6px','6 × 6px']],row_height=42,size=14)
    d.wrap(MARGIN,1060,'顔正面は1u=1pxの意図した例外。側面のチェックと全ての境界点で一致する格子ではない。11頁で例外を可視化する。',PAGE_W-2*MARGIN,13)

    for code,sex in [('B-M2','男性'),('B-F2','女性')]:
        figpage(d,f'{code} {sex} / 顔の3状態 × 3方向',f'{code}-face-three-states.png','上から無地・1pxチェック・試し塗り。左から正面・真横・斜め。同一原本の形状、同一カメラ・照明。画像は実際のUVと内蔵PNGから描画。')
    for code,sex in [('B-M2','男性'),('B-F2','女性')]:
        figpage(d,f'{code} {sex} / 全身の3状態 × 3方向',f'{code}-full-three-states.png','上から無地・1pxチェック・試し塗り。左から正面・真横・斜め。箱寸法・関節支点・ポーズはv13と一致。模様だけを切り替えて比較。')
    for code,sex in [('B-M2','男性'),('B-F2','女性')]:
        figpage(d,f'{code} {sex} / 全身の試し塗り',f'{code}-painted-full.png','8×8の目・眉・口と、襟・袖口・裾を持つ仮の服。衣服の厚みは加えず、同じ素体表面に描いてUVを検証する。配色・表情・服形状の採用案ではない。')
    for code in CODES:
        figpage(d,f'{code} / 2m・4m・8m相当で比較',f'{code}-play-distance.png','設計上の投影見本。元画像1920×1080、垂直FOV70°、視点高1.62m。距離は顔正面まで。各列は同じ580×1080pxを等倍率で切り出したもの。下段の顔は元画素を拡大せず切り出す。2mでは視点と画角の条件により足先が画面外になる。Minecraft実機画像ではない。')
    figpage(d,'顔と側面 / 8pxと6pxの境目','head-seams.png','チェック柄は顔8×8と側面6×6の境目で粒度が変わる。全ての線が連続するとは判定しない。試し塗りでは外周1pxと側面の肌色を一致させ、別面への色漏れを検査する。上下面の展開を切った辺にもチェック位相の切替がある。')
    figpage(d,'襟・裾 / 同じ箱の辺を回り込む線','clothing-seams.png','裾の帯は同じ箱の4側面で同じ高さにそろえた。襟は正面から上面・背面へ連続する位置に描き、実UVで境界色を照合。箱の段差・胸の回転による陰影とは区別する。別箱のチェック全体の連続を保証するものではない。')
    figpage(d,'手・袖口 / 小数寸法のまま塗る','hands-integer-pixels.png','1u未満の厚みも1px以上の描画枠を持つ。指の太さ・開き・支点は丸めない。細い面の1pxは正方形の実寸を表すとは限らない。例えば首2.3×0.8uは2×1px。全ての伸縮は後続台帳で確認できる。')

    d.start('48×96px / 塗れる共通テンプレート','14 / ALLOCATE FACES FIRST, THEN SELECT CANVAS')
    d.wrap(MARGIN,110,'各面の必要px数を先に決め、1px以上の余白を含む174個の共通枠を配置した。候補配置の比較では48×96が最小面積。全体寸法を先に決めて面を縮める処理は行わない。',PAGE_W-2*MARGIN,15)
    for i,(name,file) in enumerate([('共通の予約枠','common-slot-guide.png'),('男性の有効面','B-M2-uv-guide.png'),('女性の有効面','B-F2-uv-guide.png')]):
        x=MARGIN+i*258;d.text(x,220,name,17,True)
        pixels(d,V/'templates'/file,x,265,480,False)
    d.table(800,[220,277,276.89],[['対応','B-M2','B-F2'],['有効面 / 予約枠','162面 / 174枠','174面 / 174枠'],['占有px / 全4608px','1286px','1230px'],['面間 / 外周','最小1px / 最小1px','最小1px / 最小1px']],row_height=40,size=13)
    d.wrap(MARGIN,1010,'上図は同じ配置を拡大表示。男性は女性胸に対応する12面の枠を空ける。男性162面・女性174面はそれぞれ独立に描ける。白紙・有効面マスク・番号付きSVG・部位名の対応CSVを同梱。',PAGE_W-2*MARGIN,14)

    d.start('整数UVと実寸 / 再利用する共通ルール','15 / BODY VARIANTS, NPC AND CLOTHES')
    sections=[
        ('1. 形を守る','箱のfrom/to・回転・支点はv13から保持。描画枠の整数化はUVだけに適用する。腰1.5u、首0.8u、指の小数厚みもそのまま。'),
        ('2. 割り当てを決める','既存の1px/uに近い整数へ四捨五入し、短辺は最低1px。同じ箱の同じ軸は共通px数。顔正面だけ8×8を固定する。各面の実寸u・px・u/px・伸縮率を台帳へ記録する。'),
        ('3. 格子と余白を守る','各面は独立した整数矩形。枠同士は1px以上離し、画像外・別面との重なりを禁止。顔ベースと目眉口は同じ面へのレイヤー合成として意図的に重ねる。'),
        ('4. 原本で塗る','painted原本を開き、テクスチャのレイヤーで目・眉・口を個別編集。PNGを外部編集する場合も元の画素数で保存。Nearestを使用し、自動UV再配置で座標を上書きしない。'),
        ('5. 体格差・NPC・衣服へ展開','element.faceの識別子を引き継ぐ。肌や表情の差し替えは共通枠を維持。形状や衣服の面数が変われば寸法・必要pxを再計算し、収まらなければ画像を広げる。全ての部位を8×8に統一しない。'),
        ('6. 検証の範囲','8:6の顔境界・細い指の伸縮は明記した例外。静止原本と仮服で確認した線の連続を、全ポーズ・全衣服・Mip描画での保証に拡張しない。本番用の顔・服は未決定。'),
    ]
    y=118
    for title,body in sections:
        d.text(MARGIN,y,title,18,True);y=d.wrap(MARGIN,y+34,body,PAGE_W-2*MARGIN,14.5)+26
    d.wrap(MARGIN,1040,'台帳の読み方：u/px=実寸÷割り当てpx。1なら従来と同じ、1未満なら1pxの実寸が小さい。伸縮率=(u/px−1)×100%。この数値はモデル寸法の変更量ではない。',PAGE_W-2*MARGIN,13.5)

    for batch in range(8):
        rr=rows[batch*42:(batch+1)*42]
        d.start(f'全336面の対応表 / {batch+1} of 8',f'{16+batch:02d} / MODEL UV LEDGER')
        d.wrap(MARGIN,105,'実寸とUV座標は別管理。UVは上左→下右とは限らず、上面・下面の反転も保存値のまま掲載。u/pxは横・縦の順。表示は小数3桁、CSV/JSONが精密値。',PAGE_W-2*MARGIN,12.5)
        widths=[151,44,95,58,145,128,152.89]
        table=[['モデル / 部位','面','実寸 u','枠 px','UV [u0,v0,u1,v1]','u / px','伸縮率 %']]
        for r in rr:
            table.append([r['code']+'/'+r['element'],{'north':'N','east':'E','south':'S','west':'W','up':'UP','down':'DN'}[r['face']],
                pair([r['width_u'],r['height_u']]),f"{r['width_px']}x{r['height_px']}",','.join(map(str,r['uv'])),pair(r['u_per_px']),pair(r['scale_change_pct'])])
        d.table(175,widths,table,row_height=20.8,size=10.1)
        d.text(MARGIN,1090,f'掲載 {batch*42+1}〜{(batch+1)*42}面 / 元データ uv-faces.csv と全原本を照合',12,color=SECOND)

    d.start('検証範囲・原本・出典','24 / VERIFICATION AND SOURCES')
    d.wrap(MARGIN,114,'原本を再読み込みし、UV座標・PNG寸法・透過レイヤー・形状の一致を独立した検査器で照合した。PDF画像は提出する同じ原本から描画したもの。',PAGE_W-2*MARGIN,16)
    audit=json.loads((V/'proof/numeric-audit.json').read_text())
    checks=[['項目','確認内容'],['形状','v13から全要素・支点・回転・箱数を保持。12原本を照合。'],['UV / 画像','全336面の整数・画像内・非重複・最小1px余白。48×96。'],['線・境界','実UVの辺をサンプリング。服の帯と肌の外周を確認。'],['透過原本','8×8の顔4レイヤー。合成PNGと全画素一致。'],['編集形式','公式Blockbenchの読込・保存・合成メソッドで往復確認。'],['編集操作','目・眉・口の表示切替と1px編集が顔枠内だけに反映。'],['描画','無地・チェック・試し塗りを正面/真横/斜めで比較。']]
    d.table(230,[150,623.89],checks,row_height=45,size=14)
    d.wrap(MARGIN,650,'確認の限界：BlockbenchのフルGUIでのインポート操作は未実施。公式ソースのメソッドをCanvas環境で実行した検証。距離比較は設計用投影で、MOD実機・アニメーション・本番Mip表示の試験は対象外。',PAGE_W-2*MARGIN,14.5)
    d.text(MARGIN,775,'出典 / 読み込んだ一次資料',18,True)
    sources=[
        ('Blockbench Minecraft Style Guide','https://blockbench.net/wiki/guides/minecraft-style-guide/'),
        ('v13保存確認版 / 538d232',REPO+'/tree/'+SOURCE_COMMIT+'/'+BASE+'/v13'),
        ('Blockbench 5.2.4 / 公式固定ソース','https://github.com/JannisX11/blockbench/tree/a9603c8f144de07ef2fad03102fe0ef648ff014e'),
    ]
    y=820
    for label,url in sources:
        d.text(MARGIN,y,label,14,True,color=ACCENT);d.link((MARGIN,y,MARGIN+760,y+28),uri=url);y+=40
    d.wrap(MARGIN,965,'Style Guideは形を箱で読み、細部をテクスチャで扱う基準として参照。通常の1u=1pxに対し、v14の顔8×8と整数枠への再配分はLifeRP固有の明示した例外。全面的な密度一致とは主張しない。',PAGE_W-2*MARGIN,13.5)
    d.wrap(MARGIN,1060,'保存物：比較PDF、12原本、48×96画像、8×8透過原本、共通テンプレート、全336面台帳、生成・検査・検版記録。採用判断はレビュー後。',PAGE_W-2*MARGIN,13.5)
    assert len(d.pages)==24
    for i,ops in enumerate(d.pages,1):
        d.pages[i-1].append({'kind':'line','start':(MARGIN,1140),'end':(PAGE_W-MARGIN,1140),'color':LINE,'width':.7})
        footer=f'LifeRP 01-01 / v14 / design comparison / {i:02d} / {len(d.pages):02d}'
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
        doc.set_metadata({'title':'LifeRP 01-01 v14 | 顔8×8・全身整数UV','author':'LifeRP design','subject':'既存形状を保持した顔8×8、全身48×96整数UV、透過レイヤー、336面台帳の比較'})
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
    result={'edition':'v14','pdf_sha256':digest(output),'pages':len(layout.pages),'page_format':'A3 portrait','size_bytes':output.stat().st_size,'all_pages_rendered':True,'text_bounds_failures':bounds,'images':embeddings,'page_coverage':coverage,'visual_review':'required after generation','face_pages':[2,3,4],'full_painted_pages':[7,8],'ledger_pages':[16,23]}
    (V/'proof/pdf-generation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['pages','size_bytes','pdf_sha256']}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--proof-dir',type=Path,required=True);a=p.parse_args()
    publish_pdf(build(),a.proof_dir)


