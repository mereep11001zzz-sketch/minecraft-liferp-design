#!/usr/bin/env python3
"""Build the editable Japanese review from the model source. Not a MOD."""
from __future__ import annotations
import argparse, html, json, pathlib, re, hashlib

ROOT=pathlib.Path(__file__).resolve().parents[1]
CSS=(ROOT/'tools/review.css').read_text()
DATA=json.loads((ROOT/'candidates.json').read_text())
ALL=DATA['all_candidates']; C={x['id']:x for x in ALL}
PAGES=[]; ASSETS=[]
NEW_BASE='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/3142cd195e52ace4ddf42adb7a9be46c0dcb9980/'
BASE='https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/5e27f2677939e22bdeeca0e4da342db763c71d31/'
OLD='https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/b163913e05f4edccda5716bb23ccce633d124ce0/design_r7/physics_r79/char_fix/'
JP={'height':'身体高','head_width':'頭幅','head_height':'頭高','head_depth':'頭奥行',
 'shoulder_span':'肩中心間','shoulder_center_span':'肩中心間','shoulder_outer_width':'肩周り最大外幅',
 'chest_width':'胸部外幅','chest_depth':'胸部奥行','pelvis_width':'骨盤部外幅','pelvis_depth':'骨盤部奥行',
 'waist_width':'腰部外幅','waist_depth':'腰部奥行','hip_y':'股関節高','knee_y':'膝高','ankle_y':'足首高',
 'shoulder_y':'肩高','elbow_y':'肘高','wrist_y':'手首高','hip_span':'股中心間',
 'upper_arm_width':'上腕幅','upper_arm_depth':'上腕奥行','forearm_width':'前腕幅','forearm_depth':'前腕奥行',
 'thigh_width':'太腿幅','thigh_depth':'太腿奥行','calf_width':'下腿幅','calf_depth':'下腿奥行',
 'hand_width':'手幅','hand_height':'手長','hand_depth':'手奥行','foot_width':'足幅','foot_height':'足厚','foot_depth':'足長',
 'eye_height':'目線高','arm_to_fingertip':'肩から指先','standing_hand_tip_y':'立位の指先高',
 'geometric_overhead_tip_y':'鉛直到達上限','sole_y':'足裏高'}

def e(s): return html.escape(str(s))
def n(v,d=3): return f'{float(v):.{d}f}'.rstrip('0').rstrip('.')
def m(cid,key): return C[cid]['metrics_m'][key]
def u(cid,key): return C[cid]['metrics_u'][key]
def pm(cid,key): return C[cid]['parameters_u'][key]/16
def dims(cid,keys):
    return ' / '.join(f'{JP[key]} {n(pm(cid,key),5)}m' for key in keys)
def delta_m(cid,base='N0',keys=None):
    values=C[cid]['parameters_u']; ref=C[base]['parameters_u']
    keys=keys or list(values)
    parts=[f'{JP.get(key,key)} {(values[key]-ref[key])/16:+.5f}m' for key in keys if abs(values[key]-ref[key])>1e-9]
    return ' / '.join(parts) if parts else '変更なし。比較基準。'
def fig(path,label='',cl='',height=None):
    ASSETS.append(path)
    if not (ROOT/path).exists():
        return f'<div class="frame {cl}" data-missing="{e(path)}"><div class="label">{e(label)}</div><div style="height:220px;padding:40px">図の出力待ち: {e(path)}</div></div>'
    sty=f' style="height:{height}px"' if height else ''
    return f'<div class="frame {cl}"><div class="label">{label}</div><img src="{e(path)}" alt="{e(label)}"{sty}></div>'
def view(cid,angle='front',surface='plain',label=None,cl='',height=None):
    titles={'front':'正面','side':'右側面','back':'背面','top':'上面・正面↓','oblique':'斜め','play4':'4m・透視全画面','play8':'8m・透視全画面'}
    return fig(f'figures/{cid}-{angle}-{surface}.png',label or f'<strong>{cid}</strong> {titles[angle]}',cl,height)
def table(headers,rows,cl='',widths=None):
    cols=''.join(f'<col style="width:{w}%">' for w in widths) if widths else ''
    return f'<table class="{cl}"><colgroup>{cols}</colgroup><thead><tr>'+''.join(f'<th>{x}</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
def page(title,dek,body,section='比較提案',ids=None):
    k=len(PAGES)+1
    PAGES.append(dict(page=k,title=title,section=section,candidate_ids=ids or [],html=f'<section class="page" id="page-{k}"><div class="eyebrow">LIFERP / NEW 01-01 / P01-01-R1 / {e(section)}</div><h1>{title}</h1><div class="dek">{dek}</div>{body}<div class="footer"><span>成人の比較提案・採用未判定 / Blockbench未確認 / 1 block = 1 m / 16 px/m</span><span>{k:02d} / P01-01-R1</span></div></section>'))
def cards(ids,angle='front',surface='plain',secondary=None,notes=None):
    out=[]
    for cid in ids:
        h=view(cid,angle,surface)
        if secondary:h+=view(cid,secondary,surface,cl='secondary')
        h+=f'<div class="caption"><b>{e(C[cid]["title"])}</b><br>{e((notes or {}).get(cid,C[cid]["note"]))}</div>'
        out.append('<div>'+h+'</div>')
    return '<div class="comparison cols'+str(len(ids))+'">'+''.join(out)+'</div>'

def build():
    cover=[]
    for i,c in enumerate(ALL):
        path=c['files']['front'];ASSETS.append(path)
        cover.append(f'<div class="card"><div class="cardhead"><span class="id">{c["id"]}</span><span class="name">{e(c["title"])}</span></div><img src="{path}" alt="{c["id"]} 正面無地"><div class="meta">H {n(c["metrics_m"]["height"],4)} m / 詳細 {10+i}頁 / 無地・同縮尺</div></div>')
    page('素体と体格差｜全15案を同じ条件で選ぶ','肩・胸の奥行・骨盤・脚配分を分けて比べる。全案は新規提案。N0をゲーム標準や既決人物にはしない。',
         '<div class="overview">'+''.join(cover)+'</div><div class="keyline"><span>3頁：一条件ずつ</span><span>4頁：輪郭の組合せ</span><span>5–6頁：形と表面</span><span>8頁：身長と比率</span><span>25–27頁：取っ手と椅子</span></div>',ids=list(C))

    scope=table(['確認対象','今回分かったこと','採用への扱い'],[
      ['新01の正本','minecraft-liferp-design/main。開始時先頭3142cd1。','新正本の01-01に成人比較を追加。'],
      ['今回の回収','旧保存点5e27f26の98原本を照合。残存する図・組版も回収。','旧側へ書き込まず、新側で再検版。'],
      ['採用元画像＋人物ID','同一人物としての対応は現行正本でも未照合。','見えない背面・上面・部位は未確認。'],
      ['旧R79編集原本','3原本を固定版から取得。Git blob SHAが一致。','旧V2の比較資料に限定。'],
      ['旧R79身体','主要身体6箱、身体高1.72m、頭高0.43m。','旧の「adopted」を新LifeRPへ移さない。'],
      ['新15案','数値原本→3D→各視点→寸法表を同じ版から生成。','新しい提案。人物IDは未割当。'],
      ['Blockbench／ゲーム','外部レンダー。実アプリ開閉とMOD実装は未実施。','生成.bbmodelを確認済み原本と呼ばない。'],
    ],widths=[20,43,37])
    page('何を基準にし、何を提案しているか','R79との相違は履歴として残す。同一人物の採用原本を取得できたとは断定しない。',
      scope+'<div class="cols2"><div><h2>採用元の対応が必要なもの</h2><p>元画像、人物ID、編集素体、身体定義版、採用した部位・角度・日付を一組にする。今回の図を追加しただけでは、この対応は成立しない。</p><div class="note">新しい背面や上面は、今回提案した形を見せる図。未取得の採用原本の角度を補った証拠にはしない。</div></div><div><h2>この冊子で比較できるもの</h2><p>無地の輪郭、同じ骨格基準点での量感、形を固定した表面差、同じ椅子・取っ手との幾何的な関係を読む。</p><div class="callout">単位だけを継承：16u＝1m、1texel＝1u。1.75m、比較姿勢、家具寸法は今回の試験値。</div></div></div><p class="small">固定出典：<a href="'+NEW_BASE+'docs/experience-design/phase-01-person.md">新01正本</a> / <a href="'+BASE+'docs/specs/01.0-natural-body.md">旧素体照合手順</a> / <a href="'+OLD+'models/character_reference.bbmodel">R79編集原本</a>。詳しい人物ID・版・SHAは source-audit.md。</p>',section='出典と確定範囲')

    page('一条件ずつ動かす｜何が見た目を変えるか','すべてH=1.75m、同じ姿勢・無地・光・縮尺。A1/A2/A3は独立した一変数。A4は脚の配分を一条件として股・膝を連動させる。',
      cards(['N0','A1','A2','A3','A4'],secondary='side')+'<div class="callout">判定：肩は正面、胸の厚みは側面、骨盤は正面と背面、脚配分は股・膝の高さで見る。正面だけでA2を判断しない。</div>',section='独立した寸法',ids=['N0','A1','A2','A3','A4'])
    combined_notes={cid: 'N0との差：'+delta_m(cid,keys=['shoulder_span','chest_width','chest_depth','pelvis_width','waist_width']) for cid in ['E1','N0','E2','E3']}
    page('輪郭を組み合わせる｜二択に固定しない','固定：H=1.75m、立位、無地、骨長・四肢量感、正面／右側面の縦34u、同じ照明。性別から筋肉・肉付き・身長を固定しない。',
      cards(['E1','N0','E2','E3'],secondary='side',notes=combined_notes)+'<div class="callout">判定：頭・胴・左右手足が大きな形として読めるか。肩と骨盤の関係を、胸や腰のテクスチャ線を外して選ぶ。ラベルは見え方を尋ねるためのもの。</div>',section='複合した輪郭',ids=['E1','N0','E2','E3'])

    for angle,title in [('front','筋肉・肉付き｜無地と表面を横並びにする'),('side','筋肉・肉付き｜側面で厚みの差を見る')]:
        parts=[]
        for cid in ['V1','N0','V2','V3']:
            measured=['chest_width','waist_width','upper_arm_width','thigh_width'] if angle=='front' else ['chest_depth','waist_depth','upper_arm_depth','thigh_depth']
            pair='<div class="surface-pair">'+view(cid,angle,'plain',f'<strong>{cid}</strong> 無地')+view(cid,angle,'texture',f'<strong>{cid}</strong> 同一形状＋表面')+'</div>'
            parts.append('<div class="volume-card"><h3>'+e(cid+' '+C[cid]['title'])+'</h3>'+pair+'<div class="caption">'+e(dims(cid,measured))+'</div></div>')
        page(title,'固定：全案H=1.75m、N0と同じ関節基準点・骨長・立位・光・縦34u。各横並びの組は同じ頂点・面・姿勢・カメラ。形状の差と表面の差を分けて見る。',
             '<div class="volume-grid">'+''.join(parts)+'</div><div class="callout">判定：腕・胴・太腿の張りは無地で見分けられるか。胸下縁や肘・膝の目印はテクスチャ。骨格固定は関節位置と骨長の固定で、内部の骨の容積を測った意味ではない。</div>',section='形とテクスチャ',ids=['V1','N0','V2','V3'])

    cross_keys=['chest_width','chest_depth','pelvis_width','pelvis_depth','waist_width','waist_depth','upper_arm_width','upper_arm_depth','thigh_width','thigh_depth']
    cross_notes={cid: ('量感の基準。'+dims(cid,['shoulder_span','chest_depth','pelvis_width'])) if cid in ['E1','E2'] else ('元案 '+('E2' if cid=='X1' else 'E1')+' からの主要差：'+delta_m(cid,'E2' if cid=='X1' else 'E1',cross_keys)) for cid in ['E2','X1','E1','X2']}
    page('骨格の見え方と量感を組み替える','固定：H=1.75m、立位、無地、元案の関節基準点・骨長、正面／斜めの縦34u、同じ照明。E2→X1とE1→X2は表面の幅・奥行だけを変える。',
      '<div class="cross-comparison">'+cards(['E2','X1','E1','X2'],secondary='oblique',notes=cross_notes)+'</div><div class="callout">判定：X1＝E2にV2の量感差分、X2＝E1にV3の量感差分。元の輪郭と量感の両方が読めるか。全差分は各案の詳細頁。生理計測や筋力の判定には使わない。</div>',section='独立性の確認',ids=['E2','X1','E1','X2'])

    notes={cid:f'身体高 {n(m(cid,"height"),4)}m / 目線高 {n(m(cid,"eye_height"),4)}m / 股関節高 {n(m(cid,"hip_y"),4)}m。頭・手・足を一律拡縮しない。' for cid in ['H1','N0','A4','H2']}
    page('同じ成人でも身長と脚配分を分ける','H1/N0/H2は頭・手・足の寸法を保ち、胴と四肢へ長さを配分。A4は総身長を保ったまま脚側へ配分する。年齢差の縮小モデルではない。',
      '<div class="comparison cols4">'+''.join('<div>'+fig(f'figures/{cid}-landmarks-front.png',f'<strong>{cid}</strong> 正面・寸法目印')+fig(f'figures/{cid}-landmarks-side.png',f'<strong>{cid}</strong> 右側面・寸法目印',cl='secondary')+f'<div class="caption"><b>{e(C[cid]["title"])}</b><br>{e(notes[cid])}</div></div>' for cid in ['H1','N0','A4','H2'])+'</div><div class="note">目印は同じ身体原本の座標。「股関節高／身体高」は比較指標で、股下長や実際の骨長の計測値ではない。身長の範囲も本番の編集上下限として確定していない。</div>',section='スタイルと寸法',ids=['H1','N0','A4','H2'])

    rows=[]
    for c in ALL:
        cid=c['id'];mm=c['metrics_m']
        rows.append([cid,e(c['title'])]+[f'<span class="numeric">{n(mm[k],4)}</span>' for k in ['height','shoulder_center_span','shoulder_outer_width','chest_depth','pelvis_width','eye_height','hip_y','arm_to_fingertip']])
    page('寸法一覧｜全案を同じ測り方で照合する','すべてm。表示は小数4桁まで、原本にはuと未丸め計算値を保持。肩中心間と肩周り最大外幅を区別する。',
      table(['ID','案','身体高','肩中心間','肩最大外幅','胸奥行','骨盤部外幅','目線高','股関節高','肩→指先'],rows,'table-overview',widths=[5,20,9,9,11,9,10,9,9,9])+
      '<div class="cols2"><div class="callout">骨格固定＝関節基準点と骨長を固定。骨や胸郭内部の3D容積を計測したという意味ではない。胸・骨盤の幅と奥行は外表面の値。</div><div class="note">肩→指先は直線に伸ばした幾何的な長さ。手がそこへ動ける可動域、障害物、手の向き、把持成立は別に確認する。</div></div>',section='数値一覧',ids=list(C))

    metric_keys=['height','eye_height','shoulder_center_span','shoulder_outer_width','chest_width','chest_depth','pelvis_width','pelvis_depth','waist_width','waist_depth','upper_arm_width','thigh_width','hip_y','knee_y','arm_to_fingertip']
    criteria={'reference':'全比較の基準として、肩・腰・四肢が自然につながって読めるか。',
      'axis':'変更した条件が必要な角度で読め、固定条件が保たれているか。',
      'combined':'無地の四方向で意図した輪郭が読み取れるか。性別の必須値にはしない。',
      'volume':'骨格基準点を変えず、外形の量感が無地でも見分けられるか。',
      'cross':'元の輪郭と量感の双方が読め、体格差を性別に固定していないか。',
      'height':'頭・手・足の大きさが保たれ、長さの配分が椅子・到達へ反映されるか。'}
    for c in ALL:
        cid=c['id'];delta=c['delta_from_N0_u']
        changes=' / '.join(f'{JP.get(k,k)} {v:+g}u' for k,v in delta.items()) or '変更なし。比較原点として置いた提案値。'
        rows=[[JP[k],n(c['metrics_u'][k],4),n(c['metrics_m'][k],5)] for k in metric_keys]
        four='<div class="detail-four">'+''.join(view(cid,a) for a in ['front','side','back','top'])+'</div>'
        bottom='<div class="detail-bottom"><div class="oblique">'+view(cid,'oblique')+'</div><div class="distance-pair">'+view(cid,'play4')+view(cid,'play8')+'</div><div>'+table(['測定項目','u','m'],rows,'metric',widths=[47,24,29])+'</div></div>'
        page(f'{cid}｜{e(c["title"])}',f'{e(c["note"])} <b>判定：</b>{criteria[c["group"]]}',four+bottom+
          f'<div class="delta"><b>N0からの入力差分：</b>{e(changes)}</div><p class="tiny muted">四面・斜めは縦34uの同じ投影範囲。上面は正面が下。透視は観察者高1.65m、垂直FOV55°、全1280×720画面。図中の正射と透視は異なる投影。形状SHA-256：{c["geometry_sha256"][:20]}…</p>',section='案別の四面・斜め・距離・寸法',ids=[cid])

    contact_path=ROOT/'contact-metrics.json'
    contact=json.loads(contact_path.read_text()) if contact_path.exists() else {}
    page('共用の取っ手｜同じ立点から中心目標との距離を比べる','変更：成人の身長と腕長。固定：頭・手・足の寸法、立点、取っ手、縦34uの側面正射、照明。肩から同じ取っ手中心へ腕の向きを合わせ、長さの差を比べる。',
      '<div class="cols3">'+''.join(fig(f'figures/{cid}-handle-side.png',f'<strong>{cid}</strong> H={n(m(cid,"height"),4)}m・側面',height=580) for cid in ['H1','N0','H2'])+'</div>'+contact_table(contact,'handle')+
      '<div class="note">N0は中心目標まで約3.2cm不足するが、手の角が取っ手手前面へ接する可能性はある。表面接触・把持は未判定。H2も上限内側という比較であり、図の重なりを把持成功にはしない。</div>',section='手の届く位置',ids=['H1','N0','H2'])
    page('共用の椅子｜座面・膝・足裏を同じ原本で見る','変更：成人の身長と胴・脚配分。固定：同じ椅子、股・膝90°、腕前方30°、縦34uの側面正射、照明。近位太腿下面を座面に合わせる比較用の仮姿勢。',
      '<div class="cols3">'+''.join(fig(f'figures/{cid}-seat-side.png',f'<strong>{cid}</strong> H={n(m(cid,"height"),4)}m・側面',height=570) for cid in ['H1','N0','H2'])+'</div>'+contact_table(contact,'seat')+
      '<div class="note">足が浮く／床へ入る差を見せる比較。体や椅子を自動拡縮して隠さない。股・膝角度、足の前後位置、座面高、足台の必要性は次に検討する。</div>',section='座位の接点',ids=['H1','N0','H2'])
    page('共用の椅子｜幅と肉付きの違いを分ける','固定：H=1.75m、骨盤部外幅0.425m、椅子、股・膝90°、腕前方30°、縦34uの正面正射、照明。変更：肩の広さ、胴・太腿の量感。座面と身体の収まりを見る。',
      '<div class="cols2">'+''.join(fig(f'figures/{cid}-seat-front.png',f'<strong>{cid}</strong> H={n(m(cid,"height"),4)}m・正面',height=630) for cid in ['E3','V3'])+'</div>'+contact_table(contact,'width')+
      '<p class="small">変更値 E3→V3：肩中心間0.5125→0.45m、腰外幅0.2875→0.39375m、腰奥行0.2→0.2875m、太腿幅0.15625→0.2125m。</p><div class="callout">幅が収まることと、動いて座れることは別の判定。着座経路、身体と肘掛け、衣服の厚み、支持の移動は今回まだ決めない。</div>',section='体格と共用寸法',ids=['E3','V3'])

    page('成人の次に残す比較｜年齢を縮尺に置き換えない','今回は成人15案。年齢差を等倍縮小で処理せず、原本と各寸法の対応を別に調べる。01-02以降へ渡す接点は参考値のまま。',
      '<div class="cols2"><div><h2>01-01内に残る年代別の比較</h2>'+table(['比較対象','分けて見るところ'],[
      ['年代ごとの原本','人物ID・元画像・編集モデル・見えている角度。'],
      ['頭と顔','身体高に対する頭の比率、顔の配置。'],
      ['胴と四肢','胴、上腕、前腕、太腿、下腿の長さの配分。'],
      ['肩と骨盤','年代内の個体差と外形。性別を一組の比率に固定しない。'],
      ['手と足','頭・胴と同率で拡縮しない。把持と足裏の接点を比較。'],
      ['共用の物','目線、取っ手、座面、机、床を同じ原本から再計算。'],
      ['高齢の個体差','小型化や猫背を一律に与えず、姿勢と体格を分ける。'],
      ])+'</div><div><h2>この冊子の時点で未決のもの</h2><div class="note"><b>ゲーム共通の身長・標準体型・上下限・関節可動域は未決。</b><br>比較用の1.75m、股・膝直角、椅子寸法を、そのまま本番規格にしない。</div>'+table(['次に参照する項目','今回渡す情報'],[
      ['01-02 関節と接点','案別の局所座標・目線・股・膝・手・足裏と、不適合が出た姿勢。'],
      ['01-03 顔・呼吸・仕草','頭と胸部の形状候補。目線マーカーは顔表現の完成ではない。'],
      ['02 外見・既製服','外表面寸法、部位別の差分、採用後に使う身体定義版。'],
      ['07 家具／08〜10 乗り物','同じ身体と共用席・取っ手の比較条件。不適合も保持。'],
      ['21/22/26 人物と保存','プレイヤー・NPCが同じ身体定義と実際の部位値を参照する方針。実装は未着手。'],
      ])+'</div></div><p class="small">体の見え方から体重・筋力・健康・性格を断定しない。物理重心や耐荷重は部位質量と動作が未採用なので未計測。</p>',section='残す設計課題')

    page('レビュー票｜残す部位と変える寸法を選ぶ','あーしの推奨はN0を比較作業の基準にし、輪郭はE1/N0/E2/E3から部位別に選ぶ進め方。量感はV群の別軸として保持する。これは採用確定ではない。',
      '<div class="cols2"><div><h2>推す構成と理由</h2><div class="callout"><b>N0を比較基準にする。</b><br>肩・胸の奥行・骨盤・脚配分をそれぞれ変更した差が追いやすい。両性の標準値や全員共通の素体にはしない。</div><p><b>量感はV1/V2/V3を別に選ぶ。</b> V2は腕・太腿の張りを形で確認しやすい。V3は胴と骨盤表面の量感を比較するために残す。X1/X2で組合せも確認する。</p><p><b>形を先に選び、表面は同じ形に載せる。</b> テクスチャだけを理由に体型を採用しない。通常距離で読めない細部は追加面より先に役割を見直す。</p><div class="note">見え方としてE1/E2のラベルが合わない場合は、肩・胸・腰・骨盤のどれが原因かを指定して直せる。</div></div><div><h2>けーくんが選ぶ欄</h2>'+table(['対象','判定と変更したいところ'],[
      ['輪郭：案ID／部位／角度','□ 残す　□ 修正　□ 保留<br>肩／胸／腰／骨盤／腕／脚／頭身：'],
      ['量感：V1／N0／V2／V3','□ 残す　□ 修正　□ 保留<br>腕・胴・太腿のどこを変えるか：'],
      ['スタイル：N0／A4／H1／H2','□ 残す　□ 修正　□ 保留<br>総身長か、胴脚の配分か：'],
      ['表面：無地／テクスチャ','□ 形は残す　□ 表面だけ修正<br>影の位置・強さ・画素の読み：'],
      ['共用の席・取っ手','□ 条件を残す　□ 別条件も見る<br>席高・立点・足台など：'],
      ['採用原本との対応','□ 未確認を維持<br>元画像・人物ID・原本版の指定：'],
      ],'decision',widths=[38,62])+'</div></div><p class="small">採用記録には、PDF版・案ID・形状SHA・部位・角度・条件・判断日を残す。今回は見本の刊行まで。採用のチェックは未記入。</p>',section='採否の記録')

    page('原本・再現・確認範囲','PDFだけを残さず、数値原本、編集モデル、全図、撮影条件、組版、照合記録を同じディレクトリからたどれるようにする。',
      '<p class="small">現行正本：minecraft-liferp-design/main。移行点3142cd1、旧原本の回収点5e27f26。本文の旧リンクは出典履歴であり、今後の保存先は新リポジトリ。</p><div class="cols2"><div><h2>編集と再現に使うファイル</h2>'+table(['保存物','役割'],[
      ['candidates.json','15案のID、版、独立変数、N0差分、寸法、目印、形状SHA。'],
      ['models/','各案の形状JSONと無地／テクスチャの生成.bbmodel。Blockbench未確認。'],
      ['textures/ と figures/','16px/mの表面と、同じ原本から出した四面・斜め・距離・接触の図。'],
      ['cameras.json','投影、距離、画角、光、表示材、姿勢の再現条件。'],
      ['contact-metrics.json / contact-eye-metrics.json','固定椅子・取っ手と各案の寸法・接点・目線・差。'],
      ['tools/ と review.html','モデル生成、組版、PDF出力の編集元。'],
      ['page-map.json / publication-audit.md','頁と原本、最終PDFの開き直し・検版・保存点。'],
      ['source-audit.md / phase-impact.md','出典・未確認と、全26設計＋5実装への参照影響。'],
      ])+'</div><div><h2>固定出典</h2><ul class="sources">'+
      f'<li><a href="{NEW_BASE}docs/experience-design/phase-01-person.md">新01「人体・内面・全身動作」</a>：今回の範囲、R79との区別。</li>'+
      f'<li><a href="{BASE}docs/specs/01.0-natural-body.md">01.0 素体照合手順</a>：同一人物・無地・同条件の観察。</li>'+
      f'<li><a href="{BASE}docs/experience-design/people.md">人物の生成・編集方針</a>：部位値と人物IDを分け、プレイヤーとNPCで共用。</li>'+
      f'<li><a href="{OLD}models/character_reference.bbmodel">旧R79モデル</a>、<a href="{OLD}blueprints/BP-CHAR-01.svg">寸法図</a>、<a href="{OLD}renders/camera_manifest.json">撮影条件</a>：比較資料として保存。</li>'+
      '<li><a href="https://blockbench.net/wiki/guides/minecraft-style-guide/">Minecraft Style Guide</a>：主要形と細部、要素数、UVと画素密度。個別の人体寸法を公式規格としない。</li></ul><h2>今回できた確認と残る確認</h2><p>図と数値の整合、同一形状の無地／表面、保存済みPDFの全頁確認を刊行記録に残す。原本同定、Blockbench実アプリ、動作中の接点、MOD実機は別の確認。</p><div class="note">他冊の全頁を検版したものではない。新資料は01-01だけに掲載し、旧地形・既存採用・実装条件を改訂していない。</div></div></div>',section='保存と出典')

def contact_table(data,kind):
    if not data:return '<p class="small">接点数値の出力待ち。</p>'
    items={x['id']:x for x in data['comparisons']}
    eyes={x['id']:x for x in json.loads((ROOT/'contact-eye-metrics.json').read_text())['comparisons']}
    if kind=='handle':
        rows=[]
        for cid in ['H1','N0','H2']:
            h=items[cid]['handle']
            diff=('不足 '+n(h['shortfall_m'],4)+'m') if h['shortfall_m'] else ('上限内余裕 '+n(h['margin_inside_bound_m'],4)+'m')
            rows.append([cid,n(eyes[cid]['handle']['eye_height_m'],5)+'m',n(h['target_distance_m'],4)+'m',n(h['straight_arm_bound_m'],4)+'m',diff,e(h['result'])])
        return '<p class="small">紫＝目線、緑＝肩基準点、青＝手先端面中心、橙＝取っ手中心。固定中心は(x,y,z)=(0.225,1.250,-0.65625)m。床上の立点は固定。</p>'+table(['案','目線高','肩→取っ手','肩→指先上限','差','判定'],rows,'table-dense',widths=[6,11,14,15,19,35])
    if kind=='seat':
        rows=[]
        for cid in ['H1','N0','H2']:
            s=items[cid]['seat']
            rows.append([cid,n(eyes[cid]['seat']['eye_height_m'],5)+'m',n(s['seat_top_y_u']/16,4)+'m',n(s['hip_axis_y_u']/16,5)+'m',n(s['sole_y_m'],5)+'m',n(s['seat_contact_error_u']/16,4)+'m'])
        return '<p class="small">紫＝目線、緑＝近位太腿下面の支持目印、橙＝足裏。座面高0.375m、幅0.5m、奥行0.5m。股・膝90°、腕前方30°は寸法比較用。</p>'+table(['案','座位の目線高','座面高','股・膝高','足裏の床からの浮き','支持目印の座面差'],rows,'table-dense',widths=[7,17,14,17,25,20])
    rows=[]
    for cid in ['E3','V3']:
        s=items[cid]['seat']
        rows.append([cid,n(eyes[cid]['seat']['eye_height_m'],5)+'m',n(m(cid,'pelvis_width'),4)+'m',n(s['seat_width_clearance_m'],4)+'m',n(s['torso_back_clearance_m'],4)+'m',n(s['sole_y_m'],5)+'m'])
    return '<p class="small">紫＝目線、緑＝近位太腿下面の支持目印、橙＝足裏。目線高は同じ原本の頭の移動から算出した参考位置。</p>'+table(['案','座位の目線高','骨盤部外幅','座面幅との差（合計）','背面と背板の隙間','足裏の浮き'],rows,'table-dense',widths=[7,17,16,22,22,16])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--draft',action='store_true');args=ap.parse_args()
    build()
    missing=sorted(set(x for x in ASSETS if not (ROOT/x).exists()))
    if missing and not args.draft: raise SystemExit('Missing figures: '+', '.join(missing))
    out='<!doctype html><html lang="ja"><meta charset="utf-8"><title>LifeRP 新01-01 素体と体格差 P01-01-R1</title><style>'+CSS+'</style><body>'+''.join(p['html'] for p in PAGES)+'</body></html>'
    (ROOT/'review.html').write_text(out)
    pg=[]
    for p in PAGES:
        figs=re.findall(r'<img src="([^"]+)"',p['html'])
        pg.append({k:v for k,v in p.items() if k!='html'}|{'figures':figs,'geometry_hashes':{cid:C[cid]['geometry_sha256'] for cid in p['candidate_ids']}})
    (ROOT/'page-map.json').write_text(json.dumps({'edition':'P01-01-R1','pages':pg,'missing_figures':missing},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pages':len(PAGES),'image_placements':len(ASSETS),'unique_images':len(set(ASSETS)),'missing':missing},ensure_ascii=False))
