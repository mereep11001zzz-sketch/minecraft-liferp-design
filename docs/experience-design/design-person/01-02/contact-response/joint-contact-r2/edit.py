from rig import *
from copy import deepcopy
from uuid import uuid5,NAMESPACE_URL
def uid(k):return str(uuid5(NAMESPACE_URL,'LifeRP/01-02/J2/'+k))
def edit(m,pads):
    s=m[0];r=Rig(m);d=deepcopy(raw(s));d['name']='J2-'+m+('-pads' if pads else '-source')
    old={e['name']:e for e in d['elements']}
    nodes={};d.update(elements=[],groups=[],outliner=[])
    for n,b in r.b.items():
        f=n[-1] in '01'
        if f and not pads and n[-1]=='1':continue
        o=old[n[:-1] if f else n];e=deepcopy(o)
        if f and pads:
            idx=int(n[-1]);e.update(name=n,uuid=uid(m+n),origin=r.p[n],rotation=[0,0,0])
            e['from']=b.c-b.h;e['to']=b.c+b.h
            # Crop along the original longitudinal UV interval; hidden cut faces retain source cap islands.
            ratio=.66 if 'thumb' in n else .74
            for face in ['north','south','up','down']:
                uv=e['faces'][face]['uv']
                first=('_R_' in n) != (face=='north')
                cut=uv[0]+(uv[2]-uv[0])*(ratio if first else 1-ratio)
                uv[2 if first!=bool(idx) else 0]=cut
        d['elements'].append(e)
        gid=uid(m+n+'-group')
        group=dict(name=n,uuid=gid,origin=r.p[n] if pads or not f else e['origin'],rotation=[0,0,0],export=True,visibility=True,isOpen=False)
        if pads:
            R=neutral().get(n,I)
            group['rotation']=Rotation.from_matrix(R).as_euler('xyz',degrees=True)
        d['groups'].append(group);node={'uuid':gid,'children':[e['uuid']]};nodes[n]=node
        (nodes[b.parent]['children'] if b.parent else d['outliner']).append(node)
    if not pads:assert {e['uuid']:e for e in d['elements']}=={e['uuid']:e for e in raw(s)['elements']}
    dump('models/'+d['name']+'.bbmodel',d)
if __name__=='__main__':
    Path('models').mkdir(exist_ok=True)
    for m in ['F-std','M-std']:
        for pads in [False,True]:edit(m,pads)
