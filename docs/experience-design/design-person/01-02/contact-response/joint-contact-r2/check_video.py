import cv2, hashlib, zlib
import numpy as np
from pathlib import Path
from tempfile import gettempdir
from rig import dump
def decode(p):
    cap=cv2.VideoCapture(p)
    fps=cap.get(cv2.CAP_PROP_FPS);n=0;digest=hashlib.sha256()
    inspect=[.3,1.3,6.1,8.3,9.2,13.7,16.25,18.1,19.1,19.35,21.5,23.8,29,33.7,35.8,38.55,40,43.4,45.92,47,47.7,48.35,51.8,54.6,56.1,57.8,58.2,61,63,66.8,67.05,68,69.8,70.3,72.3,76,77.8,82.7,90,95.3,100,111,119,124.5,133,143.4,147,151.8]
    frames=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        assert f.shape==(810,1440,3)
        if n in [round(u*60) for u in inspect]:
            frames.append(cv2.resize(f[130:700],(396,157),interpolation=cv2.INTER_AREA))
        digest.update(zlib.crc32(f).to_bytes(4,"big"));n+=1
    cap.release();assert n==9180
    if p=='normal.mp4':
        for i in [0,24]:
            cv2.imwrite(str(Path(gettempdir())/('j2-check%d.png'%i)),np.vstack([np.hstack(frames[j:j+4])for j in range(i,i+24,4)]))
    return dict(file=p,frames=n,fps=fps,sha256OfFrameCRCs=digest.hexdigest(),sampleTimesNormal=inspect)
a,b=[decode(p) for p in ['normal.mp4','slow.mp4']]
assert a['sha256OfFrameCRCs']==b['sha256OfFrameCRCs']
dump('video-check.json',[a,b])
