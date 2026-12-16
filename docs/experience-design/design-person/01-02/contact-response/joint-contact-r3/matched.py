"""J2 vs J3. Same ground, same desk in world space and two fixed cameras. No time remapping."""
from screen import *
def pair(m,g,k):
    old=Rig(m);r=Body(m);a='lateral' if k=='step' else k
    q=motion(old,a,g,timeline(2.50))[0]
    r,t,new,_,_,angles,delta=trial(m,k,g)
    au=Audit(t)
    if k=='press':
        # Bring the J3 palm plane to the J2 height by leg IK only.
        target=q['desk'].c[0,1]+q['desk'].h[1]
        change=target-new['desk'].c[0,1]-new['desk'].h[1]
        delta[:,1]+=change
        new=ground(r,angles,t,au,delta);new['desk']=q['desk'].at(0).batch(len(t))
        au.check('接触','掌/机',np.where((t>=1.3)&(t<=2.16),abs(sat(new[names(g)[2]+'palm'],new['desk'])),0))
    inspect(r,new,au)
    return q,new,au
def cut(m,g,k,start,writer):
    q,new,au=pair(m,g,k)
    assert not au.events,au.events
    views=[]
    for j,data in enumerate([q,new]):
        baseq={n:Box(b.c[::4],b.h,b.R[::4])for n,b in data.items()}
        for yaw in [0,73]:
            views.append(panel(transform(baseq,X(-4)@Y(g*yaw),0)))
    head=Image.new('RGB',(W,H),paper);d=ImageDraw.Draw(head)
    tx(d,(32,18),'LifeRP    /    01–02     J2  →  J3',24,jade,True)
    tx(d,(477,14),{'press':'同じ天板で手をつく','balance':'平地で片足を戻す','step':'平地で一歩移す'}[k],28,ink,True)
    tx(d,(1290,23),m+'   '+sides(g)+'   /   2bf125d',19,ink)
    for j,title in enumerate(['J2   /   保存した試験','J3   /   再検証']):
        x=j*800;d.rectangle((x,72,x+800,139),fill=ink if j==0 else jade)
        tx(d,(x+32,88),title,24,'white',True)
    tx(d,(33,788),'天板の位置と寸法をJ2に合わせ、J3の脚で高さを調整。掌の接触と離れる順序を比べる。' if k=='press' else '同一平面、同じ支持脚。接地と重心を移す順序を比べる。歩幅と時刻は各版の指定を使う。',20,ink)
    tx(d,(33,844),'正面・斜め横を同一縮尺で表示。J2の2.50秒以降は最終姿勢を保持。',18,jade)
    for i in range((len(new['head'].c)-1)//4):
        fb.use();fb.clear(.90,.928,.95,1)
        for j,P in enumerate(views):render(P,i,400*j,400,vec(0,14.5,0),17.6)
        ctx.copy_framebuffer(resolved,fb)
        pic=head.copy();pic.paste(Image.frombytes('RGB',fb.size,resolved.read(components=3)),(0,140))
        d=ImageDraw.Draw(pic)
        for j in range(1,4):d.line((400*j,140,400*j,760),width=4,fill=paper)
        tx(d,(520,91),'終了姿勢' if i>=150 else '等速',20,'white')
        tx(d,(1200,836),f'T  {start+i/60:05.2f}     + {i/60:.2f} s',22,ink,True)
        if i==94 and m=='F-std':pic.save('images/match-'+k+'.png')
        writer.send(pic.tobytes())
    return start+(len(new['head'].c)-1)/240
if __name__=='__main__':
    results=[]
    for m in models:
        for g in [1,-1]:
            for k in ['press','balance','step']:
                _,_,au=pair(m,g,k)
                results.append(dict(model=m,side=g,k=k,events=au.events,metrics=au.peaks))
                if au.events:print(m,g,k,au.events[:2],flush=True)
    dump('matched.json',results)
    if 'all' in sys.argv:
        writer=ff.write_frames('matched.mp4',(W,H),fps=60,macro_block_size=2,codec='libx264',pix_fmt_out='yuv420p',quality=None,output_params=['-crf','18','-preset','veryfast','-movflags','+faststart']);writer.send(None)
        start=0
        for m,g in [('F-std',1),('M-std',-1)]:
            for k in ['press','balance','step']:start=cut(m,g,k,start,writer)
        writer.close()
        subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-itsscale','2','-i','matched.mp4','-c','copy','-movflags','+faststart','matched-slow.mp4'],check=True)
