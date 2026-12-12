#!/usr/bin/env python3
"""Japanese review from saved models, independent measurements and exact figures."""
from pathlib import Path
import hashlib, json, math
import fitz
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools import subset

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
TMP=REPO/'tmp/pdfs/bust-v06'
W,H=1190.5511811023623,841.8897637795276
M=38.;CW=W-2*M
INK=(.12,.20,.25);TEAL=(.03,.43,.48);MUTED=(.31,.40,.45);RED=(.65,.20,.17)
PALE=(.94,.96,.97);LINE=(.82,.87,.89)
STATUS='検証用・全12例外観不合格・正式採用なし'
BASE='2464ec789f7f8e29516c972f2070544ecb0b00c7'
BASE_URL='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'+BASE
FONTS={};FONTFILES={};TEXT=[];FIGURES=[];PAGES=[]
CASES={};REPORTS={}
REASONS={
 'D-small':'小さい二枚のパネルと、その下の連続した横棚が残る。',
 'D-standard':'上面と短い先端面は読めるが、装甲状の面と横棚が残る。',
 'D-large':'中央がつながり、左右一枚の厚い胸板として読める。',
 'U-small':'広い下面が二枚の板として見え、下の横棚も残る。',
 'U-standard':'下面から胴への戻りより、広い板と共通の横棚が目立つ。',
 'U-large':'中央の分離が消え、厚い板が胴の上を覆う。',
 'D-opening-04':'開きを閉じても二枚の平面と共通の横棚が残る。',
 'D-opening-12':'中央は深く見えるが、広い台形の板という読みが残る。',
 'thin-D-large':'中央がつながり、前へ張り出した横長の板に見える。',
 'thin-U-large':'下面から胴への戻りより、一続きの広い板が目立つ。',
 'lean-D-large':'細い胴との対比で、横長の胸板がさらに強調される。',
 'lean-U-large':'中央が閉じ、広い下面が一体の板として読める。',
}
VIEW_LABEL={'front':'正面','side':'真横','under':'斜め下','back':'背面'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def f(x,n=3):return f'{float(x):.{n}f}'

def init_fonts():
 text=Path(__file__).read_text()
 for p in HERE.glob('*.md'):text+=p.read_text()
 for p in (HERE/'data').glob('*.json'):text+=p.read_text()
 for weight,key in [('Regular','nr'),('Bold','nb')]:
  face=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+weight+'.ttc',fontNumber=0)
  s=subset.Subsetter(options=subset.Options(retain_gids=True));s.populate(text=text);s.subset(face)
  path=TMP/('NotoSansCJKjp-v06-'+weight+'.otf');face.save(path)
  FONTFILES[key]=path;FONTS[key]=fitz.Font(fontfile=str(path))

def text(p,x,y,s,fs=12,bold=False,color=INK,width=None):
 s=str(s);key='nb' if bold else 'nr';length=FONTS[key].text_length(s,fontsize=fs)
 if width is not None:assert length<=width+.1,('wide text',s,length,width)
 assert x>=M-1 and x+length<=W-M+1 and y>=0 and y+1.45*fs<=H-18,(s,x,y,length)
 p.insert_text((x,y+fs),s,fontname=key,fontsize=fs,color=color)
 TEXT.append({'page':p.number+1,'text':s,'bbox':[x,y,x+length,y+1.4*fs]})
 return y+fs*1.6

def lines(s,width,fs=12,bold=False):
 key='nb' if bold else 'nr';out=[];line=''
 for c in str(s)+'\n':
  if c=='\n':out.append(line);line=''
  elif FONTS[key].text_length(line+c,fontsize=fs)>width:
   # Keep Japanese closing punctuation with the preceding character.
   if c in '、。，．！？：；）」』】〕〉》' and line:
    out.append(line[:-1]);line=line[-1]+c
   elif line and line[-1] in '（「『【〔〈《':
    out.append(line[:-1]);line=line[-1]+c
   else:out.append(line);line=c
  else:line+=c
 return out

def para(p,x,y,s,width,fs=12,leading=None,bold=False,color=INK):
 leading=leading or fs*1.65
 for row in lines(s,width,fs,bold):text(p,x,y,row,fs,bold,color,width);y+=leading
 return y

def new_page(doc,title,subtitle,section,ids=None):
 p=doc.new_page(width=W,height=H)
 for key,path in FONTFILES.items():p.insert_font(fontname=key,fontfile=str(path))
 text(p,M,18,'LifeRP / 01-01 / BUST SIZE & SHAPE v06',10,True,TEAL)
 text(p,M,43,title,25,True,INK,CW)
 para(p,M,84,subtitle,CW,11.5,17.5,color=MUTED)
 PAGES.append({'page':p.number+1,'title':title,'section':section,'cases':ids or []})
 return p

def image(p,path,x,y,w,h,caption=None,bg=True):
 path=Path(path);assert path.exists(),path
 assert x>=M-1 and y>=115 and x+w<=W-M+1 and y+h<=795,(path,x,y,w,h)
 rect=fitz.Rect(x,y,x+w,y+h)
 if bg:p.draw_rect(rect,color=None,fill=PALE)
 # Fit explicitly. The installed PDF engine produced stretched reuse transforms
 # despite keep_proportion=True; the final PDF is checked below, not assumed.
 with Image.open(path) as im:iw,ih=im.size
 scale=min(w/iw,h/ih);fw,fh=iw*scale,ih*scale
 fit_rect=fitz.Rect(x+(w-fw)/2,y+(h-fh)/2,x+(w+fw)/2,y+(h+fh)/2)
 p.insert_image(fit_rect,filename=str(path),keep_proportion=False)
 FIGURES.append({'page':p.number+1,'path':str(path.relative_to(HERE)),'sha256':sha(path),
  'slot_rect':[x,y,x+w,y+h],'rect':list(fit_rect),'pixel_size':[iw,ih],
  'caption':caption,'placement':'explicit uniform contain; no crop or retouch'})

def table(p,x,y,widths,rows,fs=11,rowmin=31):
 for rid,row in enumerate(rows):
  cells=[lines(v,w-16,fs,rid==0) for v,w in zip(row,widths)]
  h=max(rowmin,max(len(v) for v in cells)*fs*1.5+13)
  assert y+h<=788,('table overflow',y,h,row)
  pos=x
  for v,w in zip(cells,widths):
   p.draw_rect(fitz.Rect(pos,y,pos+w,y+h),color=LINE,fill=(.89,.94,.95) if rid==0 else ((.97,.98,.98) if rid%2 else (1,1,1)),width=.5)
   for j,line in enumerate(v):text(p,pos+8,y+5+j*fs*1.5,line,fs,rid==0,TEAL if rid==0 else INK,w-16)
   pos+=w
  y+=h
 return y

def input_line(ident):
 i=CASES[ident]['input'];return f"S {i['edge_u']:.2f}u / 開き {i['opening_deg']:.0f}° / 上下 {i['downward_deg']:+.0f}°"

def results_note(p,ident,x,y,w,fs=11):
 return para(p,x,y,'外観：不合格。'+REASONS[ident],w,fs,fs*1.6,True,RED)

def comparison(doc,title,subtitle,ids,change):
 p=new_page(doc,title,subtitle,'appearance',ids)
 col=(CW-34)/3
 for i,ident in enumerate(ids):
  x=M+i*(col+17)
  text(p,x,121,ident,15,True,TEAL,col)
  text(p,x,145,input_line(ident),10.6,False,INK,col)
  for j,v in enumerate(['front','side','under']):
   y=172+j*168
   text(p,x,y,vlabel:=VIEW_LABEL[v]+' / '+ident,10,False,MUTED,col)
   image(p,HERE/'renders'/f'{ident}__{v}.png',x,y+19,col,143,caption=vlabel+'; '+input_line(ident)+'; '+change)
  results_note(p,ident,x,683,col,11)
 text(p,M,764,'状態：同じ無地・測定直立。変更：'+change+'。出幅は測定結果。入力角は変更していない。',11,False,MUTED,CW)
 return p

def metrics_rows(ids):
 rows=[['ID','一辺 S [u]','開き / 上下 [°]','実出幅 [u]','中心間隔 [u]','前根元空き [u]','脇根元空き [u]','胸郭前の中央間 [u]','胸郭付け根等']]
 for ident in ids:
  r=REPORTS[ident];m=r['measurements']
  rows.append([ident,f(m['edge_u'],2),f(m['opening_deg'],0)+' / '+f(m['downward_deg'],0),f(m['projection_u']),f(m['center_spacing_u']),
   f(m['anterior_root_gap_u'],6),f(m['lateral_root_gap_u'],6),f(m['exposed_gap_u'],6),'成立' if r['geometric_pass'] else '不成立'])
 return rows

def section_page(doc,title,ids):
 p=new_page(doc,title,'上：水平断面。下：右箱中心を通る側面断面。埋没部も表示し、原本の12辺と平面の交点から作図。','sections',ids)
 col=(CW-34)/3
 for i,ident in enumerate(ids):
  x=M+i*(col+17);text(p,x,122,ident+' / 外観不合格',13,True,TEAL,col)
  for j,v in enumerate(['horizontal','side-section']):
   image(p,HERE/'figures/sections'/f'{ident}__{v}.png',x,151+j*217,col,207,caption=ident+'; '+input_line(ident)+'; '+v,bg=False)
 y=table(p,M,597,[143,84,124,104,105,120,120,153,CW-953],metrics_rows(ids),fs=9.6,rowmin=30)
 para(p,M,y+13,'中央間が負なら、胸郭前に露出した左右の輪郭が重なる。成立は表の静止幾何条件のみ。胴側の離隔と外観の合否は別に記録し、成立でも採用を意味しない。',CW,11,17,color=MUTED)

def orientation(doc):
 ids=['D-standard','U-standard'];p=new_page(doc,'01 / 同じサイズ・開きで、上下だけを変える',
  '状態：標準胸郭、S=2.80u、開き8°を固定。変更：トップ面の上下角 +65°（下）と -65°（上）。','orientation',ids)
 gap=22;col=(CW-2*gap)/3
 for row,ident in enumerate(ids):
  y=122+row*303
  text(p,M,y,ident+'  /  '+input_line(ident),14,True,TEAL,CW)
  for j,v in enumerate(['front','side','under']):
   x=M+j*(col+gap);text(p,x,y+27,VIEW_LABEL[v]+' / '+ident,10,False,MUTED,col)
   image(p,HERE/'renders'/f'{ident}__{v}.png',x,y+46,col,201,caption=input_line(ident)+'; '+VIEW_LABEL[v])
  results_note(p,ident,M,y+255,CW,12)
 para(p,M,741,'下向きでは広い上面と短い先端面、上向きでは広い下面が現れる。ただし、先端面を短くするだけでは、胸部全体の板状の読みは解消しなかった。',CW,12,18,color=MUTED)

def orientation_sections(doc):
 ids=['D-standard','U-standard'];p=new_page(doc,'02 / 上下の面と、付け根を断面で照合',
  '状態と入力は前頁と同じ。黄色は立方体全体、青線は胸郭。矢印は箱の前方向の水平成分を表す。','orientation-sections',ids)
 col=(CW-26)/2
 for i,ident in enumerate(ids):
  x=M+i*(col+26);text(p,x,122,ident+' / '+input_line(ident),13,True,TEAL,col)
  image(p,HERE/'figures/sections'/f'{ident}__horizontal.png',x,153,col,214,caption=ident+'; 水平断面',bg=False)
  image(p,HERE/'figures/sections'/f'{ident}__side-section.png',x,378,col,214,caption=ident+'; 側面断面',bg=False)
  m=REPORTS[ident]['measurements'];text(p,x,602,f"実出幅 {f(m['projection_u'])}u / 中心間隔 {f(m['center_spacing_u'])}u",11,False,INK,col)
  text(p,x,623,f"箱下端 Y {f(m['bottom_y_u'])}u / 胸郭下端 Y 18.200u",11,False,INK,col)
  text(p,x,644,f"胴前面への離隔 {f(m['abdomen_front_directional_separation_u'],6)}u",11,False,RED if ident.startswith('U') else INK,col)
  results_note(p,ident,x,672,col)
 para(p,M,745,'U-standardは胸郭の付け根条件を通るが、下面と胴の前面に0.485418uの方向別離隔がある。「全ての隙間がない」という結論にはしない。',CW,11.5,18,color=MUTED)

def diagnostic(doc,ident):
 p=new_page(doc,'原因確認 / '+ident+'の表示・非表示',
  '同じ原本・カメラ・縮尺・照明で、表示部位だけを変更。非表示は原因を見るための診断で、形状の改善案ではない。','visibility-diagnostic',[ident])
 col=(CW-34)/3
 states=[('', '全て表示','基準の試作。外観不合格。'),('__bust-hidden','左右バストだけ非表示','共通の横棚が同じ位置に残る。'),('__chest-hidden','胸郭だけ非表示','横棚は消えるが、左右の広い箱面は残る。')]
 for i,(suffix,label,note) in enumerate(states):
  x=M+i*(col+17);text(p,x,122,label,15,True,TEAL,col)
  for j,v in enumerate(['front','under']):
   y=158+j*242;text(p,x,y,VIEW_LABEL[v]+' / '+ident,10,False,MUTED,col)
   image(p,HERE/'renders'/f'{ident}{suffix}__{v}.png',x,y+20,col,211,caption=label+'; '+VIEW_LABEL[v]+'; '+input_line(ident))
  para(p,x,652,note,col,12,19,bold=True,color=RED if i==0 else INK)
 para(p,M,722,'判定：棚の発生源は胸郭と胴の段差。パネル状の読みには立方体の露出面も寄与する。二つの要因を確認できたが、総合的な主因を一つには断定しない。',CW,12,19,color=MUTED)

def transfer(doc,body,label):
 ids=[body+'-D-large',body+'-U-large'];p=new_page(doc,label+' / 大きいサイズの背面まで確認',
  '状態：BODY-R5の各身体を複製。変更：同じS=3.20u・開き8°・上下±65°を転用。胸郭と胴を原本のまま保持。','body-transfer',ids)
 col=(CW-3*16)/4
 for row,ident in enumerate(ids):
  y=122+row*300;text(p,M,y,ident+' / '+input_line(ident),14,True,TEAL,CW)
  for i,v in enumerate(['front','side','under','back']):
   x=M+i*(col+16);text(p,x,y+27,VIEW_LABEL[v]+' / '+ident,9.8,False,MUTED,col)
   image(p,HERE/'renders'/f'{ident}__{v}.png',x,y+47,col,184,caption=ident+'; '+VIEW_LABEL[v]+'; '+input_line(ident))
  results_note(p,ident,M,y+239,CW,11.5)
  m=REPORTS[ident]['measurements']
  text(p,M,y+265,f"数値：胸郭前の根元空き {f(m['anterior_root_gap_u'],6)}u / 中央間 {f(m['exposed_gap_u'],6)}u / 背面余裕 {f(m['back_clearance_u'],3)}u",10.5,False,MUTED,CW)
 para(p,M,744,'背面図は見え方の確認。突出ゼロは保存座標から別に検査した。背面を守れたことを、前・脇の接続や外観の合格に置き換えない。',CW,11.5,18,color=MUTED)

def intro(doc):
 p=new_page(doc,'バストの形とサイズ / 少数比較と原因確認',
  'v05の後続保存なしを照合し、同じ作業ブランチでv06を追加。今回はレビューまで。2026-12-12 JST。','overview')
 text(p,M,126,'結論：入力は分離できた。外観と、大サイズの接続は未成立。',20,True,RED,CW)
 para(p,M,166,'左右各1個の立方体を使い、一辺・ハの字の開き・トップ面の上下角を別入力にした。標準8例と、薄い胸郭／Leanの背面診断4例を保存。全12例を外観不合格として残す。',CW,14,23)
 for i,(ident,caption) in enumerate([('D-standard','下向き：広い上面と短い先端面'),('U-standard','上向き：広い下面と奥へ引く胴')]):
  x=M+i*(CW+24)/2;ww=(CW-24)/2
  text(p,x,235,caption,15,True,TEAL,ww)
  image(p,HERE/'renders'/f'{ident}__under.png',x,266,ww,260,caption=ident+'; '+input_line(ident)+'; 外観不合格')
  results_note(p,ident,x,538,ww,12)
 y=600
 for title,s in [
  ('01  形の役割','上下で面の役割は変わるが、広い露出面はパネル状に見える。'),
  ('02  原因の切り分け','バストを消しても棚は残る。胸郭を消しても二枚の広い面は残る。'),
  ('03  成立の限界','胸郭付け根などの数値条件は4例成立・8例不成立。大サイズは中央の重なりと根元の空きが発生。')]:
  text(p,M,y,title,13,True,TEAL,220);para(p,M+222,y,s,CW-222,12,19);y+=49
 text(p,M,766,'最初に：3頁（上下）→5・6頁（原因確認）→7〜10頁（大小）→15頁（大の空き）',11,True,TEAL,CW)

def rules(doc):
 p=new_page(doc,'設計値 / 三つの入力と、位置だけの補正',
  '1ブロック = 1m = 16u。+Yが上、-Zが前。トップは各立方体のnorth面。以下は試作の比較値で、採用値ではない。','rules')
 y=table(p,M,127,[155,160,252,CW-567],[['入力','比較値','意味','自動連動'],
  ['S：サイズ','2.40 / 2.80 / 3.20u','左右各立方体の一辺','a・bは変えない。出幅pは測定結果。'],
  ['a：開き','4 / 8 / 12°','左右の箱を外向きに回すyaw','平行移動だけで開きを作らない。'],
  ['b：上下角','+65 / -65°','north面が下／上を向く角度','大きくしても勝手に下向きにしない。']],fs=12,rowmin=41)
 text(p,M,y+22,'連続する配置式',17,True,TEAL)
 formula=[
  'R = Ry(-s a) Rx(-b)     /     h_i = (S/2) Σ_j |R_ij|     /     s = +1 または -1',
  'Cx = chest_center_x + s (chest_width/2 + 0.10 - hx)',
  'Cy = chest_top - 0.02 - hy',
  'Cz = min(chest_front + 0.35 S, chest_back - hz - 0.12)',
  'P = 中心X・Yを通る箱と胸郭の共通Z区間の中点',
  'Q = P + R^T (C - P)     /     from = Q - S/2     /     to = Q + S/2',
 ]
 yy=y+60
 for row in formula:text(p,M,yy,row,12.5,False,INK,CW);yy+=30
 yy=para(p,M,yy+8,'0.10uは正面外端の張り出し、0.02uは上端の余裕、0.12uは胸郭背面の余裕。外端と上端を保つため、S・a・bに応じて中心位置と埋め込みだけが変わる。中心間隔Dは入力ではなく、配置後に測る。',CW,12,19)
 yy=para(p,M,yy+12,'サイズによる方向の変更はない。minは背面に出ないための位置補正で、入力Sや角度を小さく丸める処理ではない。補正で前の接続が破れた例は、そのまま不合格として保存する。',CW,12,19)
 text(p,M,758,'標準胸郭6.20×3.60×3.20u、標準胴4.90×3.00×2.00u。B-F2 v17と同じ形状を保持。',11.5,True,TEAL,CW)

def failure_sections(doc):
 ids=['D-large','U-large'];p=new_page(doc,'大サイズの不成立 / 空きの場所を特定する',
  '状態：S=3.20u、開き8°、上下±65°。右外側の胸郭端X=3.10uで切り、胸郭前面との最大空隙を赤線で示す。','gap-diagnosis',ids)
 col=(CW-26)/2
 for i,ident in enumerate(ids):
  x=M+i*(col+26);text(p,x,124,ident+' / 接続不成立・外観不合格',14,True,RED,col)
  image(p,HERE/'figures/sections'/f'{ident}__gap-section.png',x,159,col,390,caption=ident+'; 最大根元空隙の断面',bg=False)
  r=REPORTS[ident];m=r['measurements']
  text(p,x,563,f"根元空隙 {f(m['anterior_root_gap_u'],6)}u / 中央間 {f(m['exposed_gap_u'],6)}u",11.5,True,RED,col)
  results_note(p,ident,x,591,col,11.5)
 y=table(p,M,643,[220,190,190,220,CW-820],[['身体 / 大サイズ','前方補正 [u]','背面余裕 [u]','前根元空き [u]','結果'],
  *[[label,f(REPORTS[id]['measurements']['forward_backstop_correction_u'],6),'0.120',f(REPORTS[id]['measurements']['anterior_root_gap_u'],6),'前側接続と中央分離が不成立'] for id,label in [('D-large','標準'),('thin-D-large','薄い胸郭'),('lean-D-large','Lean')]]],fs=10.5,rowmin=29)
 para(p,M,y+9,'赤線は脇寄りの胸郭前面で測った空き。「下端全体の隙間」とは呼ばない。中央の重なりは水平断面でも確認できる。',CW,10.5,16,color=MUTED)

def measurement_table(doc):
 p=new_page(doc,'全12例 / 入力・出幅・接続判定の一覧',
  '入力角と実測角は全例で一致。成立は指定した静止幾何条件だけを指す。全例の外観は不合格。','measurements',list(CASES))
 ids=['D-small','D-standard','D-large','U-small','U-standard','U-large','D-opening-04','D-opening-12','thin-D-large','thin-U-large','lean-D-large','lean-U-large']
 y=table(p,M,126,[143,84,124,104,105,120,120,153,CW-953],metrics_rows(ids),fs=9.5,rowmin=31)
 text(p,M,y+22,'判定を分ける',15,True,TEAL)
 y=para(p,M,y+53,'全12例：左右各1個の等辺立方体・6面、内部支点、非バスト部位保持、入力S/a/b一致、背面条件を確認。胸郭前面と脇の空隙・中央分離まで含めると4例成立、8例不成立。',CW,12,20)
 y=para(p,M,y+10,'胴前面への方向別離隔は別記録。U-standardは0.485418uあり、下面の目視確認が必要。胴側面への離隔を、そのまま「付け根断絶」として数値合否に混ぜない。',CW,12,20)
 para(p,M,y+10,'完全な座標、左右のorigin・from・to、評価点、入力と実測はdata/cases.json、independent-geometry.json、measurements.csvに保存。表示の丸めで判定を変えない（許容誤差1e-8u）。',CW,11.5,19,color=MUTED)

def final_page(doc):
 p=new_page(doc,'保存物と、今回確定していないこと',
  '設計・編集原本・図版・レビューPDFを同じv06に保存する。正式採用・MOD実装・01-02へは進めない。','publication')
 y=table(p,M,127,[250,CW-250],[['項目','保存先と確認内容'],
  ['編集可能な原本12点','models/*.bbmodel / 全身を保持し、左右バストだけ変更。editable-models.zipも同梱。'],
  ['設計と実測','design.md / data/cases.json / data/measurements.csv / 独立検証JSON'],
  ['比較図','renders/の無地56図、figures/sections/の正確な断面26図、比較用のPDF頁画像'],
  ['原因と外観','data/stage-gate.json / data/appearance-independent.json / 表示切替の記録'],
  ['刊行と再取得','publication-audit.md / 目視検版・描画検査・固定コミット再取得の記録']],fs=12,rowmin=45)
 text(p,M,y+23,'参考資料の使い方',16,True,TEAL)
 y=para(p,M,y+55,'下向きの参考では「胸郭上側から広い面が前下へ続き、短い先端面へ変わる」、斜め下の参考では「下面と、その奥へ引いた胴が別に見える」を確認した。画像のモデル・テクスチャ・推定寸法は取り込んでいない。画像名とSHA-256、観察の範囲はsources.mdに記録。',CW,12,20)
 text(p,M,y+18,'確認範囲',16,True,TEAL)
 y=para(p,M,y+50,'保存JSONとBlockbench公式free形式の回転順ZYXを照合し、レンダーは同じ立方体の6面に直接交差させた。追加の面・穴埋め・ベベル・見た目の補正はない。Blockbench GUIでの実開き、関節運動、衣服、Minecraft実機の検証は含まない。',CW,12,20)
 y=para(p,M,y+11,'今回の12点と配置式が不合格という結果であり、二つの立方体による全ての配置が不可能と証明したものではない。採用値・合格する入力領域は未設定。B-F2 v17・BODY-R5・v05以前の保存原本は保持。',CW,12,20,bold=True,color=RED)
 text(p,M,765,'引継ぎ元 v05 固定版の索引を開く',11.5,True,TEAL)
 p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(M,763,M+340,785),'uri':BASE_URL+'/docs/experience-design/design-person/01-01/bust-cube-study/v05/README.md'})

def main():
 global CASES,REPORTS
 TMP.mkdir(parents=True,exist_ok=True)
 CASES={c['id']:c for c in read(HERE/'data/cases.json')['cases']}
 REPORTS={r['id']:r for r in read(HERE/'data/independent-geometry.json')['cases']}
 assert len(CASES)==12 and set(CASES)==set(REPORTS)
 assert read(HERE/'data/appearance-independent.json')['summary']['appearance_fail_count']==12
 init_fonts();doc=fitz.open()
 intro(doc);rules(doc);orientation(doc);orientation_sections(doc);diagnostic(doc,'D-standard');diagnostic(doc,'U-standard')
 for prefix,label,b in [('D','下向き',65),('U','上向き',-65)]:
  ids=[prefix+'-'+size for size in ['small','standard','large']]
  comparison(doc,label+' / 一辺だけを変えて小・標準・大を比べる',
   f'状態：標準胸郭、開き8°、上下角{b:+d}°を固定。変更：立方体の一辺S。位置・埋め込みは同じ式で補正。',ids,'一辺Sのみ 2.40 → 2.80 → 3.20u')
  section_page(doc,label+' / 大小の水平・側面断面と実測',ids)
 ids=['D-opening-04','D-standard','D-opening-12']
 comparison(doc,'開き / 平行移動ではなくハの字の角度を変える',
  '状態：標準胸郭、S=2.80u、上下角+65°を固定。変更：左右のyaw 4°・8°・12°。',ids,'開きaのみ 4 → 8 → 12°')
 section_page(doc,'開き / 水平断面で方向と中央の奥行きを読む',ids)
 transfer(doc,'thin','薄い胸郭');transfer(doc,'lean','Lean')
 failure_sections(doc);measurement_table(doc);final_page(doc)
 total=len(doc)
 for p in doc:
  p.draw_line((M,802),(W-M,802),color=LINE,width=.7)
  text(p,M,810,STATUS,9,True,RED)
  text(p,W-M-85,810,f'{p.number+1:02d} / {total:02d}',9,False,MUTED)
 doc.set_metadata({'title':'LifeRP 01-01 v06 バストの形とサイズ・少数比較と不採用レビュー',
  'author':'LifeRP design review','subject':'3入力、表示非表示による原因確認、最小12例。正式採用なし。','creator':'Saved cuboid review composition'})
 doc.set_toc([[1,r['title'],r['page']] for r in PAGES])
 out=HERE/'review.pdf';doc.save(out,garbage=4,deflate=True);doc.close()
 doc=fitz.open(out);checks=[]
 for p in doc:
  tt=p.get_text();assert STATUS in tt and '\ufffd' not in tt
  image_checks=[]
  for item in p.get_image_info():
   a,b,c,d,e,ff=item['transform']
   sx=math.hypot(a,b)/item['width'];sy=math.hypot(c,d)/item['height']
   ratio=sx/sy;assert abs(ratio-1)<1e-5,('image aspect distortion',p.number+1,ratio,item)
   image_checks.append({'bbox':list(item['bbox']),'pixel_size':[item['width'],item['height']],
    'horizontal_to_vertical_scale_ratio':ratio,'pass':True})
  q=TMP/f'page-{p.number+1:02d}-mupdf.png';p.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(q)
  checks.append({'page':p.number+1,'status_present':True,'text_chars':len(tt),
   'image_count':len(image_checks),'image_aspect_checks':image_checks,'mupdf_render':str(q)})
 audit={'edition':'P01-01-BUST-SIZE-SHAPE-v06','page_count':len(doc),'page_size':'A3 landscape',
  'pdf':{'path':'review.pdf','bytes':out.stat().st_size,'sha256':sha(out)},'font_sha256':{k:sha(v) for k,v in FONTFILES.items()},
  'page_map':PAGES,'text_boxes':TEXT,'figure_placements':FIGURES,'page_checks':checks}
 (HERE/'data/pdf-layout-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
 (HERE/'data/page-map.json').write_text(json.dumps(PAGES,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'pdf':str(out),'pages':len(doc),'bytes':out.stat().st_size,'sha256':sha(out)},ensure_ascii=False))

if __name__=='__main__':main()
