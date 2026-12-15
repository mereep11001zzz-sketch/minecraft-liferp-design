from audit import *
from scipy.optimize import linprog
sizes={'pinch':(.42,.48,.32,.94),'cup':(1.43,2.24,1.43,.58),'wide':(1.55,2.24,1.55,.58)}

def wrench(q,ids,i):
    # Four corners of each actual face patch. Inscribed friction pyramid.
    obj=q['object'].at(i);points=[];areas={}
    for n in ids:
        b=q[n].at(i);side=1 if n=='thumb1' else -1
        assert abs(b.R[0,2])>1-1e-8
        lo=np.maximum(b.c-b.radius(),obj.c-obj.h);hi=np.minimum(b.c+b.radius(),obj.c+obj.h)
        areas[n]=float(np.prod(np.maximum(0,(hi-lo)[1:]))) if abs(hi[0]-lo[0])<EPS else 0.
        if areas[n]<.002:return 0.,areas
        for y,z in itertools.product([lo[1],hi[1]],[lo[2],hi[2]]):
            for dy,dz in [(0,.55),(0,-.55),(.55,0),(-.55,0)]:
                f=vec(side,dy,dz);points.append(np.r_[f,np.cross(vec(lo[0],y,z)-obj.c,f)])
    M=V(points).T
    S=np.repeat(np.eye(len(ids)),16,axis=1)
    r=linprog(-M[1],A_ub=S,b_ub=np.minimum(8.,V(list(areas.values()))*70),A_eq=M[[0,2,3,4,5]],b_eq=np.zeros(5),bounds=(0,None),method='highs')
    return (max(0.,-r.fun) if r.success else 0.),areas

def grip(r,k,g,t,abort=False):
    # Local +X distal, Y up, -Z palmar. Mirror the entire test for the left hand.
    N=len(t);w,h,z,left=sizes[k];pin=k=='pinch';L,W,T=r.L,r.W,r.T
    cen=vec(left+w/2,.67 if pin else 0,-T/2-z/2-(.515 if pin else .035))
    base=Box(cen,vec(w,h,z)/2,I).batch(N)
    def pose(u):
        b={'palm':Box(vec(L/2),vec(L,W,T)/2,I).batch(N)}
        for f in ['index','middle','ring','little','thumb']:
            n='hand_R_'+f;hh=r.b[n+'0'].h.copy();D=2*(hh[0]+r.b[n+'1'].h[0]);A=D*(.66 if f=='thumb' else .74)
            p=r.p[n+'0']-r.p['hand_R_palm']
            if f=='thumb':
                p[2]=-.22
                b0=np.rad2deg(np.arccos((left-hh[2]-p[0])/A))
                R=Y(b0+24*(1-u));U=Y(90+29*(1-u))
            else:
                c=np.rad2deg(np.arccos((left+w+hh[2]-p[0])/A))
                if pin and f!='index':c=8
                R=Y(c*u);U=Y((90 if not pin or f=='index' else 18)*u)
            for tag,pos,sz,M in [('0',p,A,R),('1',p+mv(R,vec(A)),D-A,U)]:
                b[f+tag]=Box(pos+mv(M,vec(sz/2)),vec(sz/2,*hh[1:]),M,'palm' if tag=='0' else f+'0').batch(N)
        return b
    ids=['thumb1','index1']+([] if pin else ['middle1','ring1','little1'])
    closed=pose(np.ones(1));cap,areas=wrench(dict(closed,object=base),ids,0)
    load=.35 if pin else 1.2
    close=ease(t,.32,.80)
    test=pose(close);test['object']=base
    supported=all(abs(sat(test[n],base)[np.searchsorted(t,.81)])<EPS for n in ids)
    ok=bool(cap>=load*1.4 and supported and not Audit(t).inspect(test).events and not abort)
    u=close-ease(t,1.74 if ok else .93,2.06 if ok else 1.31)
    q=pose(u);lift=1.8*ease(t,.9,1.42) if ok else t*0
    height=lift-np.minimum(lift,78.5*np.maximum(0,t-1.74)**2)
    M=np.diag([g,1,1])
    for n,b in q.items():
        q[n]=b.world(M,vec(0,lift,1.4*(1-ease(t,0,.31)+ease(t,2.13,2.45))))
    q['object']=base.world(M,vec(0,height,0))
    # Pedestal only under the article.
    q['pad']=Box(vec(g*cen[0],cen[1]-h/2-.35,cen[2]),vec(.36*w,.35,.30*z),I).batch(N)
    audit=Audit(t).inspect(q)
    for n in ids:
        if ok:audit.check('保持',n,np.where((t>=.81)&(t<=1.74),abs(sat(q[n],q['object'])),0))
    if ok:
        a=(t>=.81)&(t<=1.74);v=q['object'].c-q['palm'].c
        audit.check('滑り','掌/物',np.where(a,np.linalg.norm(v-v[a][0],axis=1),0),.002)
        audit.check('解放順','支持中落下',np.where(t<=1.74,lift-height,0))
    return q,audit,dict(capacity=cap,patch=areas,load=load,lift=ok,abort=abort)
if __name__=='__main__':
    for m in ('F-std','M-std'):
        for k in sizes:
            q,a,d=grip(Rig(m),k,1,np.arange(601)/240)
            print(m,k,d,[(x['part'],round(x['peak'],4),round(float(x['peakTime']),3)) for x in a.events])
