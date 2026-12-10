"""LifeRP v14: preserve v13 geometry, allocate integer face UVs, paint native layers.

This is a design artifact builder, not a Minecraft implementation. Face budgets
are computed BEFORE atlas packing. No cube coordinate/pivot/rotation is rounded.
Native Blockbench layer serialization follows a9603c8f144de07ef2fad03102fe0ef648ff014e:
js/texturing/layers.ts TextureLayer.getSaveCopy and js/texturing/textures.js.
"""
from pathlib import Path
import base64, copy, csv, hashlib, io, json, math, uuid
from PIL import Image, ImageDraw

V = Path(__file__).resolve().parents[1]
BASE = V.parent / 'v13'
SOURCE_COMMIT = '538d232454dfb7b5f6742d596ea104a00684c9c2'
MATERIAL_COMMIT = '4753a39e51f23083652e498e6a3a8cefe7af59e2'
BB_SOURCE = 'a9603c8f144de07ef2fad03102fe0ef648ff014e'
CODES = ('B-M2', 'B-F2')
FACES = ('north', 'east', 'south', 'west', 'up', 'down')
SKIN = (195, 155, 124, 255)
SHIRT = (49, 104, 109, 255)
TRIM = (218, 208, 175, 255)
TROUSERS = (62, 76, 96, 255)
SHOES = (40, 48, 59, 255)
INK = (51, 42, 39, 255)
CYAN = (20, 192, 210, 255)
FACE_COLORS = {'north':'#65b7e3','east':'#8ab77d','south':'#e5c76b',
               'west':'#d69bb8','up':'#d8dfe7','down':'#929cae'}

def sha(b): return hashlib.sha256(b).hexdigest()
def gitblob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def r(v): return round(float(v), 9)
def dims(e): return [r(b-a) for a,b in zip(e['from'],e['to'])]
def px(v): return max(1, int(math.floor(v+.5+1e-8)))
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL, 'LifeRP-v14-'+s))
def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
def png(im):
    b=io.BytesIO(); im.save(b,format='PNG',optimize=True); return b.getvalue()
def data_url(im): return 'data:image/png;base64,'+base64.b64encode(png(im)).decode()
def write_png(path, im): path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(png(im))
def face_size(a, f):
    w,h,d=a
    return {'north':[w,h],'south':[w,h],'east':[d,h],'west':[d,h],
            'up':[w,d],'down':[w,d]}[f]

def budgets(models):
    result={}
    for code,model in models.items():
        result[code]={}
        for e in model['elements']:
            actual=dims(e); integer=list(map(px,actual))
            result[code][e['name']]={f:([8,8] if e['name']=='head' and f=='north'
                                     else face_size(integer,f)) for f in FACES}
    return result

def pack(budget, names):
    """Pack readable six-face groups; 1px gutter BETWEEN every independent face."""
    groups={}
    for name in names:
        sizes={f:[max(budget[c].get(name,{}).get(f,[0,0])[a] for c in CODES)
                  for a in range(2)] for f in FACES}
        x=1; loc={}; top=max(sizes['up'][1],sizes['down'][1]); y=top+2
        for f in ('east','north','west','south'):
            w,h=sizes[f];loc[f]=[x,y,w,h];x+=w+1
        ux=loc['north'][0]
        loc['up']=[ux,1,*sizes['up']]
        loc['down']=[ux+sizes['up'][0]+1,1,*sizes['down']]
        width=max(x,loc['down'][0]+loc['down'][2]+1)
        height=y+max(sizes[f][1] for f in ('east','north','west','south'))+1
        groups[name]={'size':[width,height],'local_faces':loc}
    ordered=sorted(names,key=lambda n:(-groups[n]['size'][1],-groups[n]['size'][0],names.index(n)))
    candidates=[]
    for width in range(32,193,8):
        if width<max(g['size'][0] for g in groups.values()):continue
        x=y=rowh=0;positions={}
        for name in ordered:
            w,h=groups[name]['size']
            if x+w>width:y+=rowh;x=0;rowh=0
            positions[name]=[x,y];x+=w;rowh=max(rowh,h)
        height=int(math.ceil((y+rowh)/8)*8)
        if width/height>2 or height/width>2: continue
        candidates.append({'width':width,'height':height,'area':width*height,
                           'aspect':max(width/height,height/width),'positions':positions})
    chosen=min(candidates,key=lambda x:(x['area'],x['aspect'],max(x['width'],x['height']),x['width']))
    for name,group in groups.items():
        ox,oy=chosen['positions'][name];group['slot']=[ox,oy,*group['size']]
        group['faces']={f:[ox+p[0],oy+p[1],p[2],p[3]] for f,p in group.pop('local_faces').items()}
    return groups,[chosen['width'],chosen['height']], [{k:v for k,v in c.items() if k!='positions'} for c in candidates]

def signed_uv(x,y,w,h,f):
    # Keep the v13 Blockbench cube orientation: sides +/+, up -/-, down -/+.
    if f=='up': return [x+w,y+h,x,y]
    if f=='down': return [x+w,y,x,y+h]
    return [x,y,x+w,y+h]

def paste_local(target, patch, row):
    # Patch uses signed UV parameter coordinates; image placement keeps v13 flips.
    u0,v0,u1,v1=row['uv']
    if u1<u0:patch=patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if v1<v0:patch=patch.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    target.paste(patch,(min(u0,u1),min(v0,v1)))

def make_checker(rows, size, budget):
    out=Image.new('RGBA',size)
    for row in rows:
        w,h=row['width_px'],row['height_px'];f=row['face'];name=row['element']
        b=budget[name];dw=b['east'][0];ww=b['north'][0]
        ox={'east':0,'north':dw,'west':dw+ww,'south':dw+ww+b['west'][0],
            'up':dw,'down':dw+ww}.get(f,0)
        # The face patch is in signed UV coordinates; reverse flipped cap indices
        # so its source pattern agrees with the original box-net orientation.
        patch=Image.new('RGBA',(w,h))
        for yy in range(h):
            for xx in range(w):
                v=(xx+yy+ox)%2
                patch.putpixel((xx,yy),(205,215,224,255) if v==0 else (85,103,119,255))
        paste_local(out,patch,row)
    return out

def make_clothes(rows,size):
    im=Image.new('RGBA',size)
    for row in rows:
        name,f=row['element'],row['face'];w,h=row['width_px'],row['height_px']
        color=None
        if name in ('chest','abdomen') or name.startswith('breast_') or name.startswith('arm_'): color=SHIRT
        elif name=='pelvis' or name.startswith('leg_'): color=SHOES if name.endswith('_foot') else TROUSERS
        if color is None:continue
        p=Image.new('RGBA',(w,h),color);d=ImageDraw.Draw(p)
        # Closed 1px rings: exact same row on all four side faces of the same box.
        ring=name=='abdomen' or name.startswith('arm_') and name.endswith('_lower')
        if ring and f in ('north','east','south','west'):d.rectangle((0,h-1,w-1,h-1),fill=TRIM)
        if ring and f=='down':d.rectangle((0,0,w-1,h-1),fill=TRIM)
        if name=='chest' and f in ('north','up','south'):
            mid=w//2;front_start=max(1,mid-1);front_end=min(w-2,mid+1)
            # north's signed-U direction is opposite to up and south in the
            # Blockbench cube convention. Mirror the SAME physical X interval;
            # this is observable for the female even-width (6px) allocation.
            start,end=(front_start,front_end) if f=='north' else (w-1-front_end,w-1-front_start)
            d.rectangle((start,0,end,h-1 if f=='up' else 0),fill=TRIM)
        paste_local(im,p,row)
    return im

def native_layer(name, image, offset):
    return {'type':'pixel_layer','name':name,'parent_uuid':'','offset':offset,
            'scale':[1,1],'opacity':100,'visible':True,'blend_mode':'default',
            'width':image.width,'height':image.height,'data_url':data_url(image)}

def svg_atlas(path, groups, rows, size, title):
    scale=10; margin=40;width=size[0]*scale+margin*2;height=size[1]*scale+margin*2
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<rect width="100%" height="100%" fill="#f7f8fa"/>',
           f'<text x="{margin}" y="22" font-size="14" font-family="sans-serif">{title} | {size[0]} × {size[1]} px | 1px gaps</text>']
    for row in rows:
        x,y,x1,y1=row['uv_range'];w=x1-x;h=y1-y
        parts.append(f'<rect x="{margin+x*scale}" y="{margin+y*scale}" width="{w*scale}" height="{h*scale}" fill="{FACE_COLORS[row["face"]]}" stroke="#263348" stroke-width=".6"/>')
        for xx in range(x+1,x1):parts.append(f'<path d="M{margin+xx*scale},{margin+y*scale}v{h*scale}" stroke="#ffffff" stroke-opacity=".6" stroke-width=".4"/>')
        for yy in range(y+1,y1):parts.append(f'<path d="M{margin+x*scale},{margin+yy*scale}h{w*scale}" stroke="#ffffff" stroke-opacity=".6" stroke-width=".4"/>')
        label=f'{row["number"]}.{row["face"][0].upper()}'
        if w>=2 and h>=2:parts.append(f'<text x="{margin+(x+w/2)*scale}" y="{margin+(y+h/2)*scale+3}" font-size="7" text-anchor="middle" font-family="sans-serif" fill="#152033">{label}</text>')
    parts.append('</svg>');path.write_text('\n'.join(parts)+'\n')

def main():
    for folder in ['models','textures','layers','templates']:(V/folder).mkdir(exist_ok=True)
    models={c:json.loads((BASE/'models'/f'LifeRP_{c}_open_plain_v13.bbmodel').read_text()) for c in CODES}
    budget=budgets(models)
    names=[e['name'] for e in models['B-F2']['elements']]
    groups,atlas,candidates=pack(budget,names)
    allrows=[]; model_rows={};source_register=[];outputs=[];layer_registry=[]
    common_rows=[]
    for number,name in enumerate(names,1):
        for f in FACES:
            x,y,w,h=groups[name]['faces'][f]
            common_rows.append({'number':number,'element':name,'face':f,'uv_range':[x,y,x+w,y+h]})
    svg_atlas(V/'templates/common-slot-map.svg',groups,common_rows,atlas,'v14 common semantic slots')
    common=Image.new('RGBA',atlas);guide=Image.new('RGBA',atlas)
    for row in common_rows:
        ImageDraw.Draw(common).rectangle((row['uv_range'][0],row['uv_range'][1],row['uv_range'][2]-1,row['uv_range'][3]-1),fill=(255,255,255,255))
        ImageDraw.Draw(guide).rectangle((row['uv_range'][0],row['uv_range'][1],row['uv_range'][2]-1,row['uv_range'][3]-1),fill=FACE_COLORS[row['face']])
    write_png(V/'templates/common-slot-mask.png',common)
    write_png(V/'templates/common-slot-guide.png',guide)
    write_png(V/'templates/common-blank.png',Image.new('RGBA',atlas))
    face_images={k:Image.new('RGBA',(8,8)) for k in ('eyes','brows','mouth')}
    for p in [(2,3),(5,3)]:face_images['eyes'].putpixel(p,INK)
    for p in [(2,1),(5,1)]:face_images['brows'].putpixel(p,INK)
    for p in [(3,5),(4,5)]:face_images['mouth'].putpixel(p,(114,65,59,255))
    face_images={'face-base':Image.new('RGBA',(8,8),SKIN),**face_images}
    for name,im in face_images.items():write_png(V/'layers'/f'{name}-8x8.png',im)
    write_png(V/'layers/face-blank-8x8.png',Image.new('RGBA',(8,8)))
    faceflat=face_images['face-base'].copy()
    for name in ('eyes','brows','mouth'):faceflat.alpha_composite(face_images[name])
    write_png(V/'layers/face-composite-8x8.png',faceflat)
    for code,source in models.items():
        rows=[]
        for number,e in enumerate(source['elements'],1):
            actual=dims(e)
            for f in FACES:
                w,h=budget[code][e['name']][f];wu,hu=face_size(actual,f)
                x,y,sw,sh=groups[e['name']]['faces'][f]
                density=[r(w/wu),r(h/hu)];units=[r(wu/w),r(hu/h)]
                exception=('face_front_8x8' if e['name']=='head' and f=='north' else
                           'subunit_dimension' if min(wu,hu)<1 else
                           'integer_frame_resampling' if [w,h]!=[wu,hu] else 'none')
                row={'code':code,'number':number,'element':e['name'],'uuid':e['uuid'],'face':f,
                     'slot_id':e['name']+'.'+f,'width_u':wu,'height_u':hu,'width_px':w,'height_px':h,
                     'uv':signed_uv(x,y,w,h,f),'uv_range':[x,y,x+w,y+h],
                     'slot':[x,y,sw,sh], 'px_per_u':density,'u_per_px':units,
                     'stretch_ratio':units,'scale_change_pct':[r((u-1)*100) for u in units],
                     'anisotropy':r(max(density)/min(density)), 'exception':exception}
                rows.append(row)
        allrows.extend(rows);model_rows[code]=rows
        plain=Image.new('RGBA',atlas);skin=Image.new('RGBA',atlas)
        original_rgba=Image.open(io.BytesIO(base64.b64decode(source['textures'][0]['source'].split(',')[1]))).getpixel((0,0))
        mask=Image.new('RGBA',atlas);guide=Image.new('RGBA',atlas)
        for row in rows:
            a,b,c,d=row['uv_range'];rect=(a,b,c-1,d-1)
            ImageDraw.Draw(plain).rectangle(rect,fill=original_rgba)
            ImageDraw.Draw(skin).rectangle(rect,fill=SKIN)
            ImageDraw.Draw(mask).rectangle(rect,fill=(255,255,255,255))
            ImageDraw.Draw(guide).rectangle(rect,fill=FACE_COLORS[row['face']])
        write_png(V/'templates'/f'{code}-paintable.png',mask)
        write_png(V/'templates'/f'{code}-face-mask.png',mask)
        write_png(V/'templates'/f'{code}-uv-guide.png',guide)
        svg_atlas(V/'templates'/f'{code}-uv-map.svg',groups,rows,atlas,f'v14 {code} integer face map')
        checker=make_checker(rows,atlas,budget[code]);clothes=make_clothes(rows,atlas)
        face=next(rw for rw in rows if rw['element']=='head' and rw['face']=='north')
        offset=face['uv_range'][:2]
        layer_images=[('body-base',skin,[0,0]),('test-clothes',clothes,[0,0])]
        layer_images += [(name,im,offset) for name,im in face_images.items()]
        painted=Image.new('RGBA',atlas);native=[]
        for name,im,pos in layer_images:
            painted.alpha_composite(im,tuple(pos));native.append(native_layer(name,im,list(pos)))
            path=V/'layers'/f'{code}-{name}.png';write_png(path,im)
            layer_registry.append({'code':code,'texture_index':2,'layer_name':name,'path':str(path.relative_to(V)),
                                   'size':list(im.size),'offset':list(pos),'sha256':sha(path.read_bytes())})
            if list(im.size)==[8,8]:
                aligned=Image.new('RGBA',atlas);aligned.alpha_composite(im,tuple(pos))
                write_png(V/'layers'/f'{code}-{name}-atlas.png',aligned)
        seam=Image.new('RGBA',atlas)
        for row in rows:
            w,h=row['width_px'],row['height_px'];p=Image.new('RGBA',(w,h),(215,218,222,255))
            if row['face'] in ('north','east','south','west'):
                yy=(h-1)//2;ImageDraw.Draw(p).rectangle((0,yy,w-1,yy),fill=CYAN)
            paste_local(seam,p,row)
        teximages={'plain':plain,'checker':checker,'painted':painted,'seam':seam}
        textures=[]
        for i,(name,im) in enumerate(teximages.items()):
            filename=f'{code}-{name}-{atlas[0]}x{atlas[1]}.png';write_png(V/'textures'/filename,im)
            tex=copy.deepcopy(source['textures'][0])
            tex.update({'name':filename,'uuid':uid(code+'-'+name),'id':str(i),
                        'width':atlas[0],'height':atlas[1],'uv_width':atlas[0],'uv_height':atlas[1],
                        'layers_enabled':name=='painted','source':data_url(im),'internal':True,'mode':'bitmap'})
            if name=='painted':tex['layers']=native
            textures.append(tex)
        mapping={(rw['element'],rw['face']):rw for rw in rows}
        for pose in ('open','relaxed_down'):
            p=BASE/'models'/f'LifeRP_{code}_{pose}_plain_v13.bbmodel';raw=p.read_bytes();original=json.loads(raw)
            source_register.append({'code':code,'pose':pose,'source':str(p.relative_to(V.parent)),
                                    'source_commit':SOURCE_COMMIT,'material_commit':MATERIAL_COMMIT,
                                    'sha256':sha(raw),'git_blob':gitblob(raw)})
            for mode in ('plain','checker','painted'):
                data=copy.deepcopy(original)
                data['name']=f'LifeRP {code} v14 {pose} {mode} - integer UV / face 8x8'
                data['model_identifier']=f'liferp_{code.lower().replace("-","_")}_v14_{pose}_{mode}'
                data['resolution']={'width':atlas[0],'height':atlas[1]};data['textures']=copy.deepcopy(textures)
                for e in data['elements']:
                    for f in FACES:
                        e['faces'][f]['uv']=mapping[(e['name'],f)]['uv']
                        e['faces'][f]['texture']=('plain','checker','painted').index(mode)
                        e['faces'][f].pop('rotation',None)
                p=V/'models'/f'LifeRP_{code}_{pose}_{mode}_v14.bbmodel';write_json(p,data)
                outputs.append({'path':str(p.relative_to(V)),'sha256':sha(p.read_bytes()),'code':code,'pose':pose,
                                'mode':mode,'source_sha256':sha(raw),'geometry_changed':False})
    write_json(V/'layers/manifest.json',{'edition':'v14','native_layer_order':'bottom_to_top',
          'native_schema_source':f'https://github.com/JannisX11/blockbench/blob/{BB_SOURCE}/js/texturing/layers.ts',
          'composition_source':f'https://github.com/JannisX11/blockbench/blob/{BB_SOURCE}/js/texturing/textures.js',
          'atlas':atlas,'face_grid':[8,8],'entries':layer_registry})
    write_json(V/'uv-layout.json',{'edition':'v14','source_commit':SOURCE_COMMIT,'material_commit':MATERIAL_COMMIT,
          'atlas':atlas,'face_budget_policy':'nearest integer per existing cube axis, half up, minimum 1; head.north=8x8 only',
          'allocation_before_packing':True,'minimum_gap_px':1,'common_slots':groups,
          'packing_candidates':candidates,'models':{c:{'atlas':atlas,'cube_count':len(models[c]['elements']),
          'face_count':len(model_rows[c]),'face_rows':model_rows[c]} for c in CODES}})
    write_json(V/'uv-faces.json',allrows)
    fields=['code','number','element','uuid','face','slot_id','width_u','height_u','width_px','height_px',
            'u0','v0','u1','v1','px_per_u_x','px_per_u_y','u_per_px_x','u_per_px_y','scale_change_pct_x',
            'scale_change_pct_y','anisotropy','exception']
    with (V/'uv-faces.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for row in allrows:
            vals=[row[k] for k in fields[:10]]+row['uv']+row['px_per_u']+row['u_per_px']+row['scale_change_pct']+[row['anisotropy'],row['exception']]
            writer.writerow(dict(zip(fields,vals)))
    write_json(V/'source-register.json',source_register)
    stats={c:{'cube_count':len(models[c]['elements']),'face_count':len(model_rows[c]),
              'pixel_area':sum(x['width_px']*x['height_px'] for x in model_rows[c]),
              'integer_allocation_exception_faces':sum(x['exception']!='none' for x in model_rows[c]),
              'density_min':min(min(x['px_per_u']) for x in model_rows[c]),
              'density_max':max(max(x['px_per_u']) for x in model_rows[c])} for c in CODES}
    write_json(V/'model-generation.json',{'edition':'v14','source_commit':SOURCE_COMMIT,'models':outputs,
              'atlas':atlas,'unique_faces':len(allrows),'geometry_changed':False,'statistics':stats,
              'layer_manifest':'layers/manifest.json','texture_modes':['plain','checker','painted','seam'],
              'common_template_slots':len(common_rows),'unused_common_slots_B_M2':12})
    print(json.dumps({'atlas':atlas,'models':len(outputs),'faces':len(allrows),'statistics':stats},ensure_ascii=False))

if __name__=='__main__':main()
