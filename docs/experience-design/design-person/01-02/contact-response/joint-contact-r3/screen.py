"""Compare on a fixed orthographic bench, all frames in 3D. No post-stabilisation."""
from body import *
from impact import simulation,impacts
import film as base
from film import ctx,buf,vao,gl,ff,points,uv,normals,light,Image,ImageDraw,font,tx
from functools import lru_cache
import subprocess
W,H=1600,900
fb=ctx.simple_framebuffer((W,620),components=4,samples=4)
resolved=ctx.simple_framebuffer(fb.size)
ink='#172e44';jade='#007465';sand='#a7512b';paper='#f6f7f3'
scenes=[
 ('cup','五指とカップ','oldgrip','close','J2の指形状・同時閉じ','指ごとに閉じる','腕の軌道とカップをそろえ、親指の付け根と四指の閉じ始めを比べる。',1.58),
 ('cup','驚いても持ち続ける','normal','keep','通常の挙上','刺激後も保持','2.45 秒で刺激。頭と手首が動いても、親指と物の相対位置が変わらないか。',2.625),
 ('cup','保持と落下の分岐','keep','release','握りを維持','支持を失う','同じ刺激。支持を失った後だけカップが下がる。手の中をすり抜けないか。',3.067),
 ('cup','途中でやめる','close','cancel','接触して持ち上げる','閉じる途中で取消','支持条件の揃わない側は、台の上に物を残す。',2.26),
 ('desk','回内と机の支え','touch','press','触れるだけ','体重を預ける','1.55 秒で刺激。右欄は足への荷重移動を終えてから、掌を離す。',1.98),
 ('feet','片足支持から立て直す','balance','step','軸足だけで戻す','一歩ついて移す','同じ足を上げた状態から、足が着く順序と重心の投影を追う。',2.64),
 ('feet','床が変わるとき','slope','edge','傾斜 4°','横段差 0.61 u','平地とは別試験。足箱が縁を越えるまで軸足を固定する。',1.68),
 ('feet','着地と切り返し','oldland','land','J2　着地の試験','J3　骨盤の速度を接続','同一素体・平面。着地後の沈みと切り返し。J2 は 2.50 秒で停止する。',.79),
 ('chest','胸郭と胸の相対運動','fixed','breath','胸郭に固定','加速度に遅れて追従','胸郭座標で拡大。線は基準位置。回転を誇張しない。',1.38),
 ('arm','力みと脱力','oldlife','breath','J2　肩と腕','J3　腰から指先まで','力が抜ける順と速さ。J2 は 2.50 秒で停止する。',2.57),
 ('arm','振幅を変えても残す順序','quiet','breath','控えめ 0.73','標準 1.00','姿勢を保ち、肩、肘、手首、指の順で下ろす。',2.53),
 ('arm','接触から反射へ','miss','hit','面まで 0.65 u 残す','面に接触','手首、肘、肩、胴へ伝わるか。面が遠い場合に反射しないか。',1.41),
 ('fall','掌で受ける・膝をつく','catch','kneel','両掌で受ける','下腿から接地','同じ床で支えの違いを観察。停止を待つ時間は条件ごとに異なる。',1.4),
 ('fall','前後の転倒と再起立','front','back','前方へ崩れる','後方へ崩れる','動作開始から 1 秒で物理側へ渡し、停止後は脚を折り直して回復へ。',1.52),
 ('fall','側方に崩れた後の復帰','oldside','side','J2　物理開始から再生','J3　制御から接続','左は 1 秒まで開始姿勢、4 秒以降は停止。右は能動的に起き上がる試験。',5.37),
 ('stairs','段差の縁と足先','ledge','roll','後方へ倒れる','横へ転がる','同じ素体、別方向の三段。段差は静止まで。足先だけを動かす補正は使わない。',1.51)]
def duration(k):
    if k=='oldgrip':return 4.85
    if k.startswith('old'):return 4 if k=='oldside' else 2.5
    if k in actions:return 4.85 if actions[k]==cup else 4 if actions[k]==desk else 3.6
    return 1+(7 if k in ('catch','roll') else 3)+(0 if k in ('roll','ledge') else 3)
def plan():
    start=0;rows=[]
    for i,(mode,title,left,right,A,B,hint,at) in enumerate(scenes,1):
        m,g=('M-std',-1) if i in (4,7,8,11,15) else ('F-std',1)
        D=max(duration(left),duration(right))
        rows.append(dict(i=i,mode=mode,title=title,left=left,right=right,A=A,B=B,hint=hint,at=at,m=m,g=g,start=round(start,4),D=D))
        start+=D
    return rows
def color(n):
    if n.startswith('cup'):return (88,166,141) if n!='cup4' else (58,127,116)
    if n.startswith(('pad','desk','post')):return (195,158,113)
    if n.startswith('line'):return (185,201,206)
    if n=='com':return (212,99,49)
    if n=='head':return (164,182,194)
    if n=='floor':return (213,223,225)
    return base.color(n)
def prep(m,k,g):
    if k=='oldgrip':
        r=Rig(m);t=timeline(4.85);q,au,d,*_=cup(r,'common',g,t)
        assert not inspect(r,q,au)
    elif k in ['oldland','oldlife']:
        r=Rig(m);q,au,d=motion(r,'land' if k=='oldland' else 'breath',g,timeline(2.5))
    elif k=='oldside':
        from fall import fall
        r=Rig(m);q,d,_=fall(r,'side',g,3)
        q={n:Box(np.concatenate([np.broadcast_to(b.c[0],(1440,3)),b.c]),b.h,np.concatenate([np.broadcast_to(b.R[0],(1440,3,3)),b.R]))for n,b in q.items()}
    elif k in actions:r,t,q,au,d,*_=trial(m,k,g)
    else:r,q,d,_=simulation(m,k,g)
    stride=4 if k in actions or k in ('oldland','oldlife','oldgrip') else 24
    q={n:Box(b.c[::stride].copy(),b.h,b.R[::stride].copy())for n,b in q.items()}
    N=len(q['head'].c)
    if 'object' in q:
        b=q.pop('object')
        for j,(x,y,z,dx,dy,dz) in enumerate([(-.68,0,0,.035,1.12,.715),(.68,0,0,.035,1.12,.715),(0,0,-.68,.645,1.12,.035),(0,0,.68,.645,1.12,.035),(0,-1.08,0,.645,.04,.645)]):
            q['cup'+str(j)]=Box(b.c+mv(b.R,vec(x,y,z)),vec(dx,dy,dz),b.R)
    if 'desk' in q or 'cup0' in q:
        b=q['desk' if 'desk' in q else 'pad'];height=b.c[0,1]-b.h[1]
        for i,(x,z) in enumerate([(-2.85,-1.54),(2.85,-1.54),(2.85,1.54),(-2.85,1.54)] if 'desk' in q else [(0,0)]):
            q['post'+str(i)]=Box(vec(b.c[0,0]+x,height/2,b.c[0,2]+z),vec(.108,height/2,.108),I).batch(N)
    if k in ('step','edge','balance','land','slope','oldland'):
        c=r.com(q);q['com']=Box(vec(c[:,0],.14+np.tan(np.deg2rad(4 if k=='slope' else 0))*(-c[:,2]),c[:,2]),vec(.165,.115,.165),I).batch(N)
    return q,d
def transform(q,R,origin):
    return {n:Box(mv(R,b.c-origin),b.h,R@b.R) for n,b in q.items()}
def cam(q,mode,g,near):
    if mode in ('fall','stairs'):
        return transform(q,X(-12)@Y(48*g) if near else Y(90*g),0)
    if near and mode=='chest':
        b=q['chest'];return transform({n:x for n,x in q.items() if n in ['chest','breast_R','breast_L','abdomen']},Y(90*g)@inv(b.R),b.c)
    if near and mode=='feet':return transform(q,X(-5)@Y(g*28),vec(0,4,0))
    if near:
        b=q[names(g)[2]+'palm']
        if mode=='cup':
            # Stable view in the hand frame, looking down onto the contact faces.
            return transform({n:x for n,x in q.items() if n.startswith(('hand_'+sides(g),'arm_'+sides(g),'cup','pad','post'))},X(-40)@Y(127*g)@inv(b.R[102]),b.c[102]+vec(0,.54,0))
        return transform(q,X(-17)@Y(52*g),b.c)
    return transform(q,X(-5)@Y(g*(19 if mode=='feet' else 72)),0)
def panel(q):
    names=list(q)
    return (np.stack([b.c for b in q.values()],1),np.stack([b.R for b in q.values()],1),V([b.h for b in q.values()]),V([color(n) for n in names])/255)
def render(data,i,x,w,focus,scale):
    c,R,h,pal=data;i=min(i,len(c)-1)
    vs=(points*h[:,None,:])@R[i].transpose(0,2,1)+c[i,:,None,:]
    shade=.84+.22*((normals@R[i].transpose(0,2,1))@light)
    values=np.empty((len(h),36,8),np.float32)
    values[:,:,3:6]=np.repeat(shade,6,axis=1)[:,:,None]*pal[:,None,:]
    values[:,:,6:]=uv
    ctx.viewport=(x,0,w,620)
    values[:,:,:3]=(vs-focus)*vec(2*scale/w,-scale/310,.006)
    buf.write(values);vao.render(vertices=len(h)*36)
def state(k,t,d):
    if k in ('oldgrip','close','normal','keep','release','cancel'):
        if k=='cancel' and t>1.5:return '取消　台の上に残す'
        if t<1.22:return '接近・対向'
        if t<1.70:return '接触した指  %d / 5'%sum(1 for s in d['first'] if s!=None and s<=t)
        if d['land'] and t>=d['loss']:return '落下中' if t<d['land'] else '受け台に着く'
        if k in ('keep','release') and 2.45<=t<2.91:return '刺激・支持あり'
        if t<3.42:return '挙上・保持' if t<2.91 else '台へ戻す'
        return '開く・離脱'
    if k in impacts or k=='oldside':
        if t<1:return '初期姿勢' if k=='oldside' else '姿勢制御'
        if t>=duration(k):return '終了姿勢'
        if t>=(8 if k=='catch' else 4):return '復帰制御'
        return '物理制御'
    if k in ('press','touch'):
        if t<1.3:return '回内・接近'
        if t>=d['lift']:return '掌を離す'
        if t>=1.55 and t<d['free']:return '足へ荷重を返す'
        return '掌と足で支える' if k=='press' and t<d['free'] else '足で支持'
    if k in ('step','balance','slope','edge'):
        return '支持脚へ' if t<.63 else '片足支持' if t<2.03 else '接地' if t<2.07 else '両足支持'
    if k in ('hit','miss'):return '接近' if t<1.16 else '接触なし' if k=='miss' else '手首から反射'
    return '終了姿勢' if t>=duration(k) else '観察中'
def scene(item):
    m,g,mode=item['m'],item['g'],item['mode']
    keys=[item['left'],item['right']]
    raw=[prep(m,k,g) for k in keys]
    moving=mode in ('fall','stairs');panels=[]
    for j,(q,d) in enumerate(raw):
        for near in (False,True):
            data=panel(cam(q,mode,g,near));x=800*j
            if near and mode=='cup' and item['i'] in (2,4):
                b=q[names(g)[2]+'palm'];data=panel(transform({n:x for n,x in q.items() if n.startswith(('hand_'+sides(g),'arm_'+sides(g),'cup','pad','post'))},X(-46)@Y(-32*g)@inv(b.R[102]),b.c[102]+vec(0,.54,0)))
            if moving:
                if near:continue
                if item['i'] in (15,16):data=panel(transform(q,X(-9)@Y(27*g),0))
                # Lock the viewpoint over the complete trajectory for both subjects.
                focus=vec(0,11,0);scale=14
            else:
                scale=17.3;focus=vec(-g*1.3 if mode!='feet' else 0,14.4,0)
                if near:
                    scale={'chest':64, 'feet':30,'cup':53,'desk':37,'arm':32}[mode]
                    focus=vec(0,0,0) if mode!='cup' else vec(g*(-1.24 if item['i'] in (1,3) else .4),0,0)
            if near and mode=='chest':focus=vec(-.7,0,0)
            panels.append([data,x+(400 if near else 0),800 if moving else 400,focus,scale])
    if moving:
        allpts=[]
        for j,P in enumerate(panels):
            keys3=list(raw[j][0]);c,R,h,pal=P[0]
            use=[i for i,n in enumerate(keys3) if not n.startswith(('step','floor'))]
            rad=mv(abs(R[:,use]),h[use]);allpts.extend([(c[:,use]+s*rad).reshape(-1,3)for s in [1,-1]])
        points3=np.vstack(allpts);lo=points3.min(0);hi=points3.max(0)
        for P in panels:P[3]=(lo+hi)/2;P[4]=min(746/(hi[0]-lo[0]),565/(hi[1]-lo[1]))
    page=Image.new('RGB',(W,H),paper);d=ImageDraw.Draw(page)
    tx(d,(36,19),'LifeRP   /   01–02     J3',23,jade,True)
    tx(d,(397,12),f"{item['i']:02d}    {item['title']}",31,ink,True)
    tx(d,(1250,20),m+'    '+sides(g)+'      /      2bf125d',21,ink)
    for j in (0,1):
        x=j*800;co=ink if j==0 else jade
        d.rectangle((x,72,x+799,139),fill=co)
        tx(d,(x+24,87),item['B' if j else 'A'],24,'white',True)
    tx(d,(32,789),item['hint'],22,ink,True)
    tx(d,(32,851),'LIFERP    /    MOTION STUDY       •       同一縮尺      /      '+('全身' if moving else '全身と接点')+'      /      60 fps 基準',17,'#526a78')
    def frame(i):
        fb.use();fb.clear(.9,.928,.95,1)
        for data,x,w,origin,scale in panels:render(data,i,x,w,origin,scale)
        ctx.copy_framebuffer(resolved,fb)
        pic=Image.frombytes('RGB',fb.size,resolved.read(components=3))
        pg=page.copy();pg.paste(pic,(0,140));d=ImageDraw.Draw(pg)
        if mode=='chest':
            for j in range(2):
                c,M,h,palette=panels[2*j+1][0]
                b=list(n for n in raw[j][0] if n in ('chest','abdomen','breast_R','breast_L')).index('breast_R')
                def corner(R,ctr):
                    pts=(signs*h[b])@R.T+ctr
                    return pts[pts[:,0].argmin()]
                pos=corner(M[i,b],c[i,b]);ref=corner(panels[1][0][1][0,b],panels[1][0][0][0,b])
                xx=round(600+800*j+64*(pos[0]+.7));yy=round(450-64*pos[1])
                y0=round(450-64*ref[1]);d.line((410+800*j,y0,xx,y0),fill=ink,width=2)
                d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=jade)
                tx(d,(435+800*j,687),f"胸郭基準    ΔY  {pos[1]-ref[1]:+.3f} u",18,ink,True)
        if mode=='feet':
            for j,(q,_) in enumerate(raw):
                idx=min(i,len(q['com'].c)-1)
                a0=j*800+600;y0=696
                d.rectangle((a0-186,y0-28,a0+186,y0+50),fill=paper)
                for s in 'RL':
                    b=q['leg_'+s+'_foot'];x=b.c[idx,0]
                    projected=np.min(b.vertices()[idx]@q['floor'].R[idx,:,1])
                    if abs(projected)<.01 or (keys[j]=='edge' and abs(projected-.61)<.01):
                        d.line((a0+26*(x-b.h[0]),y0,a0+26*(x+b.h[0]),y0),fill=jade,width=8)
                xc=a0+26*q['com'].c[idx,0]
                d.polygon([(xc-8,y0-18),(xc+8,y0-18),(xc,y0-4)],fill=sand)
                tx(d,(a0-105,y0+13),'足の支持幅 ／ 重心の投影',16,ink)
        if not moving:
            for x in (400,1200):d.line((x,140,x,760),fill=paper,width=2)
        d.line((800,72,800,760),fill=paper,width=5)
        for j,k in enumerate(keys):tx(d,(j*800+528,92),state(k,i/60,raw[j][1]),19,'#ddf2ee',True)
        d.rectangle((0,760,round(i*W/(item['D']*60)),765),fill=jade)
        tx(d,(1170,838),'T %06.2f s     +%05.2f'%(item['start']+i/60,i/60),24,jade,True)
        return pg
    return frame
if __name__=='__main__':
    video='all' in sys.argv
    if video:
        dump('timeline.json',plan())
        writer=ff.write_frames('normal.mp4',(W,H),fps=60,macro_block_size=2,codec='libx264',pix_fmt_out='yuv420p',quality=None,output_params=['-crf','18','-preset','veryfast','-movflags','+faststart']);writer.send(None)
    for it in plan():
        if not video and str(it['i']) not in sys.argv:continue
        frame=scene(it);print(it['i'],it['title'],flush=True)
        frame(round(it['at']*60)).save('images/%02d.png'%it['i'])
        if video:
            for i in range(round(it['D']*60)):writer.send(frame(i).tobytes())
    if video:
        writer.close()
        subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-itsscale','2','-i','normal.mp4','-c','copy','-movflags','+faststart','slow.mp4'],check=True)
