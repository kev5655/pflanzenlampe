import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import *

# ---------- A MAST (Tisch, rund 25 mm) ----------
begin('A Mast',0); z=.5; box('Sideboard',(0,0,z/2),(1.5,.5,z),SIDE,.006)
box('Grundplatte',(0,0,z+.009),(.34,.22,.018),WOOD,.006); mx=-.125
rod('Mastfuss',(mx,0,z+.018),(mx,0,z+.07),.027,PR,r2=.019,bev=.003); rod('Mast rund 25',(mx,0,z+.02),(mx,0,z+.68),.0125,BLK); rod('Endkappe',(mx,0,z+.675),(mx,0,z+.69),.0145,PR,bev=.003)
az=z+.585; box('Kreuzklemme',(mx,0,az),(.048,.05,.056),PR,.008); knob((mx,-.025,az+.012),(0,-1,0),.014)
rod('Arm rund 16',(mx-.07,0,az),(.095,0,az),.008,ALU); rod('Endkappe',(mx-.078,0,az),(mx-.066,0,az),.0105,PR,bev=.002)
box('Lampengelenk',(.08,0,az-.012),(.032,.03,.05),PR,.007); knob((.08,-.015,az-.015),(0,-1,0),.011)
rod('Lampe Scheibe',(.08,0,az-.055),(.08,0,az-.036),.115,BLK,bev=.004); torus('Lampenring',(.08,0,az-.05),.115,.006,PR,1.4); rod('LED',(.08,0,az-.0575),(.08,0,az-.0555),.103,LED); alight((.08,0,az-.062),.2,.2,3.2,True)
box('Klemme Sensorbox',(mx,0,z+.36),(.044,.044,.04),PR,.007); brain((mx,-.04,z+.36),.45)
b=pot(.07,0,z+.018,.072,.12,WHT); plant('monstera',b,.3,3); stake(b,-.045,-.035,.075,[(mx+.03,-.02,z+.2),(mx+.012,-.02,z+.335)])
wire('Netzkabel',[(mx,.02,z+.04),(mx-.02,.09,z+.022),(mx-.06,.125,z+.004),(mx-.16,.15,z+.004),(-.4,.19,z+.004),(-.6,.21,z+.004)],.0025,BLK)
finish('A',(0,0,z+.335),(.28,-1.55,z+.62),50,[('L','Kreuzklemme: lösen, schieben, festdrehen',(mx-.02,-.02,az)),('L','Sensorbox mit WLAN-Controller und Kamera',(mx-.04,-.05,z+.36)),('L','Mast, Rundrohr 25 mm',(mx-.01,0,z+.22)),('R','Lampenkopf, austauschbar und kippbar',(.19,-.02,az-.045)),('R','Arm 16 mm, seitlich verschiebbar',(.03,0,az+.006)),('R','Sonde für Erdfeuchte und Licht',(.03,-.04,z+.2)),('R','Topf steht auf der Platte: kippt nicht',(.15,-.1,z+.012))])

# ---------- B PORTAL (Tisch, Vierkant 20) ----------
begin('B Portal',8); box('Sideboard',(0,0,z/2),(1.7,.5,z),SIDE,.006); hx=.42; bz=z+.46
for s in(-1,1):
    x=s*hx; rod('Fuss Vierkant',(x,-.13,z+.016),(x,.13,z+.016),.01,ALU,True); rod('Pfosten Vierkant 20',(x,0,z+.02),(x,0,z+.6),.01,ALU,True)
    box('T-Verbinder',(x,0,z+.026),(.032,.07,.045),PR,.005); box('Kappe',(x,0,z+.603),(.024,.024,.012),PR,.003)
    for y in(-.13,.13): box('Gummifuss',(x,y,z+.014),(.026,.02,.028),PR,.004)
    box('Schiebeklemme',(x,0,bz),(.042,.042,.06),PR,.006); knob((x+s*.021,0,bz),(s,0,0),.015)
rod('Querstange hinten',(-hx,.05,z+.02),(hx,.05,z+.02),.008,ALU,True); rod('Querstange Vierkant 20',(-hx,0,bz),(hx,0,bz),.01,ALU,True)
box('LED-Leiste',(0,0,bz-.026),(.7,.045,.016),BLK,.003); box('LED',(0,0,bz-.035),(.68,.034,.003),LED,.0005); alight((0,0,bz-.04),.68,.034,5)
for x in(-.27,.27): box('Leistenclip',(x,0,bz-.008),(.028,.054,.042),PR,.004)
box('Klemme Sensorbox',(-hx,0,z+.27),(.038,.038,.04),PR,.005); brain((-hx+.045,-.034,z+.27),.5)
for i,(x,k,s,m) in enumerate([(-.24,'herb',.15,TERRA),(-.08,'snake',.22,WHT),(.085,'herb',.17,SAGE),(.25,'bush',.19,TERRA)]):
    b=pot(x,0,z,.062,.105,m); plant(k,b,s,i+20)
    if i in(0,2): stake(b,.02,-.04,.07,[(x-.07,.03,z+.12),(x-.13,.06,z+.04),(-hx+.02,.05,z+.035)] )
finish('B',(0,0,z+.3),(.42,-1.95,z+.6),46,[('L','Zwei Schiebeklemmen mit Drehknopf',(-hx-.02,-.02,bz)),('L','Sensorbox mit WLAN-Controller und Kamera',(-hx+.02,-.05,z+.27)),('L','T-Verbinder als Steckteil',(-hx,-.035,z+.026)),('R','LED-Leiste, mit Clips montiert',(.2,-.02,bz-.02)),('R','Pfosten, Vierkant 20 × 20 mm',(hx,-.01,z+.34)),('R','Sonde je Topf für Erdfeuchte',(.105,-.04,z+.165)),('R','Breite frei wählbar: nur Stange kürzen',(hx,-.12,z+.016))])

# ---------- C STATIV (Boden, Rundholz) ----------
begin('C Stativ',16); hz=1.62; r0,r1=.46,.06
for i in range(3):
    a=-pi/2+.5+i*2*pi/3; f=lambda t,k=0:V(((r1+(r0-r1)*t)*math.cos(a),(r1+(r0-r1)*t)*math.sin(a),hz*(1-t)+.02*t))
    rod('Bein Rundholz 22',f(-.02),f(1),.011,WOOD); rod('Huelse',f(.0),f(.075),.0165,PR,bev=.003); rod('Fuss',f(.975),f(1.008),.0155,PR,bev=.004)
    if i==0: bl,ba=f(.5),a
rod('Nabe',(0,0,hz-.035),(0,0,hz+.02),.08,PR,bev=.01); rod('Klemmkragen',(0,0,hz+.015),(0,0,hz+.06),.022,PR,bev=.004); knob((0,-.022,hz+.04),(0,-1,0),.015)
lz=1.17; rod('Hubrohr rund 16',(0,0,lz),(0,0,hz+.3),.008,BLK); rod('Endkappe',(0,0,hz+.295),(0,0,hz+.312),.011,PR,bev=.003)
rod('Nabe Lampe',(0,0,lz-.012),(0,0,lz+.03),.024,PR,bev=.005); torus('Ringlampe',(0,0,lz),.135,.013,BLK); torus('LED',(0,0,lz-.006),.135,.0105,LED)
for i in range(3): a=i*2*pi/3+.3; rod('Speiche',(0,0,lz+.004),(.13*math.cos(a),.13*math.sin(a),lz+.004),.005,ALU)
alight((0,0,lz-.03),.28,.28,9,True)
box('Klemme Sensorbox',bl,(.04,.04,.05),PR,.006); brain(bl+V((0,-.036,0)),-.35)
b=pot(0,0,0,.15,.27,WHT); plant('monstera',b,.8,9); stake(b,.07,-.1,.12,[(.16,-.12,.4),(.22,-.13,.6),bl+V((0,.01,-.03))])
finish('C',(0,0,.93),(.7,-4.3,1.35),49,[('L','Hubrohr gleitet durch die Nabe',(0,0,hz+.2)),('L','Ringlampe, an drei Speichen montiert',(-.14,0,lz)),('L','Beine, Rundholz 22 mm',(-.3,-.1,.6)),('R','Nabe mit Klemmkragen, 3D-Druck',(.07,-.02,hz)),('R','Sensorbox mit WLAN-Controller und Kamera',bl+V((.03,-.05,0))),('R','Sonde für Erdfeuchte und Licht',(.07,-.1,.38)),('R','Druckfüsse, rutschfest',(r0*math.cos(-pi/2+.5),r0*math.sin(-pi/2+.5),.03))],1.0)

# ---------- D REGALTURM (Boden, Vierkant 20) ----------
begin('D Regalturm',24); w,d,H=.25,.17,1.3
for sx in(-1,1):
    for sy in(-1,1):
        rod('Pfosten Vierkant 20',(sx*w,sy*d,.0),(sx*w,sy*d,H),.01,BLK,True); box('Fuss',(sx*w,sy*d,.012),(.032,.032,.024),PR,.005)
for n,zz in enumerate((.14,.7,H-.01)):
    for sy in(-1,1): rod('Traeger',(-w,sy*d,zz),(w,sy*d,zz),.01,BLK,True)
    for sx in(-1,1):
        rod('Traeger',(sx*w,-d,zz),(sx*w,d,zz),.01,BLK,True)
        for sy in(-1,1): box('Eckverbinder',(sx*w,sy*d,zz),(.036,.036,.05),PR,.006)
    box('Boden Holz',(0,0,zz+.017),(2*w-.04,2*d+.01,.014),WOOD,.003)
for zz,pw in((.55,5),(1.13,5)):
    for sx in(-1,1):
        rod('Lampentraeger',(sx*w,-d,zz),(sx*w,d,zz),.007,ALU,True)
        for sy in(-1,1): box('Schiebeklemme',(sx*w,sy*d,zz),(.037,.037,.042),PR,.006); knob((sx*(w+.018),sy*d,zz),(sx,0,0),.012)
    box('LED-Panel',(0,0,zz),(2*w-.02,.2,.014),WHT,.003); box('LED',(0,0,zz-.008),(2*w-.07,.17,.003),LED,.0005); alight((0,0,zz-.013),2*w-.07,.17,pw)
    for sx in(-1,1): box('Panelhalter',(sx*(w-.018),0,zz),(.04,.06,.026),PR,.005)
brain((w-.055,-d-.028,.765-.065),0)
for i,(x,k,s,m,zz,r) in enumerate([(-.13,'bush',.22,TERRA,.164,.065),(.03,'herb',.17,WHT,.164,.06),(.165,'snake',.22,SAGE,.164,.055),(-.12,'snake',.24,WHT,.724,.065),(.06,'herb',.18,TERRA,.724,.065),(-.11,'trail',.3,SAGE,1.314,.07),(.11,'monstera',.22,WHT,1.314,.06)]):
    b=pot(x,-.02 if k!='trail' else -.07,zz,r,.1,m); plant(k,b,s,i+50)
    if i in(1,4): stake(b,.02,-.04,.06,[(x+.1,.05,zz+.11),(w-.03,.1,zz+.05),(w-.012,d-.02,zz+.02)])
finish('D',(0,0,.77),(1.25,-3.5,1.4),52,[('L','Eckverbinder, überall dasselbe Druckteil',(-w,-d,.7)),('L','Lampenpanel je Etage, eigene Höhe',(-.16,-.1,1.13)),('L','Rahmen, Vierkant 20 × 20 mm',(-w,-d,.36)),('R','Vier Schiebeklemmen pro Panel',(w+.03,-d,1.13)),('R','Sensorbox mit WLAN-Controller und Kamera',(w-.03,-d-.045,.7)),('R','Sonde je Topf für Erdfeuchte',(.05,-.06,.33)),('R','Druckfüsse',(w,-d,.015))],1.0)

# ---------- E HAENGEND (Decke, Kette und Schnur) ----------
begin('E Haengend',32); Z=2.4; R=.155; tz=1.36; hub=2.16; lz=1.9
CORD=mat('Schnur',(.62,.52,.38),.9)
box('Decke',(0,-1,Z+.02),(6,5.5,.04),WHT,0)
rod('Deckenrosette',(0,0,Z-.028),(0,0,Z),.05,PR,r2=.06,bev=.004); torus('Deckenhaken',(0,0,Z-.036),.011,.0028,ALU)
chain((0,0,Z-.045),(0,0,hub+.03),9); torus('Stahlring',(0,0,hub+.012),.014,.0035,ALU)
rod('Schnurverteiler',(0,0,hub-.02),(0,0,hub+.008),.03,PR,bev=.005)
angs=[pi*1.12,-pi*.12,pi/2]
for a in angs:
    e=V((R*math.cos(a),R*math.sin(a),0)); rod('Tragschnur',(e.x*.15,e.y*.15,hub-.01),e+V((0,0,tz-.01)),.0022,CORD)
    ball('Knoten',e+V((0,0,tz-.018)),.008,CORD); rod('Schnurhuelse',e+V((0,0,tz-.008)),e+V((0,0,tz+.03)),.009,PR,bev=.003)
rod('Tablett Holz',(0,0,tz),(0,0,tz+.016),R+.02,WOOD,bev=.005)
for dx in(-.011,.011): rod('Lampenschnur',(dx,0,lz+.035),(dx,0,hub-.015),.0018,CORD)
box('Schnurklemme',(0,0,2.045),(.044,.022,.03),PR,.006); knob((0,-.011,2.045),(0,-1,0),.011)
rod('Lampenhalter',(0,0,lz+.004),(0,0,lz+.04),.03,PR,r2=.018,bev=.004); rod('Lampe Scheibe',(0,0,lz-.012),(0,0,lz+.006),.092,BLK,bev=.004); torus('Lampenring',(0,0,lz-.007),.092,.0055,PR,1.4); rod('LED',(0,0,lz-.0145),(0,0,lz-.0125),.082,LED); alight((0,0,lz-.02),.16,.16,3.2,True)
t=.62; q=V((R*math.cos(angs[0]),R*math.sin(angs[0]),0)); sp=V((q.x*(.15+.85*t),q.y*(.15+.85*t),hub+(tz-hub)*t))
box('Schnurklemme Box',sp,(.024,.024,.05),PR,.005); brain(sp+V((-.018,-.026,0)),.7)
b=pot(0,0,tz+.016,.075,.12,WHT); plant('monstera',b,.27,5); stake(b,.045,-.04,.07,[(.1,-.02,tz+.2),V((R*math.cos(angs[1])*.9,R*math.sin(angs[1])*.9,tz+.3)),(.05,-.02,hub-.05),(.012,-.01,hub-.015)])
wire('Netzkabel',[(0,.012,lz+.03),(.016,.014,2.05),(.012,.02,hub),(.02,.01,2.28),(.018,.01,Z-.02)],.002,BLK)
finish('E',(0,0,1.86),(.5,-2.9,1.78),55,[('L','Kette in der Länge einhängen: alles rauf oder runter',(0,-.01,2.27)),('L','Schnurklemme: nur die Lampe verstellen',(-.02,-.02,2.045)),('L','Sensorbox mit WLAN-Controller und Kamera',sp+V((-.05,-.05,0))),('L','Tablett aus Holz für jeden Topf',(-.12,-.11,tz+.008)),('R','Deckenrosette verdeckt Haken und Kabel',(.05,-.02,Z-.016)),('R','Last hängt am Stahlring, nicht am Druckteil',(.014,-.005,hub+.012)),('R','Leichte Lampe, austauschbar',(.085,-.04,lz-.004)),('R','Sonde für Erdfeuchte und Licht',(.045,-.045,tz+.2))],1.0)

# ---------- F TABLAR (Wand, unter das Regalbrett geklemmt) ----------
begin('F Tablar',40); wy=.2; yb=wy-.02; D_=.22; yc=yb-D_/2; th=.022; SW=.9
levels=(.85,1.27,1.69)
for zz in levels:
    box('Tablar',(0,yc,zz),(SW,D_,th),WOOD,.002)
    for x in(-.36,.36): box('Wandwinkel',(x,yb-.003,zz-.06),(.022,.006,.1),BLK,.001); box('Wandwinkel',(x,yc+.02,zz-th/2-.003),(.022,D_-.04,.006),BLK,.001)
yf=yb-D_
for n,(zz,drop) in enumerate(((levels[1],.075),(levels[2],.045))):
    u_=zz-th/2; lz=u_-drop
    for x in(-.27,.27):
        box('Tablarklemme oben',(x,yf+.02,zz+th/2+.003),(.04,.05,.006),PR,.002); box('Tablarklemme vorne',(x,yf-.004,zz-.004),(.04,.008,th+.028),PR,.002)
        box('Tablarklemme unten',(x,yf+.05,u_-.014),(.04,.112,.01),PR,.003); knob((x,yf+.022,u_-.018),(0,0,-1),.011)
        rod('Hubstange rund 10',(x,yf+.085,u_-.012),(x,yf+.085,u_-.125),.005,ALU); rod('Endkappe',(x,yf+.085,u_-.122),(x,yf+.085,u_-.132),.0075,PR,bev=.002)
        box('Schieber',(x,yf+.085,lz),(.03,.032,.032),PR,.005); knob((x,yf+.069,lz),(0,-1,0),.01)
    box('LED-Leiste',(0,yf+.115,lz),(.72,.04,.014),BLK,.003); box('LED',(0,yf+.115,lz-.008),(.7,.03,.003),LED,.0005); alight((0,yf+.115,lz-.013),.7,.03,3.6)
brain((-.41,yf+.05,levels[2]-.065),.75); box('Halter Sensorbox',(-.41,yf+.05,levels[2]-.024),(.03,.04,.028),PR,.004)
wire('Verbindungskabel',[(.36,yf+.115,levels[2]-.056),(.42,yf+.15,levels[2]-.07),(.475,yb-.032,levels[2]-.12),(.475,yb-.032,levels[1]+.05),(.475,yb-.032,levels[1]-.05),(.42,yf+.15,levels[1]-.09),(.36,yf+.115,levels[1]-.086)],.002,BLK)
for i,(x,k,s_,m,l,r_) in enumerate([(-.3,'bush',.17,TERRA,0,.058),(-.1,'snake',.19,WHT,0,.056),(.11,'herb',.14,SAGE,0,.058),(.31,'monstera',.17,WHT,0,.058),(-.24,'herb',.15,WHT,1,.058),(-.02,'bush',.17,SAGE,1,.058),(.22,'snake',.2,TERRA,1,.056),(-.3,'monstera',.22,TERRA,2,.06),(.02,'snake',.22,WHT,2,.056),(.27,'bush',.2,SAGE,2,.06)]):
    zt=levels[l]+th/2; b=pot(x,yc+.005,zt,r_,.095,m); plant(k,b,s_,i+80)
    if i in(2,4): stake(b,.02,-.035,.05,[(x+.07,yc+.04,zt+.1),(x+.09,yb-.02,zt+.06),(x+.09,yb-.01,zt+.005)])
finish('F',(0,.1,1.36),(.75,-3.0,1.5),52,[('L','Sensorbox mit WLAN-Controller und Kamera',(-.42,yf+.03,levels[2]-.065)),('L','Klemme am Tablar: kein Bohren',(-.27,yf-.008,levels[1]-.004)),('L','Schieber: Lampe 3 bis 11 cm tiefer',(-.27,yf+.06,levels[1]-.086)),('L','Vorhandenes Tablar, 18 bis 25 mm dick',(-.4,yf,levels[0])),('R','LED-Leiste beleuchtet das Tablar darunter',(.1,yf+.095,levels[2]-.056)),('R','Ein Kabel verbindet alle Etagen',(.475,yb-.032,levels[1]+.15)),('R','Sonde je Topf für Erdfeuchte',(.13,yc-.035,levels[0]+.15))],wy)

ausgabe('alle_entwuerfe','notes')
