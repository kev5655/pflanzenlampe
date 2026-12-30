import json,os,re
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'renders','')
import glob
def font(b,s):
    c=[p for p in glob.glob('/usr/share/fonts/truetype/**/*.ttf',recursive=True)]
    for n in (['DejaVuSans-Bold','LiberationSans-Bold','Ubuntu-B'] if b else ['DejaVuSans','LiberationSans-Regular','Ubuntu-R']):
        for p in c:
            if p.endswith('/'+n+'.ttf'): return ImageFont.truetype(p,s)
    return ImageFont.load_default(s)
T={'A':('A  Mast','Tisch · 34 × 22 cm, 69 cm hoch · eine Pflanze'),'B':('B  Portal','Tisch oder Fensterbank · 84 × 28 cm, 60 cm hoch · 4 bis 5 Töpfe'),'C':('C  Stativ','Boden · Ø 92 cm, 162 cm hoch, eine Pflanze'),'D':('D  Regalturm','Boden · 54 × 38 cm, 130 cm hoch · 6 bis 10 Töpfe'),'E':('E  Hängend','Decke · Ø 35 cm, ca. 105 cm lang · eine Pflanze'),'F':('F  Tablar','Wand · unter bestehende Tablare geklemmt · Leiste 72 cm')}
T_A={'A1':('A1  Rohr','Rundrohr · COB-Lampe 24 V'),'A2':('A2  Nutprofil','Nutprofil · LED-Streifen 24 V'),'A3':('A3  Doppelstange','Zwei Wellen 12 mm · LED-Panel 24 V'),'A4':('A4  Tischklemme','Rundrohr · E27-Lampe 230 V'),'A5':('A5  Gelenkarm','Vierkantrohr 15 × 15 · drei LED-Streifen 24 V'),'A6':('A6  Lichtrahmen','Alu-Nutprofil 20 × 20 · vier LED-Eckprofile 24 V'),'A7':('A7  Dreieck','Nutprofil mit Strebe · LED-Streifen 24 V'),'A8':('A8  Zwei Stützen','Nutprofil · LED-Streifen 24 V · zwei Töpfe'),'A9':('A9  Dreieckständer','Rundrohr · LED-Streifen 24 V')}
DATEI={'A':'A_Mast','B':'B_Portal','C':'C_Stativ','D':'D_Regalturm','E':'E_Haengend','F':'F_Tablar','A1':'A1_Rohr','A2':'A2_Nutprofil','A3':'A3_Doppelstange','A4':'A4_Tischklemme','A5':'A5_Gelenkarm','A6':'A6_Lichtrahmen','A7':'A7_Dreieck','A8':'A8_Zwei_Stuetzen','A9':'A9_Dreieckstaender'}
W,H=1600,1200; f=font(0,21)
def head(d,k): d.text((44,30),T[k][0],font=font(1,46),fill='white',stroke_width=2,stroke_fill=(50,45,40)); d.text((46,90),T[k][1],font=font(0,24),fill='white',stroke_width=2,stroke_fill=(50,45,40))
def raster(bilder,name):
    n=3; ov=Image.new('RGB',(n*802-6,-(-len(bilder)//n)*597))
    for i,(k,im) in enumerate(bilder): head(ImageDraw.Draw(im),k); ov.paste(im.resize((796,597)),(i%n*802,i//n*597))
    ov.save(R+name)
def blatt(notizen,keys,uebersicht):
  N=json.load(open(R+'roh/'+notizen)); roh=[]
  for k in keys:
    im=Image.open(R+'roh/'+k+'.png').convert('RGB'); raw=im.copy(); d=ImageDraw.Draw(im,'RGBA')
    head(d,k)
    for side in 'LR':
        L=sorted([n for n in N[k] if n[0]==side],key=lambda n:-n[3]); y0=150
        for _,t,x,y in L:
            x,y=x*W,(1-y)*H; words=re.sub(r'(?<=\d) (?=mm|cm|V|×)|(?<=×) ','\u00a0',t).split(' '); lines=['']
            for w in words:
                if d.textlength((lines[-1]+' '+w).strip(),font=f)>255: lines.append(w)
                else: lines[-1]=(lines[-1]+' '+w).strip()
            h=len(lines)*27+18; w=max(d.textlength(l,font=f) for l in lines)+26; ty=max(y0,min(y-h/2,H-h-20)); y0=ty+h+14
            bx=30 if side=='L' else W-30-w; ex=bx+w if side=='L' else bx
            d.line((ex,ty+h/2,x,y),fill=(30,26,22,150),width=5); d.line((ex,ty+h/2,x,y),fill='white',width=2); d.ellipse((x-6,y-6,x+6,y+6),fill='white',outline=(30,26,22),width=2)
            d.rounded_rectangle((bx,ty,bx+w,ty+h),8,fill=(28,25,22,225))
            for j,l in enumerate(lines): d.text((bx+13,ty+7+j*27),l,font=f,fill='white')
    im.save(R+DATEI[k]+'.png'); roh.append((k,raw))
  raster(roh,uebersicht)
T.update(T_A)
if os.path.exists(R+'roh/notes.json'): blatt('notes.json','ABCDEF','Uebersicht.png')
if os.path.exists(R+'roh/notes_a.json'):
  blatt('notes_a.json',list(T_A),'A_Uebersicht.png')
  raster([(k,Image.open(R+'roh/'+k+'_detail.png').convert('RGB')) for k in T_A],'A_Details.png')
