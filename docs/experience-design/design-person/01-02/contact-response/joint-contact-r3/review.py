"""J3 review booklet. Use J3_REV for immutable source links on GitHub."""
from publish import *
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
for role,name in [('normal','meiryo'),('bold','meiryob')]:pm.registerFont(TTFont(role,'C:/Windows/Fonts/'+name+'.ttc',subfontIndex=0))
W,H=1040,720
c=canvas.Canvas('review.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('LifeRP 01-02｜J3 関節と身体の接点　テーマ別レビュー');c.setAuthor('LifeRP / 01-02')
ink='#142f44';jade='#007365';paper='#f9faf7';gray='#455e70';aqua='#e5f3ee';bronze='#a54d25'
def rect(x,y,w,h,co):
    c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def text(x,y,s,size=14,co=ink,b=False,maxw=None):
    role='bold' if b else 'normal';w=pm.stringWidth(s,role,size)
    assert w<=(maxw or W-x-20),(s,w,maxw)
    c.setFont(role,size);c.setFillColor(HexColor(co));c.drawString(x,H-y,s);return w
def link(x,y,s,f,size=13):
    w=text(x,y,s,size,jade,True);rect(x,y+4,w,.75,jade)
    url='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'+rev+'/'+sub+f if rev else Path(f).resolve().as_uri()
    c.linkURL(url,(x,H-y-8,x+w,H-y+size),relative=0,thickness=0)
def header(no,title,subtitle):
    rect(0,0,W,H,paper);rect(0,0,W,6,jade)
    text(38,38,'LifeRP    /    01–02     J3',15,jade,True)
    text(823,37,'レビュー候補     /     %02d'%no,13,gray,True)
    text(36,88,title,29,ink,True);text(39,119,subtitle,14,gray)
    rect(38,667,963,1,'#b3c8c8')
    text(38,694,'B-F2 v17   /   B-M2 v16       •       2bf125d    →    '+version,10,gray)
    link(749,693,'設計書','design.md');link(842,693,'等速','normal.mp4');link(923,693,'半速','slow.mp4')
def pic(x,y,w,name):
    c.drawImage('images/'+name+'.png',x,H-y-w*9/16,w,w*9/16,mask='auto')
def body(x,y,s,w,sz=14):
    row=''
    for ch in s:
        if pm.stringWidth(row+ch,'normal',sz)>w and ch not in '。、」）':
            text(x,y,row,sz,gray);y+=23;row=''
        row+=ch
    text(x,y,row,sz,gray);return y
header(1,'関節と身体の接点','最初の判断は手と腕。カップを持ったまま驚く場合と、支えを失って落とす場合を比べる。')
pic(38,157,604,'03')
for i,(a,b) in enumerate([('01　手と腕を先に見る','等速の冒頭23.40秒。手元の拡大と全身で、親指、四指、手首、肘の順に見る。'),('02　支持と動きのつながり','机と平地はJ2と同じ天板・床の別映像も用意。胸と転倒は別テーマとして記録。'),('03　判定の境界','01-01は維持。外観の採否、Minecraftの操作・観察、正式採用は未確認。')]):
    y=182+i*116;text(674,y,a,17,jade,True);body(674,y+30,b,310)
rect(38,535,962,70,aqua);text(55,564,'男女10体の試験入力     /     動作360件・転倒90件・同条件の追加60件',17,ink,True)
text(55,589,'条件ごとの計測結果。試験件数には比較用の入力が含まれる。すべての動作の自然さを保証しない。',13,gray)
link(40,640,'手と腕の等速','hand.mp4');link(223,640,'同・半速','hand-slow.mp4');link(373,640,'J2とJ3の等速','matched.mp4');link(570,640,'元映像の照合','reference.md');link(745,640,'再実行手順','run.md')
c.showPage()
pages=[
(1,'掌を保ち、五指の閉じ方を変える','変えたもの','指の根元と掌は固定。四指の長さは保ち、途中の分割位置、閉じ始めと接触順を変えた。親指は側面から対向する。','女性右の接触順','中指1.542秒、示指1.571秒、親指1.592秒、環指1.621秒、小指1.667秒。全指をそろえてから上げる。','左はJ2の指形状・同時閉じを同じ腕へ載せた対照。元の添付映像とカメラが一致する保証はない。','models/J3-F-std-close.bbmodel'),
(2,'驚いても、手の中の位置と向きを保つ','同じ刺激','局所2.45秒で頭と肩が反応。右欄の掌は約5.21°回る。位置だけを物に固定すると、指が壁から外れる。','検査した範囲','保持中の掌基準位置と回転を照合。閉じた姿勢の静的支持を検査した。物体の独立した摩擦運動は未検証。','親指を橙、四指を青緑で表示。1.43u角の試験体とこの腕の経路に限る。','models/J3-F-std-keep.bbmodel'),
(3,'手を開いたときだけ落ちる','解除の条件','親指と四指のうち2本以上の対向支持が失われた標本で拘束を解く。刺激時刻だけを落下の条件に使わない。','同じ区間の実測','2.9625秒で支持喪失、2.9667秒で初下降、3.0833秒に着地。指令を前後に動かした12条件でも下降時刻が変化した。','本編12.66秒付近。閉じる途中で取り消す試験は14.55秒から。台を離れないことを確認する。','trigger.csv'),
(5,'掌を机に残し、先に足へ戻す','回内の経路','腕を下ろした姿勢から肘をいったんたたみ、回内を分配。腕の短い試験体で天板に触れたため、骨盤を引く経路に修正。','刺激後の違い','1.55秒で刺激。軽い接触は1.67秒に離す。荷重側は掌分担10.5%を2.09秒までに戻し、2.16秒から離す。','足圧中心は試験用の静的な近似。腕の動きの自然さや実際の床反力は別に確認する。','models/J3-F-std-press.bbmodel'),
(6,'足が着いてから荷重を渡す','平地の基準','同じ脚を上げた状態から、軸足で戻る側と踏み直す側を比較した。橙が重心投影、緑が足の支持幅。','接触の順序','2.03秒で新しい足が着き、2.07秒から支持を移す。傾斜4°と段差0.61uは別入力で再計測した。','旧添付の見え方を参照。J2の平面での直接比較は別映像の4.00秒と7.60秒から。','matched.mp4'),
(8,'着地後に骨盤の速度をつなぐ','見直した点','空中から接地、沈み込み、切り返しへ速度を引き継ぐ。足箱の接触時に骨盤を急停止させない。','接地前後の上下速度','J2は −4.650 → −0.182u/s、J3は −4.373 → −4.394u/s。240 Hzで計測し、480 Hzでも動作の途中を検査した。','平地着地の骨盤についての計測。足先の独立回転や実際の弾性を保証しない。','continuity.csv'),
(9,'呼吸と胸郭に対する小さな遅れ','胸郭の位置で比較','左は固定、右は上下加速度から減衰を伴う相対回転を求めた。胸郭に座標を合わせ、同じ角の高さを表示する。','力が抜ける順序','肩2.04秒、肘2.085秒、手首2.20秒、指2.27秒。振幅0.73と1.00で比較した。','添付の着地・着座を参考にした立位試験。着座時の同条件比較は未確認。','body.py'),
(12,'接触した面から反応を伝える','距離だけを変える','腕の入力をそろえ、一方は面を0.65u遠ざける。届いた場合だけ、手首から肘、肩、胴へ反射を伝える。','記録の読み方','右は接触約1.16秒、左は非接触。相手を模した面は固定。相手の全身運動や打ち合いの完成動作は対象外。','支持中の滑り、物との交差、親子の分離を別項目にした。外から見える角は画像でも判断する。','body.json'),
(13,'受け止める手と、膝からの崩れ','切り替える前の1秒','姿勢制御の末尾3標本から並進・回転・関節速度を求めて渡す。物理の入力状態への転記差は0。','回復の経路','停止後は手を先に動かし、股と膝を折り直す。掌支持の一時制限を解き、腕を下ろす。補助制御付きの起立例。','支持が間に合わない前後転倒は59.60秒から。自力で立てることの証明には使わない。','controller.py'),
(15,'転倒後は別の制御で立ち上がる','J2との違い','左は初期姿勢を1秒保持して物理を開始。右は動作中から物理に渡し、静止後は復帰を制御する。','残る速度差','復帰最初の移動は最大0.000106u。箱の中心速度差は最大0.1412u/s。補正や姿勢の硬さは等速で判断を残す。','左の再生終了は局所4秒。右の立ち上がりは逆再生を使っていない。','falling.json'),
(16,'段差の縁と足先を再計測する','今回の後方10体','無補正で足箱が0.00628〜0.01482u入った。全身に法線補正を加えた後は計測許容内。','別に残す条件','添付6本に元の後方段差は含まれず、同一場面への修正は未確認。三段での停止までを試し、段差からの起立は含めない。','転倒全体の1回の補正は最大0.186u、角度2.761°。視覚的な跳ねと外角は採否を保留。','impact.py')]
for no,(i,title,h1,b1,h2,b2,note,f) in enumerate(pages,2):
    x=plan[i-1];t=x['start']
    header(no,title,f"比較 {i:02d}      {x['m']}   {'右' if x['g']==1 else '左'}      /      等速 {fmt(t)}      半速 {fmt(t*2)}      /      本文の秒数は各区間の開始から")
    pic(38,162,604,'%02d'%i)
    for y,h,bodytext in [(178,h1,b1),(360,h2,b2)]:
        text(669,y,h,17,jade,True)
        end=body(670,y+32,bodytext,317);assert end<y+163,(i,end)
    rect(38,538,963,73,aqua);text(55,565,'確認範囲',13,jade,True);body(55,591,note,920,13)
    link(38,643,'比較画像','images/%02d.png'%i);link(205,643,'関連する原本・記録',f)
    c.showPage()
header(13,'判定表　｜　数値と見た目を分けて引き継ぐ','採用前。時間は本編の等速開始。今回の変更は01-02の派生試験に限る。')
cols=[40,252,549,680,884]
for x,s in zip(cols,['既決事項','反映箇所','時刻','今回の判定','更新フェーズ']):text(x,165,s,13,jade,True)
rows=[('掌と対向','指別閉じ・全腕・保持','00:00.00','接触計測 合格'),('支持後の落下','保持と解除・取消','00:09.70','時間順 合格'),('掌から足へ','机の回内・荷重','00:19.40','分担試験 合格'),('片足・一歩','着地と移し替え','00:23.40','幾何 合格'),('胸と脱力','相対回転・遅れ','00:34.20','着座 未確認'),('接触から反射','空振り・接触','00:45.00','分岐 合格'),('転倒と復帰','移行・補助起立','00:48.60','自力復帰 未確認'),('足先の貫通','新規の三段・後方','01:13.60','原試作 未確認')]
for i,row in enumerate(rows):
    y=202+i*44
    if i%2==0:rect(37,y-23,964,41,aqua)
    for j,(x,s) in enumerate(zip(cols,(*row,'01-02'))):text(x+5,y,s,13,bronze if '未確認' in s else ink)
text(39,568,'Blockbench 5.2.4 で静止原本12点を再読込。映像は全フレームを復号し、代表時刻を目視した。',14,gray)
text(39,599,'等速通しの自然さ、Minecraftの操作側と観察側、けーくんのプレイ採用は未確認。',14,gray)
link(38,640,'再読込記録','blockbench.json');link(218,640,'同条件比較','matched.mp4');link(388,640,'同条件・半速','matched-slow.mp4')
c.showPage();c.save()
