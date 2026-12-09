#!/usr/bin/env python3
"""Optional measurement overlays from the exact same numerical body source."""
import json
from PIL import Image,ImageDraw,ImageFont
from model_build import ROOT,render,CAMERAS,project,FONT

def main():
    cs=json.loads((ROOT/'candidates.json').read_text())['all_candidates']
    for c in cs:
        if c['id'] not in ['N0','H1','A4','H2']:continue
        cid=c['id'];m=json.loads((ROOT/f'models/{cid}.json').read_text())
        atlas=Image.open(ROOT/f'textures/{cid}-texture.png')
        for view in ['front','side']:
            im=render(m['parts'],atlas,CAMERAS[view],False,True)
            d=ImageDraw.Draw(im);font=ImageFont.truetype(FONT,20)
            marks=[('eye','目の高さ'),('hip_R','股関節の目印'),('wrist_R','手首の目印'),('sole_R','足裏')]
            for i,(name,label) in enumerate(marks):
                xyz=c['anchors_u'][name];q=project([xyz],CAMERAS[view])[0];x,y=q[:2]
                col=[(208,125,51),(63,143,125),(72,112,155),(63,143,125)][i]
                d.ellipse((x-5,y-5,x+5,y+5),fill=col,outline='white',width=1)
                tx=48 if name=='hip_R' else (460 if view=='front' else 445)
                end=tx+140 if name=='hip_R' else tx-10
                d.line((x,y,end,y),fill=col,width=2)
                d.text((tx,y-14),f'{label}\n{xyz[1]/16:.4f} m',font=font,fill=col,spacing=1)
            im.save(ROOT/f'figures/{cid}-landmarks-{view}.png')

if __name__=='__main__':main()
