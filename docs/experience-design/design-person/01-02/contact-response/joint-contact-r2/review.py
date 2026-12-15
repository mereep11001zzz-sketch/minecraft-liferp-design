"""Generate Japanese J2 booklet. The body of each image comes from the three-view renderer."""
from publish import *
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
for k,f in [('jp','meiryo'),('bold','meiryob')]:pm.registerFont(TTFont(k,'C:/Windows/Fonts/'+f+'.ttc',subfontIndex=0))
c=canvas.Canvas('review.pdf',pagesize=(960,660),pageCompression=1)
c.setTitle('LifeRP 01-02｜関節と身体の接点 J2　検証レビュー')
c.setAuthor('LifeRP / 01-02')
ink='#142e43';teal='#007b74';soft='#e6f2ef';gray='#475e70';paper='#f8f9f6';orange='#a94924'
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,660-y-h,w,h,fill=1,stroke=0)
def text(x,y,s,size=14,co=ink,b=False,width=900):
    f='bold' if b else 'jp'
    assert pm.stringWidth(s,f,size)<width,(s,pm.stringWidth(s,f,size),width)
    c.setFont(f,size);c.setFillColor(HexColor(co));c.drawString(x,660-y,s)
def link(x,y,s,path):
    text(x,y,s,12,teal,True)
    w=pm.stringWidth(s,'bold',12);rect(x,y+4,w,1,teal)
    from urllib.parse import urljoin
    c.linkURL(urljoin(URL,path),(x,660-y-6,x+w,660-y+14),relative=0,thickness=0)
def header(no,title,section):
    rect(0,0,960,660,paper);rect(0,0,960,6,teal)
    text(35,36,'LifeRP    /    01–02     +     J2',14,teal,True)
    text(757,36,'検証レビュー    /    %02d'%no,13,gray,True)
    text(34,82,title,27,ink,True)
    text(36,111,section,13,gray)
    rect(35,611,890,1,'#bacacb')
    text(35,636,'B-F2 v17   /   B-M2 v16      •      5932115   →   '+SRCID,10,gray)
    link(709,636,'設計書','design.md');link(783,636,'等速','normal.mp4');link(845,636,'0.5倍速','slow.mp4')
def line(x,y,s,w=318,sz=13):
    row=''
    for ch in s:
        if pm.stringWidth(row+ch,'jp',sz)>w:
            text(x,y,row,sz,gray);y+=21;row=''
        row+=ch
    text(x,y,row,sz,gray);return y+21
def image(k,x,y,w):
    c.drawImage('images/'+k+'.png',x,660-y-w*9/16,width=w,height=w*9/16,mask='auto')
header(1,'関節と身体の接点','2026.12.16　　設計候補　／　正式採用・実装・次フェーズへの移行は保留')
image('catch',35,148,552)
for i,(n,s) in enumerate([('550','動作・接触460件と転倒90件。各試験の指定した数値条件を通過。'),('127 / 900','要求端の前で停止した単軸条件。制限した入力で全件再試験。'),('4','Blockbenchで別名保存し再読込した静止原本。派生2体を含む。')]):
    y=173+106*i;text(623,y,n,23,teal,True);line(624,y+27,s,290)
text(36,500,'採用前に見ること',16,orange,True)
line(36,528,'肩・肘・膝の外角、机に手をつくまでの回内、足の接地順と転倒の勢いを確認する。映像は試験用。歩行・走行・打ち合いの完成動作は決めていない。Minecraftには反映していない。',862)
link(36,586,'女性の接点原本','models/J2-F-std-pads.bbmodel');link(202,586,'男性の接点原本','models/J2-M-std-pads.bbmodel');link(371,586,'軸別計測','axes.csv');link(501,586,'再実行手順','run.md')
c.showPage()
pages=[
('arm','掌の行き先を変えず、肩で逃がす','肘中心を保持する','肩から掌中心への線を軸に、追加回転が小さい順に試す。上腕が頭や胸に入る解は棄却する。','止める条件','胸へ寄せた別経路では女性標準113.75°、厚め106°まで。男性標準は補正で124.75°まで解がある。共通の通常域へ広げない。','側面で肘の折れ、斜めで上腕の付け根。図の経路と胸へ寄せた探索は別条件。','hinges.json'),
('leg','膝の支点を途中で動かさない','0.44u を固定候補に','女性標準の外側切れ込みは中心0.742から0.305u²へ減った。試験端付近で外幅が最大0.22u増す。輪郭の採否は保留。','厚め・短脚を照合','0.72uでは139.25〜139.5°付近に足と太ももの干渉が出た。140°は試験端。複合の急な条件は股54°、膝114°に抑えた。','右脚の外角、足首のひねり、戻り際の太ももと胴の間を追う。','outline.csv'),
('breath','力を抜く順序を分ける','胸郭と腰','呼吸は胴と胸郭へ分け、接点が動くほど上乗せしない。首の横倒しは根元で±2.5°、頭で±10°までを共通の試験端とした。','緊張から脱力へ','肩を基準に、肘0.05秒、手首0.15秒、指0.20秒を遅らせた。標準と振幅0.76を比較。性格への割り当ては決めていない。','肩・肘が先に緩むか。指の時間差が遠目で読めるかは等速で確認する。','motion.py'),
('press','軽い接触と荷重を分ける','掌は止めたまま','軽い接触では足に荷重を残す。荷重試験では掌に最大12%を仮配分し、足側に戻ってから離す。床反力の実測は未実施。','初稿の反りを修正','上体を9°前へ。肘を23°から35°へ曲げる。掌を下へ向けた初期配置を前提とし、中立からそこへ返す経路は未確認。','女性は10秒から軽い接触、12.5秒から荷重。側面で掌・骨盤・足の順を見る。','trials.json'),
('cup','物を上げる前に対向面を確認する','指先の接触面','親指と示指で小物、親指と四指で1.43uと1.55uの角型を試した。接触矩形から静的な力とトルクの釣り合いを検査する。','支持を失った瞬間','保持後、局所1.74秒から指を開く。次の標本で支持が切れ、物が降下。手首中立は親指と前腕が干渉し、−40°の追試で解消。','ここは手の局所試験。台上の既存動画、別形状、動荷重や肩からの到達には拡張しない。','wrist.csv'),
('step','支持足を残して段差を越える','先に重心を移す','片足を上げる前に支持側へ寄せる。足を固定し、足首から股までの長さと膝の前寄せを使って脚の向きを求める。','試した床','平地の前後・横、傾斜6°、段高0.60u、横幅2.85u。底面は同時接地。踵から足先への転がり、靴と荷物は未確認。','着地直後の切り返しは女性37.5秒から。沈み込みと横方向の荷重移動を分けて見る。','motion.py'),
('catch','両掌が間に合う場合と、力が抜ける場合','切替時の差','準備した姿勢と速度を物理側へ複写。初期の箱姿勢・剛体速度差は0。ゲームの姿勢制御器からの引き継ぎは実装していない。','支持と衝突','女性標準は約0.14秒で両掌が着いた。膝をつく、前方、側面、後方の条件では受ける部位と接触順を分けて記録した。','肩、手首の角度制限と接地後の揺れを見る。全身の静止は骨盤終速だけで採用しない。','falls.json'),
('ledge','後方段差で足先を再検査する','新しい三段試験','奥行7u、高さ差2u。無補正では足箱が0.00627〜0.01564u入った。接触余白と法線方向の全身補正後、10体で数値許容内。','残る観察','全転倒で最大1回の全身補正0.199u。補正時の跳ねを要確認。添付の後方1例は未入手のため、同じ場所での解消は未確認。','足先だけを動かす補正は使わない。正面で隠れた区間は横と斜めから縁を追う。','fall.py')]
for no,(k,title,h1,b1,h2,b2,foot,ref) in enumerate(pages,2):
    i=list(labels).index(k);a=movie[i]['seconds'];b=movie[i+26]['seconds']
    header(no,title,'等速     女性 '+stamp(a)+'     男性 '+stamp(b)+'            0.5倍速     女性 '+stamp(2*a)+'     男性 '+stamp(2*b))
    image(k,35,148,548)
    for y,h,body in [(173,h1,b1),(332,h2,b2)]:
        text(610,y,h,16,teal,True);end=line(611,y+28,body,311)
        assert end<=y+157
    rect(35,485,890,76,soft);text(51,510,'観察点',13,teal,True);line(51,539,foot,847)
    link(36,588,'比較画像を開く','images/'+k+'.png');link(208,588,'試験記録・条件を開く',ref)
    c.showPage()
for no in (10,11):
    header(no,'映像索引　'+('関節・手・支持足' if no==10 else '接地・反応・転倒'),'各区間の開始時刻。三方向を同時表示。スローの画面内時計は等速の時刻を示す。項目から図版を開ける。')
    xx=[42,280,468,655,798]
    for x,s in zip(xx,['項目','女性  等速','男性  等速','女性  半速','男性  半速']):text(x,149,s,12,gray,True)
    for j in range(13):
        i=j+13*(no-10);k=list(labels)[i];y=178+32*j
        if j%2==0:rect(35,y-19,888,30,soft)
        link(xx[0],y,f'{i+1:02}   '+labels[k],'images/'+k+'.png')
        a,b=[movie[z]['seconds']for z in [i,i+26]]
        for x,s in zip(xx[1:],[a,b,a*2,b*2]):text(x,y,stamp(s),13)
    c.showPage()
header(12,'判定を引き継ぐ範囲','形状計測・目視・編集原本・実機の結果は分けて扱う。')
for i,(a,b,d) in enumerate([
('単軸','制限後 合格','900方向条件。127件は途中で止め、制限後の往復を再確認した。'),
('動作・接触','計測 合格','10体。240 Hzで460件。手の局所試験、静的な荷重配分を含む。'),
('転倒','計測 合格','1,440 Hzで90件。角度と床を補正し、接触時刻と補正量を保存した。'),
('陰性対照','7種を検出','分離、干渉、床、物、滑り、逆曲げ、支持中の落下。'),
('Blockbench','再読込 合格','5.2.4で4件を別名保存。箱・面UV・テクスチャ画素・頂点を照合。'),
('映像','部分確認','全フレームを復号。代表標本は確認。等速通しの自然さは未判定。'),
('実装・実機','未実施','MOD反映なし。Minecraft、セーブ復帰、けーくんのプレイ採用は未実施。'),
('持ち越し','要確認','胸と脇の接合、手の回内、荷重下の到達、動的な足圧、転倒時の跳ね。')]):
    y=157+i*48
    if i%2==0:rect(35,y-25,890,44,soft)
    text(46,y,a,13,ink,True);text(203,y,b,13,teal if i<5 else orange,True);text(361,y,d,12,width=560)
text(36,554,'添付3点は本文による引き継ぎ。カップ・踏み直し・後方段差は本版の試験条件に限る。',13,gray)
link(36,587,'制限した入力','blocked.csv');link(215,587,'破綻と取消','negative.json');link(385,587,'再読込記録','blockbench.json');link(568,587,'設計の起点','../joint-motion-comparison-v1/direction.md')
c.showPage();c.save()
