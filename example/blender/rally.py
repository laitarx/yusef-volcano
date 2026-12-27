import bpy,math,bmesh,sys,os
FONT=next((f for f in ('/System/Library/Fonts/Supplemental/Arial Black.ttf','C:/Windows/Fonts/ariblk.ttf','/usr/share/fonts/truetype/msttcorefonts/Arial_Black.ttf') if os.path.exists(f)),None)
from mathutils import Matrix as M,Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context.scene.collection;MT={}
def mat(n,c,r=.5,m=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;MT[n]=x
for a in(('paint',(.010,.17,.66)),('paint_cream',(.80,.70,.50)),('paint_frame',(.010,.17,.66)),('chrome',(.80,.80,.82),.12,1),('letter',(.92,.88,.78),.5),('mudcake',(.36,.25,.17),1),('paint_white',(.85,.16,.02)),('carbon',(.018,.018,.02),.35),('gold',(.55,.36,.12),.3,1),('edge',(.35,.33,.3),.45,1),('rubber',(.045,.043,.042),.9),('metal',(.4,.4,.42),.4,1),('black',(.02,.02,.022),.6),('glass',(.01,.012,.015),.06),('lamp_red',(.7,.01,.01),.25),('lamp_amber',(.9,.3,.02),.3),('lamp_white',(.9,.9,.8),.2),('canvas',(.23,.20,.12),.95),('can',(.10,.14,.07),.6)):mat(*a)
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
SC_=.80
# --BODY--
AX=(-1.28,1.30);R=.37
def loft(n,secs,m,sub=2):
    bm=bmesh.new();rg=[]
    for y,pts in secs:
        full=[(x,z) for x,z in pts]+[(-x,z) for x,z in reversed(pts) if x>1e-6];rg.append([bm.verts.new((x,y,z)) for x,z in full])
    k=len(rg[0])
    for a,b in zip(rg,rg[1:]):
        for i in range(k):bm.faces.new((a[i],a[(i+1)%k],b[(i+1)%k],b[i]))
    bm.faces.new(rg[0]);bm.faces.new(rg[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    cr=bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        if e.calc_face_angle(0)>.75:e[cr]=.72
    o=put(bm,n,m,0);q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub;return o
def sec(w,zb,zt,dk,crown=.03):return[(0,zb),(w*.90,zb),(w,zb+.10),(w*1.0,zt-.14),(w*.95,zt-.03),(dk,zt),(0,zt+crown)]
# sheet-metal body: flat flanks, a crisp shoulder, and haunches that swell out of the panels round each wheel
def ip(T,y):
    for (y0,v0),(y1,v1) in zip(T,T[1:]):
        if y<=y1:
            t=max(0,min(1,(y-y0)/(y1-y0)));t=t*t*(3-2*t);return v0+(v1-v0)*t
    return T[-1][1]
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
WT=[(-1.94,.795),(-1.5,.822),(1.1,.820),(1.7,.79),(1.98,.735),(2.10,.68)];ZT=[(-1.94,.915),(-1.5,.94),(-.75,.93),(.3,.92),(1.02,.885),(1.6,.80),(1.98,.68),(2.10,.60)];ZB=[(-1.94,.47),(-1.5,.28),(-.75,.22),(1.0,.22),(1.9,.27),(2.10,.33)]
def side_x(y,z):
    zt=ip(ZT,y);w=ip(WT,y)-.035*((z-.60)/.35)**2-.012*sst(.70,.715,z)
    for a in AX:w+=.185*(1-sst(.50,.735,math.hypot((y-a)*(.97 if a<0 else 1.0),(z-R)*(1.02 if z>R else .75))))
    return w
def top_z(y,x):
    z=ip(ZT,y)+.030*(1-(x/.82)**2)
    for a in AX:z+=(.085 if a<0 else .10)*(1-sst(.12,.60,abs(y-a)))*sst(.50,.74,x)
    return z
def body():
    ys=[-1.955,-1.95,-1.935]+[-1.915+i*(4.0/150) for i in range(151)]+[2.095,2.105];bm=bmesh.new();rg=[]
    for n_,y in enumerate(ys):
        k={0:.93,1:.972,2:.992,len(ys)-1:.95,len(ys)-2:.98}.get(n_,1);zb=ip(ZB,y);L=[(0,zb),(.35,zb),(.62,zb)];zs=ip(ZT,y)-.045
        for i in range(30):z=zb+.03+(zs-zb-.03)*i/29;L.append((side_x(y,z)-(.03 if i==0 else 0),z))
        xs=L[-1][0];r_=.05;ztp=top_z(y,xs-r_)
        for i in range(1,7):t=i/6*math.pi/2;L.append((xs-r_+r_*math.cos(t),zs+(ztp-zs)*math.sin(t)))
        for i in range(1,23):x=(xs-r_)*(1-i/22);L.append((x,top_z(y,x)))
        zc=(zb+ip(ZT,y))/2;L=[(x*k,zc+(z-zc)*k) for x,z in L];full=L+[(-x,z) for x,z in reversed(L) if x>1e-6];rg.append([bm.verts.new((x,y,z)) for x,z in full])
    m=len(rg[0])
    for p_,q_ in zip(rg,rg[1:]):
        for i in range(m):bm.faces.new((p_[i],p_[(i+1)%m],q_[(i+1)%m],q_[i]))
    bm.faces.new(rg[0]);bm.faces.new(rg[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return put(bm,'body','paint',0)
B=body()
for a in AX:
    c_=cyl('cut',(0,a,R),.455,3,'black','X',0,seg=96);q=B.modifiers.new('c','BOOLEAN');q.object=c_;q.operation='DIFFERENCE';c_['cut']=1
box('floor',(0,0,.30),(1.2,3.7,.10),'black',.02)
for a in AX:box('well',(0,a,.66),(1.30,.70,.26),'black',.02)
# wide box flares over the wheels
def flare(sx,a,r0,r1,x0,x1,t0,t1,m):
    bm=bmesh.new();N=26;rg=[]
    for i in range(N+1):
        t=t0+(t1-t0)*i/N;c_,s_=math.cos(t),math.sin(t);k=1+.10*max(0,math.cos(t-2.3))
        P=[(x0,r0),(x1,r0),(x1+.012,r0+.03),(x1-.02,r0+.095),(x0+.04,r1*k),(x0,r1*k)]
        rg.append([bm.verts.new((sx*x,a+r*c_,R+r*s_)) for x,r in P])
    for p,q in zip(rg,rg[1:]):
        for i in range(6):bm.faces.new((p[i],p[(i+1)%6],q[(i+1)%6],q[i]))
    bm.faces.new(rg[0]);bm.faces.new(rg[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);put(bm,'flare',m,.010)
def trim(sx,a): # rubber lip that follows the cut edge
    bm=bmesh.new();N=40;rg=[]
    for i in range(N+1):
        t=-.10+(math.pi+.20)*i/N;c_,s_=math.cos(t),math.sin(t);x=side_x(a+.47*c_,R+.47*s_)
        rg.append([bm.verts.new((sx*(x+dx),a+r*c_,R+r*s_)) for dx,r in((-.10,.445),(.022,.445),(.030,.455),(.022,.478),(-.01,.488),(-.10,.470))])
    for p,q in zip(rg,rg[1:]):
        for i in range(6):bm.faces.new((p[i],p[(i+1)%6],q[(i+1)%6],q[i]))
    bm.faces.new(rg[0]);bm.faces.new(rg[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);put(bm,'trim','carbon',.004)
def seam(sx,pts,r=.0045,m='black'): # a shut line drawn on the real surface
    P=[]
    for (y0,z0),(y1,z1) in zip(pts,pts[1:]):
        for i in range(12):y,z=y0+(y1-y0)*i/12,z0+(z1-z0)*i/12;P.append((sx*(side_x(y,z)+.0005),y,z))
    y,z=pts[-1];P.append((sx*(side_x(y,z)+.0005),y,z));tube('seam',P,r,m)
for sx in(-1,1):
    for a in AX:
        trim(sx,a)
        for i in range(11):t=.12+(math.pi-.24)*i/10;y,z=a+.525*math.cos(t),R+.525*math.sin(t);cyl('rivet',(sx*(min(side_x(y,z),1.01)+.001),y,z),.009,.010,'metal','X',.002,seg=8)
        if a>0:box('flap',(sx*.88,a-.46,.27),(.22,.014,.24),'lampstrap' if 0 else 'paint_white',.004,rot=(.10,0,0))
    box('skirt',(sx*.83,0,.25),(.10,1.7,.10),'carbon',.02);box('stripe',(sx*.827,-.05,.60),(.006,1.55,.10),'paint_white',0);seam(sx,[(.60,.88),(.62,.70),(.60,.36),(.50,.30),(-.34,.30),(-.46,.42),(-.44,.70),(-.40,.88)]);box('hnd',(sx*.822,-.28,.80),(.02,.13,.028),'chrome',.008);box('hndb',(sx*.812,-.28,.80),(.02,.16,.05),'black',.012);cyl('fuel',(sx*(side_x(-.86,.86)+.0),-.86,.86),.055,.016,'paint','X',.004,seg=32);cyl('fuelr',(sx*(side_x(-.86,.86)-.004),-.86,.86),.064,.016,'black','X',.004,seg=32)
    box('mir',(sx*.80,.66,1.02),(.17,.09,.11),'carbon',.025);tube('mirs',[(sx*.62,.70,.94),(sx*.74,.66,1.0)],.012,'black')
    box('intake',(sx*.845,-.62,.70),(.06,.34,.20),'black',.02);box('intl',(sx*.862,-.44,.70),(.05,.03,.24),'carbon',.01)
# greenhouse: painted cage with glass set into it
q=dict(rb=(.64,-1.52,.92),rt=(.515,-.74,1.335),ft=(.515,.28,1.36),fb=(.66,1.04,.90))
g=[(sx*x,y,z) for x,y,z in q.values() for sx in(-1,1)]
cen=V((0,-.2,1.0))
def patch(n,P,m,off=0,bu=.03,u0=0,u1=1,v0=0,v1=1,rd_=0,N=16): # P: rear-low, front-low, front-high, rear-high
    P=[V(p) for p in P];nn=(P[1]-P[0]).cross(P[3]-P[0]).normalized()
    if nn.dot(sum(P,V())/4-cen)<0:nn=-nn
    bm=bmesh.new();gr=[]
    for i in range(N+1):
        for j in range(N+1):
            a_,b_=2*i/N-1,2*j/N-1
            if rd_:a_,b_=a_*(1-rd_*abs(b_)**6),b_*(1-rd_*abs(a_)**6)
            u=u0+(u1-u0)*(a_+1)/2;v_=v0+(v1-v0)*(b_+1)/2;q_=(P[0]*(1-u)+P[1]*u)*(1-v_)+(P[3]*(1-u)+P[2]*u)*v_;gr.append(bm.verts.new(q_+nn*(off+bu*16*u*(1-u)*v_*(1-v_)*.6)))
    for i in range(N):
        for j in range(N):bm.faces.new([gr[k] for k in(i*(N+1)+j,(i+1)*(N+1)+j,(i+1)*(N+1)+j+1,i*(N+1)+j+1)])
    bm.faces.ensure_lookup_table();bm.normal_update()
    if bm.faces[len(bm.faces)//2].normal.dot(nn)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    return put(bm,n,m,0)
rbL,rbR,rtL,rtR,ftL,ftR,fbL,fbR=g
patch('roof',[rtL,ftL,ftR,rtR],'paint',0,.045);patch('back',[rbL,rbR,rtR,rtL],'paint',0,.02);patch('screen',[fbL,fbR,ftR,ftL],'paint',0,.05)
patch('scs',[fbL,fbR,ftR,ftL],'black',.003,.05,.06,.94,.04,.92,.06);patch('scg',[fbL,fbR,ftR,ftL],'glass',.006,.05,.08,.92,.07,.89,.06)
patch('bks',[rbL,rbR,rtR,rtL],'black',.003,.02,.09,.91,.06,.92,.06);patch('bkg',[rbL,rbR,rtR,rtL],'glass',.006,.02,.11,.89,.09,.89,.06)
for i,(a_,b_,c_,d_) in enumerate(((rbL,fbL,ftL,rtL),(rbR,fbR,ftR,rtR))):
    patch('side',[a_,b_,c_,d_],'paint',0,.03)
    for u0,u1 in((.12,.37),(.42,.88)):
        patch('sds',[a_,b_,c_,d_],'black',.003,.03,u0-.018,u1+.018,.11,.90,.07);patch('sdg',[a_,b_,c_,d_],'glass',.007,.03,u0,u1,.155,.86,.07)
    sx=(-1,1)[i];tube('pil',[a_,d_,c_,b_],.024,'paint_frame');tube('gut',[V(d_)+V((sx*.018,.02,.012)),V(c_)+V((sx*.018,-.02,.012))],.008,'chrome')
tube('hdr',[rtL,rtR],.024,'paint_frame');tube('hdf',[ftL,ftR],.024,'paint_frame');tube('basr',[rbL,rbR],.016,'black');tube('basf',[fbL,fbR],.016,'black')
for sx in(-1,1):tube('basS',[(sx*.65,-1.50,.932),(sx*.668,1.02,.905)],.013,'black')
for t in(.30,.44,.58,.72):   # slats over the lower rear glass
    a=V(g[0]).lerp(V(g[2]),t-.18);b=V(g[1]).lerp(V(g[3]),t-.18);c_=(a+b)/2;box('slat',(0,c_.y-.035,c_.z+.03),((b-a).length*.80,.10,.012),'carbon',.004,rot=(.25,0,0))
box('scoop',(0,-.10,1.415),(.34,.52,.11),'carbon',.035,taper=(.8,.8));box('scoopi',(0,.165,1.41),(.26,.02,.07),'black',.01)
tube('ant',[(.30,-.55,1.36),(.31,-.72,1.95)],.004,'black')
# tail: dark panel, four round lamps, brake strip, vents
box('tail',(0,-1.925,.755),(1.42,.05,.23),'paint',.02)
for sx in(-1,1):box('pod',(sx*.495,-1.938,.762),(.40,.05,.21),'black',.03)
for sx in(-1,1):
    for x in(.58,.41):cyl('lampr',(sx*x,-1.968,.765),.070,.05,'lamp_red','Y',.02,seg=40);cyl('ringr',(sx*x,-1.950,.765),.084,.045,'chrome','Y',.008,seg=40);cyl('dot',(sx*x,-1.992,.765),.026,.008,'lamp_amber','Y',.003)
box('strip',(0,-1.965,.845),(.60,.02,.018),'lamp_red',.004)
for i in range(4):box('vent',(0,-1.968,.70+.030*i),(.52,.02,.010),'carbon',.002)
# trunk lid seam, latches, rivets, louvres
box('seam',(0,-1.55,.955),(1.12,.008,.03),'black',0)
for sx in(-1,1):
    box('latch',(sx*.34,-1.86,.955),(.05,.10,.02),'metal',.005)
box('bay',(0,-1.66,.955),(.86,.40,.05),'black',.015)
for sx in(-1,1):box('rail',(sx*.45,-1.66,.965),(.035,.44,.05),'metal',.008)
for y,z0,h,nx in((-1.56,.97,.23,4),(-1.75,.96,.15,4)):
    box('plenum',(0,y,.99),(.72,.13,.05),'metal',.012)
    for i in range(nx):
        x=-.27+.18*i;cyl('stack',(x,y,z0+h/2),.040,h,'chrome','Z',0,seg=32)
        cyl('bell',(x,y,z0+h+.022),.041,.05,'chrome','Z',0,seg=32,r2=.078);tube('lip',[(x+.077*math.cos(q*math.pi/12),y+.077*math.sin(q*math.pi/12),z0+h+.048) for q in range(25)],.007,'chrome')
        cyl('throat',(x,y,z0+h+.0455),.070,.004,'black','Z',0,seg=32)
for sx in(-1,1):
    tube('cage',[(sx*.53,-.70,1.37),(sx*.60,-1.05,1.24),(sx*.70,-1.62,.93)],.022,'metal');tube('hose',[(sx*.36,-1.60,.99),(sx*.43,-1.70,1.03),(sx*.50,-1.78,1.00),(sx*.54,-1.84,.93)],.016,'black')
tube('cagex',[(-.60,-1.05,1.24),(.60,-1.05,1.24)],.018,'metal')
for i in range(0):box('lv',(0,-1.60-.045*i,.972),(.46,.022,.014),'metal',.004,rot=(.5,0,0))
for i in range(9):cyl('tb',(-.66+.165*i,-1.962,.655),.008,.010,'metal','Y',.002,seg=6)
for t in(.30,.44,.58,.72):
    a=V(g[0]).lerp(V(g[2]),t-.18);b=V(g[1]).lerp(V(g[3]),t-.18);c_=(a+b)/2;box('slatm',(0,c_.y-.092,c_.z+.018),((b-a).length*.80,.012,.018),'metal',.003,rot=(.25,0,0))
tube('guard',[(-.62,-2.02,.47),(-.60,-2.13,.44),(.60,-2.13,.44),(.62,-2.02,.47)],.022,'metal')
for x in(-.44,0,.44):tube('gs',[(x,-2.13,.44),(x,-1.98,.36)],.014,'metal')
# bumper, diffuser, exhausts, tow gear
box('bump',(0,-1.97,.555),(1.36,.15,.15),'chrome',.045,taper=(1,.8));box('bump2',(0,-2.00,.615),(1.22,.03,.02),'black',.006)
box('diff',(0,-1.88,.36),(1.06,.34,.05),'carbon',.01,rot=(-.35,0,0))
for i in range(7):box('fin',(-.48+.16*i,-1.93,.37),(.014,.34,.17),'carbon',.003)
for sx in(-1,1):
    for x in(.10,.27):cyl('exhaust',(sx*x,-2.05,.555),.070,.28,'metal','Y',.006,seg=40);cyl('exr',(sx*x,-2.185,.555),.082,.03,'metal','Y',.008,seg=40);cyl('exi',(sx*x,-2.196,.555),.060,.008,'black','Y',0,seg=40)
    box('strap',(sx*.52,-2.05,.50),(.045,.07,.13),'lamp_red',.01);
    for x in(.36,.60):cyl('bb',(sx*x,-2.038,.565),.014,.014,'metal','Y',.002,seg=6)
    tube('pin',[(sx*.45,-1.86,.955),(sx*.45,-1.80,.985),(sx*.45,-1.74,.955)],.007,'metal')
# rear wing
def foil(y,z,ch,th,w,rot,m):
    bm=bmesh.new();P=[]
    for i in range(18):
        t=2*math.pi*i/18;x_=.5*math.cos(t);h_=th*math.sin(t)*(1.1-.8*x_) ;P.append((x_*ch,h_+.10*ch*(4*x_*x_-1)*-.5*-1))
    a=[bm.verts.new((-w/2,p,q)) for p,q in P];f=bm.faces.new(a);e=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(w,0,0),verts=[x for x in e['geom'] if isinstance(x,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.transform(M.Translation((0,y,z))@M.Rotation(rot,4,'X'));put(bm,'foil',m,0)
foil(-1.78,1.36,.40,.022,1.62,.16,'paint_white');foil(-1.98,1.45,.17,.014,1.62,.50,'carbon')
for sx in(-1,1):
    box('endp',(sx*.82,-1.84,1.36),(.016,.52,.27),'paint_cream',.01);box('ends',(sx*.830,-1.84,1.30),(.004,.44,.05),'paint_white',0)
    box('upr',(sx*.42,-1.70,1.12),(.020,.20,.46),'carbon',.006,rot=(.18,0,0))
def text(t_,l,s_,m,rot=(math.pi/2,0,0)):
    c=bpy.data.curves.new('T','FONT');c.body=t_;c.size=s_;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.002;c.font=bpy.data.fonts.load(FONT) if FONT else c.font;t=bpy.data.objects.new('T',c);C.objects.link(t);t.location=l;t.rotation_euler=rot;bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.transform(t.matrix_world);bpy.data.objects.remove(t);me.materials.clear();me.materials.append(MT[m]);C.objects.link(bpy.data.objects.new('txt',me))
text('YUSEF AI',(0,-1.985,1.355),.115,'letter',(math.pi/2+.10,0,0))
text('10',(.848,.12,.62),.34,'paint_cream',(math.pi/2,0,math.pi/2));text('10',(-.848,.12,.62),.34,'paint_cream',(math.pi/2,0,-math.pi/2))
# --WHEEL--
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
    LG=16;mud=(2,3,4,9)
    for grp in(0,1):
        if grp:bm=bmesh.new()
        for i in[i for i in range(LG) if (i in mud)==bool(grp)]:
            a=2*math.pi*i/LG;h=2*math.pi/LG*.5
            blk(a,-.045,.458,.085,.080,.050,.42);blk(a+h,.045,.458,.085,.080,.050,-.42)
            for s in(-1,1):o_=h if s>0 else 0;blk(a+o_,s*.115,.446,.064,.090,.056,0);blk(a+o_,s*.146,.402,.016,.075,.06,0)
        put(bm,'tread','mudcake' if grp else 'rubber',.006,e,seg=1)
    for q0 in(.3,2.4,4.5):
        for sd in(-1,1):tube('mark',[(sd*.1475,.345*math.cos(q0+q*.05),.345*math.sin(q0+q*.05)) for q in range(13)],.012,'paint_cream',e)
    cyl('barrel',(0,0,0),.232,.17,'black','X',.01,e,seg=48)
    for s in(-1,1):
        tube('lip',[(s*.128,.236*math.cos(q*math.pi/24),.236*math.sin(q*math.pi/24)) for q in range(49)],.014,'gold',e)
        cyl('cap',(s*.115,0,0),.05,.05,'gold','X',.012,e)
        for k in range(10):
            a=k*math.pi/5
            bm=bmesh.new();g=bmesh.ops.create_cube(bm,size=1);bmesh.ops.transform(bm,verts=g['verts'],matrix=M.Rotation(a,4,'X')@M.Translation((s*.108,0,.135))@M.Diagonal((.030,.026,.20,1)));put(bm,'spoke','gold',.006,e)
        for k in range(5):a=k*2*math.pi/5+.3;cyl('nut',(s*.135,.03*math.cos(a),.03*math.sin(a)),.007,.012,'metal','X',0,e,seg=6)
    e.location=loc;e.scale=(1.12,SC_,SC_)
    return e
# --PLACE--
for n,x,y in(('wheel_rl',-.86,AX[0]),('wheel_rr',.86,AX[0]),('wheel_fl',-.86,AX[1]),('wheel_fr',.86,AX[1])):wheel(n,(x,y,R))
# --EXPORT--
bpy.context.view_layer.update()
# metric box UVs, then join by parent+material to keep draw calls low
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();G={}
for o in[o for o in C.objects if o.type=='MESH' and not o.get('cut')]:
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
