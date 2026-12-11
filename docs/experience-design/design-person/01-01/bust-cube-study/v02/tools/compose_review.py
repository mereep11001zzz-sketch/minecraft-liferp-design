#!/usr/bin/env python3
"""Compose Japanese review pages from exact saved models and verified renders.

All 3D appearance panels have the same orthographic span, pose and light rig.
The 2D taxonomy is explicitly a schematic, never an appearance prediction.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from reportlab.pdfgen import canvas
from reportlab import rl_config
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A3,landscape
import build_models as g
from visuals import *

W,H=3200,2263
FILES=[]
RECORDS=[]
CASES={}
RAW={}
ARGS=None
NOTES={
 'pivot-preserved':'幾何は成立。前向きの平面と脇の段差が残るため、外観不採用。支点だけの変更では見た目は変わらない。',
 'near':'箱と支点を左右各0.15u内へ。間隔は変わるが、2枚の板を寄せた印象が残る。外観不採用。',
 'far':'箱と支点を左右各0.35u外へ。間隔は独立して変わる。脇近くまで明瞭な矩形の境界が残る。外観不採用。',
 'high':'付け根のX軸回転だけで最前辺が上がる。大きな縦の平面が残るため、外観不採用。',
 'lower25':'最前辺は下がるが、下面の胸郭への戻りは上がる。短い矩形の塊に見え、外観不採用。',
 'lower40':'トップ低下と上下の面比率は連動。下面が高く戻る水平くさびであり、下垂の再現ではない。外観不採用。',
 'lower60-rejected':'初期支点のまま深く回すと、胸郭上端から0.1461u出る。形・収まりとも不採用。',
 'high-raw':'未補正の出幅は0.5535u。補正後の高めと比べるための途中形で、同出幅の合格案に数えない。',
 'lower40-raw':'未補正の出幅は0.7341u。回転だけでは出幅を固定できないことを示す途中形。',
 'outward05':'付け根の横位置を動かさず外向き。投影幅・接触形が連動する。板を外へ開いた印象が残り、外観不採用。',
 'outward10':'外向きは明瞭。正面の辺は水平だが両端の奥行きは異なる。盾のような面が残り、外観不採用。',
 'asym-spacing':'右だけ横位置を変更。間隔の左右差は読めるが、基準の別パーツ感を引き継ぐ。外観不採用。',
 'asym-pitch':'右−5°、左−25°。各側の最前辺は水平。長い板と短いくさびの組合せに見え、外観不採用。',
 'lean-base':'胸郭前面に合わせてZ＋0.29u登録。出幅0.64uと付け根の連続は維持。基準の平面感は残る。',
 'lean-lower25':'背面余裕は0.0706u。幾何は通るが余裕が小さい。付け根と外観の合格は別。',
 'lean-lower40':'背面へ0.1212u突出。標準胸郭での成立をLeanへ自動適用できない。幾何不採用。',
 'thin-base':'胸郭前面に合わせてZ＋0.25u登録。出幅0.64uを揃えて比較。板状の外観は変わらない。',
 'thin-lower25':'背面余裕0.1506u。幾何は通るが、矩形の別パーツ感が残るため外観不採用。',
 'thin-lower40':'背面へ0.0412u突出。小さくても許容値に丸めず不採用として記録する。',
 'lean-outward05':'外向き5°は背面余裕0.1226u。方向の差は出るが、板状の接線と境界は残る。',
 'lean-outward10':'背面へ0.0515u突出。向きを変えても奥行き占有が増えるため、薄い胸郭では失敗する。',
 'thin-outward05':'外向き5°の幾何は成立。方向と間隔は区別できるが、自然な接続には見えない。',
 'thin-outward10':'背面余裕は0.0285uのみ。幾何の成立を安全な共通範囲や外観合格へ読み替えない。',
 'deep65':'支点候補をY20.0/Z−1.1へ移し直し、基準輪郭を保ってから回転。収まりは改善するが、下向きの板に見える。',
 'deep75':'さらに回すと大きな上側平面が露出し、下向きの縦長板に戻る。数値は収まるが外観不採用。',
 'lean-deep65':'深い支点の再試行はLeanでも幾何成立。側面の境界と角張った別パーツ感が残り、外観不採用。',
 'thin-deep65':'薄い胸郭でも収まりを確認。上面側の長いくさびが残り、自然な下垂としては不採用。',
}

def read_inputs():
    global CASES,RAW
    base=g.read(STUDY/'data/pivot-checkpoint.json')['cases']
    rows=g.read(STUDY/'data/case-metrics.json')['cases']
    CASES={r['id']:r for r in base+rows}
    manifest=g.read(ARGS.renders/'render-manifest.json')
    RAW={r['id']:r for r in manifest['models']}
    for ident,row in RAW.items():
        assert row['source_sha256']==CASES[ident]['model_sha256'],ident
        for v in row['views'].values():assert g.sha(ARGS.renders/v['image'])==v['image_sha256']
    manifest['renderer_source_edition']=manifest['edition']
    manifest['edition']=g.EDITION
    manifest['unused_renderer_defaults']={k:manifest.pop(k) for k in ['orthographic','perspective']}
    manifest['comparison_camera']={'projection':'orthographic','vertical_span_u':8,'center_u':[0,19.2,-.3],'frame_px':[640,640],'pixels_per_u':80,'note':'Per-view records below are authoritative. Selected thorax crop intentionally excludes the lower abdomen and other whole-body elements.'}
    g.save(STUDY/'data/render-manifest.json',manifest)

def image_for(ident,view,size=520):
    if ident=='pivot-preserved':
        if view=='under':p=ARGS.checkpoint/'pivot-preserved__under.png'
        else:p=ARGS.old/('small-cube-study__'+view+'.png')
    else:p=ARGS.renders/RAW[ident]['views'][view]['image']
    pic=Image.open(p).convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
    bg=Image.new('RGBA',(size,size),BG);bg.alpha_composite(pic)
    return bg.convert('RGB')

def page(title,subtitle):return banner(W,H,title,subtitle)
def register(im,name,title,ids=None):
    FILES.append(name+'.jpg');i=len(FILES)
    d=ImageDraw.Draw(im);d.line((48,H-68,W-48,H-68),fill='#d5e0e4',width=2)
    text(d,(48,H-52),'LifeRP 01-01 / BUST-PIVOT v02 / 比較版・正式採用なし',23,MUTED)
    text(d,(W-200,H-52),f'{i:02d}',27,TEAL,True)
    p=STUDY/'figures'/FILES[-1];im.convert('RGB').save(p,quality=94,subsampling=0,optimize=True)
    RECORDS.append({'page':i,'file':str(p.relative_to(STUDY)),'title_ja':title,'case_ids':ids or [],'sha256':g.sha(p)})

def triptych(ids,title,subtitle,name):
    im=page(title,subtitle);d=ImageDraw.Draw(im)
    headers=['正面','真横','斜め','下から','支点を通る実断面']
    xs=[50+k*620 for k in range(5)]
    for x,h in zip(xs,headers):center(d,x+285,200,h,30,INK,True)
    for i,ident in enumerate(ids):
        row=CASES[ident];r=row['breasts']['breast_R'];l=row['breasts']['breast_L'];y=255+i*625
        d.rounded_rectangle((48,y,W-48,y+47),8,fill='#eaf2f4')
        geom='幾何成立' if row['geometry_pass'] else '幾何不合格'
        text(d,(65,y+2),row['label_ja']+'  |  '+ident,29,TEAL,True)
        text(d,(1590,y+2),f'右P=({r["pivot_u"][0]:.3f}, {r["pivot_u"][1]:.3f}, {r["pivot_u"][2]:.3f})u  /  {geom}',26,TEAL if row['geometry_pass'] else RED)
        for j,view in enumerate(['front','side','oblique','under']):im.paste(image_for(ident,view,490),(xs[j]+30,y+53))
        sec,secdata=section(g.REPO/row['model_path'],size=490);im.paste(sec.convert('RGB'),(xs[4]+30,y+53))
        d=ImageDraw.Draw(im)
        rot=r['rotation_degrees'];detail=f'角度 右({rot[0]:g}, {rot[1]:g}, 0)° / 出幅 {r["projection_u"]:.4f}u / Z補正 {r["world_z_compensation_u"]:+.4f}u'
        if rot!=l['rotation_degrees']: detail+=f' / 左({l["rotation_degrees"][0]:g}, {l["rotation_degrees"][1]:g}, 0)°'
        text(d,(65,y+554),detail,25,MUTED)
        paragraph(d,(65,y+589),NOTES[ident],W-130,26,RED if not row['geometry_pass'] else INK,leading=32)
    register(im,name,title,ids)

def overview():
    im=page('バストの造形と支点を再設計した比較記録','出幅0.64u / 左右各2.40u立方体 / 成人女性・測定直立 / 1m＝16u')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((48,225,W-48,440),16,fill='#f9eeeb')
    text(d,(80,250),'今回の結論：接続の数値は改善。外観合格は得られていない。',44,RED,True)
    paragraph(d,(80,325),'27原本を保存。基準・間隔・高低・外向き・左右差・Lean・薄い胸郭・支点再試行を照合した。装甲感が残るため、合格後に行う「離れ＋下がり」とサイズ展開は進めていない。',W-160,32,INK)
    ids=['pivot-preserved','lower25','deep65']
    for k,ident in enumerate(ids):
        x=70+k*1040;im.paste(image_for(ident,'oblique',860),(x+40,500))
        d=ImageDraw.Draw(im);center(d,x+470,1380,CASES[ident]['label_ja'],36,TEAL,True)
        paragraph(d,(x,1445),NOTES[ident],950,30,INK)
    d=ImageDraw.Draw(im)
    text(d,(65,1685),'最初に見る順番',36,TEAL,True)
    rows=[('形の整理','3〜6頁：離れ／外向き、下側の厚み／低いトップ／垂れる輪郭を分ける。'),('支点と実モデル','7〜14頁：R5比較・支点補正・間隔・回転・外向き・左右差・支点再試行。'),('薄い胸郭と判定','15〜24頁：Lean・薄い胸郭、背面の失敗、独立表現の限界、採否・寸法・保存。')]
    for j,(label,body) in enumerate(rows):
        y=1750+j*118;text(d,(80,y),label,31,TEAL,True);paragraph(d,(430,y),body,2650,31,INK)
    register(im,'review-01-overview','結果と見る順番',ids)

def source_page():
    im=page('実物と統計モデルを区別して照合する','ユーザー指定資料を優先。人体の寸法をLifeRPへ換算せず、輪郭の連続と比較する軸を読む。')
    d=ImageDraw.Draw(im)
    items=[('実物資料：Reece et al. (2015), 図6','3D Surface Imaging of the Human Female Torso in Upright to Supine Positions','https://pmc.ncbi.nlm.nih.gov/articles/PMC4380553/figure/F6/',
            '3人×3姿勢の図。立位の比較は左列の(i)・(iv)・(vii)。中央45°・右0°を別人の体格差や立位の候補と混ぜない。Bには左側の再建歴があるため、成人一般の標準とは扱わない。',
            '見る点：胸郭からの盛り上がり、上側と下側の輪郭、左右差。トップ位置と下側の境界を一つの値へまとめない。図6は正面像であり、この図から真横の寸法や支点は復元しない。'),
           ('補助資料：Weiherer et al. (2022 / 2023), 図9','Learning the shape of female breasts: an open-access 3D statistical shape model ...','https://link.springer.com/article/10.1007/s00371-022-02431-3#Fig9',
            '実物スキャンを元にしたRBSM。左の平均形と、8主成分を正負方向へ動かした形を示す。本人の実物スキャン一覧ではない。',
            '見る点：胸郭を大きく変えずにも形・左右差が変わること。各PCを「離れ」「外向き」「下垂」専用入力へ一対一で置換しない。形の変化は複数の特徴を含む。')]
    for i,(head,title,url,body,obs) in enumerate(items):
        y=245+i*630;d.rounded_rectangle((50,y,W-50,y+570),14,fill=BG)
        text(d,(85,y+25),head,38,TEAL,True);text(d,(85,y+95),title,28,MUTED);text(d,(85,y+143),url,27,TEAL)
        paragraph(d,(85,y+215),body,W-170,33,INK,leading=47)
        paragraph(d,(85,y+390),obs,W-170,32,INK,leading=46)
    text(d,(65,1555),'今回のラフと3D原本の関係',38,TEAL,True)
    paragraph(d,(65,1620),'3〜6頁は軸を説明する独自の2D模式図。実物のトレースや計測復元、立方体の完成予想ではない。7頁以降の外観・断面は保存した実モデルから作る。Pは造形操作用の支点であり、人体に一つの回転ヒンジがあるという意味ではない。',W-130,33,INK,leading=48)
    paragraph(d,(65,1830),'既存の立方体ラフは検討履歴として保持。補助の測定概念はワコール公式、Huang et al. 2017、Swanson 2012も参照。出典、閲覧・取得状態、図の読み分けはsources.mdに記録した。元の論文図を本PDFへ転載・加工していない。',W-130,31,MUTED,leading=46)
    register(im,'review-02-sources','実物資料と統計モデルの区別')

def existing_pages():
    for i in range(1,5):
        src=STUDY/f'figures/taxonomy-{i:02d}.png';pic=Image.open(src).convert('RGB')
        im=Image.new('RGB',(W,H),'white');sc=min((W-60)/pic.width,(H-100)/pic.height);new=pic.resize((round(pic.width*sc),round(pic.height*sc)),Image.Resampling.LANCZOS)
        im.paste(new,((W-new.width)//2,5));register(im,f'review-{len(FILES)+1:02d}-taxonomy',f'形態比較ラフ {i}')
    pic=Image.open(STUDY/'figures/checkpoint-R5-vs-pivot.png').convert('RGB');im=Image.new('RGB',(W,H),'white');im.paste(pic,(0,100));register(im,'review-07-checkpoint','小さめ1体とR5の5方向比較',['pivot-preserved'])

def pivot_page():
    im=page('支点を変えても、最初の輪郭は動かさない','旧支点Qから胸郭内Pへ移設。座標を補正してから同じX軸角度−15°を保存する。')
    d=ImageDraw.Draw(im)
    old=g.V01;new=g.REPO/CASES['pivot-preserved']['model_path']
    for i,(p,label) in enumerate([(old,'移設前：最前辺上のQ'),(new,'移設後：胸郭内のP')]):
        sec,_=section(p,size=900,pivot_label='Q' if i==0 else 'P');im.paste(sec.convert('RGB'),(70+i*990,270));d=ImageDraw.Draw(im);center(d,520+i*990,1180,label,36,TEAL,True)
    d=ImageDraw.Draw(im)
    paragraph(d,(2110,285),'新支点 P\n右 (1.40, 20.20, −1.35)u\n左 (−1.40, 20.20, −1.35)u\n\n旧支点 Q\n右 (1.40, 20.62, −2.24)u\n\n胸郭前面 Z=−1.60u\nPは0.25u内側。',1000,35,INK,leading=57)
    text(d,(65,1315),'右箱の保存値（左箱はX鏡像）',39,TEAL,True)
    vals=[('from','[0.20, 18.436037797183, −2.100969986454]'),('to','[2.60, 20.836037797183, +0.299030013546]'),('origin / rotation','[1.40, 20.20, −1.35] / [−15, 0, 0]°'),('from/to共通補正','[0, +0.216037797183, +0.139030013546]u')]
    for i,(k,v) in enumerate(vals):
        y=1400+i*95;text(d,(90,y),k,34,TEAL,True);text(d,(700,y),v,36,INK)
    paragraph(d,(65,1820),'式：v′ = v + (I − R^(-1))(P − Q)。R^(-1)は逆行列。回転後は P + R(v′ − P) = Q + R(v − Q)。左右各8頂点を保存原本から再計算し、最大差を記録した。支点移設で見た目が変わった図は作らない。',W-130,33,INK,leading=48)
    paragraph(d,(65,2010),'回転による出幅補正は箱と支点を同じ世界Z方向へ移す。高低比較ではY平行移動を使わない。外向きは世界Y軸回転を後に適用し、正面投影で辺の水平を保つ。',W-130,31,MUTED,leading=45)
    register(im,'review-08-pivot','支点移設の座標と不変性',['pivot-preserved'])

def contact(e,chest):
    # Get exact plane-Z intersections of cube edges, retaining all valid points.
    v,faces=legacy.points_faces(e);z=chest['from'][2];hits=[]
    for face in faces:
        for i,j in zip(face,face[1:]+face[:1]):
            a,b=v[i],v[j];da=a[2]-z;db=b[2]-z
            if abs(da)<1e-9:hits.append(a)
            if da*db<0:hits.append(a+(b-a)*(-da/(db-da)))
    a=np.unique(np.round(np.array(hits),10),axis=0)
    return a

def limits_page():
    im=page('トップの低下と、下に垂れる輪郭は違う','同じ出幅0.64u・同じ初期支点のまま回転した結果を、実断面で読む。')
    d=ImageDraw.Draw(im);ids=['pivot-preserved','lower25','lower40']
    for i,ident in enumerate(ids):
        x=70+i*1040;row=CASES[ident];sec,_=section(g.REPO/row['model_path'],size=880);im.paste(sec.convert('RGB'),(x,255));d=ImageDraw.Draw(im)
        m=g.read(g.REPO/row['model_path']);es=g.elements(m);a=contact(es['breast_R'],es['chest']);r=row['breasts']['breast_R']
        center(d,x+440,1155,f'X軸 {r["rotation_degrees"][0]:g}°',36,TEAL,True)
        paragraph(d,(x,1220),f'最前辺Y：{r["front_edge_height_u"]:.6f}u\n下側交点Y：{a[:,1].min():.6f}u\n上側交点Y：{a[:,1].max():.6f}u',950,34,INK,leading=55)
    paragraph(d,(65,1460),'角度を深くすると最前辺は下がる。しかし、下側の輪郭が胸郭へ戻る位置は18.3068u → 19.0866u → 19.4418uへ上がる。「トップが低い」と「下側が下へ垂れる」を同じ操作・同じ判定にできない。',W-130,37,RED,True,leading=54)
    text(d,(65,1695),'立方体で連動するもの',38,TEAL,True)
    paragraph(d,(65,1765),'上側の面と下側の面は直交する。辺の角度を変えると、トップ高・上下面の見える割合・接触する縦幅が同時に変わる。同トップ・同付け根・同下端を保って「上側だけ厚い」「下側だけ厚い」を独立に作れない。候補表には残し、対応できない形として記録する。',W-130,34,INK,leading=49)
    paragraph(d,(65,1990),'付け根幅も、yaw=0の同じ2.40u立方体では2.40u。yawによる投影幅の変化を「付け根幅だけの変更」と呼ばない。曲線の下面・下方へ回り込む輪郭は、面を加工しない単一立方体では独立表現できない。',W-130,31,MUTED,leading=44)
    register(im,'review-19-limits','高さと下垂・上下厚みの独立性',ids)

def failure_page():
    im=page('小さな突き抜けも、失敗として残す','下図は保存原本の背面と支点断面。見た目の都合で胸郭厚や出幅を自動変更しない。')
    d=ImageDraw.Draw(im);ids=['lean-lower40','thin-lower40','lean-outward10']
    for i,ident in enumerate(ids):
        x=65+i*1040;row=CASES[ident];r=row['breasts']['breast_R']
        im.paste(image_for(ident,'back',750),(x+60,265));sec,_=section(g.REPO/row['model_path'],size=750);im.paste(sec.convert('RGB'),(x+60,1100))
        d=ImageDraw.Draw(im);center(d,x+450,1015,row['label_ja'],33,TEAL,True)
        center(d,x+450,1870,f'背面への突出 {abs(r["chest_clearances"]["back_u"]):.6f}u',34,RED,True)
    paragraph(d,(65,1985),'この3例は背面で不合格。加えて初期支点の−60°は上端で不合格（14頁）。接合判定は箱全体の上下・左右・背面、支点の胸郭内／立方体内を同時に見る。外観合格はその後に別判定する。',W-130,33,INK,leading=47)
    register(im,'review-20-failures','背面失敗を正確に記録',ids)

def decision_page():
    im=page('採否：操作の成立と、造形の合格を分ける','幾何が成立する操作にも、自然な外観の合格が必要。今回の比較対象は全て正式採用しない。')
    d=ImageDraw.Draw(im)
    rows=[('間隔：寄り／離れ','独立操作として成立','箱と支点をX方向へ一緒に移す。板状の見え方を引き継ぐため外観不採用。'),('外向き','方向差は成立・他量は連動','world-Y yaw。間隔とは別操作。投影幅と接触形が変わり、Leanでは10°で背面失敗。'),('トップ高／低','差は成立・独立軸ではない','付け根X軸回転。上下の面比率と下側の戻り位置も変わる。下垂とは呼ばない。'),('上側／下側の厚み','独立表現できない','同トップ・同付け根・同下側輪郭のまま片側の厚みだけを変えられない。'),('下側なだらか／下に垂れる','独立表現できない','平面6面の凸立方体では曲線や下方への折り返しを独立に持たせられない。'),('付け根の狭さ／広さ','同サイズでは独立不可','yaw0では幅2.40u固定。拡大やyawを使えば別の軸も変わる。'),('左右差','入力を左右別に持てる','間隔差・角度差を確認。各辺は水平。ただし元の形の外観不合格は解消しない。'),('前への出幅','制御原理は成立','今回は0.64uを主比較。大きさの差は付け根の削除ではなく出幅で扱う方針を維持。'),('離れ＋下がり／小・標準・大','展開を実行しない','外観合格の形が0件のため、ユーザー指定の合格ゲートを通過していない。')]
    y=245;col=[65,770,1400];widths=[680,605,1715]
    for k,t in enumerate(['比較軸','判定','理由・見る箇所']):text(d,(col[k]+15,y),t,31,TEAL,True)
    y+=63
    for i,row in enumerate(rows):
        height=154;d.rounded_rectangle((55,y,W-55,y+height-8),8,fill=BG if i%2==0 else '#ffffff')
        for k,s in enumerate(row):paragraph(d,(col[k]+15,y+18),s,widths[k]-30,29,RED if k==1 and ('不可' in s or 'できない' in s or '実行' in s) else INK,b=(k==0),leading=40)
        y+=height
    paragraph(d,(65,1775),'採否の理由：矩形の別パーツ境界・側面の段差・板／くさびに見える広い平面が残った。暗い接線を空洞とは断定しない。今回試した角度・支点・胸郭の組合せに限った結論である。',W-130,33,INK,leading=47)
    paragraph(d,(65,1990),'次の設計判断に残すもの：形態8軸＋サイズ、支点移設の厳密式、接触と背面の制限、合格しなかった実原本。立方体一般の全配置が不可能だとは断定しない。01-02・MOD実装・標準原本の更新には進めない。',W-130,31,MUTED,leading=45)
    register(im,'review-21-decisions','採否と展開ゲート')

def table_pages():
    rows=list(CASES.values())
    for part in range(2):
        group=rows[part*14:(part+1)*14]
        im=page(f'保存原本の数値台帳 {part+1} / 2','単位u・角度degree。Pと角度は補正後。pは胸郭前面から全頂点の最小Zまで。詳細精度はJSON・CSV。')
        d=ImageDraw.Draw(im);xs=[60,660,1070,1590,1925,2190,2500,2810]
        heads=['原本ID','右P：X / Y / Z','左P：X / Y / Z','右 / 左 X角','|yaw|','出幅 R / L','Z補正 R / L','背面余裕']
        for x,t in zip(xs,heads):text(d,(x,250),t,25,TEAL,True)
        for i,row in enumerate(group):
            y=305+i*112;r=row['breasts']['breast_R'];l=row['breasts']['breast_L'];d.rectangle((50,y,W-50,y+108),fill=BG if i%2==0 else 'white')
            vals=[row['id'],' / '.join(f'{a:.3f}' for a in r['pivot_u']),' / '.join(f'{a:.3f}' for a in l['pivot_u']),f'{r["rotation_degrees"][0]:g} / {l["rotation_degrees"][0]:g}',f'{abs(r["rotation_degrees"][1]):g}',f'{r["projection_u"]:.4f} / {l["projection_u"]:.4f}',f'{r["world_z_compensation_u"]:+.4f} / {l["world_z_compensation_u"]:+.4f}',f'{min(r["chest_clearances"]["back_u"],l["chest_clearances"]["back_u"]):.6f}']
            for j,(x,t) in enumerate(zip(xs,vals)):paragraph(d,(x,y+20),t,(xs[j+1]-x-20) if j<len(xs)-1 else 325,24,RED if j==7 and t.startswith('-') else INK,leading=34)
            if not row['geometry_pass']:text(d,(xs[0],y+64),'幾何不合格',23,RED,True)
        paragraph(d,(65,1930),'全原本で胸は左右各2.40u、その他27要素は元の胸郭ケースと同一。Y平行移動は0。深い支点の4案は、基準角で輪郭を保つ再支点化を行ってから回す。小数表示の丸めは図の表示だけで、原本の頂点は丸めない。',W-130,31,MUTED,leading=45)
        register(im,f'review-{len(FILES)+1:02d}-parameters',f'全原本の数値台帳 {part+1}',[r['id'] for r in group])

def verification_page():
    im=page('編集原本・図版・PDFを同じ比較版として渡す','BUST-PIVOT v02。標準原本とBODY-R5は保管し、今回の追加ファイルだけを独立した版へ保存。')
    d=ImageDraw.Draw(im)
    blocks=[('保存物','Blockbench編集原本27点。形態ラフ4枚。R5比較・5方向の実モデル比較・断面・数値台帳。JSON/CSV、生成・作図スクリプト、検版記録。editable-models.zipにも同じ27原本を収録。'),('一致を確かめる項目','各原本のSHA-256、各図の描画入力・カメラ・照明・画像SHA-256、PDF全頁の描画、元の27要素とテクスチャ・アウトライナーの保持。基準支点移設では左右8頂点の不変性も照合。'),('判定の限界','Blockbench GUIでの手動インポート・動作中の変形・服との接触・MOD実機は今回実施していない。保存JSONと埋め込みテクスチャから描画・検査した設計比較。測定直立以外へ合格を拡張しない。'),('開き方','同じGitHub固定コミットのREADMEからreview.pdf、models/、data/、tools/へ進む。モデル名と図のIDは一致する。図は胸郭を抜粋し、編集原本は頭・腕・手・脚を含む全身を保持する。'),('保全したもの','B-M2 v16、B-F2 v17、既存BODY-R5、保存済みの骨格・体格・姿勢、v01原本と図版は上書きしない。最初の1体＋R5比較は先行保存し、そこから診断版を追加した。')]
    y=250
    for title,body in blocks:
        d.rounded_rectangle((55,y,W-55,y+285),12,fill=BG)
        text(d,(90,y+25),title,38,TEAL,True);paragraph(d,(90,y+100),body,W-180,34,INK,leading=48);y+=325
    paragraph(d,(65,1935),'正式採用0件。自然な付け根の造形は未解決として残す。数値検査や刊行確認が通ったことを、造形の合格へ読み替えない。',W-130,37,RED,True,leading=54)
    register(im,f'review-{len(FILES)+1:02d}-verification','保存・検証・未実施範囲')

def write_csv():
    p=STUDY/'data/parameters.csv'
    with p.open('w',newline='',encoding='utf-8-sig') as f:
        cols=['case','side','pivot_x','pivot_y','pivot_z','pitch','yaw','roll','projection','uncompensated_projection','world_z_compensation','world_y_translation','front_edge_y','back_clearance','top_clearance','bottom_clearance','geometry_pass','model_sha256']
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for ident,row in CASES.items():
            for name,r in row['breasts'].items():
                w.writerow(dict(zip(cols,[ident,name,*r['pivot_u'],*r['rotation_degrees'],r['projection_u'],r['uncompensated_projection_u'],r['world_z_compensation_u'],r['world_y_translation_u'],r['front_edge_height_u'],r['chest_clearances']['back_u'],r['chest_clearances']['top_u'],r['chest_clearances']['bottom_u'],r['geometry_pass'],row['model_sha256']])))

def main():
    global ARGS
    ap=argparse.ArgumentParser();ap.add_argument('--renders',type=Path,required=True);ap.add_argument('--old',type=Path,required=True);ap.add_argument('--checkpoint',type=Path,required=True);ARGS=ap.parse_args()
    read_inputs();overview();source_page();existing_pages();pivot_page()
    configs=[
      (['near','pivot-preserved','far'],'寄り・基準・離れ','箱と支点を横へ一緒に動かす。向き・高さ・箱寸法・出幅を固定。','09-spacing'),
      (['high','lower25','lower40'],'高めと下がり試行：付け根の軸で回す','Y平行移動0。最前辺は各側で水平。出幅0.64uへ世界Z方向だけ補正。','10-pitch'),
      (['high-raw','high','lower40-raw'],'回転で変わる出幅と前後補正','高めはZ−0.0865u、下がり強はZ＋0.0941uで0.64uへ揃える。補正後の下がり強は前頁。','11-projection'),
      (['pivot-preserved','outward05','outward10'],'離れと外向きを分ける','支点のXを固定し、右はyaw負・左はyaw正。回転はRy @ Rx。辺のYは揃うがZは揃わない。','12-outward'),
      (['pivot-preserved','asym-spacing','asym-pitch'],'左右差を入力ごとに分ける','間隔差と角度差を別に試す。正面の「各側の辺が水平」と「左右が同じ高さ」は別条件。','13-asymmetry'),
      (['lower60-rejected','deep65','deep75'],'支点候補も再検討する','追加案はPの初期値を(±1.40,20.00,−1.10)uへ。基準輪郭を保ってから回し、Y平行移動0。','14-deeper-pivot'),
      (['lean-base','lean-lower25','lean-lower40'],'Lean：薄い奥行きでの再検査','胸郭Z=±1.31u。標準の配置を胸郭前面へ登録し直し、同じ出幅0.64uで比較。','15-lean'),
      (['thin-base','thin-lower25','thin-lower40'],'薄い胸郭：標準で通っても同じとは限らない','胸郭Z=±1.35u。幅・高さ・姿勢は元のケースを保持。出幅を変えて失敗を隠さない。','16-thin'),
      (['lean-outward05','lean-outward10','thin-outward05'],'外向きにも背面の上限がある','角度の上限はピッチとyawの組合せで変わる。今回は個別診断で、合格範囲の合成を行わない。','17-yaw-thorax'),
      (['thin-outward10','lean-deep65','thin-deep65'],'薄い胸郭と支点再試行の残り','外向き10°の小さな余裕、深い支点での収まりを確認。幾何の成立と外観の不採用を併記する。','18-deeper-thorax')]
    for ids,title,sub,name in configs:triptych(ids,title,sub,'review-'+name)
    limits_page();failure_page();decision_page();table_pages();verification_page();write_csv()
    rl_config.useA85=False
    dest=STUDY/'review.pdf';c=canvas.Canvas(str(dest),pagesize=landscape(A3),pageCompression=1,invariant=1)
    c.setTitle('LifeRP 01-01 バストの造形と支点 / BUST-PIVOT v02');c.setAuthor('LifeRP design study')
    pw,ph=landscape(A3)
    for rec in RECORDS:
        c.bookmarkPage('p'+str(rec['page']));c.addOutlineEntry(rec['title_ja'],'p'+str(rec['page']),level=0,closed=False)
        # Keep full-resolution standalone pages; embed a smaller, readable PDF copy.
        page_image=Image.open(STUDY/rec['file']).convert('RGB')
        page_image=page_image.resize((2560,round(page_image.height*2560/page_image.width)),Image.Resampling.LANCZOS)
        packed=io.BytesIO();page_image.save(packed,format='JPEG',quality=90,subsampling=0,optimize=True);packed.seek(0)
        c.drawImage(ImageReader(packed),0,0,width=pw,height=ph)
        # The source links are actionable; figures remain unmodified originals.
        if rec['page']==2:
            c.linkURL('https://pmc.ncbi.nlm.nih.gov/articles/PMC4380553/figure/F6/',(20,ph-160,pw-20,ph-120),relative=0)
            c.linkURL('https://link.springer.com/article/10.1007/s00371-022-02431-3#Fig9',(20,ph-405,pw-20,ph-350),relative=0)
        c.showPage()
    c.save()
    g.save(STUDY/'data/page-manifest.json',{'edition':g.EDITION,'pages':RECORDS,'pdf_sha256':g.sha(dest),'pdf_bytes':dest.stat().st_size,'page_count':len(RECORDS),'page_size':'A3 landscape','pdf_image_encoding':'2560px wide JPEG, quality 90, 4:4:4; standalone figures retain 3200px','appearance_scale':'Each comparison cell uses an 8u vertical orthographic span; same pose and LIGHTS from R5 renderer','figure_policy':'Taxonomy is an original 2D schematic; all other geometric appearances are exact saved models, no bevel or smoothing.'})
    print(json.dumps({'pdf':str(dest),'pages':len(RECORDS),'bytes':dest.stat().st_size,'sha256':g.sha(dest)},ensure_ascii=False))
if __name__=='__main__':main()
