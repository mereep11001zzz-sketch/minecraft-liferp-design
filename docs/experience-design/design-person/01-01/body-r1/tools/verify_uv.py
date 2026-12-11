#!/usr/bin/env python3
"""Independently inspect saved JSON/embedded PNGs; no generator imports."""
import base64,csv,hashlib,io,json,math
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]

def main():
 records=[];errors=[];checks=0;all_models=sorted((ROOT/'models').glob('*.bbmodel'))
 for path in all_models:
  j=json.loads(path.read_text());width,height=j['resolution'].values();assert len(j['textures'])==1
  t=j['textures'][0];raw=base64.b64decode(t['source'].split(',',1)[1]);im=Image.open(io.BytesIO(raw)).convert('RGBA')
  local=[]
  if im.size!=(width,height) or (t['uv_width'],t['uv_height'])!=(width,height):local.append('texture dimensions differ')
  rects=[];mask=set();min_gap=10**9
  for e in j['elements']:
   for name,f in e['faces'].items():
    checks+=1;uv=f['uv'];u0,u1=sorted(uv[::2]);v0,v1=sorted(uv[1::2]);slot=e['name']+'.'+name
    if any(not isinstance(x,int) for x in uv):local.append(slot+': UV noninteger')
    if not (0<=u0<u1<=width and 0<=v0<v1<=height):local.append(slot+': zero/outside')
    if e.get('box_uv') or e.get('autouv')!=0 or f['texture']!=0:local.append(slot+': automatic/unresolved UV')
    if slot=='head.north':
     if [u1-u0,v1-v0]!=[8,8]:local.append('face not8x8')
     if 'checker' not in path.name and 'lines' not in path.name:
      if set(im.crop((u0,v0,u1,v1)).getdata())!={(160,160,160,255)}:local.append('face not empty neutral grey')
    for other,a,b,c,d in rects:
     dx=max(a-u1,u0-c,0);dy=max(b-v1,v0-d,0)
     if dx==0 and dy==0:local.append(slot+': overlap/touch '+other)
     min_gap=min(min_gap,max(dx,dy))
    rects.append((slot,u0,v0,u1,v1))
    for y in range(v0,v1):
     for x in range(u0,u1):
      if (x,y) in mask:local.append(slot+': duplicate texel')
      mask.add((x,y))
      if im.getpixel((x,y))[3]!=255:local.append(slot+': unpainted active pixel')
  for y in range(height):
   for x in range(width):
    if (x,y) not in mask and im.getpixel((x,y))[3]!=0:local.append('paint outside active faces')
  if min_gap<1:local.append('padding below1pixel')
  ids=[e['uuid'] for e in j['elements']]
  if len(ids)!=len(set(ids)) or j['outliner']!=ids:local.append('outliner UUID coverage')
  if j['meta']!={'format_version':'5.0','model_format':'free','box_uv':False}:local.append('unexpected format metadata')
  if j['groups'] or j['animations']:local.append('unexpected rig/animation')
  if '_checker' in path.name or '_lines' in path.name:
   canonical=ROOT/'models'/(path.name.split('__')[0]+'__T.bbmodel')
   ref=json.loads(canonical.read_text())
   stripped=lambda model:[{k:v for k,v in e.items() if k!='faces'} for e in model['elements']]
   if stripped(j)!=stripped(ref):local.append('diagnostic geometry differs from audited T model')
  records.append({'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'elements':len(ids),'faces':len(rects),'atlas_px':[width,height],'minimum_rect_gap_px':min_gap,'active_texels':len(mask),'empty_face_8x8':not any('face' in x for x in local),'errors':local,'status':'PASS' if not local else 'FAIL'})
  errors.extend({'file':path.name,'problem':err} for err in local)
 # Budget transitions: a diagnostic of a defined integer policy, not geometric rounding.
 transitions=[]
 for n in range(1,12):
  boundary=n+.5
  values=[max(1,math.floor(x+.5+1e-8)) for x in (boundary-1e-6,boundary,boundary+1e-6)]
  assert values==[n,n+1,n+1]
  transitions.append({'physical_size_boundary_u':boundary,'probe_delta_u':1e-6,'pixel_results_below_at_above':values})
 report={'version':'P01-01-BODY-R1','status':'PASS' if not errors else 'FAIL','model_files':len(records),'face_checks':checks,'errors':errors,'records':records,'rounding_boundaries':transitions,'scope':'Saved editable bbmodel structure, UUID references, all face rectangles, transparent padding, embedded PNG, neutral face. Native GUI interaction and MOD render are not asserted.'}
 (ROOT/'proof/uv-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','model_files','face_checks','errors')}))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
