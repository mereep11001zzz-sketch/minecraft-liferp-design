from film import *
if __name__=='__main__':
    for label in ['leg','arm']:
        pic=Image.new('RGB',(1700,1910),paper);d=ImageDraw.Draw(pic)
        tx(d,(42,23),'01–02    /    J2      '+labels[label]+'    •    同一入力、右側、1.23 秒',32,ink,True)
        for i,m in enumerate(models):
            f,_=setup(m,label,1,True,1,0)
            p=f(74).crop((0,135,1440,695)).resize((802,312),Image.Resampling.LANCZOS)
            x=38+i//5*842;y=85+i%5*356
            tx(d,(x,y),m+'    /    正面 ・ 横 ・ 斜め',20,teal,True)
            pic.paste(p,(x,y+32))
        tx(d,(42,1866),'5932115   /   B-F2 v17    +    B-M2 v16     •     体格差は検査用。カメラは各体の全区間を収める。',17)
        pic.save('images/matrix-'+label+'.png')
