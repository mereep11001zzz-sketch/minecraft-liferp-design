"""Compare decoded video frames. Contact sheets are temporary, for human inspection."""
from lab import *
import imageio_ffmpeg as ff, subprocess, tempfile, cv2, concurrent.futures
def frames(src):
    args=[ff.get_ffmpeg_exe(),'-v','error','-i',src,'-an','-fps_mode','passthrough','-f','framemd5','-']
    md=subprocess.check_output(args).decode('ascii')
    hashes=[s.split(',')[-1].strip() for s in md.splitlines() if s and s[0]!='#']
    cap=cv2.VideoCapture(src);fps=cap.get(5)
    assert len(hashes)==round((22.4 if src.startswith('matched') else 81.60)*60)
    return dict(file=src,fps=fps,frames=len(hashes),sha256=hashlib.sha256(''.join(hashes).encode()).hexdigest())
def sample():
    data=json.load(open('timeline.json',encoding='utf8'))
    v=cv2.VideoCapture('normal.mp4')
    for i,row in enumerate(data):
        a=row['start'];D=row['D']
        rel=([.3,1.35,1.57,1.69,2.5,2.65,2.97,3.04,3.09,3.58,4.05,4.7] if i<4 else
             [.2,.54,.84,1.29,1.56,1.78,2,2.1,2.18,2.51,3.02,3.7] if i==4 else
             [.1,.4,.6,.8,1.13,1.29,1.48,1.97,2.08,2.27,2.56,3.17] if i<12 else
             [.15,.67,.98,1,1.025,1.18,1.46,1.66,2.6,D-2.28,D-1.25,D-.14])
        sheet=[]
        for r in rel:
            v.set(1,round((a+r)*60));ok,f=v.read();assert ok
            sheet.append(cv2.resize(f[140:760],(388,150),interpolation=cv2.INTER_AREA))
        out=Path(tempfile.gettempdir())/('j3-%02d.jpg'%(i+1))
        cv2.imwrite(str(out),np.vstack([np.hstack(sheet[j:j+3])for j in (0,3,6,9)]))
        row['relativeSamples']=rel
    return data
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        a,b=[pool.submit(frames,s+'.mp4') for s in ('normal','slow')]
        info=sample();x,y=a.result(),b.result()
    assert x['sha256']==y['sha256'] and abs(x['fps']/y['fps']-2)<.001
    dump('decoded.json',dict(normal=x,slow=y,sample=info))
