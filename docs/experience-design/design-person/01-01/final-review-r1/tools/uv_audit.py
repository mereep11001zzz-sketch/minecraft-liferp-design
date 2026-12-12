#!/usr/bin/env python3
"""Real per-face UV, density and padding audit; separate new chest texture.

The source body atlas and its face coordinates are preserved by
add_bust_texture. Newly designed left/right cubes receive square integer UVs
on one independent embedded texture. No geometry fields are edited.
"""
from __future__ import annotations
import argparse,base64,copy,csv,hashlib,io,json,math,uuid
from pathlib import Path
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
FACES=('north','east','south','west','up','down')
CHEST_NAMES=('breast_R','breast_L')

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def budget(x):return max(1,int(math.floor(float(x)+.5+1e-8)))
def face_size(e,face):
    x,y,z=np.asarray(e['to'])-e['from']
    return {'north':(x,y),'south':(x,y),'east':(z,y),'west':(z,y),'up':(x,z),'down':(x,z)}[face]
def png_bytes(im):
    b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def source_image(t):
    if not t['source'].startswith('data:image/png;base64,'):raise ValueError('Embedded texture required')
    return Image.open(io.BytesIO(base64.b64decode(t['source'].split(',',1)[1]))).convert('RGBA')
def _texture(name,W,H,im):
    data=png_bytes(im)
    return {'name':name,'uuid':str(uuid.uuid5(uuid.NAMESPACE_URL,'liferp-final-review/'+name)),
      'id':name,'width':W,'height':H,'uv_width':W,'uv_height':H,'internal':True,
      'mode':'bitmap','render_mode':'default','render_sides':'auto','visible':True,'saved':False,
      'layers_enabled':False,'source':'data:image/png;base64,'+base64.b64encode(data).decode()}

def add_bust_texture(model):
    """Return deep copy, report. Body texture bytes and non-chest UVs survive."""
    j=copy.deepcopy(model);chest=[e for e in j['elements'] if e['name'] in CHEST_NAMES]
    if not chest:return j,{'changed':False,'reason':'No chest cubes'}
    if len(chest)!=2:raise ValueError('Expected left/right chest cube pair')
    pp=[]
    for e in chest:
        if e.get('type','cube')!='cube':raise ValueError('Old chest mesh may not enter final UV design')
        sizes=np.asarray(e['to'])-e['from']
        if sizes.min()<=0 or np.ptp(sizes)>1e-8:raise ValueError('Chest must remain a true cube')
        pp.append(budget(sizes[0]))
    cell=max(pp)+2;W=int(math.ceil((3*cell+1)/16)*16);H=int(math.ceil((4*cell+1)/16)*16)
    existing=[i for i,t in enumerate(j['textures']) if t.get('name','').startswith('FINAL-R1-chest-')]
    if len(existing)>1:raise ValueError('Duplicate final chest atlases must be resolved explicitly')
    tid=existing[0] if existing else len(j['textures'])
    im=Image.new('RGBA',(W,H),(0,0,0,0));records=[]
    for si,e in enumerate(chest):
        for fi,face in enumerate(FACES):
            k=si*6+fi;x=1+(k%3)*cell;y=1+(k//3)*cell;n=pp[si]
            prior=e['faces'][face];old=list(prior['uv']);uv=[x,y,x+n,y+n]
            if old[0]>old[2]:uv[0],uv[2]=uv[2],uv[0]
            if old[1]>old[3]:uv[1],uv[3]=uv[3],uv[1]
            e['faces'][face]={**prior,'uv':uv,'texture':tid}
            for v in range(y,y+n):
                for u in range(x,x+n):im.putpixel((u,v),(160,160,160,255))
            records.append({'element':e['name'],'face':face,'old_texture':prior['texture'],'old_uv':old,
                            'new_texture':tid,'new_uv':uv,'face_side_u':float(np.asarray(e['to'])[0]-e['from'][0]),'pixels':[n,n]})
    tex=_texture(f'FINAL-R1-chest-plain-{W}x{H}.png',W,H,im);tex['id']=str(tid)
    if existing:j['textures'][tid]=tex
    else:j['textures'].append(tex)
    for a,b in zip(model['elements'],j['elements']):
        if a['name'] not in CHEST_NAMES:assert a==b
        else:
            assert {k:v for k,v in a.items() if k!='faces'}=={k:v for k,v in b.items() if k!='faces'}
    assert all(t==model['textures'][i] for i,t in enumerate(j['textures']) if i!=tid)
    return j,{'changed':True,'body_atlas_and_non_chest_faces_unchanged':True,'new_texture_index':tid,
              'reused_existing_final_chest_slot':bool(existing),
              'new_texture_size_px':[W,H],'square_chest_faces':True,'minimum_clear_border_px':1,
              'padding_between_reserved_slots_px':2,'records':records}

def add_changed_face_texture(model):
    """Explicitly reallocate only changed non-chest integer pixel budgets.

    Geometry is untouched. Already assigned FINAL delta faces join this small
    atlas, so a subsequent documented derivation cannot orphan their pixels.
    """
    j=copy.deepcopy(model);existing=[i for i,t in enumerate(j['textures']) if t.get('name','').startswith('FINAL-R1-delta-')]
    if len(existing)>1:raise ValueError('Duplicate delta atlases require explicit resolution')
    tid=existing[0] if existing else len(j['textures']);items=[]
    for e in j['elements']:
        if e['name'] in CHEST_NAMES:continue
        if e.get('type','cube')!='cube':raise ValueError('Expected final cubes')
        for face,f in e['faces'].items():
            size=list(map(float,face_size(e,face)));expected=[8,8] if e['name']=='head' and face=='north' else list(map(budget,size))
            old=f['uv'];pixels=[abs(old[2]-old[0]),abs(old[3]-old[1])]
            if pixels!=expected or (existing and f['texture']==tid):
                items.append({'element':e['name'],'face':face,'old_texture':f['texture'],'old_uv':list(old),
                              'old_pixels':pixels,'physical_size_u':size,'new_pixels':expected,'budget_changed':pixels!=expected})
    if not items:return j,{'changed':False,'changed_face_count':0,'records':[]}
    items.sort(key=lambda r:(r['element'],r['face']))
    choices=[]
    for W in (16,32,48,64,80,96):
        if max(r['new_pixels'][0] for r in items)+2>W:continue
        x,y,rh=1,1,0;coords=[]
        for r in items:
            w,h=r['new_pixels']
            if x+w+1>W:x=1;y+=rh+2;rh=0
            coords.append((x,y));x+=w+2;rh=max(rh,h)
        H=int(math.ceil((y+rh+1)/16)*16);choices.append((W*H,abs(math.log(W/H)),W,H,coords))
    if not choices:raise ValueError('Changed face exceeds design atlas width choices')
    _,_,W,H,coords=min(choices);im=Image.new('RGBA',(W,H),(0,0,0,0));es={e['name']:e for e in j['elements']}
    for r,(x,y) in zip(items,coords):
        w,h=r['new_pixels'];old=r['old_uv'];uv=[x,y,x+w,y+h]
        if old[0]>old[2]:uv[0],uv[2]=uv[2],uv[0]
        if old[1]>old[3]:uv[1],uv[3]=uv[3],uv[1]
        f=es[r['element']]['faces'][r['face']];f.update(uv=uv,texture=tid)
        for v in range(y,y+h):
            for u in range(x,x+w):im.putpixel((u,v),(160,160,160,255))
        r.update(new_texture=tid,new_uv=uv)
    tex=_texture(f'FINAL-R1-delta-plain-{W}x{H}.png',W,H,im);tex['id']=str(tid)
    if existing:j['textures'][tid]=tex
    else:j['textures'].append(tex)
    affected={(r['element'],r['face']) for r in items}
    for a,b in zip(model['elements'],j['elements']):
        assert {k:v for k,v in a.items() if k!='faces'}=={k:v for k,v in b.items() if k!='faces'}
        for face,f in a['faces'].items():
            if (a['name'],face) not in affected:assert f==b['faces'][face]
    assert all(t==model['textures'][i] for i,t in enumerate(j['textures']) if i!=tid)
    return j,{'changed':True,'changed_face_count':sum(r['budget_changed'] for r in items),
              'assigned_face_count':len(items),'new_texture_index':tid,'new_texture_size_px':[W,H],
              'geometry_and_unaffected_uv_unchanged':True,'original_texture_bytes_unchanged':True,
              'reused_existing_final_delta_slot':bool(existing),'records':items}

def diagnostic_model(model,variant):
    if variant not in ('checker','line'):raise ValueError('checker or line required')
    j=copy.deepcopy(model);images=[source_image(t) for t in j['textures']]
    for e in j['elements']:
        if e.get('type','cube')!='cube':raise ValueError('Final cube UV diagnostics do not use old meshes')
        for f in e['faces'].values():
            u0,v0,u1,v1=f['uv'];x0,x1=sorted((u0,u1));y0,y1=sorted((v0,v1))
            if any(int(x)!=x for x in (x0,x1,y0,y1)):raise ValueError('Integer UV required')
            for y in range(int(y0),int(y1)):
                for x in range(int(x0),int(x1)):
                    val=(220 if (x+y)%2 else 52) if variant=='checker' else (52 if x==x0 or y==y0 else 220)
                    images[f['texture']].putpixel((x,y),(val,val,val,255))
    for t,im in zip(j['textures'],images):
        t['source']='data:image/png;base64,'+base64.b64encode(png_bytes(im)).decode()
        t['name']=t['name'].replace('plain',variant)
    j['name']=j.get('name','LifeRP')+' / UV diagnostic '+variant
    return j

def audit_model(model_path,allow_diagnostic=False):
    path=Path(model_path);path=path if path.is_absolute() else REPO/path
    j=json.loads(path.read_text());textures=[];issues=[];rows=[]
    for index,t in enumerate(j['textures']):
        im=source_image(t);W=t.get('uv_width',j['resolution']['width']);H=t.get('uv_height',j['resolution']['height'])
        if im.size!=(W,H):issues.append(f'texture:{index}:pixel_uv_extent_mismatch')
        textures.append({'index':index,'size_px':[W,H],'png_sha256':hashlib.sha256(png_bytes(im)).hexdigest(),
                         'rgba':np.asarray(im)})
    for e in j['elements']:
        if e.get('type','cube')!='cube':
            issues.append(e['name']+':mesh_is_not_final_cube');continue
        for face,f in e['faces'].items():
            key=e['name']+'.'+face;uv=f['uv'];tid=f.get('texture')
            if not isinstance(tid,int) or not 0<=tid<len(textures):issues.append(key+':missing_texture');continue
            W,H=textures[tid]['size_px'];x0,x1=sorted((uv[0],uv[2]));y0,y1=sorted((uv[1],uv[3]));px=[x1-x0,y1-y0]
            size=list(map(float,face_size(e,face)));expected=[8,8] if key=='head.north' else list(map(budget,size))
            integer=all(abs(x-round(x))<1e-10 for x in uv);inside=0<=x0<x1<=W and 0<=y0<y1<=H
            padding=min(x0,y0,W-x1,H-y1);matches=px==expected
            if not integer:issues.append(key+':fractional_uv')
            if not inside:issues.append(key+':out_of_bounds_or_zero_area')
            if padding<1:issues.append(key+':texture_border_below_1px')
            if not matches:issues.append(key+':pixel_budget_mismatch')
            if key=='head.north' and inside:
                colors=np.unique(textures[tid]['rgba'][int(y0):int(y1),int(x0):int(x1)].reshape(-1,4),axis=0)
                face_blank=len(colors)==1 and colors[0][3]==255
                if not face_blank and not allow_diagnostic:issues.append('head.north:face_not_blank_uniform')
            else:face_blank=None
            exceptions=[]
            if key=='head.north':exceptions.append('顔正面は形状寸法と別に8×8pxを固定')
            if min(size)<1:exceptions.append('1u未満の面幅も最小1px。形状を丸めない')
            if any(abs(a-b)>1e-8 for a,b in zip(size,px)) and not exceptions:exceptions.append('面寸法を最寄り整数pxへ。形状寸法は保持')
            rows.append({'element':e['name'],'face':face,'texture':tid,'uv':uv,'rect':[x0,y0,x1,y1],
              'physical_size_u':size,'pixels':px,'expected_pixels':expected,'u_per_px':[size[i]/px[i] if px[i] else None for i in range(2)],
              'integer_uv':integer,'in_bounds':inside,'texture_border_px':padding,'pixel_budget_match':matches,
              'face_blank':face_blank,'density_exceptions_ja':exceptions})
    overlaps=[];padding_pairs=[];min_gap=None
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            if a['texture']!=b['texture']:continue
            ax0,ay0,ax1,ay1=a['rect'];bx0,by0,bx1,by1=b['rect']
            area=max(0,min(ax1,bx1)-max(ax0,bx0))*max(0,min(ay1,by1)-max(ay0,by0))
            gapx=max(bx0-ax1,ax0-bx1,0);gapy=max(by0-ay1,ay0-by1,0);gap=max(gapx,gapy)
            min_gap=gap if min_gap is None else min(min_gap,gap)
            pair=[a['element']+'.'+a['face'],b['element']+'.'+b['face']]
            if area>0:overlaps.append({'faces':pair,'overlap_px2':area})
            if gap<1:padding_pairs.append({'faces':pair,'gap_px':gap})
    if overlaps:issues.append('unintended_uv_overlaps')
    if padding_pairs:issues.append('face_padding_below_1px')
    return {'path':str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),'sha256':sha(path),
      'texture_sizes_px':[t['size_px'] for t in textures],'texture_sha256':[t['png_sha256'] for t in textures],
      'face_count':len(rows),'face_front_8x8':any(r['element']=='head' and r['face']=='north' and r['pixels']==[8,8] for r in rows),
      'minimum_face_gap_px':min_gap,'overlaps':overlaps,'padding_failures':padding_pairs,
      'issues':issues,'pass':not issues,'rows':rows,'diagnostic':allow_diagnostic,
      'scope_ja':'整数UV・実画像・画素密度・空顔・余白を保存原本から検査。動作・肌表現の合格とは別。'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True,help='JSON list, or {models:[paths/records]}');p.add_argument('--output',type=Path,default=HERE/'data/uv-audit.json');a=p.parse_args()
    data=json.loads(a.input.read_text());items=data if isinstance(data,list) else data['models'];results=[]
    for item in items:
        path=item if isinstance(item,str) else item.get('path',item.get('model_path'))
        results.append(audit_model(path,allow_diagnostic=isinstance(item,dict) and item.get('diagnostic',False)))
    report={'edition':'P01-01-FINAL-REVIEW-R1','models':results,'model_count':len(results),'pass_count':sum(r['pass'] for r in results),
      'failed_paths':[r['path'] for r in results if not r['pass']],'pixel_budget_rule':'max(1, floor(size_u + 0.5)); head.north=8x8',
      'whole_body_64x64_required':False,'minimum_padding_px':1}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    csvpath=a.output.with_suffix('.csv');fields=['path','element','face','texture','physical_width_u','physical_height_u','pixels_width','pixels_height','u_per_px_width','u_per_px_height','uv','integer_uv','in_bounds','pixel_budget_match','density_exception']
    with csvpath.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in results:
            for row in r['rows']:
                w.writerow({'path':r['path'],'element':row['element'],'face':row['face'],'texture':row['texture'],
                  'physical_width_u':row['physical_size_u'][0],'physical_height_u':row['physical_size_u'][1],
                  'pixels_width':row['pixels'][0],'pixels_height':row['pixels'][1],'u_per_px_width':row['u_per_px'][0],'u_per_px_height':row['u_per_px'][1],
                  'uv':json.dumps(row['uv']),'integer_uv':row['integer_uv'],'in_bounds':row['in_bounds'],'pixel_budget_match':row['pixel_budget_match'],'density_exception':'／'.join(row['density_exceptions_ja'])})
    print(json.dumps({'models':len(results),'passed':report['pass_count'],'failed':report['failed_paths']},ensure_ascii=False))

if __name__=='__main__':main()
