from film import plan,guide
from motion import *
SRCID='beace40adb3c0f0c6935bf65c9d2541a9e2b7f63'
URL='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'+SRCID+'/docs/experience-design/design-person/01-02/contact-response/joint-contact-r2/'
def read(f):return json.loads(Path(f).read_text(encoding='utf8'))
def stamp(x):return f'{int(x//60):02}:{x%60:04.1f}'
movie=plan()
def duration(k):return 7 if k in ['roll','catch'] else 3 if k in list(labels)[19:] else 2.5
def rows():
    out=[]
    for d in read('trials.json')+read('falls.json'):
        k=d['case'];m=d['model'];g=d['side'];f=d.get('fast',False)
        shot=next(x for x in movie if x['m'][0]==m[0] and x['k']==k)
        same=(shot['m'],shot['g'],shot['fast'])==(m,g,f)
        t=shot['seconds'];D=d['duration'];mt=d['metrics']
        cmd=f"physics(('{m}','{k}',{g}))" if d['rate']==1440 else f"job(('{m}','{k}',{g},{f}))"
        miss='／'.join(x['part']for x in d['events'])
        memo='反り修正済み。中立からの掌の返しが未確認' if k=='press' else '小型接触面と指の間隔は側面を見る' if k in ('hit','miss') else '前腕はwrist.csv、肩からの到達は未確認' if k in sizes else '補正量と停止過程を要目視' if d['rate']==1440 else '全区間の自然さを要目視'
        out.append({'版':'J2','試験固定版':SRCID,'モデル':m,'側':'右' if g==1 else '左','case':k,'項目':labels[k],'条件':'急' if f else '通常','秒':D,'Hz':d['rate'],'形状計測':'要修正' if miss else '合格','隙間u':mt.get('隙間',0),'干渉増分u':mt.get('干渉',0),'床台u':mt.get('床・台','対象外'),'物u':mt.get('物','対象外'),'固定ずれu':mt.get('滑り','計測外'),'外角':'outline.csv / 目視未確認' if k in ('arm','leg') else '未確認','等速開始':stamp(t) if same else '収録なし','スロー開始':stamp(2*t) if same else '収録なし','動画目視':'未確認','Blockbench再読込':'合格（静止原本）' if m.endswith('std') else '未確認','Minecraft':'未確認','総合': '要修正' if miss else '未確認','理由・成立範囲':miss or memo,'観察':guide[k],'再現（run.md）':cmd})
    return out
def publish():
    table('register.csv',rows())
    s=['# J2　動画と図版の索引','','[等速](normal.mp4) 2分33秒 ／ [0.5倍速](slow.mp4) 5分06秒。時刻は各区間の開始。画面内の T は等速換算。正面で左右と支持幅、横で接触・沈み、斜めで隙間・外角・別部位への干渉を見る。女性標準は右、男性標準は左を主に使用し、左右対称の物理試験は共通。体格派生は数値と別図で比較する。','','原本・計測 '+SRCID+' ／ B-F2 v17 掌修正、B-M2 v16。','','|区間・図|女性 等速 / 半速|男性 等速 / 半速|見どころ|','|---|---|---|---|']
    for i,(k,j) in enumerate(labels.items()):
        a,b=[movie[x]['seconds'] for x in (i,i+26)]
        s.append(f'|[{i+1:02} {j}](images/{k}.png)|{stamp(a)} / {stamp(2*a)}|{stamp(b)} / {stamp(2*b)}|{guide[k]}|')
    s+=['','![10体の股・膝・足首](images/matrix-leg.png)','![10体の肩・肘・手首](images/matrix-arm.png)']
    Path('index.md').write_text('\n'.join(s)+'\n',encoding='utf8')
if __name__=='__main__':publish()
