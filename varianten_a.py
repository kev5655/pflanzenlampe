"""Neun Varianten von Entwurf A (Mast) aus Normteilen und 3D-gedruckten Verbindern."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import *

STEEL=mat('Stahl verzinkt',(.5,.51,.53),.25,1); HOLE=mat('Innensechskant',(.004,.004,.004),.6)
Z0=.5   # Oberkante Tisch

# ---------- Normteile ----------
def quer(d):
    return V((0,0,1)).rotation_difference(V(d)).to_matrix().to_4x4()
def nutprofil(a,b,name='Nutprofil 2020'):
    """Alu-Nutprofil 20 x 20, Nut 6, entlang einer Achse."""
    a,b=V(a),V(b); L=(b-a).length; mm=.001
    seite=[(10,-10),(10,-3.1),(8.2,-3.1),(8.2,-5.5),(6.5,-5.5),(3.9,-2.9),(3.9,2.9),(6.5,5.5),(8.2,5.5),(8.2,3.1),(10,3.1)]
    pts=[]
    for k in range(4):
        c,s=[(1,0),(0,1),(-1,0),(0,-1)][k]; pts+=[((x*c-y*s)*mm,(x*s+y*c)*mm) for x,y in seite]
    bm=bmesh.new(); u=[bm.verts.new((x,y,-L/2)) for x,y in pts]; o=[bm.verts.new((x,y,L/2)) for x,y in pts]; n=len(pts)
    for i in range(n): bm.faces.new((u[i],u[(i+1)%n],o[(i+1)%n],o[i]))
    bm.faces.new(o); bm.faces.new(u[::-1])
    bmesh.ops.transform(bm,matrix=Matrix.Translation((a+b)/2)@quer(b-a),verts=bm.verts)
    return obj(name,bm,ALU)
def schraube(c,d,m=5):
    """Zylinderkopfschraube, Auflage bei c, Kopf zeigt in Richtung d."""
    c,d=V(c),V(d).normalized(); r=.00085*m
    rod(f'Schraube M{m}',c-d*.004,c+d*.001*m,r,STEEL,bev=.0004); rod('Innensechskant',c+d*.001*m,c+d*(.001*m+.0002),r*.55,HOLE,bev=0)
def leiste(a,b,breit=.017,hoch=.008,name='LED-Profil 17 x 8'):
    """LED-Streifen im Alu-U-Profil mit Diffusor, leuchtet nach unten."""
    a,b=V(a),V(b); m=(a+b)/2; L=(b-a).length; rz=math.atan2((b-a).y,(b-a).x)
    box(name,m,(L,breit,hoch),ALU,.0008,rz); box('Diffusor',m-V((0,0,hoch/2+.0008)),(L-.002,breit-.004,.002),LED,.0005,rz)
def drehteil(name,c,prof,m,n=64):
    c=V(c); bm=bmesh.new(); g=[]
    for r,h in prof: g.append([bm.verts.new(c+V((r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),h))) for i in range(n)])
    for A,B in zip(g,g[1:]):
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    return obj(name,bm,m,True)

# ---------- Druckteile ----------
def druck(name,c,s,rund=(),eckig=(),bev=.004):
    """Druckteil mit echten Ausschnitten. rund: (Mitte, Richtung, Radius), eckig: (Mitte, Masse)."""
    o=box(name,c,s,PR,bev); weg=[rod('x',V(p)-V(d)*.3,V(p)+V(d)*.3,r,PR,bev=0) for p,d,r in rund]+[box('x',p,g,PR,0) for p,g in eckig]
    for w in weg: b=o.modifiers.new('Ausschnitt','BOOLEAN'); b.operation='DIFFERENCE'; b.solver='EXACT'; b.object=w
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); o.data=me
    for w in weg: bpy.data.objects.remove(w)
    return o
def steuerbox(c,rz=0):
    """Gehaeuse fuer ESP32 und MOSFET, mit Kamera und Dimmknopf. Front zeigt nach -Y."""
    q=Matrix.Rotation(rz,3,'Z'); c=V(c); P=lambda x,y,z:c+q@V((x,y,z))
    box('Steuerbox ESP32',c,(.092,.034,.058),PR,.006,rz); box('Front',P(0,-.0172,0),(.082,.003,.048),BLK,.001,rz)
    rod('Kamera-Ring',P(-.022,-.018,.004),P(-.022,-.024,.004),.0115,WHT); rod('Kamera',P(-.022,-.024,.004),P(-.022,-.0255,.004),.008,GLASS)
    rod('Dimmknopf',P(.019,-.018,.001),P(.019,-.034,.001),.0135,ALU,bev=.0015); box('Zeiger',P(.019,-.0345,.0075),(.0018,.001,.008),BLK,0,rz)
    ball('Status-LED',P(-.002,-.019,-.016),.0022,GRN); ball('Lichtsensor',P(-.022,0,.029),.007,WHT)
    rod('DC-Buchse',P(.046,.004,-.012),P(.05,.004,-.012),.006,BLK)

def fusslaschen(x):
    """Zwei Laschen, die einen Nutprofil-Mast auf einem Querprofil in Y-Richtung halten."""
    z=Z0
    for s in(-1,1):
        box('Fusslasche',(x,s*.0325,z+.0285),(.02,.045,.005),PR,.001); box('Fusslasche',(x,s*.0125,z+.051),(.02,.005,.05),PR,.001); schraube((x,s*.042,z+.031),(0,0,1)); schraube((x,s*.015,z+.062),(0,s,0))
def leistenpaar(halter,x0,x1,az):
    """Zwei LED-Profile unter einem Nutprofil-Arm auf Hoehe az."""
    for x in halter:
        box('Leistenhalter',(x,0,az-.0135),(.022,.13,.007),PR,.002); schraube((x,-.022,az-.0105),(0,0,1),4); schraube((x,.022,az-.0105),(0,0,1),4)
        for y in(-.05,.05): druck('Leistenclip',(x,y,az-.0215),(.022,.024,.012),eckig=[((x,y,az-.0225),(.03,.0174,.012))],bev=.001)
    for y in(-.05,.05): leiste((x0,y,az-.021),(x1,y,az-.021))

# ---------- Szene ----------
def tisch(): box('Sideboard',(0,0,Z0/2),(1.5,.5,Z0),SIDE,.006)
def netzkabel(x,y,z):
    wire('Kabel 24 V',[(x,y,z),(x-.03,y+.05,Z0+.02),(x-.08,y+.09,Z0+.003),(x-.18,.16,Z0+.003),(-.45,.19,Z0+.003),(-.62,.21,Z0+.003)],.0022,BLK)
KAM=(.28,-1.55,Z0+.43); ZIEL=(0,0,Z0+.335)

# ---------- A1 ROHR: Rundrohr 25 und 16, eine COB-Lampe ----------
begin('A1 Rohr',0); z=Z0; tisch(); mx=-.125; az=z+.6; lx=.08
box('Grundplatte',(0,0,z+.009),(.34,.22,.018),WOOD,.004)
druck('Mastfuss',(mx,0,z+.018+.03),(.06,.06,.06),[((mx,0,z),(0,0,1),.01265)],[((mx,-.03,z+.056),(.003,.06,.046))])
druck('Flansch',(mx,0,z+.022),(.075,.095,.008),[((mx,0,z),(0,0,1),.01265)],bev=.002)
for y in(-.039,.039): schraube((mx-.024,y,z+.026),(0,0,1)); schraube((mx+.024,y,z+.026),(0,0,1))
schraube((mx-.03,-.021,z+.056),(-1,0,0))
rod('Mast Rundrohr 25',(mx,0,z+.018),(mx,0,z+.68),.0125,ALU); rod('Endkappe',(mx,0,z+.677),(mx,0,z+.689),.0142,PR,bev=.003)
ay=-.0235
druck('Kreuzklemme',(mx,-.012,az),(.05,.066,.05),[((mx,0,az),(0,0,1),.01265),((mx,ay,az),(1,0,0),.0081)],[((mx,.021,az),(.003,.03,.06)),((mx,-.04,az),(.06,.018,.003))])
schraube((mx-.025,.0165,az),(-1,0,0)); knob((mx+.025,.0165,az),(1,0,0),.012); schraube((mx-.017,ay-.004,az+.025),(0,0,1)); schraube((mx+.017,ay-.004,az+.025),(0,0,1))
rod('Arm Rundrohr 16',(mx-.06,ay,az),(lx+.03,ay,az),.008,ALU)
for x in(mx-.062,lx+.032): rod('Endkappe',(x-.005,ay,az),(x+.005,ay,az),.0098,PR,bev=.002)
druck('Lampengelenk',(lx,ay,az-.012),(.03,.032,.056),[((lx,ay,az),(1,0,0),.0081)]); knob((lx,ay-.016,az-.022),(0,-1,0),.011)
rod('Kuehlkoerper',(lx,ay,az-.05),(lx,ay,az-.04),.036,BLK)
for i in range(7): t=(i-3)*.01; w=2*math.sqrt(.036**2-t*t); box('Kuehlrippe',(lx+t,ay,az-.0565),(.002,w,.015),BLK,.0004)
drehteil('Lampenschirm',(lx,ay,az-.064),[(.032,0),(.044,0),(.09,-.058),(.0875,-.058),(.042,-.003),(.032,-.003),(.032,0)],PR)
rod('COB-Modul',(lx,ay,az-.0675),(lx,ay,az-.0655),.022,LED); alight((lx,ay,az-.075),.05,.05,3.4,True)
druck('Klemme Steuerbox',(mx,-.004,z+.34),(.044,.046,.036),[((mx,0,z),(0,0,1),.01265)]); steuerbox((mx,-.044,z+.34),.35)
b=pot(.075,-.01,z+.018,.072,.12,WHT); plant('monstera',b,.29,3); stake(b,-.045,-.035,.075,[(mx+.03,-.02,z+.2),(mx+.012,-.02,z+.31)])
wire('LED-Kabel',[(lx-.01,ay+.01,az-.04),(lx-.03,ay+.012,az-.012),(mx+.04,ay+.013,az-.01),(mx+.018,.012,az-.04),(mx+.015,.012,z+.45),(mx+.014,.006,z+.36)],.0017,BLK); netzkabel(mx+.01,.02,z+.33)
finish('A1',ZIEL,KAM,50,[('L','Kreuzklemme: zwei Bohrungen, zwei Schlitze, M5-Schrauben',(mx-.02,-.045,az+.012)),('L','Steuerbox: ESP32, Dimmknopf, Kamera',(mx-.04,-.06,z+.34)),('L','Mast, Alu-Rundrohr 25 mm',(mx-.01,0,z+.2)),('L','Mastfuss, mit vier M5 verschraubt',(mx-.03,-.02,z+.045)),('R','Arm, Alu-Rundrohr 16 mm',(.03,ay,az+.006)),('R','Eine COB-LED 24 V mit Kühlkörper',(lx+.03,ay-.01,az-.05)),('R','Lampenschirm, 3D-Druck, Ø 18 cm',(lx+.075,ay-.04,az-.108)),('R','Sonde für Erdfeuchte',(.03,-.045,z+.2))],
       detail=((mx+.03,-.01,az-.012),(mx+.2,-.46,az+.14),58))

# ---------- A2 NUTPROFIL: Profil 2020, zwei LED-Streifen ----------
begin('A2 Nutprofil',8); tisch(); mx=-.14; az=z+.6; fy=.105
nutprofil((mx,-fy-.01,z+.016),(mx,fy+.01,z+.016))
for y in(-fy,fy):
    nutprofil((mx+.01,y,z+.016),(.18,y,z+.016)); box('Fusskappe',(.183,y,z+.0135),(.012,.026,.027),PR,.003); box('Gummifuss',(mx,y,z+.003),(.022,.022,.006),BLK,.001)
    box('Ecklasche',(mx+.018,y,z+.0285),(.056,.02,.005),PR,.001); schraube((mx,y,z+.031),(0,0,1)); schraube((mx+.034,y,z+.031),(0,0,1))
nutprofil((mx,0,z+.026),(mx,0,z+.68)); box('Endkappe',(mx,0,z+.683),(.023,.023,.008),PR,.002)
def winkel(name,c,sx,sz,L=.05):
    """Verschraubter Eckwinkel fuer Nut 6. c ist die Innenecke."""
    c=V(c); t=.005; box(name,c+V((sx*L/2,0,sz*t/2)),(L,.02,t),PR,.001); box(name,c+V((sx*t/2,0,sz*L/2)),(t,.02,L),PR,.001)
    for y in(-.0085,.0085):
        bm=bmesh.new(); p=[c+V((sx*t*.8,y+dy,sz*t*.8)) for dy in(-.0015,.0015)]; f=[]
        for q in p: f.append([bm.verts.new(q+V(v)) for v in((0,0,0),(sx*(L-t),0,0),(0,0,sz*(L-t)))])
        bm.faces.new(f[0]); bm.faces.new(f[1][::-1])
        for i in range(3): bm.faces.new((f[0][i],f[0][(i+1)%3],f[1][(i+1)%3],f[1][i]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj(name+' Rippe',bm,PR)
    schraube(c+V((sx*L*.68,0,sz*t)),(0,0,sz)); schraube(c+V((sx*t,0,sz*L*.68)),(sx,0,0))
fusslaschen(mx)
nutprofil((mx+.01,0,az),(.2,0,az)); box('Endkappe',(.203,0,az),(.008,.023,.023),PR,.002)
winkel('Armwinkel',(mx+.01,0,az-.01),1,-1,.055)
druck('Armlasche',(mx+.02,-.0125,az),(.075,.005,.02),bev=.001); schraube((mx,-.015,az),(0,-1,0)); schraube((mx+.044,-.015,az),(0,-1,0))
leistenpaar((-.045,.155),-.1,.21,az)
alight((.055,0,az-.03),.3,.11,3.4)
box('Nutplatte Steuerbox',(mx,-.013,z+.34),(.03,.006,.05),PR,.001); steuerbox((mx,-.034,z+.34),0)
b=pot(.055,0,z,.072,.12,TERRA); plant('bush',b,.32,12); stake(b,-.04,-.04,.075,[(mx+.05,-.03,z+.2),(mx+.02,-.012,z+.31)])
wire('LED-Kabel',[(-.1,-.05,az-.018),(-.115,-.03,az-.03),(mx+.011,-.012,az-.07),(mx+.0105,-.009,z+.42),(mx+.012,-.012,z+.37)],.0016,BLK); netzkabel(mx,.013,z+.32)
finish('A2',ZIEL,KAM,50,[('L','Armlasche und Winkel, mit M5 und Nutensteinen',(mx,-.016,az)),('L','Steuerbox, stufenlos in der Nut verschiebbar',(mx-.04,-.05,z+.34)),('L','Mast, Nutprofil 20 × 20, Nut 6',(mx-.008,-.01,z+.2)),('L','Offener Fuss: Topf steht direkt auf dem Tisch',(mx,-fy,z+.016)),('R','Arm, gleiches Nutprofil',(.1,-.01,az+.006)),('R','Zwei LED-Streifen 24 V im Alu-Profil, 31 cm',(.17,-.057,az-.021)),('R','Gedruckte Clips halten die LED-Profile',(.155,-.06,az-.014)),('R','Sonde für Erdfeuchte',(.015,-.045,z+.18))],
       detail=((mx+.05,0,az-.02),(mx+.21,-.46,az+.02),55))

# ---------- A3 DOPPELSTANGE: zwei Wellen 12 mm, LED-Panel ----------
begin('A3 Doppelstange',16); tisch(); mx=-.135; az=z+.585; dx=.022; ay=.024; r=.006; px=.09
box('Grundplatte',(0,0,z+.009),(.36,.22,.018),WOOD,.004)
druck('Fussblock',(mx,0,z+.018+.02),(.08,.05,.04),[((mx-dx,0,z),(0,0,1),r+.0001),((mx+dx,0,z),(0,0,1),r+.0001)],[((mx,0,z+.048),(.044,.003,.03))])
schraube((mx,-.025,z+.045),(0,-1,0)); schraube((mx-.033,-.025,z+.03),(0,-1,0),4); schraube((mx+.033,-.025,z+.03),(0,-1,0),4)
for s in(-1,1): rod('Welle 12',(mx+s*dx,0,z+.018),(mx+s*dx,0,z+.665),r,STEEL)
druck('Kopfstueck',(mx,0,z+.66),(.074,.026,.022),bev=.005)
druck('Schlitten',(mx,0,az),(.078,.074,.044),[((mx+s*dx,0,z),(0,0,1),r+.0001) for s in(-1,1)]+[((mx,s*ay,az),(1,0,0),r+.0001) for s in(-1,1)],[((mx,0,az),(.02,.03,.06))])
knob((mx,-.037,az),(0,-1,0),.015)
for s in(-1,1): schraube((mx+s*.03,-.0375,az+.014),(0,-1,0),4); schraube((mx+s*.03,-.0375,az-.014),(0,-1,0),4)
for s in(-1,1): rod('Welle 12 Arm',(mx-.055,s*ay,az),(px+.085,s*ay,az),r,STEEL)
for x in(px-.06,px+.075):
    druck('Panelhalter',(x,0,az-.006),(.022,.074,.028),[((x,s*ay,az),(1,0,0),r+.0001) for s in(-1,1)],bev=.003)
    for s in(-1,1): schraube((x,s*ay,az+.008),(0,0,1),4)
box('Aluplatte 220 x 200 x 2',(px,0,az-.021),(.22,.2,.002),ALU,.0005)
for i in range(6): y=-.08+i*.032; box('LED-Streifen',(px,y,az-.0225),(.21,.01,.001),WHT,0); [box('LED-Chip',(px-.0975+k*.015,y,az-.0235),(.005,.005,.0014),LED,0) for k in range(14)]
alight((px,0,az-.03),.2,.18,3.6)
druck('Klemme Steuerbox',(mx,0,z+.33),(.074,.026,.036),[((mx+s*dx,0,z),(0,0,1),r+.0001) for s in(-1,1)],bev=.003); steuerbox((mx,-.031,z+.33),0)
b=pot(.085,0,z+.018,.074,.12,SAGE); plant('herb',b,.27,31); stake(b,-.045,-.035,.075,[(mx+.06,-.02,z+.2),(mx+.03,-.018,z+.3)])
wire('LED-Kabel',[(px-.1,.05,az-.018),(px-.13,.04,az-.03),(mx+.005,.012,az-.06),(mx,.008,z+.45),(mx,.008,z+.35)],.0017,BLK); netzkabel(mx,.014,z+.32)
finish('A3',ZIEL,KAM,50,[('L','Schlitten: eine Rändelschraube, verdreht sich nicht',(mx-.03,-.037,az)),('L','Steuerbox: ESP32, Dimmknopf, Kamera',(mx-.04,-.048,z+.33)),('L','Zwei Präzisionswellen 12 mm',(mx-dx,-.005,z+.2)),('L','Fussblock, geklemmt mit M5',(mx-.03,-.025,z+.035)),('R','Arm, zwei gleiche Wellen',(.02,-ay,az+.004)),('R','Aluplatte 22 × 20 cm als Kühlkörper',(px+.11,-.08,az-.021)),('R','Sechs LED-Streifen 24 V, aufgeklebt',(px+.08,-.08,az-.0235)),('R','Sonde für Erdfeuchte',(.04,-.04,z+.2))],
       detail=((mx+.05,0,az-.01),(mx+.24,-.46,az+.13),52))

# ---------- A4 TISCHKLEMME: E27-Fassung, eine Pflanzenlampe ----------
begin('A4 Tischklemme',24); kx=-.2; mx=kx-.026; az=z+.56; lx=.07; TH=.025
box('Tischplatte',(kx+.6,0,z-TH/2),(1.2,.5,TH),SIDE,.003)
for y in(-.2,.2): box('Tischbein',(kx+.1,y,(z-TH)/2),(.04,.04,z-TH),SIDE,.003)
druck('Tischklemme',(kx-.0025,0,z-.03),(.099,.056,.1),[((mx,0,z),(0,0,1),.01265)],[((kx+.03,0,z-.03+.001),(.06,.08,.062)),((mx-.02,0,z-.03),(.03,.003,.12))],bev=.004)
schraube((mx-.017,-.028,z),(0,-1,0)); schraube((mx-.017,-.028,z-.055),(0,-1,0))
sx=kx+.026; rod('Klemmschraube M8',(sx,0,z-.105),(sx,0,z-.032),.004,STEEL); rod('Druckteller',(sx,0,z-.033),(sx,0,z-TH-.0005),.013,PR,bev=.001); rod('Sterngriff',(sx,0,z-.118),(sx,0,z-.1),.018,PR,bev=.004)
rod('Mast Rundrohr 25',(mx,0,z-.075),(mx,0,z+.64),.0125,ALU); rod('Endkappe',(mx,0,z+.637),(mx,0,z+.649),.0142,PR,bev=.003)
ay=-.0235
druck('Kreuzklemme',(mx,-.012,az),(.05,.066,.05),[((mx,0,az),(0,0,1),.01265),((mx,ay,az),(1,0,0),.0081)],[((mx,.021,az),(.003,.03,.06)),((mx,-.04,az),(.06,.018,.003))])
schraube((mx-.025,.0165,az),(-1,0,0)); knob((mx+.025,.0165,az),(1,0,0),.012); schraube((mx-.017,ay-.004,az+.025),(0,0,1)); schraube((mx+.017,ay-.004,az+.025),(0,0,1))
rod('Arm Rundrohr 16',(mx-.05,ay,az),(lx+.04,ay,az),.008,ALU)
for x in(mx-.052,lx+.042): rod('Endkappe',(x-.005,ay,az),(x+.005,ay,az),.0098,PR,bev=.002)
druck('Fassungshalter',(lx,ay,az-.012),(.034,.034,.05),[((lx,ay,az),(1,0,0),.0081)]); knob((lx,ay-.017,az-.014),(0,-1,0),.01)
rod('Haltering',(lx,ay,az-.052),(lx,ay,az-.034),.0275,PR,bev=.003); rod('E27-Fassung',(lx,ay,az-.085),(lx,ay,az-.045),.0225,BLK,bev=.002)
drehteil('LED-Pflanzenlampe E27',(lx,ay,az-.085),[(.0135,.002),(.0145,-.012),(.022,-.03),(.036,-.05),(.046,-.066),(.0475,-.076)],WHT); drehteil('Lampenglas',(lx,ay,az-.161),[(.0475,0),(.044,-.006),(.03,-.011),(.012,-.0135),(.0005,-.014)],LED)
alight((lx,ay,az-.18),.09,.09,3.4,True)
druck('Klemme Steuerbox',(mx,-.004,z+.3),(.044,.046,.036),[((mx,0,z),(0,0,1),.01265)]); steuerbox((mx,-.044,z+.3),.35)
b=pot(.07,-.01,z,.075,.125,WHT); plant('snake',b,.27,44); stake(b,-.05,-.03,.075,[(mx+.09,-.02,z+.17),(mx+.012,-.02,z+.27)])
wire('Lampenkabel 230 V',[(lx+.012,ay+.012,az-.036),(lx-.02,ay+.016,az-.016),(mx+.05,ay+.016,az-.012),(mx+.02,.014,az-.05),(mx+.004,.0155,z+.3),(mx,.0155,z+.05),(mx-.01,.034,z-.05),(mx-.01,.05,z-.2),(mx-.02,.08,.02)],.003,BLK)
finish('A4',(-.03,0,Z0+.27),(.24,-1.65,Z0+.36),50,[('L','Kreuzklemme, gleiches Teil wie bei A1',(mx-.02,-.045,az+.012)),('L','Sensorbox: schaltet per WLAN die Steckdose',(mx-.04,-.06,z+.3)),('L','Mast, Alu-Rundrohr 25 mm',(mx-.01,0,z+.16)),('L','Tischklemme bis 35 mm, Schraube M8',(mx-.01,-.028,z-.03)),('R','Arm, Alu-Rundrohr 16 mm',(.0,ay,az+.006)),('R','Fertige E27-Fassung mit Kabel und Stecker',(lx+.02,ay-.01,az-.068)),('R','LED-Pflanzenlampe E27, überall erhältlich',(lx+.046,ay-.01,az-.155)),('R','Sonde für Erdfeuchte',(.02,-.04,z+.19))],
       detail=((mx+.03,0,z-.03),(mx-.13,-.5,z+.09),52))

# ---------- A5 GELENKARM: Vierkantrohr 15, schwenkbare LED-Leiste ----------
begin('A5 Gelenkarm',32); tisch(); mx=-.125; h=.0075
box('Grundplatte',(0,0,z+.009),(.34,.22,.018),WOOD,.004)
druck('Mastfuss',(mx,0,z+.018+.0275),(.036,.036,.055),bev=.004); druck('Flansch',(mx,0,z+.022),(.07,.09,.008),bev=.002)
for y in(-.034,.034): schraube((mx-.023,y,z+.026),(0,0,1)); schraube((mx+.023,y,z+.026),(0,0,1))
schraube((mx,-.018,z+.05),(0,-1,0))
J1,J2,J3=V((mx,0,z+.33)),V((mx-.055,0,z+.625)),V((.075,0,z+.6))
def strebe(a,b,luft=.022):
    d=(b-a).normalized(); rod('Vierkantrohr 15',a+d*luft,b-d*luft,h,ALU,True)
def gelenk(J,innen,aussen):
    """Gabelgelenk: Zunge am Teil Richtung innen, Gabel am Teil Richtung aussen, M6 mit Griff."""
    J=V(J); innen,aussen=V(innen).normalized(),V(aussen).normalized(); R=.0155
    rod('Gelenkzunge',J-V((0,.0045,0)),J+V((0,.0045,0)),R,PR,bev=.0008); rod('Steckhuelse',J+innen*.014,J+innen*.052,.0105,PR,True,bev=.002)
    for s in(-1,1): rod('Gelenkgabel',J+V((0,s*.0052,0)),J+V((0,s*.0125,0)),R,PR,bev=.0012)
    rod('Steckhuelse',J+aussen*.0165,J+aussen*.052,.0125,PR,True,bev=.002)
    knob(J-V((0,.0125,0)),(0,-1,0),.014); schraube(J+V((0,.0125,0)),(0,1,0),6)
    for d,w in((innen,.0105),(aussen,.0125)): schraube(J+d*.04-V((0,w,0)),(0,-1,0),3)
rod('Mast Vierkantrohr 15',(mx,0,z+.018),J1-V((0,0,.022)),h,ALU,True); strebe(J1,J2); strebe(J2,J3)
gelenk(J1,(0,0,-1),J2-J1); gelenk(J2,J1-J2,J3-J2)
rod('Gelenkzunge',J3-V((0,.0045,0)),J3+V((0,.0045,0)),.0155,PR,bev=.0008); rod('Steckhuelse',J3+(J2-J3).normalized()*.014,J3+(J2-J3).normalized()*.052,.0105,PR,True,bev=.002)
for s in(-1,1): rod('Gelenkgabel',J3+V((0,s*.0052,0)),J3+V((0,s*.0125,0)),.0155,PR,bev=.0012); box('Gabelsteg',J3+V((0,s*.0088,-.018)),(.026,.0073,.03),PR,.001)
knob(J3-V((0,.0125,0)),(0,-1,0),.014); lz=J3.z-.037; lx=J3.x
druck('Leistentraeger',(lx,0,lz),(.05,.11,.01),bev=.002)
for y in(-.034,0,.034):
    leiste((lx-.14,y,lz-.009),(lx+.14,y,lz-.009))
for x in(-.143,.143): box('Endstueck',(lx+x,0,lz-.008),(.01,.1,.014),PR,.002)
for y in(-.045,.045): schraube((lx-.015,y,lz+.005),(0,0,1),4); schraube((lx+.015,y,lz+.005),(0,0,1),4)
alight((lx,0,lz-.018),.27,.09,3.4)
druck('Klemme Steuerbox',(mx,-.003,z+.19),(.032,.034,.036),bev=.003); steuerbox((mx,-.036,z+.19),.3)
b=pot(.085,0,z+.018,.072,.12,WHT); plant('monstera',b,.3,8); stake(b,-.045,-.035,.075,[(mx+.07,-.02,z+.21),(mx+.03,-.012,z+.18)])
wire('LED-Kabel',[(lx-.04,.01,lz+.005),J3+V((-.03,.016,.0)),J2.lerp(J3,.5)+V((0,.012,0)),J2+V((.012,.018,-.01)),J1.lerp(J2,.5)+V((0,.012,0)),J1+V((.01,.018,0)),(mx,.011,z+.27),(mx,.013,z+.2)],.0016,BLK); netzkabel(mx,.018,z+.18)
finish('A5',ZIEL,KAM,50,[('L','Drei gleiche Gelenke, M6 mit Drehgriff',J2+V((-.012,-.03,0))),('L','Steckhülsen, mit M3 gesichert',J1+V((-.01,-.01,-.035))),('L','Steuerbox: ESP32, Dimmknopf, Kamera',(mx-.04,-.05,z+.19)),('L','Mastfuss, mit vier M5 verschraubt',(mx-.018,-.015,z+.045)),('R','Vierkantrohr 15 × 15 mm, Alu',J2.lerp(J3,.45)+V((0,-.008,0))),('R','Lampenkopf kippbar',J3+V((.012,-.03,0))),('R','Drei LED-Streifen 24 V im Alu-Profil, 28 cm',(lx+.11,-.042,lz-.009)),('R','Sonde für Erdfeuchte',(.04,-.04,z+.2))],
       detail=(J2+V((.035,0,-.005)),J2+V((.17,-.46,.09)),58))

# ---------- A6 LICHTRAHMEN: Nutprofil 2020, vier LED-Profile ----------
begin('A6 Lichtrahmen',40); tisch(); my=.155; py=-.015; H=.15; fz=z+.43; g=.016
box('Grundplatte',(0,.025,z+.009),(.28,.33,.018),WOOD,.004)
nutprofil((0,my,z+.018),(0,my,z+.62)); box('Endkappe',(0,my,z+.623),(.023,.023,.008),PR,.002)
for s in(-1,1): box('Fusslasche',(s*.0325,my,z+.021),(.045,.024,.006),PR,.001); box('Fusslasche',(s*.0128,my,z+.046),(.0055,.02,.055),PR,.001); schraube((s*.044,my,z+.024),(0,0,1)); schraube((s*.0155,my,z+.058),(s,0,0))
ecken=[(-H,py-H),(H,py-H),(H,py+H),(-H,py+H)]
for i,(x,y) in enumerate(ecken):
    x2,y2=ecken[(i+1)%4]; a,b_=V((x,y,fz)),V((x2,y2,fz)); d=(b_-a).normalized(); inn=V((-d.y,d.x,0)); rz=math.atan2(d.y,d.x); L=2*H-.03
    box('LED-Eckprofil 16 x 16',(a+b_)/2,(L,g,g),ALU,.0008,rz)
    rod('Diffusor',a+d*.016+inn*.0045-V((0,0,.0045)),b_-d*.016+inn*.0045-V((0,0,.0045)),.0062,LED,bev=0)
    box('Rahmenecke',(x,y,fz),(.036,.036,.022),PR,.004); schraube((x,y,fz+.011),(0,0,1),4)
    l=(a+b_)/2+inn*.02-V((0,0,.02)); alight(l,.26 if i%2==0 else .02,.02 if i%2==0 else .26,.95)
druck('Schieber',(0,my,fz),(.044,.044,.05),eckig=[((0,my,fz),(.0204,.0204,.08))],bev=.004); knob((.022,my,fz),(1,0,0),.014)
druck('Rahmenhalter',(0,py+H+.002,fz),(.07,.024,.026),eckig=[((0,py+H,fz-.001),(.09,.0164,.0164))],bev=.003)
for s in(-1,1): schraube((s*.027,py+H,fz+.013),(0,0,1),4)
steuerbox((-.03,my-.034,z+.525),0); box('Nutplatte Steuerbox',(0,my-.0135,z+.525),(.03,.007,.045),PR,.001)
b=pot(0,py,z+.018,.075,.125,TERRA); plant('monstera',b,.32,19); stake(b,-.05,-.03,.075,[(-.1,.08,z+.17),(-.03,my-.01,z+.2),(-.0,my-.0105,z+.3),(-.005,my-.011,z+.38)])
wire('LED-Kabel',[(-.045,py+H+.004,fz+.008),(-.05,my-.02,fz+.04),(-.045,my-.025,z+.5)],.0016,BLK); netzkabel(-.02,my+.012,z+.3)
finish('A6',(0,.03,Z0+.32),(.45,-1.55,Z0+.72),50,[('L','Steuerbox: ESP32, Dimmknopf, Kamera von oben',(-.07,my-.05,z+.525)),('L','Vier LED-Eckprofile 16 × 16, je 27 cm',(-.09,py-H-.006,fz)),('L','Vier gleiche Druckecken verbinden die Profile',(-H-.01,py-H-.01,fz)),('L','Sonde für Erdfeuchte',(-.05,-.05,z+.2)),('R','Mast hinter der Pflanze, Nutprofil 20 × 20',(.01,my-.01,z+.585)),('R','Schieber mit Rändelschraube',(.045,my,fz)),('R','Pflanze wächst durch den Lichtrahmen',(.06,py-.05,fz)),('R','Topf steht auf der Platte: kippt nicht',(.12,-.12,z+.012))],
       detail=((.05,.1,fz+.01),(.32,-.3,fz+.27),45))

# ---------- A7 DREIECK: Nutprofil 2020 mit verstellbarer Strebe ----------
begin('A7 Dreieck',48); tisch(); mx=-.135; az=z+.6; uz=z+.385; sx=.055
box('Grundplatte',(0,0,z+.009),(.36,.24,.018),WOOD,.004)
nutprofil((mx,0,z+.018),(mx,0,z+.68)); box('Endkappe',(mx,0,z+.683),(.023,.023,.008),PR,.002)
for s in(-1,1): box('Fusslasche',(mx,s*.0325,z+.021),(.024,.045,.006),PR,.001); box('Fusslasche',(mx,s*.0128,z+.046),(.02,.0055,.055),PR,.001); schraube((mx,s*.044,z+.024),(0,0,1)); schraube((mx,s*.0155,z+.058),(0,s,0))
def scharnier(J,block,aussen):
    """Gabelgelenk M6: Zunge am Schieber in Richtung block, Gabel mit Huelse in Richtung aussen."""
    J=V(J); block=V(block); aussen=V(aussen).normalized(); R=.0135
    rod('Gelenkzunge',J-V((0,.0045,0)),J+V((0,.0045,0)),R,PR,bev=.0008)
    box('Zungensteg',J+block*.009,(.018,.009,.026) if block.x else (.026,.009,.018),PR,.0008)
    for s in(-1,1): rod('Gelenkgabel',J+V((0,s*.0052,0)),J+V((0,s*.0125,0)),R,PR,bev=.0012)
    rod('Steckhuelse',J+aussen*.0145,J+aussen*.05,.0125,PR,True,bev=.002)
    knob(J-V((0,.0125,0)),(0,-1,0),.012); schraube(J+V((0,.0125,0)),(0,1,0),6); schraube(J+aussen*.038-V((0,.0125,0)),(0,-1,0),3)
J1,J2,J3=V((mx+.036,0,az)),V((mx+.036,0,uz)),V((sx,0,az-.036))
for h_ in(az,uz): druck('Schieber Mast',(mx,0,h_),(.044,.044,.046),eckig=[((mx,0,h_),(.0204,.0204,.08))]); knob((mx-.022,0,h_),(-1,0,0),.014)
druck('Schieber Arm',(sx,0,az),(.046,.044,.044),eckig=[((sx,0,az),(.08,.0204,.0204))]); knob((sx,0,az+.022),(0,0,1),.014)
scharnier(J1,(-1,0,0),(1,0,0)); nutprofil(J1+V((.02,0,0)),(.215,0,az)); box('Endkappe',(.218,0,az),(.008,.023,.023),PR,.002)
scharnier(J2,(-1,0,0),J3-J2); scharnier(J3,(0,0,1),J2-J3)
sd=(J3-J2).normalized(); rod('Strebe Vierkantrohr 15',J2+sd*.022,J3-sd*.022,.0075,ALU,True)
leistenpaar((-.015,.165),-.075,.22,az); alight((.075,0,az-.03),.29,.11,3.4)
box('Nutplatte Steuerbox',(mx,-.013,z+.255),(.03,.006,.05),PR,.001); steuerbox((mx,-.034,z+.255),0)
b=pot(.085,0,z+.018,.072,.12,SAGE); plant('monstera',b,.27,3); stake(b,-.045,-.035,.075,[(mx+.05,-.03,z+.19),(mx+.02,-.012,z+.23)])
wire('LED-Kabel',[(-.075,.05,az-.02),(-.095,.035,az-.04),(mx+.012,.024,az-.08),(mx+.008,.026,uz+.04),(mx+.008,.026,uz-.04),(mx+.01,.012,z+.29)],.0016,BLK); netzkabel(mx,.013,z+.24)
finish('A7',ZIEL,KAM,50,[('L','Oberer Schieber: Höhe der Lampe',(mx-.022,-.02,az-.01)),('L','Unterer Schieber: Neigung des Arms',(mx-.022,-.02,uz)),('L','Steuerbox: ESP32, Dimmknopf, Kamera',(mx-.04,-.05,z+.255)),('L','Mast, Nutprofil 20 × 20',(mx-.008,-.01,z+.13)),('R','Arm, Nutprofil 20 × 20',(.12,-.01,az+.006)),('R','Zwei LED-Streifen 24 V im Alu-Profil, 30 cm',(.2,-.057,az-.021)),('R','Dreieck: verstellbare Strebe, Vierkantrohr 15 mm',J2.lerp(J3,.5)+V((.006,-.008,0))),('R','Sonde für Erdfeuchte',(.04,-.045,z+.2))],
       detail=((mx+.085,0,z+.5),(mx+.25,-.66,z+.56),52))

# ---------- A8 ZWEI STUETZEN: Portal aus Nutprofil 2020 ----------
begin('A8 Zwei Stuetzen',56); tisch(); w=.24; az=z+.5; fy=.12
for s in(-1,1):
    x=s*w; nutprofil((x,-fy,z+.016),(x,fy,z+.016)); nutprofil((x,0,z+.026),(x,0,z+.6)); box('Endkappe',(x,0,z+.603),(.023,.023,.008),PR,.002); fusslaschen(x)
    for y in(-fy,fy): box('Fusskappe',(x,y+math.copysign(.003,y),z+.0135),(.026,.012,.027),PR,.003)
    druck('Schieber',(x,0,az),(.044,.044,.05),eckig=[((x,0,az),(.0204,.0204,.08))]); knob((x+s*.022,0,az),(s,0,0),.015)
    box('Steckhuelse',(x-s*.038,0,az),(.04,.028,.028),PR,.002); schraube((x-s*.046,-.014,az),(0,-1,0))
    box('Ecklasche',(x-s*.018,.09,z+.0285),(.056,.02,.005),PR,.001); schraube((x,.09,z+.031),(0,0,1)); schraube((x-s*.034,.09,z+.031),(0,0,1))
nutprofil((-w+.01,.09,z+.016),(w-.01,.09,z+.016),'Querprofil hinten'); nutprofil((-w+.024,0,az),(w-.024,0,az),'Querprofil 2020')
leistenpaar((-.12,.12),-.175,.175,az); alight((0,0,az-.03),.35,.11,4)
box('Nutplatte Steuerbox',(-w,-.013,z+.29),(.03,.006,.05),PR,.001); steuerbox((-w,-.034,z+.29),0)
for i,(x,k,s_,m) in enumerate([(-.095,'herb',.19,TERRA),(.095,'monstera',.22,WHT)]):
    b=pot(x,-.01,z,.068,.115,m); plant(k,b,s_,i+61)
    if not i: stake(b,-.045,-.03,.07,[(-w+.05,-.025,z+.17),(-w+.02,-.012,z+.265)])
wire('LED-Kabel',[(-.175,-.05,az-.018),(-.19,-.035,az-.035),(-w+.02,-.02,az-.06),(-w+.012,-.01,z+.37),(-w+.012,-.012,z+.32)],.0016,BLK); netzkabel(-w,.013,z+.27)
finish('A8',(0,0,z+.3),(.32,-1.75,z+.45),50,[('L','Zwei Schieber mit Drehknopf: Höhe der Lampe',(-w-.02,-.02,az)),('L','Steuerbox: ESP32, Dimmknopf, Kamera',(-w-.04,-.05,z+.29)),('L','Sonde für Erdfeuchte',(-.14,-.05,z+.175)),('L','Füsse und Querprofil hinten: steht stabil',(-w,-fy,z+.02)),('R','Querprofil, Nutprofil 20 × 20',(.05,-.01,az+.006)),('R','Zwei LED-Streifen 24 V im Alu-Profil, 35 cm',(.15,-.057,az-.021)),('R','Zwei Stützen, gleiches Nutprofil',(w,-.01,z+.27)),('R','Breite frei wählbar: nur Profile kürzen',(w,-fy,z+.02))],
       detail=((-w+.05,0,az-.01),(-w+.2,-.5,az+.13),52))

# ---------- A9 DREIECKSTAENDER: zwei schraege Rohre 16, Lampe an beiden Beinen ----------
begin('A9 Dreieckstaender',64); tisch(); mx=-.135; az=z+.53; zu,zo=z+.018,z+.72; yu,yo=.14,.0125; r=.008; tx=.2
def bein(s,h): return V((mx,s*(yu+(yo-yu)*(h-zu)/(zo-zu)),h))
box('Grundplatte',(0,0,z+.009),(.36,.36,.018),WOOD,.004)
for s in(-1,1):
    d=(bein(s,zo)-bein(s,zu)).normalized(); rod('Bein Rundrohr 16',bein(s,zu),bein(s,zo),r,ALU)
    druck('Beinfuss',bein(s,z+.04),(.04,.04,.044),[(bein(s,zu),d,r+.0001)]); box('Flansch',(mx,s*yu,z+.0215),(.08,.04,.007),PR,.002)
    for x in(-.03,.03): schraube((mx+x,s*yu,z+.025),(0,0,1))
    schraube(bein(s,z+.045)+V((.02,0,0)),(1,0,0))
    J=bein(s,az)+V((.037,0,0)); K=V((tx,s*.0145,az)); a=(K-J).normalized(); rz=math.atan2(a.y,a.x)
    druck('Schieber Bein',bein(s,az),(.042,.04,.05),[(bein(s,az),d,r+.0001)]); knob(bein(s,az)+V((0,s*.02,0)),(0,s,0),.014)
    box('Zungensteg',J-V((.01,0,0)),(.02,.026,.009),PR,.0008); rod('Gelenkzunge',J-V((0,0,.0045)),J+V((0,0,.0045)),.0135,PR,bev=.0008)
    for q in(-1,1): rod('Gelenkgabel',J+V((0,0,q*.0052)),J+V((0,0,q*.0118)),.0135,PR,bev=.0012)
    schraube(J+V((0,0,.0118)),(0,0,1)); rod('Steckhuelse',J+a*.0145,J+a*.05,.0115,PR,True,bev=.002); schraube(J+a*.036+V((0,0,.0115)),(0,0,1),3)
    rod('Arm Vierkantrohr 15',J+a*.022,K+a*.008,.0075,ALU,True); schraube(K+V((0,0,.0125)),(0,0,1))
    L=(K-J).length; ab=V((0,0,-.0125)); leiste(J+a*.06+ab,J+a*(L-.028)+ab)
    for t_ in(.085,L-.055): box('Leistenclip',J+a*t_-V((0,0,.003)),(.018,.023,.027),PR,.002,rz)
    l=bpy.data.lights.new('LED-Licht','AREA'); l.energy=1.9; l.color=(1,.86,.68); l.shape='RECTANGLE'; l.size=L-.09; l.size_y=.02
    o=bpy.data.objects.new('LED-Licht',l); bpy.data.collections['A9 Dreieckstaender'].objects.link(o); o.location=V((64,0,0))+(J+K)/2-V((0,0,.025)); o.rotation_euler=(0,0,rz); o.visible_camera=False
druck('Kopfstueck',(mx,0,zo-.012),(.036,.062,.05),bev=.006)
for y in(-.018,.018): schraube((mx+.018,y,zo-.012),(1,0,0))
for q in(-1,1): box('Spitze',(tx,0,az+q*.01),(.036,.056,.005),PR,.002)
box('Spitze vorne',(tx+.0155,0,az),(.005,.056,.025),PR,.002)
bz=z+.29; c=bein(-1,bz); d=(bein(-1,zo)-bein(-1,zu)).normalized()
druck('Klemme Steuerbox',c-V((0,.004,0)),(.034,.036,.036),[(c,d,r+.0001)],bev=.003); steuerbox(c-V((-.01,.036,0)),.45)
b=pot(.065,0,z+.018,.072,.12,WHT); plant('monstera',b,.27,3); stake(b,-.03,-.05,.075,[(-.03,-.09,z+.17),c+V((.03,-.01,-.06)),c+V((.012,0,-.02))])
J=bein(-1,az); wire('LED-Kabel',[J+V((.1,.012,-.014)),J+V((.06,-.002,-.04)),J+V((.011,-.006,-.07)),bein(-1,z+.4)+V((.0095,0,0)),c+V((.0095,0,.02))],.0016,BLK)
wire('Kabel 24 V',[c+V((-.009,0,-.02)),bein(-1,z+.15)+V((-.01,0,0)),bein(-1,z+.065)+V((-.022,0,0)),(mx-.05,-.13,z+.02),(mx-.1,-.09,z+.003),(-.4,.03,z+.003),(-.7,.12,z+.003)],.0022,BLK)
finish('A9',(-.0,0,z+.355),(.82,-1.42,z+.62),50,[('L','Kopfstück verbindet beide Beine',(mx-.01,-.03,zo-.012)),('L','Zwei Schieber: Lampe von 30 bis 60 cm verstellbar',bein(-1,az)+V((-.015,-.02,0))),('L','Steuerbox: ESP32, Dimmknopf, Kamera',c+V((-.035,-.06,0))),('L','Zwei schräge Beine, Alu-Rundrohr 16 mm',bein(-1,z+.16)),('L','Beinfuss, mit M5 verschraubt',(mx-.01,-yu-.02,z+.04)),('R','Zwei Arme, Vierkantrohr 15 mm',(.08,-.03,az+.0075)),('R','LED-Streifen 24 V unter jedem Arm',(.15,-.03,az-.0125)),('R','Spitze verbindet beide Arme',(tx+.018,0,az)),('R','Sonde für Erdfeuchte',(.035,-.055,z+.205)),('R','Topf steht auf der Platte: kippt nicht',(.15,-.12,z+.018))],
       detail=((mx+.09,0,az+.03),(mx+.5,-.52,az+.27),50))

ausgabe('varianten_a','notes_a')
