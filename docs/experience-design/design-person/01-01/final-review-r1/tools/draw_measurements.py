#!/usr/bin/env python3
"""Three precise, same-scale measurement plates from saved BBModels.

Only transparent exact-geometry renders and measurement annotations are
composited. Every annotation point is projected through render_final's camera
basis. The input models are never edited.
"""
from __future__ import annotations
import json, math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from measure_models import HERE, REPO, read, write, sha, resolve, points, point, elements
from render_final import render_model, camera_basis

W,H=3200,2000
BG='#f8fafc';INK='#172b45';MUTED='#516278';BLUE='#2073af';TEAL='#008477';PURPLE='#7850a6';LINE='#cdd8e4'
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(n,bold=False):return ImageFont.truetype(BOLD if bold else FONT,n)
def text(d,xy,s,size=32,fill=INK,bold=False,anchor=None):d.text(xy,s,font=font(size,bold),fill=fill,anchor=anchor)
def lines(d,xy,items,size=30,gap=14,fill=INK):
    x,y=xy
    for s in items:text(d,(x,y),s,size,fill);y+=size+gap
def arrow(d,a,b,color=BLUE,width=3,heads='both',head=12):
    a=np.asarray(a,float);b=np.asarray(b,float);d.line([tuple(a),tuple(b)],fill=color,width=width)
    q=b-a;n=np.linalg.norm(q)
    if n<1e-8:return
    q=q/n;perp=np.array([-q[1],q[0]])
    if heads in ('both','start'):d.polygon([tuple(a),tuple(a+q*head+perp*head*.45),tuple(a+q*head-perp*head*.45)],fill=color)
    if heads in ('both','end'):d.polygon([tuple(b),tuple(b-q*head+perp*head*.45),tuple(b-q*head-perp*head*.45)],fill=color)
def project(p,v,offset=(0,0)):
    r,u,n=camera_basis(v['direction']);q=np.asarray(p)-v['center'];scale=v['height']/v['span']
    return np.array([v['width']/2+q@r*scale+offset[0],v['height']/2-q@u*scale+offset[1]])
def dot(d,p,color=BLUE,radius=6):
    x,y=p;d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color,outline='white',width=2)
def new_plate(title,subtitle):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    text(d,(70,35),title,56,bold=True)
    text(d,(72,116),subtitle,31,MUTED)
    d.line((70,175,W-70,175),fill=LINE,width=3)
    return im,d
def panel(d,left,label):
    d.rounded_rectangle((left,210,left+745,1790),radius=20,fill='white',outline=LINE,width=2)
    text(d,(left+28,231),label,38,bold=True)
def load_all():
    cs={c['id']:c for c in read(HERE/'data/cases.json')['cases']}
    ms={c['id']:c for c in read(HERE/'data/measurements.json')['values']}
    return cs,ms
def job_render(job):
    rec=render_model(resolve(job['model_path']),HERE/job['output'],job['view'],supersample=1)
    return {'id':job['id'],**rec}
def build_jobs(cs):
    jobs=[]
    for sex in ['M','F']:
        cid=sex+'-standard'
        for name,direction in [('front',[0,0,-1]),('side',[1,0,0])]:
            jobs.append({'id':cid+'-standing-'+name,'model_path':cs[cid]['models']['measurement'],
                'output':'renders/measure/'+cid+'-standing-'+name+'.png',
                'view':{'name':name,'direction':direction,'center':[0,15.3,0],'span':34.,'width':480,'height':1200}})
    for cid in ['M-standard','F-standard','M-flesh-high','F-flesh-high']:
        jobs.append({'id':cid+'-seat','model_path':cs[cid]['models']['seat'],
            'output':'renders/measure/'+cid+'-seat.png',
            'view':{'name':'side','direction':[1,0,0],'center':[0,12,-3.4],'span':28.,'width':520,'height':1100}})
    for sex in ['M','F']:
        cid=sex+'-standard';mp=resolve(cs[cid]['models']['measurement']);es=elements(read(mp))
        for side in ['R','L']:
            names=[n for n in es if n.startswith('hand_'+side+'_')]
            p=np.vstack([points(es[n]) for n in names]);center=(p.min(0)+p.max(0))/2
            jobs.append({'id':cid+'-hand-'+side,'model_path':str(mp.relative_to(REPO)),
                'output':'renders/measure/'+cid+'-hand-'+side+'.png',
                'view':{'name':'oblique','direction':[.8,.22,-1.],'center':center.tolist(),'span':6.,'width':600,'height':800,'selected_names':names}})
    return jobs

def standing(cs,ms,jobs):
    im,d=new_plate('測定直立｜全高・肩・目線・腰・股下','1ブロック＝1m＝16u ｜ 原点 (0,0,0)、床 Y=0、+Y上／−Z前／+X本人の右。全4図は同縮尺・同照明。')
    annotations=[]
    for i,(cid,viewname) in enumerate([('M-standard','front'),('M-standard','side'),('F-standard','front'),('F-standard','side')]):
        left=70+i*770;row=ms[cid];job=jobs[cid+'-standing-'+viewname];v=job['view'];origin=(left+115,320)
        label=('男性 B-M2 v16' if cid.startswith('M') else '女性 B-F2 v17＋v09')+'｜'+('正面' if viewname=='front' else '真横')
        panel(d,left,label)
        pic=Image.open(HERE/job['output']).convert('RGBA');im.paste(pic,origin,pic);d=ImageDraw.Draw(im)
        floor=project([0,0,0],v,origin);d.line((left+30,floor[1],left+715,floor[1]),fill=MUTED,width=3)
        dot(d,floor,INK,6);text(d,(left+30,floor[1]+14),'床・原点 Y=0',28,MUTED)
        height=row['height_or_length_u'];topp=project([0,height,0],v,origin)
        ax=left+65;arrow(d,(ax,topp[1]),(ax,floor[1]),BLUE,4)
        d.line((ax-8,topp[1],topp[0],topp[1]),fill=BLUE,width=2)
        d.line((ax-8,floor[1],floor[0],floor[1]),fill=BLUE,width=2)
        text(d,(left+27,286),'全高 '+f'{height:.2f}u / {height/16:.3f}m',29,BLUE,bold=True)
        model=read(resolve(cs[cid]['models']['measurement']));es=elements(model)
        points_now=[('肩',np.array(es['arm_L_upper' if viewname=='front' else 'arm_R_upper']['origin']),row['shoulder_height_R_u']),
                    ('目線',np.array(row['eye_reference_xyz_u']),row['eye_reference_height_u']),
                    ('腰',np.array([0,row['waist_height_u'],0]),row['waist_height_u']),
                    ('股下',np.array([0,row['design_inseam_u'],0]),row['design_inseam_u'])]
        for name,world,val in points_now:
            q=project(world,v,origin);end=left+625
            label_y=q[1]+({'腰':-22,'股下':22}.get(name,0))
            d.line([tuple(q),(end-35,q[1]),(end,label_y)],fill=TEAL,width=3);dot(d,q,TEAL,6)
            text(d,(end+8,label_y-23),name,28,TEAL,bold=True)
            text(d,(end+8,label_y+12),f'{val:.3f}u',25,TEAL)
            annotations.append({'case':cid,'view':viewname,'name':name,'world_xyz_u':world.tolist(),'figure_pixel':q.tolist(),'label_y':float(label_y),'value_u':val})
        if viewname=='side':
            q=project(row['eye_reference_xyz_u'],v,origin);end=project(np.array(row['eye_reference_xyz_u'])+np.array([0,0,-2.2]),v,origin)
            arrow(d,q,end,TEAL,3,heads='end',head=10)
        lines(d,(left+28,1555),[
            f'肩高 {row["shoulder_height_R_u"]:.3f}u / {row["shoulder_height_R_u"]/16:.4f}m',
            f'目線 {row["eye_reference_height_u"]:.4f}u / {row["eye_reference_height_u"]/16:.4f}m',
            f'腰高 {row["waist_height_u"]:.3f}u / {row["waist_height_u"]/16:.4f}m',
            f'股下 {row["design_inseam_u"]:.3f}u / {row["design_inseam_u"]/16:.4f}m'],29,gap=11)
    lines(d,(80,1830),['目線は空顔8×8の上から3.5/8行。肩高は保存された上腕支点、腰高は腰箱上面、股下は腰箱下面。',
                         'すべて模型の設計測定値。人物の実測平均や人体計測の肩峰高・股下へ読み替えない。mへの換算はu÷16。'],32,gap=14,fill=MUTED)
    out=HERE/'figures/measurement-standing.png';out.parent.mkdir(exist_ok=True);im.save(out,optimize=True)
    return {'figure':str(out.relative_to(HERE)),'annotations':annotations}

def seated(cs,ms,jobs):
    im,d=new_plate('静的座高｜太もも下面の測定平面から頭頂まで','保存された座位原本（腕T）をそのまま読む。全4図は同縮尺・同照明。単位u、÷16でm。')
    ann=[];land={x['case_id']:x for x in read(HERE/'data/seat-figure-landmarks.json')['cases']}
    for i,cid in enumerate(['M-standard','F-standard','M-flesh-high','F-flesh-high']):
        left=70+i*770;label=('男性' if cid[0]=='M' else '女性')+'｜'+('標準' if cid.endswith('standard') else '高脂肪')+'・真横'
        panel(d,left,label);job=jobs[cid+'-seat'];v=job['view'];origin=(left+112,320)
        pic=Image.open(HERE/job['output']).convert('RGBA');im.paste(pic,origin,pic);d=ImageDraw.Draw(im)
        r=land[cid];surface=r['thigh_reference_plane_y_u'];top=r['head_top_y_u'];height=r['static_sitting_height_u']
        floor=project([0,0,0],v,origin);base=project([0,surface,0],v,origin);head=project([0,top,0],v,origin)
        d.line((left+30,floor[1],left+715,floor[1]),fill=MUTED,width=3);text(d,(left+30,floor[1]+10),'床 Y=0',26,MUTED)
        d.line((left+42,base[1],left+700,base[1]),fill=TEAL,width=4);dot(d,base,TEAL,6)
        d.line((left+65,head[1],head[0],head[1]),fill=BLUE,width=2);dot(d,head,BLUE,6)
        arrow(d,(left+65,head[1]),(left+65,base[1]),BLUE,4)
        mid=(head[1]+base[1])/2
        d.rounded_rectangle((left+12,mid-45,left+112,mid+46),radius=8,fill='white')
        text(d,(left+18,mid-40),'座高',28,BLUE,bold=True);text(d,(left+18,mid+2),f'{height:.2f}',28,BLUE,bold=True)
        text(d,(left+28,1460),'太もも下面の測定平面',32,TEAL,bold=True)
        lines(d,(left+28,1520),[f'下面 Y={surface:.3f}u',f'頭頂 Y={top:.3f}u',f'座高 {height:.3f}u = {height/16:.5f}m'],31,gap=14)
        ann.append({'case':cid,'thigh_plane_y_u':surface,'head_top_y_u':top,'sitting_height_u':height,'plane_figure_y':float(base[1]),'head_figure_pixel':head.tolist()})
    lines(d,(80,1830),['青い矢印は静的座高。緑線は回転後の両太もも頂点の最小Yであり、実際の椅子の座面ではない。',
                         '椅子・服との接触、沈み込み、支持荷重、立ち座りの動作は未検証。高脂肪の差は太もも厚と保存座位の配置を含む。'],32,gap=14,fill=MUTED)
    out=HERE/'figures/measurement-seated.png';im.save(out,optimize=True)
    return {'figure':str(out.relative_to(HERE)),'annotations':ann}

def hands(cs,ms,jobs):
    im,d=new_plate('手の静的基準｜手首・掌中心・掌の局所north面中心','男女標準の左右手を、同じ斜め方向・同縮尺・同照明で投影。手だけを表示し、原本の形状は変更していない。')
    ann=[]
    for i,(cid,side) in enumerate([('M-standard','R'),('M-standard','L'),('F-standard','R'),('F-standard','L')]):
        left=70+i*770;label=('男性' if cid[0]=='M' else '女性')+'｜本人の'+('右手' if side=='R' else '左手')
        panel(d,left,label);job=jobs[cid+'-hand-'+side];v=job['view'];origin=(left+75,320)
        pic=Image.open(HERE/job['output']).convert('RGBA');im.paste(pic,origin,pic);d=ImageDraw.Draw(im)
        row=ms[cid]
        info=[('W','手首',row['hand_'+side+'_wrist_xyz_u'],BLUE),
              ('C','掌中心',row['hand_'+side+'_palm_center_xyz_u'],TEAL),
              ('N','掌north面',row['hand_'+side+'_palm_front_reference_xyz_u'],PURPLE)]
        for k,(letter,label,p,color) in enumerate(info):
            q=project(p,v,origin);anchor=np.array([left+35,420+k*120.])
            d.line((anchor[0]+45,anchor[1]+20,q[0],q[1]),fill=color,width=3);dot(d,q,color,8)
            d.rounded_rectangle((anchor[0]-4,anchor[1]-3,anchor[0]+46,anchor[1]+52),radius=9,fill='white',outline=color,width=3)
            text(d,(anchor[0]+8,anchor[1]),letter,34,color,bold=True)
            y=1180+k*145;text(d,(left+28,y),letter+'  '+label,33,color,bold=True)
            text(d,(left+28,y+50),'('+', '.join(f'{x:.3f}' for x in p)+') u',31)
            ann.append({'case':cid,'side':side,'name':letter,'world_xyz_u':p,'figure_pixel':q.tolist()})
        # Shared camera projection of world-axis directions, fixed 0.6 u length.
        base=np.array([left+605,1650.]);r,u,n=camera_basis(v['direction'])
        for label,axis,color in [('+X',np.array([1,0,0]),BLUE),('+Y',np.array([0,1,0]),TEAL),('−Z',np.array([0,0,-1]),PURPLE)]:
            dv=np.array([axis@r,-axis@u])*100;end=base+dv
            arrow(d,base,end,color,3,heads='end',head=10);text(d,end+np.array([3,-22]),label,24,color,bold=True)
    lines(d,(80,1830),['Wは手首支点、Cは掌の全8頂点の中心、Nは掌の局所north面中心を実回転した点。座標は身体原点からのu。',
                         '内部にある基準点も注記として透視表示。道具位置・服へ渡す静的基準であり、握り・持ち物との実接触の合格ではない。'],32,gap=14,fill=MUTED)
    out=HERE/'figures/measurement-hands.png';im.save(out,optimize=True)
    return {'figure':str(out.relative_to(HERE)),'annotations':ann}

def main():
    cs,ms=load_all();jobs=build_jobs(cs)
    with ProcessPoolExecutor(max_workers=2) as pool:records=list(pool.map(job_render,jobs))
    clipped=[r['id'] for r in records if r['clipped_vertex_count']]
    if clipped:raise ValueError('Measurement model clipped: '+str(clipped))
    by={j['id']:j for j in jobs}
    figures=[standing(cs,ms,by),seated(cs,ms,by),hands(cs,ms,by)]
    for f in figures:f['sha256']=sha(HERE/f['figure']);f['pixel_size']=[W,H]
    write(HERE/'data/measurement-figure-audit.json',{'version':'P01-01-FINAL-REVIEW-R1',
        'method':'exact saved geometry ray render; annotation points projected with identical camera basis; models unmodified',
        'render_records':records,'figures':figures,'clipped_vertices_total':sum(r['clipped_vertex_count'] for r in records),
        'visual_review':'pending'})
    print(json.dumps({'figures':[f['figure'] for f in figures],'renders':len(records),'clipped_vertices':0}))

if __name__=='__main__':main()
