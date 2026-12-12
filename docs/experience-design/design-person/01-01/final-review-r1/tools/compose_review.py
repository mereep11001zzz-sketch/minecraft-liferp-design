#!/usr/bin/env python3
"""Compose the final review from serialized originals and audited figures.

No modeling or rendering occurs here. Whole images are placed without cropping.
Every displayed model is linked and the page/figure ledger records its source.
"""
from pathlib import Path
import json, hashlib, math
import fitz
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
TMP = REPO / 'tmp/final-review/pdf'
W, H = 1190.5511811023623, 841.8897637795276
M, CW = 38., 1114.5511811023623
INK, TEAL, MUTED = (.12,.20,.25), (.03,.43,.48), (.32,.40,.44)
PALE, LINE, RED = (.945,.965,.97), (.82,.87,.89), (.68,.22,.17)
GH = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/work/bust-deformation-v05/'
PREFIX = str(HERE.relative_to(REPO)) + '/'
FONTS, FILES, TEXT, FIGURES, PAGES, LINKS = {}, {}, [], [], [], []
PLAN = json.loads((HERE/'data/page-plan.json').read_text())['pages']
CASES = {x['id']:x for x in json.loads((HERE/'data/cases.json').read_text())['cases']}
METRICS = {x['id']:x for x in json.loads((HERE/'data/measurements.json').read_text())['values']}
AGE = json.loads((HERE/'data/age-parameters.json').read_text())['rows']
LIMITS = json.loads((HERE/'data/age-bust-limits.json').read_text())['rows']

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def init_fonts():
    TMP.mkdir(parents=True,exist_ok=True)
    chars = Path(__file__).read_text()
    for p in list(HERE.glob('*.md')) + [HERE/'data/page-plan.json',HERE/'data/measurements.json',HERE/'data/cases.json',HERE/'data/age-parameters.json']:
        chars += p.read_text()
    for weight,key in [('Regular','nr'),('Bold','nb')]:
        f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+weight+'.ttc',fontNumber=0)
        s=subset.Subsetter(options=subset.Options(retain_gids=True));s.populate(text=chars);s.subset(f)
        out=TMP/('NotoSansCJKjp-final-'+weight+'.otf');f.save(out)
        FILES[key]=out;FONTS[key]=fitz.Font(fontfile=str(out))

def text(p,x,y,s,fs=12,bold=False,color=INK,width=None):
    s=str(s);key='nb' if bold else 'nr';length=FONTS[key].text_length(s,fontsize=fs)
    if width is not None: assert length<=width+.2,('wide',s,length,width)
    assert x>=M-.2 and x+length<=W-M+.3 and y>=0 and y+fs*1.4<=H-15,(s,x,y,length)
    p.insert_text((x,y+fs),s,fontname=key,fontsize=fs,color=color)
    TEXT.append({'page':p.number+1,'text':s,'bbox':[x,y,x+length,y+fs*1.4]})
    return y+fs*1.6

def lines(s,w,fs=12,bold=False):
    out=[];line='';font=FONTS['nb' if bold else 'nr']
    for ch in str(s)+'\n':
        if ch=='\n': out.append(line);line=''
        elif font.text_length(line+ch,fontsize=fs)>w:
            if ch in '、。，．！？：；）」』】〕〉》' and line:
                out.append(line[:-1]);line=line[-1]+ch
            else: out.append(line);line=ch
        else: line+=ch
    return out

def para(p,x,y,s,w,fs=12,leading=None,bold=False,color=INK):
    leading=leading or fs*1.6
    for row in lines(s,w,fs,bold): text(p,x,y,row,fs,bold,color,w);y+=leading
    return y

def link(p,rect,url,label):
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(rect),'uri':url})
    LINKS.append({'page':p.number+1,'rect':list(rect),'url':url,'label':label})

def link_text(p,x,y,s,path,fs=11):
    text(p,x,y,s,fs,True,TEAL)
    w=FONTS['nb'].text_length(s,fontsize=fs)
    link(p,[x,y,x+w,y+fs*1.45],path if path.startswith('https:') else GH+PREFIX+path,s)

def page(doc,spec):
    p=doc.new_page(width=W,height=H)
    for k,v in FILES.items(): p.insert_font(fontname=k,fontfile=str(v))
    text(p,M,17,'LifeRP / 01-01 / FINAL DESIGN REVIEW R1',10,True,TEAL)
    text(p,M,40,spec['title'],24,True,width=CW)
    para(p,M,81,spec.get('subtitle',''),CW,11.7,18,color=MUTED)
    PAGES.append({'page':p.number+1,'title':spec['title'],'kind':spec['kind'],'criteria':spec.get('criteria',[]),'cases':[],'evidence':[]})
    return p

def footer(p):
    p.draw_line((M,794),(W-M,794),color=LINE,width=.7)
    text(p,M,805,'1 block = 1 m = 16 u   /   最終レビュー用・正式採用なし',9.7,color=MUTED)
    text(p,W-M-89,805,f'{p.number+1:02d} / {len(PLAN):02d}',10.2,True,color=TEAL)

def picture(p,path,x,y,w,h,model=None,bg=False,floor=False):
    path=HERE/path if not Path(path).is_absolute() else Path(path)
    assert path.exists(),path
    assert x>=M-.2 and x+w<=W-M+.3 and y>=115 and y+h<=784,(path,x,y,w,h)
    slot=fitz.Rect(x,y,x+w,y+h)
    if bg:p.draw_rect(slot,color=None,fill=PALE)
    with Image.open(path) as im: iw,ih=im.size
    scale=min(w/iw,h/ih);fw,fh=iw*scale,ih*scale
    rect=fitz.Rect(x+(w-fw)/2,y+(h-fh)/2,x+(w+fw)/2,y+(h+fh)/2)
    floor_record=None
    if floor:
        source=json.loads(path.with_suffix('.json').read_text())
        assert source['inputs']['view']['name'] in ['front','side']
        fy=rect.y0+source['floor_origin_px'][1]/ih*rect.height
        p.draw_line((rect.x0,fy),(rect.x1,fy),color=(.55,.63,.66),width=.65)
        text(p,rect.x0+2,fy-12,'Y=0',8.2,color=MUTED)
        floor_record={'source':str(path.with_suffix('.json').relative_to(HERE)),'world_y_u':0,'source_pixel_y':source['floor_origin_px'][1],'pdf_y_pt':fy,'meaning':'horizontal floor through sole vertices; no contact or mass simulation'}
    p.insert_image(rect,filename=str(path),keep_proportion=False)
    rec={'page':p.number+1,'path':str(path.relative_to(HERE)),'sha256':sha(path),'slot':list(slot),'rect':list(rect),'pixels':[iw,ih],'placement':'whole image; uniform scale; no crop or retouch'}
    if floor_record:rec['floor_annotation']=floor_record
    if model:
        rec['model']=model;rec['model_sha256']=sha(REPO/model)
        link(p,rect,GH+model,Path(model).name)
    FIGURES.append(rec)
    PAGES[-1]['evidence'].append(rec['path'])

def table(p,x,y,widths,rows,fs=11,rowmin=31,head=True):
    for ri,row in enumerate(rows):
        ishead=head and ri==0
        cells=[lines(s,w-16,fs,ishead) for s,w in zip(row,widths)]
        hh=max(rowmin,max(map(len,cells))*fs*1.5+12)
        assert y+hh<=780,('table overflow',y,hh,row)
        xx=x
        for cell,w in zip(cells,widths):
            fill=(.89,.94,.95) if ishead else ((.975,.982,.985) if ri%2 else (1,1,1))
            p.draw_rect(fitz.Rect(xx,y,xx+w,y+hh),color=LINE,fill=fill,width=.5)
            for j,line in enumerate(cell):text(p,xx+8,y+5+j*fs*1.5,line,fs,ishead,TEAL if ishead else INK,w-16)
            xx+=w
        y+=hh
    return y

def note(p,s,y=738):
    para(p,M,y,s,CW,11,16.5,color=MUTED)

def grid(p,spec):
    tiles=list(spec['tiles']);cols=spec['cols']
    # Six parallel body views: fronts above sides, keeping identical image scale.
    if len(tiles)==6 and (cols==6 or spec['page'] in [17,18,19,22,23]):
        tiles=[tiles[i] for i in (0,2,4,1,3,5)];cols=3
    rows=math.ceil(len(tiles)/cols);gap=14;top=124;bottom=727
    width=(CW-(cols-1)*gap)/cols;height=(bottom-top-(rows-1)*14)/rows
    for i,t in enumerate(tiles):
        x=M+(i%cols)*(width+gap);y=top+(i//cols)*(height+14)
        p.draw_rect(fitz.Rect(x,y,x+width,y+height),color=LINE,fill=PALE,width=.6)
        label=t['label']+' / '+t['view_ja']
        lab=lines(label,width-16,11.3,True)
        assert len(lab)<=2,('caption',label,lab)
        for k,line in enumerate(lab):text(p,x+8,y+6+k*15,line,11.3,True,TEAL,width-16)
        detail=t.get('detail','')
        dl=lines(detail,width-16,10.2)
        assert len(dl)<=2,('detail',detail,dl)
        for k,line in enumerate(dl):text(p,x+8,y+38+k*14,line,10.2,False,MUTED,width-16)
        picture(p,t['image'],x+4,y+71,width-8,height-77,t['model'],floor=26<=spec['page']<=31)
        PAGES[-1]['cases'].append(t['case_id'])
    gridnote=spec.get('notes','全て同じ頁内で同縮尺・同照明。図をクリックすると対応する編集原本へ移動する。')
    if 26<=spec['page']<=31:gridnote='床Y=0の細線を表示。片足支持は右主・左補助で両足接地。床・胸と上腕の静止配置を確認。物理重心・動作中の接触・可動域は未判定。'
    note(p,gridnote)
    link_text(p,M,771,'原本台帳・入力値', 'data/cases.json',10)
    link_text(p,M+152,771,'姿勢台帳', 'data/postures.json',10)

def figure(p,spec):
    picture(p,spec['image'],M,122,CW,605)
    note(p,spec.get('notes',''))
    link_text(p,M,772,'図・原本・測定の対応表','data/page-map.json',10)

def cover(p):
    text(p,M,132,'最初に見るページ',21,True,TEAL)
    rows=[['ページ','見るもの','今回の判断'],
          ['2','7項目の判定表','何を数値確認し、何を見た目の判断に残したか'],
          ['5–6','標準女性の統合前後','v09の胸2箱と、保持したB-F2 v17の全身'],
          ['17–25','胸の大小・細身・断面・制限','出幅の変化、上下の辺、付け根、成立する組合せ'],
          ['29–32','女性の6姿勢と旧交差','標準の身構えに追加した腕の外開き2°'],
          ['33–44','年齢代表と同年齢の低め・高め','部位比率、設計身長、胸入力の明示制限'],
          ['45–51','測定基準とUV','座高・手の接点・整数UV・チェック柄'],
          ['52–57','92ケースの寸法と引き渡し','必要な原本・入力値・採否・残件に移動']]
    y=table(p,M,173,[105,300,CW-405],rows,13,rowmin=47)
    y=para(p,M,y+23,'41体格ケース＋51年齢・身長ケース、静止38姿勢を検証。旧72体格は一括再生成せず、保存原本の参照と影響する差分を組み合わせた。',CW,15,24,bold=True)
    y=para(p,M,y+12,'標準男性はB-M2 v16、標準女性はB-F2 v17へv09の左右2立方体を統合した。この版の定義・数値検査と、01-01全体の正式採用は別の判定である。',CW,13,21)
    link_text(p,M,746,'設計本文', 'design.md',12)
    link_text(p,M+124,746,'編集原本一覧', 'models/README.md',12)
    link_text(p,M+292,746,'刊行・保存後照合', 'publication-audit.md',12)
    note(p,'作業ブランチ work/bust-deformation-v05。mainへのマージ、01-02、MOD実装は今回の対象に含めない。',773)

def verdict(p):
    rows=[['項目','数値・原本の判定','根拠と編集原本','レビューで判断する点'],
      ['1 標準統合','PASS / 男性同一、女性は胸2箱だけ','3–6頁 / cases.json / independent-body-audit.json','女性の統合後の見え方'],
      ['2 年齢・身長','PASS / 51ケース、48旧原本の保持','33–44頁 / age-design.md / age-cases.json','LifeRPの基準身長・範囲・比率'],
      ['3 体格・変形','PASS / 41ケース、胸補間402標本','7–25頁 / deformation-design.md / body-cases.json','大小・中間・骨格代表、制限の妥当性'],
      ['4 静止姿勢','PASS / 必須36＋薄い細身2','26–32頁 / posture-design.md / postures.json','標準女性の身構えを追加2°開く候補'],
      ['5 測定・引渡し','PASS / 92測定、6,393部位行','45–47・52–56頁 / measurement-contract.md','設計基準としての目線・股下・手の接点'],
      ['6 UV','PASS / 270原本、45,984面','48–51頁 / uv-design.md / uv-audit.csv','画素予算による密度差の許容'],
      ['7 資料・保存','対応表を構成 / 検版・固定照合は記録へ','57頁 / README.md / publication-audit.md','資料を確認して01-01全体の採否を決める']]
    y=table(p,M,126,[106,235,386,CW-727],rows,11.8,50)
    y=para(p,M,y+19,'この保存版の有限代表で、未解決の数値必須条件は0件。成立しない入力は不許容例として残し、成功例に混ぜない。',CW,14,22,bold=True,color=TEAL)
    y=para(p,M,y+12,'未確認：静止図による物理重心、動作中の接触・関節可動域、椅子への実接触、握り。これらの合格を今回の静止検査から推定しない。',CW,12.5,20)
    link_text(p,M,747,'7項目の根拠・採否と残件', 'decision-register.md',12)
    note(p,'PASSは本書に列挙した原本・条件の範囲。任意の連続入力、全72体格、動作を一括して合格にしたものではない。',773)

def bust_limits(p):
    ids=['F-cube-small','F-cube-small-mid','F-standard','F-cube-large-mid','F-cube-large']
    rows=[['標準胸郭の例','一辺S [u]','面角β [°]','出幅 [u]','胸郭底への余裕 [u]','背面への余裕 [u]']]
    names=['小さめ','小→標準の中間','v09標準','標準→大の中間','大きめ']
    for ident,name in zip(ids,names):
        c=CASES[ident];a=c['checks']['measurement']['audit']['sides']['R'];v=c['checks']['measurement']['inputs']
        rows.append([name,f"{v['edge_u']:.2f}",f"{v['pitch_deg']:.1f}",f"{a['projection_u']:.6f}",f"{a['bottom_clearance_u']:.6f}",f"{a['rear_clearance_u']:.6f}"])
    y=table(p,M,125,[210,120,120,170,240,CW-860],rows,12.1,37)
    y=para(p,M,y+17,'左右各1立方体。標準の右基準角 A=(0.282561544, 21.780000000, −1.565417550)u。回転は Rx(−β) → Ry(−8°)、左は鏡像。前への出幅を増やす大小経路なので、箱体積を増やす規則ではない。',CW,12.5,20)
    y=para(p,M,y+11,'必要条件： S < (胸郭高 − 上余白) / (sinβ + cosβ)\n側方： S ≤ (胸郭半幅 − |Ax|) / cosα　　背面： S ≤ (胸郭奥行 − 前余白) / (sinβ cosα + sinα)',CW,14,23,bold=True)
    y=para(p,M,y+10,'この上限だけで成立を保証しない。保存した全頂点・上下指定辺・付け根面・下面・背面・中央の視線を再検査し、不成立なら理由を返して出力を止める。入力値の丸め・縮小は行わない。',CW,12.2,20)
    y=para(p,M,y+12,'Sとβを小→標準、標準→大の各区間で線形補間し、各201標本・計402標本を検査。出幅は単調増加。最小の下余白は0.003235432u（約0.202mm）で、動作時の余裕を証明する値ではない。',CW,12.2,20)
    y=para(p,M,y+10,'細身に標準S2.8、薄い胸郭に標準S2.8、標準胸郭にS3.1は不許容。細身・薄胸の別入力は22–24頁、低身長との制限は44頁。',CW,12.2,20,color=RED)
    link_text(p,M,759,'変形式・入力値・制限理由','deformation-design.md',11)
    link_text(p,M+279,759,'不許容例の原本と判定','data/bust-rejected-inputs.json',11)
    PAGES[-1]['cases']=ids

def pose_focus(p):
    picture(p,'figures/posture-focus.png',M,122,CW,610)
    note(p,'胸郭外の交差0.002663uを、胸郭内に0.002908u入る配置へ。内部の取付け重なりは残る。外開き2°は見た目のレビュー候補。')
    link_text(p,M,772,'姿勢の原本・原因切り分け','posture-design.md',10)

def age_rules(p):
    rows=[['年齢','M 基準 [cm]','M 範囲 [cm]','F 基準 [cm]','F 範囲 [cm]','実測資料の位置づけ']]
    obs={.5:'6〜7か月中央値 M67.6 / F66.3（CFA 2023）',3:'本表の上下端はLifeRPの造形用範囲',6:'M116.6 / F115.6（MEXT 2025）',10:'M139.5 / F140.9（MEXT 2025）',13:'M161.1 / F155.0（MEXT 2025）',16:'M169.9 / F157.5（MEXT 2025）',25:'成人基準はB-M2 v16 / B-F2 v17を保持',70:'身長を年齢だけで低下させない設計値'}
    for age in [.5,3,6,10,13,16,25,70]:
        m=next(x for x in AGE if x['sex']=='M' and x['age_years']==age);f=next(x for x in AGE if x['sex']=='F' and x['age_years']==age)
        rows.append([f'{age:g}歳',f"{m['base_cm']:g}",f"{m['low_cm']:g}–{m['high_cm']:g}",f"{f['base_cm']:g}",f"{f['low_cm']:g}–{f['high_cm']:g}",obs[age]])
    y=table(p,M,123,[75,120,160,120,160,CW-635],rows,11.3,34)
    y=para(p,M,y+16,'左の基準と範囲は全てLifeRP設計値。右の統計値は観測の参考であり、設計値の上下端を百分位や正常範囲と呼ばない。乳児の統計は月齢区間の中央値で、0.5歳ちょうどの観測値ではない。',CW,12.2,20)
    y=para(p,M,y+11,'年齢の節点は0 / 0.5 / 3 / 6 / 10 / 16 / 25 / 70 / 100歳。頭・首・胸郭・胴・腰・脚・幅・手足を別々に区分線形補間し、13歳は10–16歳の途中を検証する。成人の一律縮小ではない。',CW,12.2,20)
    y=para(p,M,y+11,'同年齢の身長入力は低−1 / 基準0 / 高+1。上下で異なる身長幅を線形配分し、脚60%・胸郭20%・胴20%へ加える。頭・首・腰の箱高と断面を保持し、上腕と前腕は各0.225×身長差だけ延長する。高齢者の姿勢を年齢で固定しない。',CW,12.2,20)
    y=para(p,M,y+11,'51ケースの保存寸法と補間節点を確認。成人期の筋肉は保存R3代表を保持し、身長変更で上書きしない。頭身・脚比率・各部の値は年齢入力表に収録する。',CW,12.2,20)
    link_text(p,M,752,'根拠資料・取得記録・全比率','age-design.md',11)
    link_text(p,M+285,752,'年齢別の入力・部位比率','data/age-parameters.csv',11)
    note(p,'出典：文部科学省 令和7年度学校保健統計（2026-02-13公表）、こども家庭庁 令和5年乳幼児身体発育調査。URL・表位置はage-design.md。',774)

def age_limits(p):
    ids=['AGE-F-16-low','AGE-F-16-center','AGE-F-25-low','AGE-F-25-center','AGE-F-25-high','AGE-F-70-low']
    rows=[['ケース','身長 [m]','既定S [u]','比較で指定S [u]','高さからのS上限 [u]','既定Sのままの判定']]
    for ident in ids:
        a=next(x for x in LIMITS if x['id']==ident)
        rows.append([ident,f"{a['height_m']:.4f}",f"{a['default_edge_u']:.6f}",f"{a['tested_edge_u']:.2f}",f"{a['height_edge_max_u']:.6f}",'PASS' if a['default_input_pass'] else '不許容：下側の包含'])
    y=table(p,M,126,[215,122,136,150,210,CW-833],rows,11.5,40)
    y=para(p,M,y+19,'標準S2.8・β71°を保つ場合、胸郭高は3.579042844uより大きい必要がある。現行の身長配分では、女性成人の身長は約1.768450889mより高い範囲に限られる。177.5cmの標準からの短縮余地は約0.655cm。',CW,13,21,bold=True,color=TEAL)
    y=para(p,M,y+13,'この制約を隠して、低身長だけ胸を小さくする処理は設けない。16・25・70歳の「同年齢の低／基準／高」では、3体とも明示的にS2.20uへ固定して身長だけを比較する。既定胸の年齢代表は、別の基準原本として保存した。',CW,12.5,20)
    y=para(p,M,y+13,'年齢に伴う胸の既定入力：S=2.8×frame×(0.2+0.8×stage)。基準角と上余白はframeに比例し、stage=0では胸郭内部へ収める。胸の成長段階は造形用入力で、医学的成熟度の判定ではない。',CW,12.5,20)
    y=para(p,M,y+13,'高さ上限は必要条件。細身の胸郭奥行や左右の根元も別に検査する。未成立の女性25歳・低め・既定S2.8を診断原本として残し、成立モデルの台帳と分離した。',CW,12.5,20)
    link_text(p,M,753,'年齢×身長×胸の入力制限','data/age-bust-limits.csv',11)
    link_text(p,M+281,753,'不許容の代表1例','data/age-rejected-example.json',11)

def dimensions(p,spec):
    rows=[['原本ID','全高/体長','肩高','目線','腰高','股下','静的座高','頭身','右掌中心Y']]
    keys=['height_or_length_u','shoulder_height_R_u','eye_reference_height_u','waist_height_u','design_inseam_u','static_sitting_height_u','head_count']
    for ident in spec['cases']:
        m=METRICS[ident]
        vals=[('N/A' if m.get(k) is None else f"{m[k]:.3f}") for k in keys]
        palm=m.get('hand_R_palm_center_xyz_u');vals.append('N/A' if palm is None else f'{palm[1]:.3f}')
        rows.append([ident]+vals)
    y=table(p,M,125,[251,111,91,91,91,91,115,91,CW-932],rows,10.9,27)
    if len(spec['cases'])<20:
        y=para(p,M,y+22,'measurements.csvにはm換算、左右の肩高、足幅、胸郭・腹・腰・脚・腕の寸法、左右の手首／掌中心／掌前面のXYZ、座位原本とSHA-256を収録。\npart-dimensions.csvは全6,393行。全部位と測定姿勢を収録する。',CW,13,21)
        y=para(p,M,y+12,'乳児6ケースの全高欄は測定治具による体長。肩高・目線等は測定治具内の設計座標であり、自立時の高さを表さない。静的座高はN/A。',CW,13,21)
    note(p,'値は表示用に小数3桁。完全精度と定義はCSV/JSON。股下は骨盤箱下面、座高は保存座位の太もも下面から頭頂。',739)
    link_text(p,M,767,'全92ケース測定表 CSV','data/measurements.csv',11)
    link_text(p,M+240,767,'完全精度 JSON・原本ハッシュ','data/measurements.json',11)
    link_text(p,M+560,767,'全要素寸法 CSV','data/part-dimensions.csv',11)
    PAGES[-1]['cases']=spec['cases']

def handoff(p):
    rows=[['区分','最終レビューへ渡す内容'],
      ['この版で確定した定義','v16男性、v17女性＋v09胸。単位・座標・入力と拒否条件、92寸法、38静止姿勢、空顔8×8と整数UV。'],
      ['レビューで判断する点','女性統合後の外観、出幅による胸の大小と中間、骨格代表、年齢・身長範囲、標準女性の身構え追加2°、画素密度差。'],
      ['未解決の数値必須条件','列挙した有限代表では0件。不許容入力は失敗理由付きで別保存。自由な連続入力や未検証の組合せは再監査が必要。'],
      ['後工程へ渡すもの','測定・T・座位のbbmodel、独立入力表、姿勢原本、部位寸法、手の接点、面UV台帳。実際の椅子接触・握り・動作接触は後工程。'],
      ['保存と確認','同じworkブランチにPDF・原本・表・採否・索引を保存。全頁検版と固定コミットからの再取得結果は刊行記録を正本とする。']]
    y=table(p,M,126,[220,CW-220],rows,13,52)
    y=para(p,M,y+21,'編集原本は図をクリックするか、models/README.mdの一覧から開く。再利用した旧原本も含めた配布ZIPに、対応するパス・ハッシュ・入力台帳を同梱する。診断用の不許容モデルは通常の候補と分ける。',CW,13,21)
    text(p,M,y+28,'引き渡しリンク',17,True,TEAL)
    y+=67
    links=[('レビュー索引','README.md'),('編集原本の一覧','models/README.md'),('全原本と表 ZIP','editable-models.zip'),('採否・残件','decision-register.md'),('測定契約','measurement-contract.md'),('刊行・保存後照合','publication-audit.md')]
    for i,(s,path) in enumerate(links):link_text(p,M+(i%3)*365,y+(i//3)*39,s,path,13)
    note(p,'mainへのマージ・正式採用・01-02・MOD実装は行わない。確認済みのv09標準形を、01-01全体の採用済みという意味へ広げない。',770)

def main():
    init_fonts();doc=fitz.open()
    dispatch={'cover':cover,'verdict':verdict,'bust_limits':bust_limits,'pose_focus':pose_focus,'age_rules':age_rules,'age_limits':age_limits,'handoff':handoff}
    for spec in PLAN:
        p=page(doc,spec)
        if spec['kind']=='grid':grid(p,spec)
        elif spec['kind']=='figure':figure(p,spec)
        elif spec['kind']=='dimensions':dimensions(p,spec)
        else:dispatch[spec['kind']](p)
        footer(p)
        print('COMPOSED',p.number+1,spec['title'],flush=True)
    doc.set_metadata({'title':'LifeRP 01-01 素体と体格差 最終設計レビュー R1','author':'LifeRP design collaboration','subject':'最終レビュー用・正式採用なし / 2026-12-13 JST','keywords':'B-M2 v16, B-F2 v17, v09, 16u, 8x8, final-review-r1'})
    doc.set_toc([[1,s['title'],s['page']] for s in PLAN])
    out=HERE/'review.pdf';doc.save(out,garbage=4,deflate=True,clean=True);doc.close()
    ledger={'version':'P01-01-FINAL-REVIEW-R1','pdf_sha256':sha(out),'page_count':len(PLAN),'page_size_pt':[W,H],'text':TEXT,'figures':FIGURES,'links':LINKS,'source_commit_before_work':'471e2530b00ecc2ec90799af2d656a1cf8751254','font_subsetting':'Noto Sans CJK JP, retain_gids=True','all_image_placement':'whole image / uniform contain / no crop'}
    (HERE/'data/pdf-layout.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
    for r in PAGES:r['cases']=list(dict.fromkeys(r['cases']))
    (HERE/'data/page-map.json').write_text(json.dumps({'pages':PAGES,'model_links':LINKS,'pdf_sha256':sha(out)},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pdf':str(out),'pages':len(PLAN),'bytes':out.stat().st_size,'sha256':sha(out),'figures':len(FIGURES)},ensure_ascii=False))

if __name__=='__main__':main()
