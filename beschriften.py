import json,os
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'renders','')
N=json.load(open(R+'roh/notes.json'))
import glob
def font(b,s):
    c=[p for p in glob.glob('/usr/share/fonts/truetype/**/*.ttf',recursive=True)]
    for n in (['DejaVuSans-Bold','LiberationSans-Bold','Ubuntu-B'] if b else ['DejaVuSans','LiberationSans-Regular','Ubuntu-R']):
        for p in c:
            if p.endswith('/'+n+'.ttf'): return ImageFont.truetype(p,s)
    return ImageFont.load_default(s)
T={'A':('A  Mast','Tisch · 34 × 22 cm, 69 cm hoch · eine Pflanze'),'B':('B  Portal','Tisch oder Fensterbank · 84 × 28 cm, 60 cm hoch · 4 bis 5 Töpfe'),'C':('C  Stativ','Boden · Ø 92 cm, 162 cm hoch, eine Pflanze'),'D':('D  Regalturm','Boden · 54 × 38 cm, 130 cm hoch · 6 bis 10 Töpfe'),'E':('E  Hängend','Decke · Ø 35 cm, ca. 105 cm lang · eine Pflanze'),'F':('F  Tablar','Wand · unter bestehende Tablare geklemmt · Leiste 72 cm')}
ov=Image.new('RGB',(2400,1194)); W,H=1600,1200; f=font(0,21)
for i,k in enumerate('ABCDEF'):
    im=Image.open(R+'roh/'+k+'.png').convert('RGB'); raw=im.copy(); d=ImageDraw.Draw(im,'RGBA')
    def head(d): d.text((44,30),T[k][0],font=font(1,46),fill='white',stroke_width=2,stroke_fill=(50,45,40)); d.text((46,90),T[k][1],font=font(0,24),fill='white',stroke_width=2,stroke_fill=(50,45,40))
    head(d)
    for side in 'LR':
        L=sorted([n for n in N[k] if n[0]==side],key=lambda n:-n[3]); y0=150
        for _,t,x,y in L:
            x,y=x*W,(1-y)*H; words=t.split(' '); lines=['']
            for w in words:
                if d.textlength((lines[-1]+' '+w).strip(),font=f)>255: lines.append(w)
                else: lines[-1]=(lines[-1]+' '+w).strip()
            h=len(lines)*27+18; w=max(d.textlength(l,font=f) for l in lines)+26; ty=max(y0,min(y-h/2,H-h-20)); y0=ty+h+14
            bx=30 if side=='L' else W-30-w; ex=bx+w if side=='L' else bx
            d.line((ex,ty+h/2,x,y),fill=(30,26,22,150),width=5); d.line((ex,ty+h/2,x,y),fill='white',width=2); d.ellipse((x-6,y-6,x+6,y+6),fill='white',outline=(30,26,22),width=2)
            d.rounded_rectangle((bx,ty,bx+w,ty+h),8,fill=(28,25,22,225))
            for j,l in enumerate(lines): d.text((bx+13,ty+7+j*27),l,font=f,fill='white')
    im.save(R+{'A':'A_Mast','B':'B_Portal','C':'C_Stativ','D':'D_Regalturm','E':'E_Haengend','F':'F_Tablar'}[k]+'.png')
    head(ImageDraw.Draw(raw)); ov.paste(raw.resize((796,597)),(i%3*802,i//3*597))
ov.save(R+'Uebersicht.png')
