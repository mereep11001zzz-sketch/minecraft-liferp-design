"""Build a complete Japanese R2 review from unchanged R1 evidence and new originals.

Images are placed whole, without cropping or retouching. The proof ledger binds
each page to the exact image and original hashes. This script never makes models.
"""
from pathlib import Path
import json, math, hashlib, os
import fitz
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools import subset

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
R1=HERE.with_name('final-review-r1')
TMP=REPO/'tmp/r2-pdf';TMP.mkdir(parents=True,exist_ok=True)
W,H=1190.551181,841.889764
M=38;CW=W-2*M
INK=(.10,.18,.22);TEAL=(.02,.38,.43);MUTED=(.32,.39,.43);LINE=(.80,.86,.88);PALE=(.95,.97,.98);RED=(.68,.19,.15)
FONTFILES={};FONTS={};TEXT=[];FIGURES=[];PAGES=[];LINKS=[]
SOURCE_REF=os.environ.get('LIFERP_R2_SOURCE_REF','work/bust-deformation-v05')
GH='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'+SOURCE_REF+'/'

def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def rel(p):return str(Path(p).resolve().relative_to(REPO))
def normalize(p,base=HERE):
    return p if p.startswith('docs/') else rel(base/p)

def table_page(title,headers,rows,caption='',criteria=None,widths=None):
    return {'kind':'table','title':title,'headers':headers,'rows':rows,'caption':caption,'criteria':criteria or [],'widths':widths}

def figure_page(f):
    return {'kind':'figure','title':f.get('title_ja',f.get('title','比較図')),
      'subtitle':f.get('subtitle_ja','保存原本の実形状・同一条件の比較。数値成立と外観の採否を分ける。'),
      'image':normalize(f['image']),'caption':f.get('caption_ja',f.get('description_ja','')),
      'models':[normalize(x) for x in f.get('models',[])], 'case_ids':f.get('case_ids',[]),'criteria':f.get('criteria',[])}

def build_plan():
    old={p['page']:p for p in read(R1/'data/page-plan.json')['pages']}
    audit=read(HERE/'data/combined-audit.json')
    measurements=read(HERE/'data/measurements-combined.json')['values']
    figures={}
    for fname in ['supplement-figures.json','bust-figures.json','posture-figures.json','age-figures.json']:
        p=HERE/'data'/fname
        if not p.exists():raise FileNotFoundError('Required figure catalog: '+str(p))
        v=read(p);figures[fname]=v['figures']
    plan=[{'kind':'cover','title':'01-01 素体と体格差 / 設計レビュー R2','subtitle':'既決事項を保持し、不足の組合せと影響派生を追加した継続保存版。正式採用なし。','criteria':[1,2,3,4,5,6,7]},
       table_page('7項目の到達点 / 完成ゲートの状態',
       ['項目','確認したこと','採否・残る確認'],[
       ['1 標準素体','B-M2 v16・B-F2 v17非胸要素・v09胸を照合。胴/腰、手指、手首、腕比を実測。','形は保持。実アプリでの標準原本再保存は未実施。'],
       ['2 年齢・身長','R1の51ケースを保持。体格重ね14ケース、54境界形状・96方向の収束を照合。','追加14の外観は要判断。任意の多入力域の全面合格ではない。'],
       ['3 体格・胸','骨格/筋肉/脂肪/下腹/胸を独立入力。胸6ケースと基準角の可配置域を追加。','標準入力の低身長・薄胸・Leanは位置調整だけでは不成立。別入力候補を判断。'],
       ['4 静止姿勢','R1の38姿勢を保持。影響26姿勢で床・前向き視線・腕交差を照合。','標準の腕追加2°、薄胸の基準角X変更を外観判断。'],
       ['5 測定・引渡し','112ケース、106静的座高、乳児6はN/A。全高/肩/目線/腰/股下/手を原本測定。','静的設計値。実椅子接触・握り・動作接触は01-02へ。'],
       ['6 UV・編集再現','342候補/診断原本の58,320面を照合。空顔8×8、整数UV、内蔵画像。','必須：Blockbenchで開く→別名保存→再読込。接続環境の障害により未実施。'],
       ['7 資料・保存','原本・入力・寸法・図・採否をこのR2へ統合。全頁と固定再取得は刊行記録に記載。','実アプリ証拠が欠けているため、01-01最終レビュー完成とは扱わない。']],
       '数値PASS・外観要判断・未成立・未実施を別状態で保持する。',list(range(1,8)),[112,546,CW-658]),
       table_page('標準の保持 / 部位寸法と接続面',
       ['検査項目','男性 B-M2 v16','女性 B-F2 v17＋v09'],[
       ['胴 幅×高×奥行 [u]','5.3 × 3.2 × 2.2','4.9 × 3.0 × 2.0'],
       ['腰 幅×高×奥行 [u]','5.5 × 1.5 × 2.4','5.3 × 1.5 × 2.2'],
       ['胴と腰','胴は腰より幅・奥行が小さい','胴は腰より幅・奥行が小さい'],
       ['掌と手首','2.0 × 1.9uの接続面が回転後の4頂点まで一致','v17の上腕/前腕と保存された掌・指を保持'],
       ['前腕/上腕の断面比','幅 0.95238095 / 厚み 0.90476190','幅 0.95238095 / 厚み 0.90476190'],
       ['腕長の現原本','上腕箱4.55 / 前腕箱4.25u、関節間4.25 / 4.25u','上腕箱4.30 / 前腕箱4.00u、関節間4.00 / 4.00u'],
       ['5本指','左右とも親指を含む5指が掌へ接続','左右とも親指を含む5指が掌へ接続'],
       ['差分の範囲','標準原本の全要素を保持','v17の非胸27要素を保持、左右2箱のみv09一致']],
       '過去の試行比率48:52へ戻さない。値は現在の原本からの実測。完全精度と頂点照合はstandard-geometry-audit.json。',[1],[220,445,CW-665])]

    def inherit(n):
        s=json.loads(json.dumps(old[n]));s['inherited_r1_page']=n;s['criteria']=s.get('criteria',[])
        if s['kind']=='grid':
            for t in s['tiles']:t['image']=normalize(t['image'],R1)
            if n in [3,4,5,6]:
                s['tiles']=s['tiles'][4:];s['cols']=4
                s['subtitle']='現在の標準原本を四方向で確認。同じカメラ・光・縮尺。保存元との一致は標準照合表に記録。'
            s['caption']=s.get('notes','同一ページ内で同じ縮尺・照明。画像をクリックすると対応する編集原本。')
            if len(s['tiles'])==6:
                # front views above side views for a readable three-case comparison
                if (s['tiles'][0].get('view_ja') != s['tiles'][1].get('view_ja')
                    and all(s['tiles'][i].get('view_ja')==s['tiles'][0].get('view_ja') for i in [0,2,4])
                    and all(s['tiles'][i].get('view_ja')==s['tiles'][1].get('view_ja') for i in [1,3,5])):
                    s['tiles']=[s['tiles'][i] for i in [0,2,4,1,3,5]]
                s['cols']=3
            if n in range(26,32):
                s['tiles']=[s['tiles'][i] for i in list(range(0,12,2))+list(range(1,12,2))]
                s['cols']=6
                s['caption']='上段は正面、下段は真横。床Y=0、支持足、前向き視線、静止時の腕と胸の関係を確認。物理重心・動作中の接触は未判定。'
        elif s['kind']=='figure':
            s['image']=normalize(s['image'],R1);s['caption']=s.get('notes','')
            if n in [20,21]:
                sm=read(R1/'data/bust-section-figures.json')['source_models']
                s['models']=[normalize(v['path'],R1) for v in sm]
                s['case_ids']=[v['case_id'] for v in sm]
            elif n in [45,46,47]:
                s['models']=[x['seat_model' if n==46 else 'measurement_model'] for x in measurements if x['id'] in ['M-standard','F-standard']]
                s['case_ids']=['M-standard','F-standard']
            elif n in [48,49,50,51]:
                s['models']=[normalize(v['path'],R1) for v in read(R1/'data/uv-diagnostics.json')['models']]
            else:s['models']=[]
        else:raise ValueError((n,s['kind']))
        plan.append(s)
    for n in [3,4,5,6]:inherit(n)
    plan.append(figure_page(figures['supplement-figures.json'][1]))
    for n in range(7,17):inherit(n)
    plan.append(figure_page(figures['supplement-figures.json'][0]))
    for n in range(17,25):inherit(n)
    domains=read(HERE/'data/bust-anchor-domains.json')['domains']
    rows=[]
    for d in domains:
        iv=d['intervals_u'];rows.append([d['id'].replace('domain-',''), ' × '.join(f'{z:.6f}' for z in d['chest_size_u']),
            f"({iv['anchor_x_u'][0]:.6f}, {iv['anchor_x_u'][1]:.6f}]", f"[0, {iv['top_clearance_u'][1]:.6f})", f"[0, {iv['front_inset_u'][1]:.6f}]",'非空' if d['containment_domain_nonempty'] else '空・不成立'])
    plan.append(table_page('胸の基準角 / 標準入力を移動できる範囲',
       ['胸郭','幅×高×奥行 [u]','基準角 |X| [u]','上余白 q [u]','前面から深さ d [u]','判定'],rows,
       'S2.8u・開き8°・面角71°を保持。負の上限が出る軸は区間が空。基準角の平行移動だけで不成立を救済できない。中央開口等の追加条件は原本で別検査。',[3],[200,230,190,180,195,CW-995]))
    for f in figures['bust-figures.json']:plan.append(figure_page(f))
    for n in range(26,32):inherit(n)
    plan.append({'kind':'figure','title':'標準女性の身構え / 腕の追加2°を前後比較','subtitle':'R1で保存した同じ胸版の前後を保持する。','image':normalize('figures/posture-focus.png',R1),
        'caption':'胸郭外の交差0.002663uから、胸郭内へ0.002908u入る配置へ。外開き2°は外観要判断。内部の取付け重なりを許容する定義。','criteria':[4],
        'models':[]})
    for f in figures['posture-figures.json']:plan.append(figure_page(f))
    for n in range(33,43):inherit(n)
    params=read(R1/'data/age-parameters.json')['rows']
    rows=[]
    for a in [0,.5,3,6,10,16,25,70,100]:
        mm=next(x for x in params if x['age_years']==a and x['sex']=='M');ff=next(x for x in params if x['age_years']==a and x['sex']=='F')
        rows.append([str(a),f"{mm['low_u']:.2f} / {mm['base_u']:.2f} / {mm['high_u']:.2f}",f"{ff['low_u']:.2f} / {ff['base_u']:.2f} / {ff['high_u']:.2f}",f"{mm['head_u']:.2f} / {ff['head_u']:.2f}"])
    plan.append(table_page('年齢比率 / 同年齢の身長範囲と頭高',
       ['年齢','男性 低/基準/高 [u]','女性 低/基準/高 [u]','頭高 男/女 [u]'],rows,
       'LifeRPの設計値。0〜0.5歳は体軸長を用いる。年齢別部位比率と身長個人差は別入力。全身一律縮小で子どもを作らず、年齢だけで猫背にしない。',[2],[120,360,360,CW-840]))
    plan.append(table_page('補間境界 / 何が連続し、何が成立しないか',
       ['確認','結果','限界'],[
       ['制御点','0 / 0.5 / 3 / 6 / 10 / 16 / 25 / 70 / 100歳','既存比率を引き継ぐ。各部位の区分線形補間。'],
       ['54境界形状','男女×身長-1/0/+1×9年齢を照合','ケース数を全入力域の合格数へ読み替えない。'],
       ['96方向の収束','0.001年と0.00001年の2距離から境界へ収束','C0連続性の有限プローブ。傾き一致の検査ではない。'],
       ['測定姿勢切替','3歳前後は同じT姿勢で形状を比較','乳児仰臥→立位の表示切替を形状の不連続と混同しない。'],
       ['高齢者','体格入力を0にした25/70/100歳の非胸形状が一致','70歳代表の筋肉/脂肪は個体入力。一律の猫背を入れない。'],
       ['既定胸','女性低身長の16/25/70/100歳で不成立','連続な入力でも胸郭内に収まるとは限らない。'],
       ['重ね合わせ','新14ケースの原本と明示入力・合否を保持','不成立の女性16歳既定基準角は別原本。']],
       '完全精度はage-boundary-audit.json。追加の原本・図・値は次頁から。',[2,3],[185,445,CW-630]))
    for f in figures['age-figures.json']:plan.append(figure_page(f))
    for n in [45,46,47]:inherit(n)
    plan.append(table_page('測定と引き渡し / 使える値と次工程',
       ['項目','01-01で渡す値・定義','次に確認すること'],[
       ['基準','1ブロック＝1m＝16u、床Y=0、左右X=0、前方−Z','動作側もこの単位・方向を引き継ぐ。'],
       ['全高・肩・目線','保存測定姿勢の全頂点と支点。目線は空顔8×8の設計行。','視線・表情の動きは01-03。'],
       ['腰・股下','腰箱の基準高、腰の下面による設計股下。部位寸法CSVを付属。','実際の衣服のゆとり、関節変形は後工程。'],
       ['手の接点','手首・掌中心・指先など静的座標を原本から出す。','握り、持ち替え、実接触は01-02。'],
       ['静的座高','106ケース測定、乳児6はN/A。男性標準16.7u、女性16.0u。','太もも下面から頭頂。椅子への圧迫・接触・重心は未判定。'],
       ['完全精度','measurements-combined.jsonとCSV、部位9,720行','表の小数表示は閲覧用。実装入力に丸め値を転記しない。']],
       'Phase 01の「静的座高が未設定」は現在の状態ではない。R1測定を引き継ぎ、R2追加20ケースも同じ基準で測定した。',[5],[185,470,CW-655]))
    for n in [48,49,50,51]:inherit(n)
    plan.append(figure_page(figures['supplement-figures.json'][2]))
    plan.append(table_page('UVと編集再現 / 必須の実アプリ確認',
       ['対象','保存ファイルの検査','実アプリの状態'],[
       ['342原本 / 58,320面','整数UV、空顔8×8、最小1px余白、画像外/意図しない重なりを検査。','JSON検査はPASS。実アプリ開閉の証拠として扱わない。'],
       ['全身アトラス','64×64固定を使わず、面の画素予算と内蔵画像を照合。','形を画素に合わせて丸めない。'],
       ['新規76原本＋主要代表','対象パス・SHA・開く/別名保存/再読込を個別台帳で指定。','全対象PENDING_REQUIRED。虚偽の実施済みチェックを付けない。'],
       ['接続ブラウザ','元のブラウザコンテキストが利用できないという接続エラー。','操作するPCブラウザの再接続が必要。'],
       ['Blockbench Web 5.2.4','WebGL context作成エラー。再読込後も起動不可。','原本を開く段階へ到達していない。'],
       ['完成ゲート','原本・図・PDFがあっても実アプリ証拠が欠ければ未通過。','application-checklist.jsonから残件を再開する。']],
       '肌・顔立ち・髪・服は作っていない。実アプリ確認が完了した場合は環境記録・対象台帳・採否・PDFを同じ版へ更新する。',[6],[225,450,CW-675]))
    for start in range(0,len(measurements),20):
        subsetrows=measurements[start:start+20]
        def fmt(x):return 'N/A' if x is None else f'{x:.4f}'
        rows=[]
        for x in subsetrows:
            seat=x.get('static_sitting_height_u',x.get('sitting_height_u'))
            rows.append([x['id'],fmt(x.get('height_or_length_u')),fmt(x.get('shoulder_height_R_u')),fmt(x.get('eye_reference_height_u')),fmt(x.get('waist_height_u')),fmt(x.get('design_inseam_u')),fmt(seat)])
        plan.append(table_page(f'引き渡し寸法 [u] / {start+1} - {min(start+20,len(measurements))}',
           ['ケースID','全高/体長','肩高','目線','腰高','設計股下','静的座高'],rows,
           '1u=0.0625m。乳児の体長と立位全高を区別。完全精度・手の座標・原本ハッシュはmeasurements-combined.json。',[5],[365,126,120,126,119,128,CW-984]))
    plan.append(table_page('採否 / 今回けーくんに判断してほしい点',
       ['対象','確認できたこと','要判断・未成立'],[
       ['標準・体格','標準の非指定部位、手指、骨格/筋肉/脂肪/下腹の独立入力を保持。','標準・体格・年齢の外観採否はディレクター判断。'],
       ['R1の大きめ','出幅は増すが、一辺は標準2.8→2.6u。比較履歴を保持。','輪郭が意図した大きめか。体積増大2.9u候補は出幅との関係も比較。'],
       ['低身長S2.8','一辺を保ち面角87°とする別入力の候補を保存。','突出が小さくなる。元の71°は位置調整だけでは不成立。'],
       ['薄胸S2.8','開き0.5°、基準角X=.05uとする別入力で6姿勢が成立。','中央間隔が狭い。元の8°は位置調整だけでは不成立。'],
       ['女性16歳細身','S2.2/開き8/面71を保持し、基準角深さd=.12uで候補成立。','元位置の背面突出0.024693uは不成立診断。'],
       ['静止姿勢','元38＋影響26を保存。支持足・視線・胸/腕を数値照合。','標準の腕追加2°、薄胸基準角X変更の見え方。'],
       ['必須の未実施','実アプリの対象台帳と原本一式を揃えた。','Blockbenchで開く→別名保存→再読込が終わるまで完成扱い不可。']],
       '正式採用、mainへのマージ、01-02、MOD実装には進まない。',[1,2,3,4,6,7],[190,460,CW-650]))
    plan.append({'kind':'handoff','title':'再現・保存・再開 / 同じ原本を使うための入口','subtitle':'仕様、実原本、入力、画像、完全精度値を同じR2の台帳で結ぶ。','criteria':[7]})
    for i,p in enumerate(plan,1):p['page']=i
    save(HERE/'data/page-plan.json',{'edition':'P01-01-FINAL-REVIEW-R2','pages':plan,'source_ref':SOURCE_REF,'complete_final_review_gate':False})
    return plan

def init_fonts(plan):
    chars=json.dumps(plan,ensure_ascii=False)+Path(__file__).read_text()
    for k,w in [('nr','Regular'),('nb','Bold')]:
        f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+w+'.ttc',fontNumber=0)
        s=subset.Subsetter(options=subset.Options(retain_gids=True));s.populate(text=chars);s.subset(f)
        path=TMP/('R2-Noto-'+w+'.otf');f.save(path);FONTFILES[k]=path;FONTS[k]=fitz.Font(fontfile=str(path))

def lines(s,width,fs,bold=False):
    font=FONTS['nb' if bold else 'nr'];out=[];line=''
    for ch in str(s)+'\n':
        if ch=='\n':out.append(line);line=''
        elif font.text_length(line+ch,fontsize=fs)>width:out.append(line);line=ch
        else:line+=ch
    return out

def text(p,x,y,s,fs=12,bold=False,color=INK):
    key='nb' if bold else 'nr';s=str(s);width=FONTS[key].text_length(s,fontsize=fs)
    assert x>=M-.5 and x+width<=W-M+.5,(p.number,s,x,width)
    assert 0<=y and y+fs*1.5<=H-15,(p.number,s,y)
    p.insert_text((x,y+fs),s,fontname=key,fontsize=fs,color=color)
    TEXT.append({'page':p.number+1,'text':s,'bbox':[x,y,x+width,y+fs*1.5]})

def para(p,x,y,s,width=CW,fs=12,bold=False,color=INK,leading=None):
    for line in lines(s,width,fs,bold):text(p,x,y,line,fs,bold,color);y+=leading or fs*1.6
    return y

def add_link(p,rect,url,label):
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(rect),'uri':url})
    LINKS.append({'page':p.number+1,'rect':list(rect),'url':url,'label':label})

def link_text(p,x,y,label,path,fs=10.5):
    text(p,x,y,label,fs,True,TEAL);ww=FONTS['nb'].text_length(label,fontsize=fs)
    add_link(p,[x,y,x+ww,y+fs*1.5],GH+normalize(path),label)

def picture(p,path,slot,model=None,floor=False):
    path=REPO/path;assert path.exists(),path
    box=fitz.Rect(slot);im=Image.open(path);iw,ih=im.size;im.close()
    scale=min(box.width/iw,box.height/ih);fw,fh=iw*scale,ih*scale
    rr=fitz.Rect(box.x0+(box.width-fw)/2,box.y0+(box.height-fh)/2,box.x0+(box.width+fw)/2,box.y0+(box.height+fh)/2)
    rec={'page':p.number+1,'path':rel(path),'sha256':sha(path),'rect':list(rr),'slot':list(box),'pixels':[iw,ih],'placement':'whole image, no crop'}
    if floor:
        metadata=read(path.with_suffix('.json'))
        assert metadata['inputs']['view']['name'] in ['front','side']
        fy=rr.y0+metadata['floor_origin_px'][1]/ih*rr.height
        p.draw_line((rr.x0,fy),(rr.x1,fy),color=(.38,.54,.57),width=.7)
        text(p,rr.x0+3,fy+1,'Y=0',7,color=TEAL)
        rec['floor_annotation']={'world_y_u':0,'pdf_y':fy,'metadata':rel(path.with_suffix('.json'))}
    p.insert_image(rr,filename=str(path),keep_proportion=False)
    if model:
        rec.update({'model':model,'model_sha256':sha(REPO/model)});add_link(p,rr,GH+model,Path(model).name)
    FIGURES.append(rec);PAGES[-1]['images'].append(rel(path))

def table(p,headers,rows,widths,y=132,fs=11.4):
    for ri,row in enumerate([headers]+rows):
        cells=[lines(c,w-16,fs,ri==0) for c,w in zip(row,widths)]
        hh=max(28,max(map(len,cells))*fs*1.5+12);assert y+hh<=736,('table overflow',p.number,y,hh,row)
        x=M
        for cell,w in zip(cells,widths):
            p.draw_rect(fitz.Rect(x,y,x+w,y+hh),color=LINE,fill=(.89,.94,.95) if ri==0 else ((.97,.98,.985) if ri%2 else (1,1,1)),width=.45)
            for j,s in enumerate(cell):text(p,x+8,y+5+j*fs*1.5,s,fs,ri==0,TEAL if ri==0 else INK)
            x+=w
        y+=hh
    return y

def render(doc,spec,count):
    p=doc.new_page(width=W,height=H)
    for k,path in FONTFILES.items():p.insert_font(fontname=k,fontfile=str(path))
    text(p,M,17,'LifeRP / 01-01 / REVIEW R2 / 実アプリ確認待ち',10,True,TEAL)
    titlefs=23 if len(spec['title'])<45 else 20
    text(p,M,39,spec['title'],titlefs,True)
    para(p,M,79,spec.get('subtitle',''),CW,11.3,color=MUTED,leading=17)
    PAGES.append({'page':p.number+1,'title':spec['title'],'criteria':spec.get('criteria',[]),'images':[],'models':[],'cases':spec.get('case_ids',[]),'kind':spec['kind']})
    kind=spec['kind']
    if kind=='cover':
        y=para(p,M,130,'実物の設計・比較一式を更新。必須の実アプリ再現確認は残っています。',CW,21,True,TEAL,31)
        y=para(p,M,y+18,'112測定ケース / 静止64姿勢 / 原本342点 / 不成立診断9点',CW,19,True,INK,30)
        y=para(p,M,y+16,'R1の270原本を保持し、年齢×身長×体格14ケース、胸6ケース、影響26姿勢と不成立例を追加しました。既存と同じ原本は参照を引き継ぎ、全件の作り直しは行っていません。',CW,15,leading=24)
        y=para(p,M,y+22,'最初に見る順番',CW,19,True,TEAL)
        for term in ['7項目の到達点','標準の保持','胸の基準角','年齢比率','UVと編集再現','採否 /']:
            page_no=next(q['page'] for q in PLAN if term in q['title'])
            q=PLAN[page_no-1];y=para(p,M+16,y+9,f"{page_no}頁  {q['title']}",CW-16,14,leading=22)
        y=para(p,M,665,'数値確認済み・外観要判断・入力不成立・必須未実施を区別します。Blockbench実アプリで開く→別名保存→再読込の証拠が揃うまで、01-01最終レビューの完成ゲートは未通過です。',CW,14,True,RED,22)
    elif kind=='table':
        widths=spec.get('widths') or [CW/len(spec['headers'])]*len(spec['headers'])
        fs=10.4 if len(spec['rows'])>15 else 11.5
        table(p,spec['headers'],spec['rows'],widths,fs=fs)
        para(p,M,735,spec.get('caption',''),CW,10.8,color=MUTED,leading=15)
    elif kind=='grid':
        tiles=spec['tiles'];cols=spec.get('cols',3);rows=math.ceil(len(tiles)/cols);gap=12
        cw=(CW-gap*(cols-1))/cols;ch=(594-gap*(rows-1))/rows
        for i,t in enumerate(tiles):
            x=M+i%cols*(cw+gap);y=125+i//cols*(ch+gap)
            p.draw_rect(fitz.Rect(x,y,x+cw,y+ch),color=LINE,fill=PALE,width=.5)
            lab=t.get('label',t.get('case_id',''))+' / '+t.get('view_ja','')
            yy=para(p,x+7,y+5,lab,cw-14,10.3,True,TEAL,14)
            yy=para(p,x+7,yy+2,t.get('detail',''),cw-14,9.4,color=MUTED,leading=13)
            picture(p,t['image'],[x+3,yy+5,x+cw-3,y+ch-4],t.get('model'),floor=spec.get('inherited_r1_page') in range(26,32))
            if t.get('model'):PAGES[-1]['models'].append(t['model'])
            if t.get('case_id'):PAGES[-1]['cases'].append(t['case_id'])
        para(p,M,735,spec.get('caption',''),CW,10.5,color=MUTED,leading=15.5)
    elif kind=='figure':
        picture(p,spec['image'],[M,122,W-M,710])
        para(p,M,722,spec.get('caption',''),CW,10.8,color=MUTED,leading=16)
        PAGES[-1]['models']=spec.get('models',[])
    elif kind=='handoff':
        rows=[['原本','models/README.md / editable-models.zip','342点。入力・寸法・内蔵画像を保持。'],
          ['不成立例','rejected-diagnostics.zip','9点。候補のZIPへ混ぜない。'],
          ['独立入力','data/input-parameters-combined.csv','骨格/筋肉/脂肪/下腹/胸・基準角を明示。'],
          ['完全精度の測定','data/measurements-combined.json','112ケースと元原本SHA-256。'],
          ['7条件の対応','data/criteria-evidence.json','原本ID・入力・画像・頁・採否の入口。'],
          ['実アプリの残件','data/application-checklist.json','新規76全件＋標準・主要境界代表。'],
          ['保存と検版','publication-audit.md','全頁確認と固定コミット再取得の実施結果。']]
        table(p,['内容','保存先','使い方'],rows,[160,430,CW-590],fs=13)
        para(p,M,585,'原本からの再現は、基準となる保存.bbmodelと入力表を組にして行います。新規生成スクリプトはR2へだけ出力し、標準・R1・BODY-R5を変更しません。モデルを変えたときは対応図・寸法・PDF・検査も更新します。',CW,14,leading=23)
        para(p,M,687,'次の未完作業は実アプリの再保存確認です。正式採用・mainマージ・01-02・MOD実装は行っていません。',CW,14,True,RED,23)
    else:raise ValueError(kind)
    link_text(p,M,774,'原本と入力の索引','models/README.md',9.5)
    link_text(p,M+158,774,'頁・画像・原本の対応','data/page-map.json',9.5)
    link_text(p,M+347,774,'採否・必須残件','decision-register.md',9.5)
    if kind=='figure':
        for i,model in enumerate(PAGES[-1]['models'][:6]):
            link_text(p,M+555+i*80,774,'原本 '+str(i+1),model,9.2)
    p.draw_line((M,798),(W-M,798),color=LINE,width=.65)
    text(p,M,806,'1 block = 1 m = 16 u  /  継続保存版・正式採用なし',9.5,color=MUTED)
    text(p,W-M-90,806,f'{p.number+1:03d} / {count:03d}',10,True,TEAL)
    PAGES[-1]['models']=list(dict.fromkeys(PAGES[-1]['models']));PAGES[-1]['cases']=list(dict.fromkeys(PAGES[-1]['cases']))
    for model in PAGES[-1]['models']:assert (REPO/model).exists(),model

if __name__=='__main__':
    PLAN=build_plan();init_fonts(PLAN);doc=fitz.open()
    for spec in PLAN:render(doc,spec,len(PLAN))
    doc.set_metadata({'title':'LifeRP 01-01 素体と体格差 設計レビュー R2','author':'LifeRP design','subject':'実アプリ確認待ち・正式採用なし','keywords':'R2, Blockbench, dimensions, 01-01'})
    doc.save(HERE/'review.pdf',garbage=4,deflate=True)
    save(HERE/'data/page-map.json',{'edition':'P01-01-FINAL-REVIEW-R2','page_count':len(PLAN),'pages':PAGES,'figures':FIGURES,'links':LINKS,'source_ref':SOURCE_REF})
    save(HERE/'data/pdf-layout.json',{'pages':len(PLAN),'text':TEXT,'figures':FIGURES,'pdf_sha256':sha(HERE/'review.pdf'),'source_ref':SOURCE_REF})
    print('PDF pages',len(PLAN),'images',len(FIGURES),'size',(HERE/'review.pdf').stat().st_size)
