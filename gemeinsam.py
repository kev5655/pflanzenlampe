import bpy,bmesh,math,random,json,sys,os
from mathutils import Vector as V, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; 
OUT=os.path.dirname(os.path.abspath(__file__))
pi=math.pi; COL=None; OFF=V((0,0,0))
def mat(n,c,r=.5,m=0,e=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=next(x for x in M.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    M.diffuse_color=(*c,1); return M
PR=mat('3D-Druck orange',(.85,.17,.03),.45); ALU=mat('Aluminium',(.62,.63,.65),.3,1); BLK=mat('Schwarz matt',(.018,.018,.02),.4)
WOOD=mat('Holz',(.5,.29,.13),.5); WHT=mat('Weiss',(.8,.79,.76),.4); LED=mat('LED',(1,.86,.66),.5,0,7); GLASS=mat('Linse',(.01,.01,.03),.05)
GRN=mat('Status-LED',(.05,1,.2),.5,0,6); SOIL=mat('Erde',(.035,.02,.012),.95); TERRA=mat('Terrakotta',(.48,.19,.1),.8); SAGE=mat('Topf salbei',(.27,.36,.3),.6)
L1=mat('Blatt dunkel',(.025,.13,.035),.4); L2=mat('Blatt hell',(.1,.28,.04),.45); L3=mat('Blatt blau',(.05,.17,.09),.45)
WALL=mat('Wand',(.5,.47,.43),.9); FLOOR=mat('Boden',(.33,.24,.17),.6); SIDE=mat('Sideboard',(.42,.28,.16),.5)
def obj(name,bm,m,smooth=False,bev=0,seg=3):
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); COL.objects.link(o); o.location=OFF
    if bev:
        b=o.modifiers.new('Fase','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    return o
def rod(name,a,b,r,m,sq=False,r2=None,bev=.0008):
    a,b=V(a),V(b); d=b-a; bm=bmesh.new()
    if sq: bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(2*r,2*r,d.length),verts=bm.verts)
    else: bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=r,radius2=r if r2 is None else r2,depth=d.length)
    q=V((0,0,1)).rotation_difference(d)
    if sq and abs(d.z)<1e-6: q=Quaternion((0,0,1),math.atan2(d.y,d.x))@Quaternion((0,1,0),pi/2)
    bmesh.ops.transform(bm,matrix=Matrix.Translation((a+b)/2)@q.to_matrix().to_4x4(),verts=bm.verts)
    o=obj(name,bm,m,False,bev)
    if not sq:
        for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o
def box(name,c,s,m,bev=.003,rz=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    bmesh.ops.transform(bm,matrix=Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z'),verts=bm.verts); return obj(name,bm,m,False,bev)
def ball(name,c,r,m):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=r); bmesh.ops.translate(bm,vec=c,verts=bm.verts); return obj(name,bm,m,True)
def torus(name,c,R,r,m,sz=1):
    bm=bmesh.new(); g=[]
    for i in range(72):
        a=2*pi*i/72; g.append([bm.verts.new((c[0]+(R+r*math.cos(b))*math.cos(a),c[1]+(R+r*math.cos(b))*math.sin(a),c[2]+sz*r*math.sin(b))) for b in [2*pi*j/16 for j in range(16)]])
    for i in range(72):
        for j in range(16): bm.faces.new((g[i][j],g[(i+1)%72][j],g[(i+1)%72][(j+1)%16],g[i][(j+1)%16]))
    return obj(name,bm,m,True)
def wire(name,pts,r,m):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.resolution_u=8; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    c.materials.append(m); o=bpy.data.objects.new(name,c); COL.objects.link(o); o.location=OFF
def leaf(p,az,L,W,el,droop,m,notch=False,fold=.25):
    n=44 if notch else 14; bm=bmesh.new(); rows=[]; p=V(p); side=V((-math.sin(az),math.cos(az),0))
    for i in range(n+1):
        t=i/n; e=el-droop*t; d=V((math.cos(az)*math.cos(e),math.sin(az)*math.cos(e),math.sin(e))); up=side.cross(d)*-1
        w=W*.5*math.sin(pi*min(1,t**(.6 if notch else .8)))+.0004
        if notch and .22<t<.9 and int(t*n)%6<2: w*=.5
        rows.append([bm.verts.new(p+side*w*s+up*abs(s)*w*fold) for s in(-1,-.5,0,.5,1)]); p=p+d*(L/n)
    for a,b in zip(rows,rows[1:]):
        for j in range(4): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    obj('Blatt',bm,m,True)
def pot(x,y,z,r,h,m):
    bm=bmesh.new(); prof=[(0,0),(r*.74,0),(r*.97,h*.98),(r,h),(r*.92,h),(r*.9,h*.88),(0,h*.88)]; n=56; g=[]
    for a,b in prof: g.append([bm.verts.new((x+a*math.cos(2*pi*i/n),y+a*math.sin(2*pi*i/n),z+b)) for i in range(n)] if a else [bm.verts.new((x,y,z+b))]*n)
    for A,B in zip(g,g[1:]):
        for i in range(n):
            vs=list(dict.fromkeys((A[i],A[(i+1)%n],B[(i+1)%n],B[i])))
            if len(vs)>2: bm.faces.new(vs)
    obj('Topf',bm,m,True,.001); rod('Erde',(x,y,z+h*.8),(x,y,z+h*.9),r*.89,SOIL); return V((x,y,z+h*.9))
def plant(kind,b,s,seed):
    R=random.Random(seed); u=R.uniform
    if kind=='snake':
        for i in range(11): a=i*2.4; q=.12*s*(i/11)**.5; leaf(b+V((q*math.cos(a),q*math.sin(a),0)),a,s*u(.7,1),s*.13,u(1.3,1.52),u(-.05,.2),L3 if i%2 else L1,fold=.5)
    elif kind in('monstera','bush'):
        N=13 if kind=='monstera' else 24
        for i in range(N):
            a=i*2.4+u(-.2,.2); t=i/N; h=s*(.28+.5*t); out=s*(.36-.2*t); e=b+V((out*math.cos(a),out*math.sin(a),h))
            wire('Stiel',[b,b+V((out*.3*math.cos(a),out*.3*math.sin(a),h*.6)),e],s*.007,L2)
            k=.42 if kind=='monstera' else .25
            leaf(e,a,s*k,s*k*(.8 if kind=='monstera' else .5),u(.1,.4),u(.8,1.3),L1 if kind=='monstera' else L2,kind=='monstera')
    elif kind=='herb':
        for i in range(20):
            a=i*2.4; q=s*.38*(i/20)**.5; h=s*u(.55,.95); tip=b+V((q*1.5*math.cos(a),q*1.5*math.sin(a),h)); o=b+V((q*.6*math.cos(a),q*.6*math.sin(a),0)); wire('Stiel',[o,(o+tip)/2,tip],s*.008,L2)
            for k in range(9): leaf(o.lerp(tip,.35+.08*k),a+k*2.4,s*.24,s*.14,u(.2,.7),.8,L2 if i%3 else L1)
    elif kind=='trail':
        for i in range(15):
            a=-pi*(i+.5)/15; D=u(.25,1)*s; r=.13*s+.02; c=math.cos(a); pts=[b,b+V((r*c,-.05,.022)),b+V((r*1.8*c,-.1,-.02)),b+V((r*2*c,-.135-u(0,.02),-D))]; wire('Ranke',pts,.0012,L2)
            for k in range(8): leaf(pts[2].lerp(pts[3],k/7),a+(k%2*2-1)*.9,.048,.036,.1,1.1,L2 if k%2 else L1)
            leaf(b+V((r*.6*math.cos(a),r*.6*math.sin(a),.02)),a,.055,.04,.8,1,L2)
def knob(c,d,r=.012):
    c,d=V(c),V(d).normalized(); rod('Schraube',c,c+d*.014,.004,ALU); rod('Drehknopf',c+d*.012,c+d*.027,r,PR,bev=.002)
def brain(c,rz=0):   # Sensorbox: Front zeigt nach -Y
    q=Matrix.Rotation(rz,3,'Z'); c=V(c); P=lambda x,y,z:c+q@V((x,y,z))
    box('Sensorbox ESP32',c,(.082,.034,.056),PR,.007,rz); box('Front',P(0,-.0172,0),(.072,.003,.046),BLK,.001,rz)
    rod('Kamera-Ring',P(-.016,-.018,.004),P(-.016,-.025,.004),.0125,WHT); rod('Kamera',P(-.016,-.025,.004),P(-.016,-.0265,.004),.009,GLASS)
    for i in range(4): box('Lueftung',P(.017,-.019,.012-i*.007),(.022,.002,.0028),WHT,.0005,rz)
    ball('Status-LED',P(.017,-.019,-.016),.0025,GRN); ball('Lichtsensor',P(.022,0,.028),.008,WHT)
def stake(b,x,y,h,to):  # Erdsonde + Lichtsensor auf Blatthoehe
    p=b+V((x,y,0)); box('Erdsonde',p+V((0,0,h/2)),(.016,.004,h),PR,.001); box('Sondenkopf',p+V((0,0,h)),(.028,.016,.02),PR,.004); ball('Lichtsensor',p+V((0,0,h+.01)),.006,WHT)
    wire('Kabel',[p+V((0,.008,h)),*[V(t) for t in to]],.0016,BLK)
def alight(c,sx,sy,p,disk=False):
    l=bpy.data.lights.new('LED-Licht','AREA'); l.energy=p; l.color=(1,.86,.68); l.shape='ELLIPSE' if disk else 'RECTANGLE'; l.size=sx; l.size_y=sy
    o=bpy.data.objects.new('LED-Licht',l); COL.objects.link(o); o.location=OFF+V(c); o.visible_camera=False
def chain(a,b,n):  # Kettenglieder, abwechselnd um 90 Grad gedreht
    a,b=V(a),V(b); L=(b-a).length/n
    for i in range(n):
        o=torus('Kettenglied',(0,0,0),.0085,.0021,ALU); o.location=OFF+a.lerp(b,(i+.5)/n); o.scale=(1,L/.0085*.72,1); o.rotation_euler=(pi/2,0,(i%2)*pi/2)
C=[]
def begin(n,x):
    global COL,OFF
    COL=bpy.data.collections.new(n); S.collection.children.link(COL); OFF=V((x,0,0))
def finish(key,target,cam,lens,notes,wy=.75,detail=None):
    box('Boden',(0,-1,-.02),(6,2*wy+4,.04),FLOOR,0); box('Wand',(0,wy,1.5),(6,.04,3.4),WALL,0)
    l=bpy.data.lights.new('Softbox','AREA'); l.energy=34; l.size=1.4; l.color=(1,.96,.92); o=bpy.data.objects.new('Softbox',l); COL.objects.link(o); p=V((-1.6,-1.7,2.2)); o.location=OFF+p; o.rotation_euler=(V(target)-p).to_track_quat('-Z','Y').to_euler()
    cd=bpy.data.cameras.new('Kamera '+key); cd.lens=lens; co=bpy.data.objects.new('Kamera '+key,cd); COL.objects.link(co); co.location=OFF+V(cam); co.rotation_euler=(V(target)-V(cam)).to_track_quat('-Z','Y').to_euler()
    if detail:
        dt,dc,dl=detail; dd=bpy.data.cameras.new('Detail '+key); dd.lens=dl; do=bpy.data.objects.new('Detail '+key,dd); COL.objects.link(do)
        do.location=OFF+V(dc); do.rotation_euler=(V(dt)-V(dc)).to_track_quat('-Z','Y').to_euler()
    C.append((key,COL,co,[(s,t,OFF+V(p)) for s,t,p in notes]))
def gpu():  # GPU nutzen, falls vorhanden
    p=bpy.context.preferences.addons['cycles'].preferences
    for typ in('OPTIX','CUDA','HIP','ONEAPI','METAL'):
        try: p.compute_device_type=typ
        except TypeError: continue
        p.get_devices(); ds=[d for d in p.devices if d.type==typ]
        if ds:
            for d in p.devices: d.use=d.type==typ
            S.cycles.device='GPU'; return
    p.compute_device_type='NONE'
def ausgabe(sammel,notizen):  # rendern und .blend-Dateien schreiben
    alle=[c[0] for c in C]; n=os.environ.get('NUR',''); nur=[k for k in alle if k in n] or alle
    W=bpy.data.worlds.new('Welt'); S.world=W; W.use_nodes=True
    bg=next((n for n in W.node_tree.nodes if n.type=='BACKGROUND'),None); bg.inputs[0].default_value=(.75,.83,1,1); bg.inputs[1].default_value=.22
    S.render.engine='CYCLES'; gpu(); S.cycles.samples=int(sys.argv[-2]); S.cycles.use_denoising=True; S.cycles.max_bounces=6
    S.render.resolution_x,S.render.resolution_y=1600,1200; S.render.resolution_percentage=int(sys.argv[-1]); S.view_settings.view_transform='AgX'; S.view_settings.exposure=.85
    S.unit_settings.length_unit='MILLIMETERS'; N={}
    for k,c,cam,notes in C:
        S.camera=cam; bpy.context.view_layer.update(); N[k]=[(s,t,*world_to_camera_view(S,cam,p)[:2]) for s,t,p in notes]
        for k2,c2,_,_ in C: c2.hide_render=(k2!=k)
        if k in nur: S.render.filepath=f'{OUT}/renders/roh/{k}.png'; bpy.ops.render.render(write_still=True)
        if k in nur and (dt:=bpy.data.objects.get('Detail '+k)): S.camera=dt; S.render.filepath=f'{OUT}/renders/roh/{k}_detail.png'; bpy.ops.render.render(write_still=True)
    for _,c,_,_ in C: c.hide_render=False
    json.dump(N,open(OUT+f'/renders/roh/{notizen}.json','w')); S.camera=C[0][2]
    bpy.context.preferences.filepaths.save_version=0
    ALL=OUT+f'/blender/{sammel}.blend'; NAMES=[(k,c.name,cam.location.x) for k,c,cam,_ in C]; XS={k:8*i for i,(k,_,_) in enumerate(NAMES)}
    bpy.ops.wm.save_as_mainfile(filepath=ALL)
    for k,n,_ in NAMES:   # je Entwurf eine eigene Datei, am Nullpunkt
        bpy.ops.wm.open_mainfile(filepath=ALL); sc=bpy.context.scene
        for c in list(bpy.data.collections):
            if c.name!=n:
                for o in list(c.objects): bpy.data.objects.remove(o)
                bpy.data.collections.remove(c)
        for o in bpy.data.objects: o.location.x-=XS[k]
        sc.camera=bpy.data.objects['Kamera '+k]; bpy.data.orphans_purge(do_recursive=True)
        bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/blender/{n.replace(' ','_')}.blend")
    print('FERTIG')
