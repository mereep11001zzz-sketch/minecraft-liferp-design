#!/usr/bin/env python3
"""Assemble the existing v04 figures into a four-page rejection-review PDF.

Reads three immutable PNGs and existing measurements. No model/figure builder
is imported or run. Figure details are shown by PDF clipping of the original
embedded image, never by rewriting, retouching or regenerating an image.
"""
from pathlib import Path
import hashlib,json,math
import fitz
from fontTools.ttLib import TTFont
from fontTools import subset
from PIL import Image

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
TMP=REPO/'tmp/pdfs/bust-v04'
TMP.mkdir(parents=True,exist_ok=True)
W,H=1190.5511811023623,841.8897637795276
M=36.;CW=W-2*M
INK=(.10,.17,.21);MUTED=(.30,.39,.44);TEAL=(.04,.43,.48);RED=(.62,.21,.19)
PALE=(.95,.97,.98);LINE=(.80,.85,.87);REDPALE=(.99,.95,.94)
STATUS='全案不採用・正式採用なし'
BASE='a35f93b6b3de3c6bf850d7d71b8ec27d7ec8ed13'
URL='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'+BASE+'/docs/experience-design/design-person/01-01/bust-cube-study/v04/README.md'
SOURCE_HASHES={
 '01-orientation-comparison.png':'bf41baa0511f3b196278db6fca7da3ed6c6bf2320b77fdf611a730a6d045d209',
 '02-sections.png':'1362aae33321921762dc13f865760f8b1e70030a019fcff6cd4f4b09186e80ee',
 '03-failure-locations.png':'0ca2718822f2c1b2a8ec245d725ada7bf79fc8583a45afe68cc06d3d89dd1dad',
}
TEXT=[];PLACEMENTS=[];FONTS={};FONTFILES={}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def fonts():
    # Full CJK range keeps every character in this Japanese review available.
    # Preserve GIDs to preserve CFF CID mapping in PDF readers.
    for weight in ['Regular','Bold']:
        src=Path('/usr/share/fonts/opentype/noto')/f'NotoSansCJK-{weight}.ttc'
        face=TTFont(src,fontNumber=0)
        opt=subset.Options(retain_gids=True)
        sub=subset.Subsetter(options=opt)
        chars=set(''.join(STRINGS))|set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,:/()-+%＝・｜→×±°<>_ ')
        sub.populate(text=''.join(chars));sub.subset(face)
        path=TMP/f'NotoSansCJKjp-{weight}-review.otf';face.save(path)
        key='nb' if weight=='Bold' else 'nr'
        FONTFILES[key]=path;FONTS[key]=fitz.Font(fontfile=str(path))

def txt(p,x,y,s,fs=12,b=False,color=INK):
    key='nb' if b else 'nr';width=FONTS[key].text_length(s,fontsize=fs)
    assert x>=M-1 and y>=0 and x+width<=W-M+1 and y+fs*1.35<H-18,(s,x,y,width)
    p.insert_text((x,y+fs),s,fontname=key,fontsize=fs,color=color)
    TEXT.append({'page':p.number+1,'text':s,'bbox_pt':[x,y,x+width,y+fs*1.35]})
    return y+fs*1.55

def paragraph(p,x,y,s,width,fs=12,leading=None,b=False,color=INK):
    key='nb' if b else 'nr';leading=leading or fs*1.65;line=''
    for c in s+'\n':
        if c=='\n' or FONTS[key].text_length(line+c,fontsize=fs)>width:
            if line:txt(p,x,y,line,fs,b,color)
            y+=leading;line='' if c=='\n' else c
        else:line+=c
    return y

def page(doc,num,title,subtitle):
    p=doc.new_page(width=W,height=H)
    for name,f in FONTFILES.items():p.insert_font(fontname=name,fontfile=str(f))
    txt(p,M,16,'LifeRP 01-01 / BUST-TOP-FACE v04 / REVIEW PDF',10,True,TEAL)
    txt(p,M,42,title,25,True)
    statuswidth=FONTS['nb'].text_length(STATUS,fontsize=13)
    box=fitz.Rect(W-M-statuswidth-25,37,W-M,67)
    p.draw_rect(box,color=None,fill=REDPALE)
    txt(p,box.x0+12,42,STATUS,13,True,RED)
    paragraph(p,M,83,subtitle,CW,12,18,color=MUTED)
    p.draw_line((M,H-39),(W-M,H-39),color=LINE,width=.6)
    txt(p,M,H-33,STATUS,10,True,RED)
    txt(p,M+245,H-33,'既存図のみ使用 / 2026-12-12 / 原図 v04 a35f93b',9,color=MUTED)
    txt(p,W-M-43,H-33,f'{num} / 4',10,True,TEAL)
    return p

def source_docs():
    result={}
    for name,expected in SOURCE_HASHES.items():
        path=HERE/'figures'/name;assert sha(path)==expected,(name,'source changed')
        with Image.open(path) as im:width,height=im.size
        d=fitz.open();p=d.new_page(width=width,height=height)
        p.insert_image(p.rect,filename=str(path));result[name]=d
    return result

def figure(p,sources,name,x,y,width,clip=None):
    d=sources[name];r=fitz.Rect(clip) if clip else d[0].rect
    height=width*r.height/r.width
    dest=fitz.Rect(x,y,x+width,y+height)
    assert dest.x0>=M-1 and dest.x1<=W-M+1 and dest.y0>=0 and dest.y1<=H-42,(name,dest)
    p.show_pdf_page(dest,d,0,clip=r,keep_proportion=True)
    PLACEMENTS.append({'page':p.number+1,'source':name,'source_sha256':SOURCE_HASHES[name],
                       'clip_source_px':list(r),'destination_pt':list(dest),
                       'operation':'PDF viewport clipping of original embedded PNG; no source image modification'})
    return dest.y1

def table(p,x,y,width,colwidths,rows,fs=11,rowheight=28):
    assert abs(sum(colwidths)-width)<.01
    for ri,row in enumerate(rows):
        yy=y+ri*rowheight
        p.draw_rect(fitz.Rect(x,yy,x+width,yy+rowheight),color=LINE,width=.5,fill=PALE if ri==0 else (1,1,1))
        xx=x
        for ci,(value,ww) in enumerate(zip(row,colwidths)):
            if ci:p.draw_line((xx,yy),(xx,yy+rowheight),color=LINE,width=.5)
            assert FONTS['nb' if ri==0 else 'nr'].text_length(value,fontsize=fs)<=ww-16,(value,ww)
            txt(p,xx+8,yy+(rowheight-fs)/2-2,value,fs,ri==0,TEAL if ri==0 else INK)
            xx+=ww
    return y+len(rows)*rowheight

STRINGS=[
 STATUS,'正面で見る：v03とA・B・C','真横・斜め下で見る：付け根と輪郭','断面で見る：接続と見かけの間隔','不合格箇所と、各案の不採用理由',
 'v03は比較元。Aは正面、Bは左右8°外向き、Cは15°下向き。4案とも不採用のレビュー資料。',
 '図版01を頁内の表示範囲だけ分けて配置。同じカメラ・照明・無地材質の比較を維持する。',
 '図版02をそのまま掲載。青＝胸郭、灰＝胴、黄＝バスト。幾何条件の成立と外観の合格は別に扱う。',
 '図版03の赤枠は既存の診断用注釈。①はA、②はB、③はCの残った問題を示す。',
 '見る順序：1頁の正面 → 2頁の真横・斜め下 → 3頁の断面 → 4頁の不採用理由。',
 'このPDFの位置付け','v04の既存図3点と既存の判定・測定値をまとめた、追加依頼によるレビュー用PDF。モデル、図、派生案は追加・再生成していない。',
 'v03は横一枚の板に見えるため不採用。A・B・Cは左右の面が分かれたが、胸郭の前に板状のパーツを付けた見え方が残り、不採用。',
 '新3案は今回の静止幾何条件を満たすが、外観は不合格。正式採用・01-01完成を意味しない。',
 '比較条件','項目','v03 比較元','A・B・C 共通','胸郭の横幅','6.20u','5.80u','立方体の一辺','3.10u','2.80u','左右中心間隔','3.10u','3.20u','最前部までの出幅','0.64u','0.64u','姿勢','成人女性・測定直立','単位：1ブロック＝1m＝16u。胴の幅・奥行き・位置は固定。',
 '図版原本と判定記録：GitHub v04 固定版 a35f93b','本PDFは既存の不採用判断を再編集した資料。面の向きや間隔を追加で試した版ではない。',
 '真横では脇に露出する四角い側面、斜め下では下側の横一続きの段を見る。Cは箱全体の下降ではなく、付け根の回転で下を向けている。',
 '新3案の中心間隔はすべて3.20u。トップ面間隔はA 0.400／B 0.817／C 0.400u、露出輪郭間隔はA 0.400／B 0.637／C 0.400u。',
 '出幅0.64uは最前部までの値。トップ面中央の出幅はA 0.640／B 0.445／C 0.278u。Bの埋没部を含む間隔0.038uを、見える中央の隙間とは扱わない。',
 '図中の「PDFへ進まない」は初回判定時の記録。本PDFは今回の追加依頼によるレビュー用の再編集で、外観合格・正式採用・派生展開を意味しない。',
 '案','不合格箇所と理由','v03','左右の箱が中央で接し、横一枚の板に見える。中央の立体的なくぼみがなく、左右の面として読めない。',
 'A：正面向き','大きい四角い前面と露出した側面が強く、胸郭の前に2枚のパネルを貼ったように見える。',
 'B：外向き8°','面の方向差は読めるが板状の前面が残り、下側の段が2箱を横につなぐ台座のように見える。',
 'C：下向き15°','付け根回転は成立するが、傾いた四角い側面と下側の共通の帯が強く見える。',
 '既存図のみ使用 / 2026-12-12 / 原図 v04 a35f93b',
]

def main():
    original={n:sha(HERE/'figures'/n) for n in SOURCE_HASHES}
    model_before={str(p.relative_to(HERE)):sha(p) for p in (HERE/'working-models').glob('*.bbmodel')}
    fonts();sources=source_docs();doc=fitz.open()
    p=page(doc,1,STRINGS[1],STRINGS[5])
    figure(p,sources,'01-orientation-comparison.png',M,132,CW,(0,194,2480,879))
    txt(p,M,454,STRINGS[9],12,True,TEAL)
    txt(p,M,490,'このPDFの位置付け',16,True)
    y=paragraph(p,M,520,STRINGS[11],526,12,20)
    y=paragraph(p,M,y+12,STRINGS[12],526,12,20)
    y=paragraph(p,M,y+12,STRINGS[13],526,12,20,b=True,color=RED)
    x=610.;width=W-M-x
    txt(p,x,490,'比較条件',16,True)
    table(p,x,521,width,[183,143,width-326],[
      ['項目','v03 比較元','A・B・C 共通'],['胸郭の横幅','6.20u','5.80u'],
      ['立方体の一辺','3.10u','2.80u'],['左右中心間隔','3.10u','3.20u'],
      ['最前部までの出幅','0.64u','0.64u']],fs=12,rowheight=31)
    paragraph(p,x,689,'単位：1ブロック＝1m＝16u。胴の幅・奥行き・位置は固定。',width,11,18,color=MUTED)
    txt(p,M,757,'図版原本と判定記録：GitHub v04 固定版 a35f93b',10,color=TEAL)
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(M,754,M+410,778),'uri':URL})
    p=page(doc,2,STRINGS[2],STRINGS[6])
    figure(p,sources,'01-orientation-comparison.png',M,120,CW,(0,194,2480,277))
    end=figure(p,sources,'01-orientation-comparison.png',M,170,CW,(0,899,2480,2089))
    paragraph(p,M,end+20,'真横では脇に露出する四角い側面、斜め下では下側の横一続きの段を見る。Cは箱全体の下降ではなく、付け根の回転で下を向けている。',CW,12,19)
    p=page(doc,3,STRINGS[3],STRINGS[7])
    end=figure(p,sources,'02-sections.png',M,115,CW)
    # Figure already includes all section labels; one concise semantic note.
    p=page(doc,4,STRINGS[4],STRINGS[8])
    fw=1080.;x=(W-fw)/2
    end=figure(p,sources,'03-failure-locations.png',x,113,fw)
    paragraph(p,M,end+8,'図中の「PDFへ進まない」は初回判定時の記録。本PDFは今回の追加依頼によるレビュー用の再編集で、外観合格・正式採用・派生展開を意味しない。',CW,10.5,15,color=MUTED)
    table(p,M,658,CW,[145,CW-145],[
      ['案','不合格箇所と理由'],
      ['v03','左右の箱が中央で接し、横一枚の板に見える。中央の立体的なくぼみがなく、左右の面として読めない。'],
      ['A：正面向き','大きい四角い前面と露出した側面が強く、胸郭の前に2枚のパネルを貼ったように見える。'],
      ['B：外向き8°','面の方向差は読めるが板状の前面が残り、下側の段が2箱を横につなぐ台座のように見える。'],
      ['C：下向き15°','付け根回転は成立するが、傾いた四角い側面と下側の共通の帯が強く見える。'],
    ],fs=10.5,rowheight=27)
    doc.set_metadata({'title':'LifeRP 01-01 v04 レビュー用PDF - 全案不採用・正式採用なし',
      'author':'LifeRP design review','subject':'既存図3点のみを再配置した不採用レビュー。モデル・図の再生成なし。',
      'keywords':'LifeRP,01-01,v04,review,rejected','creator':'Existing-figure review composition'})
    out=HERE/'review.pdf';doc.save(out,garbage=4,deflate=True);doc.close()
    assert original=={n:sha(HERE/'figures'/n) for n in SOURCE_HASHES}
    assert model_before=={str(p.relative_to(HERE)):sha(p) for p in (HERE/'working-models').glob('*.bbmodel')}
    doc=fitz.open(out)
    audit={'edition':'P01-01-BUST-TOP-FACE-v04','publication_kind':'rejected-candidates-review-only',
      'source_commit':BASE,'status_ja':STATUS,'page_count':len(doc),'page_size':'A3 landscape',
      'pdf':{'path':'review.pdf','size_bytes':out.stat().st_size,'sha256':sha(out)},
      'unchanged_source_figures':SOURCE_HASHES,'models_unchanged':model_before,
      'embedded_fonts':{k:sha(v) for k,v in FONTFILES.items()},'figure_placements':PLACEMENTS,'text_boxes':TEXT,
      'pages':[]}
    for i,p in enumerate(doc):
        text=p.get_text()
        assert STATUS in text,(i,'missing non-adoption status')
        assert '\ufffd' not in text
        path=TMP/f'page-{i+1:02d}-mupdf.png';p.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(path)
        audit['pages'].append({'page':i+1,'status_label_present':True,'extracted_text':text,'mupdf_render':str(path)})
    (HERE/'data/pdf-layout-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pdf':str(out),'pages':len(doc),'bytes':out.stat().st_size,'sha256':sha(out),'proof_directory':str(TMP)},ensure_ascii=False))

if __name__=='__main__':main()
