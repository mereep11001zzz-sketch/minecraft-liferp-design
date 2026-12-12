"""Render the unchanged models missing images and the current UV/hand evidence."""
from pathlib import Path
import json, sys, hashlib, math
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
import numpy as np

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
R1=HERE.with_name('final-review-r1')
sys.path.insert(0,str(R1/'tools'))
import render_final as render
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def r1path(p):return p if p.startswith('docs/') else str((R1/p).resolve().relative_to(REPO))

def draw_panel(name,title,items,cols=3):
    w,h=2400,1660
    im=Image.new('RGB',(w,h),'#f7fafb');d=ImageDraw.Draw(im)
    ft=ImageFont.truetype(FONT,39);fl=ImageFont.truetype(FONT,28);fs=ImageFont.truetype(FONT,22)
    d.text((34,20),title,font=ft,fill='#163c45')
    rows=math.ceil(len(items)/cols);cw=(w-56)//cols;ch=(h-140)//rows
    for i,item in enumerate(items):
        x=28+(i%cols)*cw;y=90+(i//cols)*ch
        d.rectangle((x,y,x+cw-12,y+ch-15),fill='white',outline='#c5d5dc',width=2)
        d.text((x+15,y+10),item['label'],font=fl,fill='#153e48')
        d.text((x+15,y+52),item.get('detail',''),font=fs,fill='#45616b')
        pic=Image.open(REPO/item['image']).convert('RGBA');pic.thumbnail((cw-35,ch-112),Image.Resampling.LANCZOS)
        im.paste(pic,(x+(cw-12-pic.width)//2,y+95+(ch-112-pic.height)//2),pic)
    path=HERE/'figures'/name;im.save(path)
    return {'image':str(path.relative_to(REPO)),'title_ja':title,'sha256':sha(path),'models':list(dict.fromkeys(x['model'] for x in items)),
            'case_ids':list(dict.fromkeys(x['case_id'] for x in items)),'tiles':items,'image_editing':'Layout only; exact saved-model renders; no geometric retouch.'}

def work(job):
    p=HERE/'renders'/(job['id']+'.png')
    render.render_model(REPO/job['model'],p,job['view'],job.get('variant','plain'))
    return str(p.relative_to(REPO))

def main():
    cases={c['id']:c for c in read(R1/'data/cases.json')['cases']}
    bust=read(HERE/'data/bust-cases.json')['cases']
    jobs=[];body=[];hands=[];uv=[]
    for ident in ['M-lean','F-lean','F-flesh-high']:
        model=r1path(cases[ident]['models']['measurement'])
        for v,ja in [('front','正面'),('side','真横')]:
            name='supplement-'+ident+'-'+v
            jobs.append({'id':name,'model':model,'view':{'name':v,'center':[0,16,0],'span':34,'width':600,'height':900}})
            body.append({'case_id':ident,'label':ident+' / '+ja,'detail':'R1原本を保持・不足していた個別図','model':model,'image':str((HERE/'renders'/(name+'.png')).relative_to(REPO))})
    for ident in ['M-standard','F-standard']:
        model=r1path(cases[ident]['models']['measurement']);m=read(REPO/model)
        names=[e['name'] for e in m['elements'] if e['name'].startswith('hand_R_') or e['name']=='arm_R_lower']
        for v,ja in [('side','真横'),('oblique','斜め')]:
            name='supplement-hand-'+ident+'-'+v
            jobs.append({'id':name,'model':model,'view':{'name':v,'center':[5.5,14.8,0],'span':12,'width':720,'height':720,'selected_names':names}})
            hands.append({'case_id':ident,'label':ident+' / '+ja,'detail':'右前腕・掌・5指 / 同じ12uの画角','model':model,'image':str((HERE/'renders'/(name+'.png')).relative_to(REPO))})
    for c in bust:
        model=c['models']['measurement'];m=read(REPO/model);ch=next(e for e in m['elements'] if e['name']=='chest')
        center=(np.array(ch['from'])+ch['to'])/2
        names=['chest','breast_R','breast_L']
        name='supplement-uv-'+c['id']
        jobs.append({'id':name,'model':model,'variant':'line','view':{'name':'oblique','center':center.tolist(),'span':8.2,'width':720,'height':720,'selected_names':names}})
        uv.append({'case_id':c['id'],'label':c['id'].replace('bust-',''),'detail':'保存面UVの1px線 / 同じ8.2uの画角','model':model,'image':str((HERE/'renders'/(name+'.png')).relative_to(REPO))})
    save(HERE/'data/supplement-render-jobs.json',{'jobs':jobs})
    with ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(work,jobs))
    figs=[]
    for name,title,items,cols,crit,note in [
        ('supplement-body.png','保存原本3ケース / 個別の正面と真横',[body[i] for i in [0,2,4,1,3,5]],3,[3],'R1に個別の測定直立画像がなかった3ケースを、原本の変更なしで補った。'),
        ('supplement-hands.png','標準素体 / 前腕・掌・5指の接続',hands,2,[1],'親指を含む5指と掌の接続。男性の掌と手首の4頂点一致はstandard-geometry-audit.jsonに記録。'),
        ('supplement-uv-current.png','追加胸6ケース / 現行面UVの1px線',uv,3,[6],'全身寸法比較ではなく面UVの診断。保存原本の形・回転・面UVを使用。実アプリ表示の証拠ではない。')]:
        x=draw_panel(name,title,items,cols);x.update({'criteria':crit,'caption_ja':note,'status':'数値・原図確認／実アプリ確認は未実施'})
        figs.append(x)
    save(HERE/'data/supplement-figures.json',{'figures':figs})
    print('supplement figures',len(figs),'renders',len(jobs))
if __name__=='__main__':main()
