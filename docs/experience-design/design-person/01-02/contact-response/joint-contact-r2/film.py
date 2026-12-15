from motion import *
from fall import fall
import moderngl as gl, imageio_ffmpeg as ff
import subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1440,810
ctx=gl.create_standalone_context()
fb=ctx.simple_framebuffer((W,560),components=4,samples=4);resolved=ctx.simple_framebuffer(fb.size)
fb.use();ctx.enable(gl.DEPTH_TEST)
prog=ctx.program(vertex_shader="""#version 330
in vec3 pos;in vec3 color;in vec2 uv;
out vec3 col;out vec2 coord;
void main(){gl_Position=vec4(pos,1);col=color;coord=uv;}""",
fragment_shader="""#version 330
in vec3 col;in vec2 coord;
out vec4 frag;
void main(){vec2 f=min(coord,1.-coord)/max(fwidth(coord),vec2(.00001));float edge=smoothstep(.02,.94,min(f.x,f.y));frag=vec4(col*(.68+.32*edge),1);}""")
buf=ctx.buffer(reserve=1024*1024)
vao=ctx.vertex_array(prog,[(buf,'3f 3f 2f','pos','color','uv')])
face=V([[0,1,3,2],[4,5,7,6],[0,1,5,4],[2,3,7,6],[0,2,6,4],[1,3,7,5]])
ix=V([0,1,2,0,2,3])
points=signs[face[:,ix]].reshape(-1,3)
uv=np.tile(V([[0,0],[1,0],[1,1],[0,1]])[ix],(6,1))
normals=np.repeat(I,2,axis=0)*np.tile([[-1],[1]],(3,1))
light=vec(.34,.8,-.48)
ink='#132d43';teal='#00786f';paper='#f7f8f4'
@lru_cache(None)
def font(sz,b=False):return ImageFont.truetype('C:/Windows/Fonts/meiryo'+('b' if b else '')+'.ttc',sz)
def tx(d,xy,text,size=21,c=ink,b=False):d.text(xy,text,font=font(size,b),fill=c)
def color(n):
    if n=='object':return (244,157,47)
    if n.startswith(('step','desk','pad')):return (141,170,175)
    if n=='floor':return (195,210,213)
    if 'thumb' in n:return (207,109,68)
    if any(j in n for j in ('index','middle','ring','little','palm')):return (41,163,164)
    if 'foot' in n:return (26,123,136)
    if n in ['head','neck']:return (221,181,147)
    if 'leg' in n or n=='pelvis':return (70,100,134) if 'shin' not in n else (86,119,152)
    if 'arm' in n:return (75,144,167) if 'lower' in n else (83,126,149)
    return (100,144,167) if n!='abdomen' else (123,166,180)
angles=[(0,0),(90,0),(42,16)]
def cameras(k,g):
    views=[(a*g,b) for a,b in angles]
    if k in sizes:views=[(0,0),(90*g,0),(135*g,42)]
    return [X(-b)@Y(a) for a,b in views]
def setup(m,k,g,fast,idx,seconds):
    r=Rig(m);D=7 if k in ('catch','roll') else 3 if k in list(labels)[19:] else 2.5
    if D==2.5:q,au,d=motion(r,k,g,np.arange(601)/240,fast);rate=240
    else:q,d,_=fall(r,k,g,D);rate=1440
    cameras3=cameras(k,g);names=list(q);parts=[q[n] for n in names]
    c=np.stack([b.c[::rate//60] for b in parts],axis=1)
    R=np.stack([b.R[::rate//60] for b in parts],axis=1)
    h=V([b.h for b in parts]);pal=V([color(n) for n in names])/255
    use=[i for i,n in enumerate(names) if not n.startswith(('floor','step','pad','desk'))]
    limits=[]
    for M in cameras3:
        mid=c[:,use]@M.T;radius=mv(abs(M@R[:,use]),h[use])
        lo=(mid-radius).min((0,1));hi=(mid+radius).max((0,1))
        limits.append(((lo+hi)/2,min(424/(hi[0]-lo[0]),491/(hi[1]-lo[1]))))
    scale=min(z for p,z in limits)
    if k not in sizes and D==2.5:scale=min(scale,15.7)
    page=Image.new('RGB',(W,H),paper);draw=ImageDraw.Draw(page)
    draw.rectangle((0,0,W,88),fill=ink)
    tx(draw,(32,21),'LifeRP    /    01–02     J2',26,'#8ee3d6',True)
    tx(draw,(437,16),f'{idx:02d}    {labels[k]}',32,'white',True)
    tx(draw,(1095,25),m+'    '+('R' if g==1 else 'L')+'    /    '+('深・急' if fast and k in ('arm','leg','spine','breath') else '試験'),21,'#f1f6fa')
    for j,cap in enumerate(['正面   FRONT','側面   SIDE','斜め   3/4']):
        tx(draw,(27+480*j,100),cap,19,teal,True)
    hint=guide[k]
    tx(draw,(32,710),hint,23,ink,True)
    tx(draw,(32,759),'B-F2 v17  /  B-M2 v16      •      5932115     /     CONTACT STUDY      •      設計試験',17,'#486376')
    if k in sizes:tx(draw,(859,758),'掌と指の局所試験',17,teal)
    elif k in ('arm','leg','spine'):tx(draw,(850,758),'床を外した試験',17,teal)
    def frame(i):
        fb.use();fb.clear(.904,.928,.93,1)
        vs=(points*h[:,None,:])@R[i].transpose(0,2,1)+c[i,:,None,:]
        shade=(.81+.24*((normals@R[i].transpose(0,2,1))@light))
        values=np.empty((len(names),36,8),np.float32)
        values[:,:,3:6]=np.repeat(shade,6,axis=1)[:,:,None]*pal[:,None,:]
        values[:,:,6:]=uv
        for j,M in enumerate(cameras3):
            ctx.viewport=(480*j,0,480,560)
            values[:,:,:3]=(vs@M.T-limits[j][0])*vec(scale/240,-scale/280,.007)
            buf.write(values);vao.render(vertices=len(names)*36)
        ctx.copy_framebuffer(resolved,fb)
        pic=Image.frombytes('RGB',fb.size,resolved.read(components=3))
        pg=page.copy();pg.paste(pic,(0,135));d=ImageDraw.Draw(pg)
        for j in [480,960]:d.line((j,135,j,695),fill=paper,width=4)
        d.rectangle((0,692,round(i*W/(D*60)),696),fill='#078a81')
        tx(d,(1105,713),f'T  {seconds+i/60:06.2f} s    +{i/60:04.2f}',22,teal,True)
        return pg
    return frame,D
guide=dict(zip(labels,[
'肩を開く量と、戻り際の肘・掌の向きを見る','胸郭のひねりと首の傾きを分けて見る','膝の外角と、足先が太ももに近づく経路を見る',
'肩と肘が先にゆるみ、手首と指が遅れるか','掌の下端が台に触れて戻る。荷重は足に残す','掌を止めたまま骨盤を動かす。足へ戻してから離す',
'親指と人差し指の対向面。残りの指と台の距離','角型 1.43u。閉じる、上げる、保持する、支持を切る','角型 1.55u。先端の接触面積と解放後の落下',
'片足を上げる前に支持脚へ移る','残した足裏と踏み出した足の着地点','後方へ戻した足のかかとを見る','反対脚を追わせず、横への幅を調べる',
'6° の面に足裏をそろえる。水平な床との違い','先に底面を上げてから 0.60u の縁を越える','着地直後の沈み込みと横方向への切り返し',
'重心を残し、脚と胴で受ける','指先から手首、胴へ。接触面は固定','物まで届かず、体は反応しない',
'両掌が着くか。頭部と床の間隔を見る','先に下腿が触れ、その後に支持を失う','支えが間に合わない前方転倒','手と肩から側面へ衝撃が移る',
'背面への衝突と停止','後方へ崩れる。縁と足先を追う','三段の縁と腕、接触後の回転と減速']))
def plan():
    out=[];sec=0
    for row,m in enumerate(['F-std','M-std']):
        for j,k in enumerate(labels):
            dur=7 if k in ('catch','roll') else 3 if j>=19 else 2.5
            g=-1 if row and (j<19 or k in ('side','roll')) else 1
            out.append(dict(m=m,k=k,g=g,fast=bool(row and j<4),idx=j+1,seconds=sec));sec+=dur
    return out
if __name__=='__main__':
    Path('images').mkdir(exist_ok=True)
    video='all' in sys.argv
    if video:
        writer=ff.write_frames('normal.mp4',(W,H),fps=60,macro_block_size=2,codec='libx264',pix_fmt_out='yuv420p',quality=None,output_params=['-crf','18','-preset','veryfast','-movflags','+faststart']);writer.send(None)
    for item in plan():
        k=item['k']
        if not video and (k not in sys.argv or item['m']!='F-std'):continue
        frame,D=setup(**item);print(item['m'],k,flush=True)
        i0=round((.28 if k=='catch' else 1.24 if k in sizes else .51 if D>2.5 else 1.23)*60)
        if item['m']=='F-std':frame(i0).save('images/'+k+'.png')
        if video:
            for i in range(round(60*D)):writer.send(frame(i).tobytes())
    if video:
        writer.close()
        subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-itsscale','2','-i','normal.mp4','-c','copy','-movflags','+faststart','slow.mp4'],check=True)
