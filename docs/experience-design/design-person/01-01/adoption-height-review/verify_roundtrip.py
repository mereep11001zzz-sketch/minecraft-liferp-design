from pathlib import Path
from hashlib import sha256
from PIL import Image
from functools import lru_cache
import base64,io,sys
from build import O,REPO,g,inspect
@lru_cache(maxsize=250)
def rgba(s):
    a=Image.open(io.BytesIO(base64.b64decode(s.split(',',1)[1]))).convert('RGBA')
    return a.size,sha256(a.tobytes()).hexdigest()
def same(s,t):
    a,b=g.elems(s),g.elems(t)
    assert set(a)==set(b)
    assert all({n:(v['uv'],v.get('rotation',0),v.get('texture')) for n,v in a[k]['faces'].items()}==
               {n:(v['uv'],v.get('rotation',0),v.get('texture')) for n,v in b[k]['faces'].items()} for k in a)
    assert [rgba(x['source']) for x in s['textures']]==[rgba(x['source']) for x in t['textures']]
    width=max(abs(x-y) for k in a for v in ('from','to','origin','rotation') for x,y in zip(a[k].get(v,[0,0,0]),b[k].get(v,[0,0,0])))
    assert width<1.1e-5,width
    return width
rows=[]
for r in g.load(Path(sys.argv[1])):
    p=REPO/r['file']; s=g.load(p)
    assert r['status']=='OPEN_SAVED_REOPENED' and r['version']=='5.2.4' and r['sha']==g.sha(p),r
    metrics={}
    for k in ('saved','reopened'):
        pp=Path(r[k]); assert g.sha(pp)==r[k+'_sha']
        model=g.load(pp)
        audit=inspect(model)
        problems=audit['remaining_failures']
        assert all(any(x.endswith(y) for y in ('true_cube_positive_size','left_right_mirror_about_chest_center','same_positive_edge')) for x in problems),problems
        assert audit['arm_contact'] and audit['broad_root'] and all(not v['abdomen_interior_overlap'] and 
               (v['below_part_in_front_of_abdomen_u'] is None or v['below_part_in_front_of_abdomen_u']>=.117) for v in audit['sides']),audit
        metrics[k]=dict(sha=r[k+'_sha'],delta_u_or_deg=same(s,model),strict_rounding_exceptions=problems)
    rows.append(dict(path=str(p.relative_to(O)),sha=r['sha'],status='OPEN_SAVED_REOPENED',version=r['version'],
                     face_uv_and_embedded_rgba_match=True,metrics=metrics))
expected=set(p.name for p in (O/'models').glob('*.bbmodel'))
assert expected=={Path(a['path']).name for a in rows}
g.save(O/'roundtrip.json',dict(passed=len(rows),rows=rows))
print('matched source, editor-saved and editor-reopened, UV and RGBA:',len(rows))
