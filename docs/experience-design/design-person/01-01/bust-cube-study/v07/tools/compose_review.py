#!/usr/bin/env python3
"""12-page Japanese v07 review from saved solids and independently audited figures."""
from pathlib import Path
import hashlib,importlib.util,json,math
import fitz
from fontTools.ttLib import TTFont
from fontTools import subset
HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
TMP=REPO/'tmp/pdfs/bust-v07';TMP.mkdir(parents=True,exist_ok=True)
s=importlib.util.spec_from_file_location('layout_v06',HERE.parent/'v06/tools/compose_review.py')
L=importlib.util.module_from_spec(s);s.loader.exec_module(L)
L.HERE=HERE;L.TMP=TMP;L.TEXT=[];L.FIGURES=[];L.PAGES=[];L.FONTS={};L.FONTFILES={}
W,H,M,CW=L.W,L.H,L.M,L.CW
INK,TEAL,MUTED,RED,PALE,LINE=L.INK,L.TEAL,L.MUTED,L.RED,L.PALE,L.LINE
GREEN=(.10,.44,.32)
STATUS='比較用／下向き総合不合格・正式採用なし'
BASE='02c1a698b8fe58d67ee79fdfc08a5811d5a0f416'
IDS=['D-before','D-after','U-reference']
LABELS={'D-before':'修正前 D-standard / v06','D-after':'配置修正 D-standard / v07','U-reference':'上向き原本 U-standard / v06'}
SUBS={'D-before':'面露出：不合格／旧版を保持','D-after':'面露出：通過／接続：不合格','U-reference':'見た目の基準／原本を変更しない'}
F=HERE/'figures/diagnostics'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def text(*a,**kw):return L.text(*a,**kw)
def para(*a,**kw):return L.para(*a,**kw)
def table(*a,**kw):return L.table(*a,**kw)
def image(*a,**kw):return L.image(*a,**kw)

def init_fonts():
    contents=Path(__file__).read_text()
    for p in HERE.glob('*.md'):contents+=p.read_text()
    for p in (HERE/'data').glob('*.json'):contents+=p.read_text()
    for weight,key in [('Regular','nr'),('Bold','nb')]:
        face=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+weight+'.ttc',fontNumber=0)
        ss=subset.Subsetter(options=subset.Options(retain_gids=True));ss.populate(text=contents);ss.subset(face)
        dest=TMP/('NotoSansCJKjp-v07-'+weight+'.otf');face.save(dest)
        L.FONTFILES[key]=dest;L.FONTS[key]=fitz.Font(fontfile=str(dest))

def page(doc,title,subtitle,section,ids=None):
    p=doc.new_page(width=W,height=H)
    for key,path in L.FONTFILES.items():p.insert_font(fontname=key,fontfile=str(path))
    text(p,M,18,'LifeRP / 01-01 / DOWNWARD FACE REVIEW v07',10,True,TEAL)
    text(p,M,43,title,25,True,INK,CW)
    para(p,M,84,subtitle,CW,11.5,17.5,color=MUTED)
    L.PAGES.append({'page':p.number+1,'title':title,'section':section,'cases':ids or []})
    return p

def photo(p,ident,view,x,y,w,h):
    image(p,HERE/'renders'/f'{ident}__{view}.png',x,y,w,h,caption=LABELS[ident]+' / '+view,bg=True)

def pair_figures(p,names,y=128,h=550):
    col=(CW-24)/2
    for i,name in enumerate(names):image(p,F/name,M+i*(col+24),y,col,h,caption=name,bg=False)

def overview(doc):
    p=page(doc,'下向きの面を全露出。付け根の接続は未成立',
      'v06の保存点からD-standard 1体だけを修正。上向き原本は最新レビューの見た目基準として保持。2026-12-12 JST。','overview',IDS)
    y=table(p,M,128,[150,290,CW-440],[['評価','結果','根拠と今回の扱い'],
      ['面の露出','左右とも四辺・四隅・全面が見える','片側7.84u²、埋没0。面中央だけでなく面内全域と他方の箱による遮蔽を検査。'],
      ['付け根の接続','不合格','胸郭外側寄りに最大1.221428uの空き。下側にも空気区間が残る。'],
      ['見た目','下向きの斜面は読める／総合不合格','正面向きに回していない。張り出しと接続不成立が残るため、サイズ展開を止める。']],fs=11.3,rowmin=37)
    for i,(v,cap) in enumerate([('front','通常正面：先端は下向きの斜面'),('tip_under','斜め下：先端面の全体を確認')]):
        x=M+i*(CW+24)/2;ww=(CW-24)/2
        text(p,x,y+20,cap,14,True,TEAL,ww)
        photo(p,'D-after',v,x,y+48,ww,270)
    para(p,M,y+337,'この版は完成案ではなく、改善点と失敗位置を再現できる比較記録。標準の接続が通らなかったため、大小・中間角度・Lean・薄い胸郭は新規作成していない。',CW,13,21,bold=True,color=RED)
    para(p,M,744,'最初に見る頁：3（正面・真横）→4（斜め下）→5・6（面の全体）→8・9（接続不合格）。',CW,12,19,bold=True,color=TEAL)

def conditions(doc):
    p=page(doc,'修正範囲 / 一辺・開き・下向き角を固定',
      '比較の条件を変えず、胸郭への配置と内部支点を調整。1ブロック=1m=16u、+Y=上、-Z=前。','conditions',IDS)
    rows=[['項目','修正前','配置修正後'],['左右の箱','各1個の立方体','各1個の立方体'],
      ['一辺S / ハの字a','2.80u / 8°','同じ'],['トップ面の下向き角b','+65°','同じ'],
      ['右箱の中心X','1.554694u','同じ（左は符号反転）'],['箱中心Y','19.919504u','19.754172u'],
      ['箱中心Z','-0.620000u','-1.885418u'],['移動量','-','前へ1.265418u、下へ0.165331u'],
      ['胸郭・胴、他の全身要素','v06から継承','変更なし']]
    table(p,M,131,[180,202,260],rows,fs=11.4,rowmin=34)
    xx=M+666;ww=CW-666
    photo(p,'D-after','side',xx,133,ww,334)
    para(p,xx,480,'箱を前へ出した代償も記録する。胸郭とは重なるが、外側と下側には空きが残る。',ww,12.5,20,bold=True,color=RED)
    para(p,M,530,'配置式：トップ面を胴前面より0.02u前へ置き、胸郭を包む支持平面から法線方向に0.02u外へ離す。X・S・角度は固定する。面をすべて胸郭下端より下へ置く必要はないため、下降量を抑えた。',CW,13,21)
    y=table(p,M,603,[185,CW-185],[['最新レビュー','現在の扱い'],
      ['「上向きの形はとてもいい」','上向きは原本をそのまま見た目の基準へ。v06の当時の外観判定を、現在の判断に使わない。'],
      ['「下向きは面が全部」','四隅だけでなく四辺・面内も検査。接続と見た目の総合合格は別に判定。']],fs=11.5,rowmin=36)
    para(p,M,y+14,'上向きの全サイズ接続と正式採用は未確認。v06のモデル・図・PDFは保存時のまま残す。',CW,12,18,color=MUTED)

def comparison(doc,title,subtitle,views,section):
    p=page(doc,title,subtitle,section,IDS);col=(CW-32)/3
    for i,ident in enumerate(IDS):
        x=M+i*(col+16)
        text(p,x,127,LABELS[ident],13.2,True,TEAL,col)
        text(p,x,150,SUBS[ident],10.6,False,GREEN if ident=='U-reference' else RED,col)
        for j,(view,label) in enumerate(views):
            y=178+j*269;text(p,x,y,label,11,True,INK,col);photo(p,ident,view,x,y+22,col,235)
    para(p,M,728,'同じ無地・測定直立・照明・カメラ・縮尺。上向きは見た目の比較基準であり、今回の下向き条件を適用して不採用へ戻さない。',CW,11.5,18,color=MUTED)
    para(p,M,768,'修正後：面は露出したが、胸郭外側寄りと下側の接続は不合格。陰だけで空隙の有無を判定しない。',CW,11.3,17.5,bold=True,color=RED)

def uv_page(doc):
    p=page(doc,'面の全体 / 四隅だけでは見逃す埋没を確認',
      '右箱north面を正対して展開。左箱も鏡対称として別に計算。青=胸郭内、灰=胴内、黄=露出。','face-area',['D-before','D-after'])
    pair_figures(p,['D-before__tip-face-uv.png','D-after__tip-face-uv.png'],123,548)
    table(p,M,684,[175,245,245,CW-665],[['片側の面','全体面積','埋没面積','露出割合'],
      ['v06 修正前','7.840000u²','5.008570u²','36.115178%'],['v07 配置修正後','7.840000u²','0.000000u²','100%']],fs=11.4,rowmin=29)
    para(p,M,781,'v06は四隅の3点が外に出ていても、面内部の約64%が隠れていた。',CW,10.7,16,color=MUTED)

def projection_page(doc):
    p=page(doc,'四辺と四隅 / 斜め下から実際の位置を照合',
      '診断用に保存座標の投影線とA〜Dを表示。通常の無地図は4頁。輪郭線は形状の描き足しではない。','face-corners',['D-before','D-after'])
    pair_figures(p,['D-before__tip-projection.png','D-after__tip-projection.png'],124,572)
    para(p,M,710,'見えている面だけを水色で示す。実線は可視の辺、赤破線は胸郭・胴に隠れる辺の位置。修正後は左右とも4隅・4辺・面内がすべて遮られない。',CW,12.5,20,bold=True,color=TEAL)
    para(p,M,762,'遮蔽判定は胸郭・胴・首・腰・反対側の箱を含む。下65°と横成分付きの斜め下の両視点で確認した。',CW,11.3,18,color=MUTED)

def sections(doc):
    p=page(doc,'共通断面 / ハの字と胸郭への重なりを比較',
      '上段はY=20.0uの水平断面。下段は同じX=1.554694uの側面断面。埋没部も描き、中央断面だけで合格にしない。','sections',IDS)
    col=(CW-26)/3
    for i,ident in enumerate(IDS):
        x=M+i*(col+13);text(p,x,126,LABELS[ident],12.7,True,TEAL,col)
        image(p,F/f'{ident}__horizontal-section.png',x,153,col,283,caption=ident+' 水平Y=20',bg=False)
        image(p,F/f'{ident}__side-section.png',x,445,col,283,caption=ident+' 側面X=1.554694',bg=False)
    para(p,M,741,'ハの字8°と左右の中心間隔3.109387uは保持。修正後も胸郭との重なりは残るが、中心より外側の断面では空きが現れる（次頁）。',CW,11.7,19,color=MUTED)

def root_fail(doc):
    p=page(doc,'接続の不合格 / 胸郭の外側寄りに空きが残る',
      '保存した箱と胸郭の間の空気区間を赤線で示す。見た目の陰影から推定した値ではない。','root-failure',['D-after'])
    pair_figures(p,['D-after__root-gap-boundary.png','D-after__root-gap-interior.png'],124,570)
    para(p,M,708,'外側境界X=3.10uで1.221428u。0.05u内側のX=3.05uでも0.865660uの空きがあり、輪郭上の1点だけに生じる問題ではない。',CW,13,21,bold=True,color=RED)
    para(p,M,759,'胸郭との重なり体積8.195061u³があっても、この外側の付け根は密着しない。「箱全体が離れた」状態とは区別しつつ、接続は不合格とする。',CW,11.5,18,color=MUTED)

def lower_fail(doc):
    p=page(doc,'下側の不合格 / 胴へ戻る部分の空間を残す',
      '左は胴前面方向、右は胴側面方向の拡大断面。異なる方向の空きなので合算しない。','lower-failure',['D-after'])
    pair_figures(p,['D-after__lower-front-gap.png','D-after__lower-side-gap.png'],124,570)
    para(p,M,708,'胴前面方向0.409685u、胴側面方向0.394015u。張り出しの下の空間をすべて「箱全体の浮き」とは呼ばないが、今回の「脇や下にすき間なし」は満たしていない。',CW,12.5,20,bold=True,color=RED)
    para(p,M,759,'胸郭の側面検査は支持領域なし。数値欄の0を接続合格へ読み替えない。下側・外側・中心の断面を合わせて判断する。',CW,11.5,18,color=MUTED)

def preservation(doc):
    p=page(doc,'上向き原本の保持 / 背面と変更範囲を照合',
      '上向きは最新レビューの見た目基準。D-afterの背面検査は標準1体の範囲であり、Lean・薄い胸郭へは展開していない。','preservation',IDS)
    col=(CW-32)/3
    for i,ident in enumerate(IDS):
        x=M+i*(col+16);text(p,x,126,LABELS[ident],13.2,True,TEAL,col)
        photo(p,ident,'back',x,155,col,282)
    table(p,M,459,[265,CW-265],[['照合対象','今回の結果'],
      ['v06の上向き5原本','全5点のSHA-256が固定保存点と一致。上向きの形・サイズを変更していない。'],
      ['v06全12原本、変更前と上向きの複製','全原本のハッシュ一致。比較用D/Uの複製もバイト一致。'],
      ['D-standardの固定要素','胸郭・胴・他の全身要素・グループ・テクスチャを保持。編集は左右バスト2箱だけ。'],
      ['D-standardの背面','胸郭・胴の高さ帯で背面への突出なし。胸郭背面余裕1.448185u。'],
      ['上向きの合格範囲','見た目の基準として保持。全サイズの接続・正式採用を確認済みとはしない。']],fs=11.4,rowmin=36)
    para(p,M,735,'新しい編集原本は1点だけ。B-F2 v17・BODY-R5・v06以前を上書きしていない。',CW,12,19,bold=True,color=TEAL)

def measurements(doc):
    p=page(doc,'計測表 / 面・接続・見た目を別々に判定',
      '表示値は小数6桁。内部計算は丸め前の保存座標を使う。Uの空隙値を今回の見た目不採用判定へ置き換えない。','measurements',IDS)
    rows=[['指標','下向き v06','下向き v07','上向き v06'],
      ['立方体一辺 / 開き / 上下角','2.80u / 8° / +65°','同じ','2.80u / 8° / -65°'],
      ['箱下端Y [u]','18.059007','17.893676','18.059007'],
      ['面全体の露出率','36.115178%','100%','下向き条件の対象外'],
      ['胸郭との重なり体積（片側）[u³]','19.059844','8.195061','19.059844'],
      ['胸郭前面の外側空隙 [u]','0.000000','1.221428','0.000000'],
      ['胴前面方向の下側空隙 [u]','0.000000','0.409685','0.485418（旧診断）'],
      ['胴側面方向の下側空隙 [u]','0.396826','0.394015','0.571858（診断）'],
      ['通常正面の左右露出輪郭間 [u]','0.557330','0.108391','0.440962'],
      ['面全露出／接続／見た目の総合','下向きの面が隠れる','面は通過、総合は不合格','見た目の基準・原本保持']]
    table(p,M,130,[313,239,268,CW-820],rows,fs=11.3,rowmin=34)
    text(p,M,574,'標準の段階判定：接続が通っていないため、次の展開は未実施。',16,True,RED,CW)
    table(p,M,613,[260,CW-260],[['次の確認','現在の状態'],['小・大、中間の上下角','新しいモデルを作っていない。面露出式を成立済み連続ルールとしない。'],
      ['Lean・薄い胸郭への転用','新規転用なし。背面・接続を確認済みとはしない。'],
      ['正式採用・MOD・01-02','いずれも進めない。今回の比較記録で停止。']],fs=11.5,rowmin=33)
    para(p,M,771,'これは固定角度の1体・今回の配置の不成立記録。二立方体方式全般が不可能という証明ではない。',CW,10.8,17,color=MUTED)

def sources(doc):
    p=page(doc,'保存物と再現 / 参考の役割と次の判断点',
      '同じGitHub作業ブランチ work/bust-deformation-v05 の v07へ別版保存。元のv06は保存時の状態を保持。','sources',IDS)
    table(p,M,130,[235,CW-235],[['入力資料','今回の用途'],
      ['v06 / 保存点02c1a698','編集原本と17頁PDFの継承点。開始時のブランチ最新と一致。'],
      ['IMG_0132','ハの字の開き。水平断面で中央奥の胸郭が残る関係を読む。'],
      ['IMG_0134','下向き。広い上側斜面から先端の短い面へ切り替わる参考。'],
      ['IMG_0133','上向き。最新レビューに従い、v06上向きの見た目を維持。']],fs=12,rowmin=38)
    para(p,M,354,'参考画像は実際に開いて照合した。寸法・回転角・隠れた接続を画像から推定せず、画像・第三者モデル・テクスチャは転載・取り込みしない。',CW,12.5,20,color=MUTED)
    table(p,M,412,[235,CW-235],[['保存するもの','再現・レビューの入口'],
      ['編集原本','models/D-standard.bbmodel。references/に変更前Dと無変更U。ZIPも同梱。'],
      ['面と接続の根拠','data/tip-face-audit.json、connection-audit.json、appearance-review.json。'],
      ['図と組版','renders/、figures/diagnostics/、tools/の生成・描画・監査・組版スクリプト。'],
      ['条件と保存確認','design.md、sources.md、publication-audit.md。PDF全頁検版と固定コミット照合。']],fs=11.6,rowmin=35)
    text(p,M,620,'次の判断点：面全露出を保ちながら、外側と下側の接続をどう成立させるか。',15,True,RED,CW)
    para(p,M,655,'今回は標準1体の配置調整で、その両立には届かなかった。上向き原本を基準として残し、標準が通るまで大小・中間角度・体格へは広げない。',CW,12.5,20)
    para(p,M,713,'確認の限界：保存JSONと静止形状の独立検査。Blockbench GUIの保存往復、衣服、アニメーション、Minecraft実機の合格は主張しない。',CW,11.5,18,color=MUTED)
    text(p,M,767,'01-01の比較まで。正式採用なし。MOD実装・01-02へ進まない。',12,True,TEAL,CW)

def main():
    init_fonts();doc=fitz.open()
    overview(doc);conditions(doc)
    comparison(doc,'正面・真横 / 修正前後と上向き原本',
      '上段：通常の正面。下段：真横。修正後もトップ面法線は下65°で、正面向きの大きな板へ回していない。',
      [('front','正面'),('side','真横')],'front-side')
    comparison(doc,'斜め下 / 面の全体と付け根を同時に見る',
      '上段：横成分のある斜め下。下段：下65°の面確認視点。無地のままの見え方を比較。',
      [('oblique_under','横成分のある斜め下'),('tip_under','下65°：トップ面の露出確認')],'under')
    uv_page(doc);projection_page(doc);sections(doc);root_fail(doc);lower_fail(doc);preservation(doc);measurements(doc);sources(doc)
    assert len(doc)==12
    for p in doc:
        p.draw_line((M,H-40),(W-M,H-40),color=LINE,width=.7)
        text(p,M,H-32,STATUS,9,True,RED,CW-80)
        text(p,W-M-55,H-32,f'{p.number+1:02d} / {len(doc):02d}',9,False,MUTED,55)
    doc.set_metadata({'title':'LifeRP 01-01 v07 下向きトップ面の露出と接続レビュー',
      'author':'LifeRP Design','subject':'D-standard single placement study; exposure passed, attachment failed',
      'keywords':'LifeRP, v07, Blockbench, 01-01, review, no adoption'})
    doc.set_toc([[1,p['title'],p['page']] for p in L.PAGES])
    out=HERE/'review.pdf';doc.save(out,garbage=4,deflate=True,deflate_images=True,deflate_fonts=True)
    doc.close();doc=fitz.open(out);checks=[]
    for p in doc:
        tt=p.get_text();assert STATUS in tt and '\ufffd' not in tt
        ims=[]
        for item in p.get_image_info():
            a,b,c,d,_,_=item['transform'];sx=math.hypot(a,b)/item['width'];sy=math.hypot(c,d)/item['height']
            assert abs(sx/sy-1)<1e-5
            ims.append({'bbox':list(item['bbox']),'pixel_size':[item['width'],item['height']],'aspect_ratio_pass':True})
        dest=TMP/f'page-{p.number+1:02d}-mupdf.png';p.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(dest)
        checks.append({'page':p.number+1,'text_chars':len(tt),'image_count':len(ims),'images':ims,
          'mupdf_render':str(dest),'status_present':True})
    audit={'edition':'v07','page_count':len(doc),'page_size':'A3 landscape',
      'pdf':{'path':'review.pdf','bytes':out.stat().st_size,'sha256':sha(out)},
      'font_sha256':{k:sha(v) for k,v in L.FONTFILES.items()},'page_map':L.PAGES,
      'text_boxes':L.TEXT,'figure_placements':L.FIGURES,'page_checks':checks}
    (HERE/'data/pdf-layout-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    (HERE/'data/page-map.json').write_text(json.dumps(L.PAGES,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pages':len(doc),'bytes':out.stat().st_size,'sha256':sha(out),'images':len(L.FIGURES)}))
if __name__=='__main__':main()
