"""Local side section. A cutout against the hull and excess over the two centreline sweeps."""
from rig import *
import cv2
def sweep(r,kind):
    # Coordinates in the plane are (outward, down). Mirror the elbow bend.
    if kind=='knee':
        a,b='leg_R_thigh','leg_R_shin';half=r.b[a].h[2],r.b[b].h[2];off=r.k
        end=140
    else:
        a,b='arm_R_upper','arm_R_lower';half=r.b[a].h[2],r.b[b].h[2];off=0
        end=128
    grid=.02;L=90;pts=np.arange(-L,L+1)
    x,y=np.meshgrid(pts*grid,pts*grid)
    mask=(x*x+y*y<=1.8**2)&(x>=0)
    stats=[]
    for deg in np.arange(0,end+.01,.5):
        c,s=np.cos(np.deg2rad(deg)),np.sin(np.deg2rad(deg))
        u=(x-off)*c+y*s+off;v=-(x-off)*s+y*c
        covered=((abs(x)<=half[0])&(y<=0))|((abs(u)<=half[1])&(v>=0))
        cloud=np.column_stack(np.nonzero(covered&(x*x+y*y<=1.8**2)))[:,::-1].copy().astype('int32')
        hull=cv2.fillConvexPoly(np.zeros_like(x,'uint8'),cv2.convexHull(cloud),1)
        deficit=(mask&~covered&(hull>0)).sum()*grid**2
        # Maximum external extent past the larger rest half-depth.
        excess=max(0.,float(x[covered&mask].max()-max(half)))
        stats.append((deg,round(float(deficit),5),round(excess,5)))
    return stats
if __name__=='__main__':
    rows=[]
    for m in models:
        for kind,off in [('elbow',0),('knee',0),('knee',.44),('knee',.72)]:
            z=sweep(Rig(m,off),kind);a=max(z,key=lambda x:x[1]);b=max(z,key=lambda x:x[2])
            rows.append(dict(model=m,joint=kind,offset=off,cutout=a[1],cutoutAt=a[0],outer=b[2],outerAt=b[0],samples=len(z)))
    table('outline.csv',rows)
