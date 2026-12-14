from draw_review import *
from isolate import candidate
ratio()
I=Image.new('RGB',(1080,1090),'#f8fafc');d=ImageDraw.Draw(I)
txt(d,(17,11),'同じ素体で、腕の通る位置だけ比較',30)
txt(d,(19,53),'左：基準経路　右：避ける経路。オレンジは調べた関節・部位。',18)
for i,(k,s,v,ttl,sel) in enumerate([
 ('side','M',1.,'横倒し：掌が太ももに当たる',['Rpalm','thighR','lowerR']),
 ('elbow','F',1.,'肘曲げと前腕回転：前腕が胸郭の近くを通る',['lowerR','breast_R']),
 ('frontarm','F',1.,'前上げ：頭への干渉が残る',['head','upperR'])]):
 a,b=datasets[s]['tests'][k],json.load(open('adjusted-'+s+'.json'))[k]
 y=90+i*323;txt(d,(18,y),ttl,22)
 for j,method in enumerate([r.motion,candidate]):
  x=18+526*j
  z=[(q,(222,151,91) if n in sel else c,n) for q,c,n in method(s,k,v)]
  I.paste(render(z,514,249,48 if k!='frontarm' else 54),(x,y+36))
  end=[a,b][j];txt(d,(x+6,y+289),f"{summaryline(end)}｜要確認 {end['fail']}/{end['samples']} コマ",16)
txt(d,(17,1063),'※指定角度での試作比較。人体の可動域や正式な限界角ではない。',15)
I.quantize(colors=128).save('LifeRP-body-route-compare.png',optimize=True)
