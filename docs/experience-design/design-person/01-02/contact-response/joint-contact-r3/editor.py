"""Blockbench 5 groups and contact snapshots, with split UV islands on derived pads only."""
from body import *
from uuid import uuid5,NAMESPACE_URL
import warnings
def uid(n):return str(uuid5(NAMESPACE_URL,'LifeRP/J3/'+n))
shots=dict(close=1.70,keep=2.625,release=3.0,press=1.55,step=1.55,breath=1.7)
def shot(m,k):
    g=1 if m[0]=='F' else -1
    r,t,q,_,_,a,delta=trial(m,k,g)
    i=round(shots[k]*240)
    d=deepcopy(raw(m[0]));d['name']='J3-'+m+'-'+k;old={e['name']:e for e in d['elements']}
    nodes={};d.update(elements=[],groups=[],outliner=[])
    def rotation(U):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',UserWarning)
            return Rotation.from_matrix(U).as_euler('xyz',degrees=True)
    for n,b in r.b.items():
        finger=n[-1] in '01';e=deepcopy(old[n[:-1] if finger else n])
        if finger:
            j=int(n[-1]);ratio=SPLIT[n[7:-1]]
            e.update(name=n,uuid=uid(m+n),origin=r.p[n],rotation=[0,0,0])
            e['from']=b.c-b.h;e['to']=b.c+b.h
            for face in ['north','south','up','down']:
                uv=e['faces'][face]['uv']
                first=('_R_' in n)!=(face=='north')
                cut=uv[0]+(uv[2]-uv[0])*(ratio if first else 1-ratio)
                uv[2 if first!=bool(j) else 0]=cut
        for field in ('origin','from','to'):e[field]=V(e[field])+delta[i]
        d['elements'].append(e)
        gid=uid(m+n+'-group')
        U=a.get(n,I);U=U if U.ndim==2 else U[i]
        group=dict(name=n,uuid=gid,origin=r.p[n]+delta[i],rotation=rotation(U),export=True,visibility=True,isOpen=False)
        d['groups'].append(group);node={'uuid':gid,'children':[e['uuid']]};nodes[n]=node
        (nodes[b.parent]['children'] if b.parent else d['outliner']).append(node)
    for n in ['object','pad','desk']:
        if n not in q:continue
        b=q[n].at(i);e=deepcopy(old['pelvis'])
        e.update(name=n,uuid=uid(m+n),origin=b.c,rotation=rotation(b.R))
        e['from']=b.c-b.h;e['to']=b.c+b.h
        for face in e['faces'].values():face.pop('texture',None)
        d['elements'].append(e);d['outliner'].append(e['uuid'])
    return d,{n:b.at(i).vertices() for n,b in q.items() if n!='floor'}
if __name__=='__main__':
    for m in ['F-std','M-std']:
        for k in shots:
            d,v=shot(m,k);dump('models/'+d['name']+'.bbmodel',d)
