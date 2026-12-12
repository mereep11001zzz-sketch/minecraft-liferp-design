#!/usr/bin/env python3
"""Six saved-original posture closeups. No model edits and no inferred shapes."""
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw,ImageFont
from render_final import render_model

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(n,b=False):return ImageFont.truetype(BOLD if b else FONT,n,index=0)
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    poses={r['id']:r for r in read(HERE/'data/postures.json')['poses']}
    before=read(HERE/'data/posture-first-failure.json');after=poses['posture-F-standard-braced']
    adjustment=read(HERE/'data/posture-adjustments.json')['adjustments']['posture-F-standard-braced']
    assert adjustment['arm_outward_degrees']==2.
    before_distance=max(x['outside_chest_u'] for x in before['audit']['external_bust_intersections'])
    inside_margin=-max(x['maximum_signed_chest_plane_distance_u'] for x in after['audit']['bust_intersections'] if any(n.startswith('arm_') for n in x['parts']))
    specs=[
      ('standard-before-front',before['path'],'front','不許容｜標準・身構え（修正前）','正面／追加の外開き 0°',f'交差域が胸郭の外へ {before_distance:.6f}u',False),
      ('standard-after-front',after['model_path'],'front','数値通過・見た目はレビュー｜修正候補','正面／左右の腕全体を追加で外へ2°',f'交差域は胸郭内／内包余白 {inside_margin:.6f}u',True),
      ('standard-before-oblique',before['path'],'oblique','不許容｜標準・身構え（修正前）','斜め／胸郭外の交差が残る','肩支点・胸・上腕の形は保存原本',False),
      ('standard-after-oblique',after['model_path'],'oblique','数値通過・見た目はレビュー｜修正候補','斜め／肩支点と胸形状は固定','上腕・前腕・掌・指を一緒に2°外へ開く',True),
      ('thinlean-forward',poses['posture-F-thinlean-v09-recheck-forward']['model_path'],'oblique','数値通過｜薄い細身・前かがみ','旧R5で不許容だった姿勢を再検証','新しい立方体胸では胸郭外の胸・腕交差なし',True),
      ('thinlean-braced',poses['posture-F-thinlean-v09-recheck-braced']['model_path'],'oblique','数値通過｜薄い細身・身構え','旧R5で不許容だった姿勢を再検証','保存姿勢を保持。標準用2°修正は適用しない',True)]
    records=[];renders=HERE/'renders/posture-focus';renders.mkdir(parents=True,exist_ok=True)
    selected=['neck','chest','abdomen','breast_R','breast_L','arm_R_upper','arm_L_upper']
    for key,path,view,title,subtitle,note,passed in specs:
        out=renders/(key+'.png');record=render_model(REPO/path,out,
          {'name':view,'width':850,'height':650,'center':[0,18.25,-.25],'span':10.8,'selected_names':selected},'plain',2)
        records.append({'id':key,'path':path,'source_sha256':sha(REPO/path),'title':title,'render':record})
    width,height=2200,2400;canvas=Image.new('RGB',(width,height),'white');d=ImageDraw.Draw(canvas)
    d.text((48,22),'胸と上腕の交差｜標準の修正1例と旧不許容2姿勢',font=font(41,True),fill='#243640')
    d.text((48,88),'同じ原本を、同じ光・縮尺で表示。胸の形を変更せず、標準の身構えだけ腕の外開きを試す。',font=font(26),fill='#516a76')
    top=147;ph=699;pw=1050
    for i,(key,path,view,title,subtitle,note,passed) in enumerate(specs):
        x=50+(i%2)*1080;y=top+(i//2)*ph
        d.rectangle([x,y,x+pw,y+ph-22],fill='#f3f6f7',outline='#d5dee3',width=2)
        color='#245f55' if passed else '#a74736'
        d.rectangle([x,y,x+pw,y+11],fill=color)
        d.text((x+24,y+27),title,font=font(29,True),fill=color)
        d.text((x+24,y+72),subtitle,font=font(25),fill='#243640')
        im=Image.open(renders/(key+'.png')).convert('RGBA');scale=min((pw-40)/im.width,505/im.height)
        im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
        canvas.paste(im,(x+(pw-im.width)//2,y+114),im)
        d.text((x+24,y+628),note,font=font(23),fill='#516a76')
    d.text((48,2270),'0.002663uは通常画像では判読しにくいため、交差領域の頂点と胸郭面の距離で数値判定する。',font=font(26),fill='#243640')
    d.text((48,2320),'内部の箱の重なりは残る。静止図の確認であり、物理重心・動作中の接触・正式採用の合格ではない。',font=font(25),fill='#516a76')
    dest=HERE/'figures/posture-focus.png';canvas.save(dest,optimize=True)
    data={'edition':'P01-01-FINAL-REVIEW-R1','image':'figures/posture-focus.png','image_sha256':sha(dest),
      'models_edited':False,'records':records,'same_pair_camera_scale_light':True,'before_outside_chest_u':before_distance,
      'after_intersection_inside_margin_u':inside_margin,'arm_outward_degrees':2.,'formal_adoption':False}
    (HERE/'data/posture-focus-figure.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'image':str(dest),'outside_before_u':before_distance,'inside_margin_after_u':inside_margin,'panels':6}))

if __name__=='__main__':main()
