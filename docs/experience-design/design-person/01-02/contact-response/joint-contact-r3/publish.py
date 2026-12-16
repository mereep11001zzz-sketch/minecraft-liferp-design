from lab import *
from editor import shots
from pathlib import Path
import os
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
plan=read('timeline.json')
rev=os.getenv('J3_REV','')
version=rev or 'af0da8e / J3 local'
sub='docs/experience-design/design-person/01-02/contact-response/joint-contact-r3/'
def fmt(t):return f'{int(t//60):02d}:{t%60:05.2f}'
def detail(x):
    k=x['k'];d=x.get('details',{})
    if 'loss' in d:return '取消・台上' if k=='cancel' else f"容量 {d['capacity']:.3f} / 支持終了 {d['loss']:.4f} s"
    if 'lift' in d:return f"掌分担 {100*d['load']:.1f}% / 解放 {d['lift']:.2f} s"
    if 'jump' in d:return f"移行差 {d['jump']} / 骨盤終速 {d['endSpeed']:.4f} u/s"
    if 'relative' in d:return '胸郭と肩・指の時間差。相対胸はFのみ'
    if 'touchdown' in d:return '2.03 s 接地 / 2.07 s 引継ぎ開始'
    if 'landing' in d:return '0.56 s 着地 / 0.80 s 反転'
    if 'distance' in d:return f"最小間隔 {d['distance']:.4f} u"
    return 'J2の天板・平面に対する再比較'
def register():
    out=[]
    for f,fun in [('body.json','suite.test'),('falling.json','impact.score'),('matched.json','matched.pair')]:
        for z in read(f):
            model,k,g=z['model'],z['k'],z['side']
            ms=z['metrics'];ev=z['events'];clip=[]
            if f=='matched.json':
                if (model,g) in [('F-std',1),('M-std',-1)]:clip=[dict(start=(0 if g==1 else 11.2)+{'press':0,'balance':4,'step':7.60}[k])]
            else:clip=[p for p in plan if p['m']==model and p['g']==g and k in (p['left'],p['right'])]
            stamp=lambda speed:' / '.join(fmt(x['start']*speed)for x in clip) or '収録なし'
            snap=model.endswith('std') and g==(1 if model[0]=='F' else -1) and k in shots and f=='body.json'
            scope='支持の静的近似' if k in ('press','touch','step','balance','edge','slope','land') else '試験形状限定'
            if f=='falling.json':scope='段差からの復帰は未確認' if k in ('roll','ledge') else '起立は補助付き。自力支持は未確認'
            out.append(dict(版='J3',試験版=version,原記録=f,素体=model,側='右' if g==1 else '左',試験=k,Hz=z.get('hz',240),動画='matched' if f=='matched.json' else 'normal',等速開始=stamp(1),半速開始=stamp(2),形状計測='合格' if not ev else '要修正',隙間u=ms.get('隙間','対象外'),干渉増分u=ms.get('干渉',0),床机u=ms.get('床・台',0),滑りu=ms.get('滑り','項目別'),成立条件=detail(z),失敗理由=' / '.join(e['part'] for e in ev),目視='標本のみ・採否未確認' if clip else '未確認',Blockbench='合格・静止原本' if snap else '未確認',Minecraft操作='未確認',Minecraft観察='未確認',総合='未確認' if not ev else '要修正',範囲=scope,再現=fun+'('+str((model,g,k) if f=='matched.json' else (model,k,g))+')'))
    table('register.csv',out)
def index():
    txt=['# 01-02 J3　比較の時刻と原本','','B-F2 v17 掌修正版、B-M2 v16。出発 2bf125d、試験版 '+version+'。','[等速](normal.mp4) ／ [半速](slow.mp4) ／ [手と腕のみ](hand.mp4) ／ [J2と同じ天板・平地](matched.mp4) ／ [同・半速](matched-slow.mp4)','','|図|比較条件|等速|半速|対象|観察点|','|---|---|---|---|---|---|']
    for p in plan:
        i=p['i'];t=p['start']
        txt.append(f"|[{i:02d} {p['title']}](images/{i:02d}.png)|{p['A']} / {p['B']}|{fmt(t)}|{fmt(t*2)}|{p['m']} {'R' if p['g']>0 else 'L'}|{p['hint']}|")
    txt+=['','## J2と同じ天板・平地','','[机](images/match-press.png) ／ [片足](images/match-balance.png) ／ [一歩](images/match-step.png)。女性右は00:00、00:04、00:07.60。男性左は00:11.20、00:15.20、00:18.80。左のJ2は各区間2.50秒から終了姿勢を表示。J3は時間を縮めていない。','','## 編集可能な姿勢','','各姿勢のローカル時刻。体格ごとの動作編集は [手と腕](lab.py) ／ [支持・反応](body.py) ／ [物理](impact.py) ／ [移行と復帰](controller.py)。','','|時刻|女性右|男性左|','|---|---|---|']
    for k,t in shots.items():txt.append(f'|{t:.3f} s|[{k}](models/J3-F-std-{k}.bbmodel)|[{k}](models/J3-M-std-{k}.bbmodel)|')
    txt+=['','![女性の保持姿勢を再読込](images/J3-F-std-keep.png)','![男性の保持姿勢を再読込](images/J3-M-std-keep.png)']
    Path('index.md').write_text('\n'.join(txt)+'\n',encoding='utf8')
def impact():
    rows=list(csv.DictReader((J2/'impact.csv').open(encoding='utf-8-sig')))
    for x in rows:
        x['版']='J3';x['対象']=x['対象'].replace('[人体・内面・全身動作](phase-01-person.md)','人体・内面・全身動作')
        if x['区分']=='設計' and x['順番']=='01':
            x['根拠']='01-02だけ改訂。掌・肘の元寸法、01-01原本とUVは変更なし。'
            x['原本・試験・資料']='J3の派生12姿勢・接触と支持・物理・比較動画・図版・PDF・進捗'
        else:
            x['原本・試験・資料']='原本・図版・PDF・受入条件は据置。J3の採用値なし。'
    table('impact.csv',rows)
if __name__=='__main__':register();index();impact()
