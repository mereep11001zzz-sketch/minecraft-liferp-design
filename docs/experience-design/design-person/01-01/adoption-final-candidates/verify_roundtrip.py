"""Check the editor-written and reopened project against the same source model."""
from functools import lru_cache
import base64, io, hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from build import O,D,REPO,g,uv,core,hand
def sha(raw):return hashlib.sha256(raw).hexdigest()
@lru_cache(maxsize=300)
def rgba(s):
    a=Image.open(io.BytesIO(base64.b64decode(s.split(',',1)[1]))).convert('RGBA')
    return a.size,sha(a.tobytes())
def eq(source, retrieved):
    a,b=g.elems(source),g.elems(retrieved); assert set(a)==set(b)
    keys=('from','to','origin','rotation')
    diff=max(abs(x-y) for k in a for key in keys for x,y in zip(a[k].get(key,[0]*3),b[k].get(key,[0]*3)))
    fa,fb=source['textures'],retrieved['textures'];assert len(fa)==len(fb)
    images=[rgba(t['source']) for t in fa]; assert images==[rgba(t['source']) for t in fb]
    def face(e):
        return {tag:(i['uv'],i.get('rotation',0),i.get('texture')) for tag,i in e['faces'].items()}
    assert all(face(a[n])==face(b[n]) for n in a)
    assert diff<1.1e-5,diff
    return dict(max_serialized_coordinate_delta_u_or_deg=diff,integer_uv_unchanged=True,rgba_unchanged=True,cubes=len(a),textures=len(images))
if __name__=='__main__':
    targets=sorted((O/'models').glob('*.bbmodel'))+sorted((D/'adoption-repair-01-01/models').glob('*.bbmodel'))
    by_path={}
    for f in sys.argv[1:]:
        for r in g.load(Path(f)):by_path[Path(r['file']).name]=r
    out=[]
    for p in targets:
        r=by_path.get(p.name,{})
        record={'file':str(p.relative_to(REPO)),'source_sha':g.sha(p),'version':r.get('version'),'app_status':r.get('status','NOT_RUN')}
        try:
            assert record['app_status']=='OPEN_SAVED_REOPENED' and r['sha']==record['source_sha'],r
            s=g.load(p); rounds=[Path(r[k]) for k in ('saved','reopened')]
            for key,q in zip(('saved_sha','reopened_sha'),rounds):
                assert g.sha(q)==r[key],key
                record[key]=r[key];record[key.replace('_sha','_metrics')]=eq(s,g.load(q))
            record['result']='PASS_WITH_SERIALIZATION_ROUNDING'
        except Exception as e:
            record.update(result='NOT_PASS',reason=str(e)[:600]);print('FAIL',p.name,str(e)[:300])
        out.append(record)
    g.save(O/'roundtrip.json',{'expected':len(targets),'checked':len(out),'passed':sum(x['result']=='PASS_WITH_SERIALIZATION_ROUNDING' for x in out),'rows':out})
