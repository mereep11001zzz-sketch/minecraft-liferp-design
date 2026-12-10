"""Revise only abdomen X bounds from v12 and assign exact, fractional Box-layout face UVs.

No geometry rounding. Padding slots are integer; all face spans remain measured u.
The Generic format's automatic Box UV is deliberately disabled because it floors
dimensions. PNG bitmap size and UV logical size are both 64 x 64.
"""
from pathlib import Path
import base64, copy, csv, hashlib, io, json, math, uuid
from PIL import Image

V = Path(__file__).resolve().parents[1]
BASE = V.parent / 'v12'
SOURCE_COMMIT = '68b182958adf3c4fba3b974786761c19cfea1fc6'
ATLAS = 64
FACE_ORDER = ('north', 'east', 'south', 'west', 'up', 'down')
WIDTHS = {'B-M2': (5.9, 5.3, 5.5), 'B-F2': (5.7, 5.1, 5.3)}
EPS = 1e-8

def digest(b): return hashlib.sha256(b).hexdigest()
def rounded(v): return round(float(v), 9)
def sizes(e): return [rounded(b-a) for a,b in zip(e['from'], e['to'])]
def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')

def box_faces(w,h,d,U,V):
    return {k:list(map(rounded,vals)) for k,vals in {
        'east': [U,V+d,U+d,V+d+h],
        'north': [U+d,V+d,U+d+w,V+d+h],
        'west': [U+d+w,V+d,U+2*d+w,V+d+h],
        'south': [U+2*d+w,V+d,U+2*d+2*w,V+d+h],
        'up': [U+d+w,V+d,U+d,V],
        'down': [U+d+2*w,V,U+d+w,V+d],
    }.items()}

def pack(elements):
    slots=[]
    for e in elements:
        w,h,d=sizes(e)
        slots.append((e['name'], math.ceil(2*(w+d)-EPS)+2, math.ceil(h+d-EPS)+2))
    x=y=row_h=0
    result={}
    dims={e['name']:sizes(e) for e in elements}
    for name,w,h in sorted(slots, key=lambda q:(-q[2],-q[1],q[0])):
        if x+w>ATLAS: y+=row_h; x=0; row_h=0
        # Align the north face's upper-left to a whole texel. The entire Box net
        # shifts by less than 1 px; no face size changes and no geometry moves.
        d=dims[name][2]
        shift=rounded(math.ceil(d-EPS)-d)
        result[name]={'origin':[rounded(x+1+shift),rounded(y+1+shift)], 'slot':[x,y,w,h],
                      'north_grid_aligned':True}
        x+=w; row_h=max(row_h,h)
    assert y+row_h <= ATLAS, (y+row_h,ATLAS)
    return result

def cells(a,b):
    lo,hi=sorted((a,b))
    return (max(0,math.floor(hi+EPS)-math.ceil(lo-EPS)),
            max(0,math.ceil(hi-EPS)-math.floor(lo+EPS)))

def texture_png(mode, rgb):
    im=Image.new('RGBA',(ATLAS,ATLAS),rgb)
    if mode=='checker':
        px=im.load()
        for y in range(ATLAS):
            for x in range(ATLAS): px[x,y]=(210,218,224,255) if (x+y)%2==0 else (92,108,123,255)
    b=io.BytesIO();im.save(b,format='PNG',optimize=True)
    return b.getvalue()

def run():
    (V/'models').mkdir(parents=True,exist_ok=True)
    (V/'textures').mkdir(exist_ok=True)
    source_register=[]; changes=[]; uv_models={}; all_rows=[]; outputs=[]
    for code,(old_width,new_width,waist_width) in WIDTHS.items():
        base_open=json.loads((BASE/'models'/f'LifeRP_{code}_open_v12.bbmodel').read_text())
        elements=copy.deepcopy(base_open['elements'])
        ab=next(e for e in elements if e['name']=='abdomen')
        assert abs(sizes(ab)[0]-old_width)<EPS
        center=(ab['from'][0]+ab['to'][0])/2
        ab['from'][0]=rounded(center-new_width/2); ab['to'][0]=rounded(center+new_width/2)
        placements=pack(elements)
        texture0=base_open['textures'][0]
        rgba=Image.open(io.BytesIO(base64.b64decode(texture0['source'].split(',')[1]))).getpixel((0,0))
        pngs={mode:texture_png(mode,rgba) for mode in ('plain','checker')}
        for mode,blob in pngs.items():
            (V/'textures'/f'{code}-{mode}-64.png').write_bytes(blob)
        boxes=[]
        for number,e in enumerate(elements,1):
            w,h,d=sizes(e); U,T=placements[e['name']]['origin']; faces=box_faces(w,h,d,U,T)
            box={'number':number,'name':e['name'],'uuid':e['uuid'],'dimensions':[w,h,d],
                 **placements[e['name']], 'net_dimensions':[rounded(2*(w+d)),rounded(h+d)],'faces':faces}
            boxes.append(box)
            expected={'north':[w,h],'south':[w,h],'east':[d,h],'west':[d,h],'up':[w,d],'down':[w,d]}
            for face in FACE_ORDER:
                uv=faces[face]; cx,tx=cells(uv[0],uv[2]);cy,ty=cells(uv[1],uv[3])
                dims=expected[face]
                row={'code':code,'number':number,'element':e['name'],'face':face,
                     'dimensions':dims,'uv_footprint':dims,'uv':uv,
                     'uv_range':[min(uv[0],uv[2]),min(uv[1],uv[3]),max(uv[0],uv[2]),max(uv[1],uv[3])],
                     'complete_cells':[cx,cy],'touched_cells':[tx,ty],
                     'complete_cell_count':cx*cy,'touched_cell_count':tx*ty,
                     'partial_cell_count':tx*ty-cx*cy,
                     'short_axis_below_one':min(dims)<1-EPS,
                     'noninteger_dimensions':any(abs(x-round(x))>EPS for x in dims),
                     'density_px_per_u':[1,1]}
                all_rows.append(row)
        uv_models[code]={'atlas':[ATLAS,ATLAS],'boxes':boxes,'cube_count':len(boxes)}
        for pose in ('open','relaxed_down'):
            source=BASE/'models'/f'LifeRP_{code}_{pose}_v12.bbmodel'
            raw=source.read_bytes(); old=json.loads(raw)
            source_register.append({'code':code,'pose':pose,'path':str(source.relative_to(V.parent)),
                                    'sha256':digest(raw),'source_commit':SOURCE_COMMIT,
                                    'git_blob':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()})
            for mode in ('plain','checker'):
                data=copy.deepcopy(old)
                data['name']=f'LifeRP {code} v13 {pose} {mode} - fractional Box-layout UV'
                data['model_identifier']=f'liferp_{code.lower().replace("-","_")}_v13_{pose}_{mode}'
                data['meta']['box_uv']=False
                data['resolution']={'width':ATLAS,'height':ATLAS}
                data['textures']=[]
                for tmode in ('plain','checker'):
                    tex=copy.deepcopy(texture0)
                    tex.update({'name':f'{code}-{tmode}-64.png','uuid':str(uuid.uuid5(uuid.NAMESPACE_URL,f'LifeRP-v13-{code}-{tmode}')),
                                'id':str(len(data['textures'])),'width':ATLAS,'height':ATLAS,
                                'uv_width':ATLAS,'uv_height':ATLAS,'source':'data:image/png;base64,'+base64.b64encode(pngs[tmode]).decode()})
                    data['textures'].append(tex)
                for e in data['elements']:
                    original=next(x for x in old['elements'] if x['uuid']==e['uuid'])
                    if e['name']=='abdomen':
                        center=(e['from'][0]+e['to'][0])/2
                        e['from'][0]=rounded(center-new_width/2); e['to'][0]=rounded(center+new_width/2)
                        if mode=='plain':
                            changes.append({'code':code,'pose':pose,'uuid':e['uuid'],'element':'abdomen',
                                            'before_from':original['from'],'after_from':e['from'],
                                            'before_to':original['to'],'after_to':e['to'],
                                            'before_width':old_width,'after_width':new_width,'waist_width':waist_width})
                    ref=next(x for x in boxes if x['name']==e['name'])
                    assert sizes(e)==ref['dimensions'],(code,pose,e['name'],sizes(e),ref['dimensions'])
                    e['box_uv']=False; e['autouv']=0
                    for face in FACE_ORDER:
                        e['faces'][face]['uv']=ref['faces'][face]
                        e['faces'][face]['texture']=0 if mode=='plain' else 1
                        e['faces'][face].pop('rotation',None)
                target=V/'models'/f'LifeRP_{code}_{pose}_{mode}_v13.bbmodel'
                write_json(target,data)
                outputs.append({'path':str(target.relative_to(V)), 'sha256':digest(target.read_bytes()),
                                'source':str(source.relative_to(V.parent)), 'source_sha256':digest(raw),
                                'code':code,'pose':pose,'display':mode})
    write_json(V/'source-register.json',source_register)
    write_json(V/'geometry-changes.json',changes)
    write_json(V/'uv-layout.json',{'edition':'v13','source_commit':SOURCE_COMMIT,
                                  'mode':'per-face exact Box layout; automatic box_uv disabled',
                                  'scale':'1 m = 16 u; 1 u = 1 bitmap pixel',
                                  'models':uv_models})
    write_json(V/'uv-faces.json',all_rows)
    with (V/'uv-faces.csv').open('w',newline='') as stream:
        fields=['code','number','element','face','width_u','height_u','footprint_width_px','footprint_height_px',
                'u0','v0','u1','v1','full_columns','full_rows','full_cells','touched_columns','touched_rows',
                'touched_cells','partial_cells','short_axis_below_1u','density_x','density_y']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for r in all_rows:
            writer.writerow(dict(zip(fields,[r['code'],r['number'],r['element'],r['face'],
               *r['dimensions'],*r['uv_footprint'],*r['uv'],*r['complete_cells'],r['complete_cell_count'],
               *r['touched_cells'],r['touched_cell_count'],r['partial_cell_count'],r['short_axis_below_one'],1,1])))
    write_json(V/'model-generation.json',{'source_commit':SOURCE_COMMIT,'models':outputs,
               'geometry_changes':len(changes),'atlas_pixels':[ATLAS,ATLAS], 'faces_unique':len(all_rows)})
    print(json.dumps({'models':len(outputs),'geometry_changed_cubes':len(changes),'face_rows':len(all_rows),'atlas':[ATLAS,ATLAS]}))

if __name__=='__main__': run()
