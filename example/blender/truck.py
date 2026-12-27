import bpy,math,bmesh,sys,os
RIVAL=os.environ.get('RIVAL') # full name on the plate; the canyon test keeps the old one
from mathutils import Matrix as M,Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context.scene.collection;MT={}
def mat(n,c,r=.5,m=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;MT[n]=x
for a in(('paint',(.74,.68,.55)),('paint_white',(.62,.13,.03)),('edge',(.35,.33,.3),.45,1),('rubber',(.02,.02,.02),.9),('metal',(.4,.4,.42),.4,1),('black',(.02,.02,.022),.6),('glass',(.01,.012,.015),.06),('lamp_red',(.7,.01,.01),.25),('lamp_amber',(.9,.3,.02),.3),('lamp_white',(.9,.9,.8),.2),('canvas',(.23,.20,.12),.95),('can',(.10,.14,.07),.6)):mat(*a)
def put(bm,n,m,bev=.012,par=None,seg=2,edge=False):
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);C.objects.link(o);me.materials.append(MT[m])
    if edge:me.materials.append(MT['edge'])
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(35);b.harden_normals=True
        if edge:b.material=1
    o.parent=par
    for p in me.polygons:p.use_smooth=True
    return o
def box(n,l,s,m,bev=.012,rot=(0,0,0),par=None,taper=None,edge=False):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        if taper and v.co.z>0:v.co.x*=taper[0];v.co.y=v.co.y*taper[1]+(taper[2] if len(taper)>2 else 0)/s[1]
        v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    bm.transform(M.Translation(l)@__import__('mathutils').Euler(rot).to_matrix().to_4x4());return put(bm,n,m,bev,par,edge=edge)
def cyl(n,l,r,h,m,ax='Z',bev=.008,par=None,seg=28,r2=None):
    bm=bmesh.new();bmesh.ops.create_cone(bm,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h,cap_ends=True)
    R={'Z':M.Identity(4),'X':M.Rotation(math.pi/2,4,'Y'),'Y':M.Rotation(math.pi/2,4,'X')}[ax];bm.transform(M.Translation(l)@R);return put(bm,n,m,bev,par)
def tube(n,pts,r,m,par=None):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    c.bevel_depth=r;c.bevel_resolution=4;t=bpy.data.objects.new(n,c);C.objects.link(t);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(t.evaluated_get(dg));bpy.data.objects.remove(t);me.materials.clear();me.materials.append(MT[m]);o=bpy.data.objects.new(n,me);C.objects.link(o);o.parent=par
    for p in me.polygons:p.use_smooth=True
    return o
# --- lower body: side outline with real wheel arches, front is +Y
AX=(-1.42,1.42);R=.47;Z0=.62;Z1=1.18
def side(w,n,m,edge=True):
    pts=[(-2.28,Z0+.04)]
    for a in AX:
        k=.60;s=math.asin((Z0-.47)/k)
        for i in range(15):
            t=math.pi-s-(math.pi-2*s)*i/14;pts.append((a+k*math.cos(t),.47+k*math.sin(t)))
    pts+=[(2.28,Z0+.04),(2.30,1.10),(2.24,Z1),(-2.30,Z1)]
    bm=bmesh.new();f=bm.faces.new([bm.verts.new((-w/2,y,z)) for y,z in pts]);e=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(w,0,0),verts=[g for g in e['geom'] if isinstance(g,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return put(bm,n,m,.028,edge=edge,seg=3)
side(1.78,'body','paint');box('chassis',(0,0,.62),(1.1,4.3,.2),'black')
box('hood',(0,1.5,1.24),(1.62,1.42,.14),'paint',.03,taper=(.94,.97),edge=True)
box('scoop',(0,1.45,1.33),(.7,.6,.06),'black',.02)
# cabin
box('cabin',(0,-.72,1.52),(1.72,3.06,.72),'paint',.035,taper=(.90,.93,-.03),edge=True);box('roof',(0,-.75,1.905),(1.56,2.9,.07),'paint_white',.03,edge=True)
for sx in(-1,1):
    lean=sx*-.118
    for y,l in((.42,.62),(-.42,.86),(-1.5,1.05)):
        box('win',(sx*.823,y,1.56),(.03,l,.42),'glass',.02,rot=(0,lean,0));
    for y in(.02,-.92):box('gap',(sx*.889,y,.98),(.012,.012,.6),'black',0)
    box('gapH',(sx*.888,-.45,1.19),(.02,2.0,.014),'black',0)
    for y in(-.12,-1.02):box('handle',(sx*.90,y,1.08),(.03,.15,.03),'black',.008)
    box('stripe',(sx*.8915,-.1,.90),(.006,1.5,.16),'paint_white',0)
    for a in AX:
        for i in range(13):
            t=math.pi*(.02+.96*i/12);box('flare',(sx*.93,a+.625*math.cos(t),.47+.625*math.sin(t)),(.16,.185,.05),'black',.012,rot=(t-math.pi/2,0,0))
        for i in range(6):
            t=math.pi*(.12+.76*i/5);cyl('bolt',(sx*1.012,a+.60*math.cos(t),.47+.60*math.sin(t)),.012,.012,'metal','X',0)
    tube('step',[(sx*.98,-.78,.56),(sx*1.0,-.7,.52),(sx*1.0,.7,.52),(sx*.98,.78,.56)],.035,'metal')
    box('mirror',(sx*1.06,.68,1.42),(.2,.07,.16),'black',.02);box('flap',(sx*.80,-2.08,.50),(.30,.02,.40),'rubber',.004,rot=(.08,0,0))
    # tail lamps in a cage
    box('lampbase',(sx*.76,-2.31,1.0),(.17,.05,.42),'black',.012)
    for z,m in((1.12,'lamp_red'),(.985,'lamp_amber'),(.87,'lamp_white')):cyl('lamp',(sx*.76,-2.342,z),.047,.05,m,'Y',.014);cyl('ring',(sx*.76,-2.336,z),.058,.045,'metal','Y',.006)
    tube('cage',[(sx*.68,-2.33,.80),(sx*.68,-2.40,.83),(sx*.68,-2.40,1.18),(sx*.68,-2.33,1.21)],.009,'black');tube('cage',[(sx*.84,-2.33,.80),(sx*.84,-2.40,.83),(sx*.84,-2.40,1.18),(sx*.84,-2.33,1.21)],.009,'black')
    cyl('can',(sx*.0,0,-9),.01,.01,'black')
    cyl('exh',(sx*.46,-2.38,.60),.052,.36,'metal','Y',.004);cyl('exhin',(sx*.46,-2.561,.60),.044,.004,'black','Y',0)
    cyl('hook',(sx*.62,-2.50,.74),.04,.06,'lamp_red','X',.01)
box('rwin',(0,-2.262,1.58),(1.16,.03,.40),'glass',.03,rot=(-.13,0,0));box('rwf',(0,-2.250,1.58),(1.22,.03,.46),'rubber',.03,rot=(-.13,0,0));tube('wipe',[(-.28,-2.31,1.38),(-.10,-2.285,1.50),(.22,-2.268,1.60)],.008,'black');box('wind',(0,.80,1.56),(1.42,.04,.52),'glass',.03,rot=(.20,0,0))
# rear door, hinges, ladder, bumper
box('door',(0.02,-2.31,1.02),(1.12,.035,.60),'paint',.014,edge=True)
for z in(.82,1.18):box('hinge',(-.60,-2.335,z),(.16,.04,.05),'metal',.008)
box('bumper',(0,-2.42,.72),(1.86,.17,.17),'metal',.03,edge=False);box('bumperB',(0,-2.44,.60),(1.1,.10,.10),'black',.02)
for x in(-.8,-.3,.3,.8):cyl('bb',(x,-2.51,.72),.018,.02,'black','Y',0,seg=6)
for x in(.60,.76):tube('lad',[(x,-2.30,1.22),(x,-2.38,1.26),(x,-2.30,1.86),(x,-2.18,2.02)],.014,'black')
for i in range(5):t=i/4;tube('rung',[(.60,-2.375+.085*t,1.30+.55*t),(.76,-2.375+.085*t,1.30+.55*t)],.012,'black')
box('plate',(-.52,-2.515,.72),(.36,.012,.11),'paint_white',.006)
c=bpy.data.curves.new('T','FONT');c.body='YUSEF AI';c.size=.044 if RIVAL else .105;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.002;t=bpy.data.objects.new('T',c);C.objects.link(t);t.location=(-.52,-2.523,.72);t.rotation_euler=(math.pi/2,0,0);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.transform(t.matrix_world);bpy.data.objects.remove(t);me.materials.clear();me.materials.append(MT['black']);C.objects.link(bpy.data.objects.new('platetext',me))
# rack and load
for x in(-.74,.74):tube('rail',[(x,-2.1,2.0),(x,.55,2.0)],.018,'black');tube('rail2',[(x,-2.1,2.13),(x,.55,2.13)],.018,'black')
for y in(-2.1,.55):tube('r3',[(-.74,y,2.0),(.74,y,2.0)],.018,'black');tube('r4',[(-.74,y,2.13),(.74,y,2.13)],.018,'black')
for i in range(8):y=-2.1+2.65*i/7;tube('slat',[(-.74,y,1.99),(.74,y,1.99)],.013,'black')
for x in(-.74,.74):
    for y in(-2.1,-1.2,-.3,.55):tube('post',[(x*.98,y,1.92),(x,y,2.13)],.014,'black')
for i in range(3):
    x=-.52+.21*i;box('jerry',(x,-1.93,2.22),(.17,.30,.42),'can',.03);box('jx',(x,-2.085,2.22),(.012,.012,.36),'black',0,rot=(0,.4,0));box('jx',(x,-2.085,2.22),(.012,.012,.36),'black',0,rot=(0,-.4,0));cyl('jcap',(x+.03,-1.98,2.455),.03,.05,'black')
cyl('roll',(.38,-1.9,2.16),.13,.66,'canvas','X',.03);cyl('roll2',(.1,-1.45,2.14),.13,1.2,'canvas','X',.03);box('crate',(-.05,-.75,2.15),(1.1,.75,.30),'black',.02);box('crate2',(-.05,-.75,2.31),(1.12,.77,.04),'metal',.01)
for x in(.2,.56):tube('strap',[(x,-2.03,2.05),(x,-2.04,2.16),(x,-1.9,2.297),(x,-1.76,2.16)],.012,'black')
box('bar',(0,.62,2.12),(1.3,.08,.10),'black',.015);box('barl',(0,.662,2.12),(1.24,.01,.07),'lamp_white',.004)
tube('snork',[(-.84,.95,1.15),(-.90,.86,1.30),(-.80,.62,1.98),(-.80,.62,2.05)],.035,'black');box('snh',(-.80,.66,2.10),(.11,.15,.11),'black',.02)
tube('ant',[(.80,-2.18,1.22),(.82,-2.22,2.2),(.84,-2.42,3.5)],.007,'black')
# wheels: lathe tyre, tread blocks, steel rim
def wheel(n,loc,ax=1):
    e=bpy.data.objects.new(n,None);C.objects.link(e);bm=bmesh.new();W=.145
    prof=[(.235,-.105),(.25,-.128),(.31,-.146),(.38,-.146),(.425,-.128),(.440,-.10),(.443,0),(.440,.10),(.425,.128),(.38,.146),(.31,.146),(.25,.128),(.235,.105)]
    N=72;rg=[[bm.verts.new((x,r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N))) for r,x in prof] for i in range(N)]
    for i in range(N):
        for j in range(len(prof)-1):bm.faces.new((rg[i][j],rg[(i+1)%N][j],rg[(i+1)%N][j+1],rg[i][j+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    put(bm,'tyre','rubber',0,e)
    bm=bmesh.new()
    def blk(a,x,r,sx,sy,sz,yaw):
        g=bmesh.ops.create_cube(bm,size=1);bmesh.ops.transform(bm,verts=g['verts'],matrix=M.Rotation(a,4,'X')@M.Translation((x,0,r))@M.Rotation(yaw,4,'Z')@M.Diagonal((sx,sy,sz,1)))
    for i in range(30):
        a=2*math.pi*i/30
        blk(a,-.045,.452,.075,.052,.034,.35);blk(a+.10,.045,.452,.075,.052,.034,-.35)
        for s in(-1,1):blk(a+(.05 if s>0 else 0),s*.115,.440,.062,.058,.040,0);blk(a+(.05 if s>0 else 0),s*.146,.405,.014,.05,.05,0)
    put(bm,'tread','rubber',.004,e,seg=1)
    cyl('hub',(0,0,0),.235,.20,'black','X',.01,e,seg=48)
    for s in(-1,1):
        tube('lip',[(s*.118,.232*math.cos(q*math.pi/24),.232*math.sin(q*math.pi/24)) for q in range(49)],.013,'metal',e)
        cyl('disc',(s*.082,0,0),.19,.05,'paint_white','X',.02,e,seg=40);cyl('cap',(s*.12,0,0),.055,.07,'black','X',.012,e)
        for k in range(8):a=k*math.pi/4;cyl('hole',(s*.108,.145*math.cos(a),.145*math.sin(a)),.030,.006,'black','X',0,e,seg=20)
        for k in range(6):a=k*math.pi/3+.2;cyl('nut',(s*.112,.085*math.cos(a),.085*math.sin(a)),.012,.02,'metal','X',.002,e,seg=6)
    e.location=loc
    if ax==2:e.rotation_euler=(0,0,math.pi/2)
    return e
for n,x,y in(('wheel_rl',-.80,-1.42),('wheel_rr',.80,-1.42),('wheel_fl',-.80,1.42),('wheel_fr',.80,1.42)):wheel(n,(x,y,.47))
sp=wheel('spare',(-.06,-2.50,1.16),2)
cyl('axr',(0,-1.42,.47),.05,1.5,'black','X');cyl('axf',(0,1.42,.47),.05,1.5,'black','X');cyl('diff',(0,-1.42,.47),.13,.26,'black','X',.05)
# metric box UVs, then join by parent+material to keep draw calls low
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();G={}
for o in[o for o in C.objects if o.type=='MESH']:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_basis)
    for i,m in enumerate(me.materials):G.setdefault((o.parent.name if o.parent else 'truck',m.name),[]).append((me,i))
for o in[o for o in C.objects if o.type=='MESH']:bpy.data.objects.remove(o)
root=bpy.data.objects.new('truck',None);C.objects.link(root)
for (p,mn),L in G.items():
    bm=bmesh.new();uv=bm.loops.layers.uv.new('UVMap')
    vs=0
    for me,i in L:
        b2=bmesh.new();b2.from_mesh(me);bmesh.ops.delete(b2,geom=[f for f in b2.faces if f.material_index!=i],context='FACES');t=bpy.data.meshes.new('t');b2.to_mesh(t);b2.free();bm.from_mesh(t)
    for f in bm.faces:
        f.material_index=0;n=f.normal;a=max(range(3),key=lambda k:abs(n[k]))
        for l in f.loops:c=l.vert.co;l[uv].uv=((c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y))
    me=bpy.data.meshes.new(p+'_'+mn);bm.to_mesh(me);bm.free();me.materials.append(MT[mn]);o=bpy.data.objects.new(p+'_'+mn,me);C.objects.link(o);o.parent=root if p=='truck' else bpy.data.objects[p]
    for q in me.polygons:q.use_smooth=True
    try:me.set_sharp_from_angle(angle=math.radians(32))
    except Exception as x:print('sharp',x)
for e in C.objects:
    if e.type=='EMPTY' and e is not root:e.parent=root
print('TRIS',sum(len(p.vertices)-2 for o in C.objects if o.type=='MESH' for p in o.data.polygons))
bpy.ops.export_scene.gltf(filepath=sys.argv[-1],export_format='GLB',export_apply=True)
