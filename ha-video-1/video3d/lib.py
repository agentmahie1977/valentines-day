# Shared 3D parts for HA video 1. All models are original, generic and unbranded.
import bpy,math,random,os,json
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); FONT=HERE+'/../video/fonts/AH-Bold.ttf'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);global sc,M;sc=bpy.context.scene;M={};random.seed(4);return sc
def mat(n,col,rough=.3,sss=0,metal=0,bump=0,scale=6,col2=None,coat=0,emit=0):
    if n in M:return M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;I=N['Principled BSDF'].inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.5,.12,.08);I['Subsurface Scale'].default_value=.25;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.1
    if emit:I['Emission Color'].default_value=(*col,1);I['Emission Strength'].default_value=emit
    if col2 or bump:
        tc=N.new('ShaderNodeTexCoord');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=5;L.new(tc.outputs['Object'],t.inputs['Vector'])
        if col2:
            r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.35;e[1].position=.65;e[0].color=(*col,1);e[1].color=(*col2,1);L.new(t.outputs['Fac'],r.inputs['Fac']);L.new(r.outputs['Color'],I['Base Color'])
        if bump:
            k=N.new('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=.08;L.new(t.outputs['Fac'],k.inputs['Height']);L.new(k.outputs['Normal'],I['Normal'])
    M[n]=m;return m
def glass(n,tint=(.93,.97,1),blend=.18,rough=.04,gl=(1,1,1),milk=0):
    "fast clear plastic / liquid: see-through in the middle, reflective at the edges"
    if n in M:return M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear()
    o=N.new('ShaderNodeOutputMaterial');x=N.new('ShaderNodeMixShader');t=N.new('ShaderNodeBsdfTransparent');g=N.new('ShaderNodeBsdfGlossy');w=N.new('ShaderNodeLayerWeight')
    t.inputs['Color'].default_value=(*tint,1);g.inputs['Roughness'].default_value=rough;g.inputs['Color'].default_value=(*gl,1);w.inputs['Blend'].default_value=blend
    e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*[.55*a*b for a,b in zip(tint,(.75,.92,1))],1);e.inputs[1].default_value=.42;y=N.new('ShaderNodeMixShader');y.inputs[0].default_value=.55
    L.new(w.outputs['Fresnel'],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],y.inputs[1]);L.new(e.outputs[0],y.inputs[2]);L.new(y.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);
    if milk:
        z=N.new('ShaderNodeMixShader');z.inputs[0].default_value=milk;q=N.new('ShaderNodeEmission');q.inputs[0].default_value=(*tint,1);q.inputs[1].default_value=.75;L.new(x.outputs[0],z.inputs[1]);L.new(q.outputs[0],z.inputs[2]);L.new(z.outputs[0],o.inputs[0])
    M[n]=m;return m
# common materials
def P(k):
    return {'white':lambda:mat('white',(.8,.82,.84),.35,coat=.3),'lab':lambda:mat('lab',(.72,.76,.8),.4,coat=.2),'teal':lambda:mat('teal',(.01,.2,.24),.3,coat=.5),'blue':lambda:mat('blue',(.02,.12,.55),.28,coat=.6),'dark':lambda:mat('dark',(.02,.025,.03),.35,coat=.3),
    'steel':lambda:mat('steel',(.7,.72,.75),.22,metal=1),'yel':lambda:mat('yel',(.85,.5,.02),.35,coat=.3),'redp':lambda:mat('redp',(.6,.02,.02),.35,coat=.4),'ink':lambda:mat('ink',(.01,.02,.03),.6),'paper':lambda:mat('paper',(.85,.85,.82),.7),
    'cells':lambda:mat('cells',(.55,.012,.016),.4,col2=(.75,.03,.035),scale=9,coat=.3),'plas':lambda:glass('plas'),'clear':lambda:glass('clear',(.93,.975,1),.1),'pink':lambda:glass('pink',(1,.36,.42),.1,milk=.38),'alsev':lambda:glass('alsev',(.97,.95,.78),.1),'buffy':lambda:mat('buffy',(.85,.75,.55),.5,sss=.2),'frost':lambda:glass('frost',(.82,.9,.95),.45,.25)}[k]()
def link(o,m=None):
    sc.collection.objects.link(o)
    if m:o.data.materials.append(m)
    return o
def mesh(n,v,f,m,smooth=True,ang=40):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=link(bpy.data.objects.new(n,d),m)
    if smooth:
        bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    return o
def rnd(p,r,n=5):
    "round the inner corners of a polyline profile"
    o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        a,b,c=map(Vector,(a,b,c));k=min(r,(a-b).length*.45,(c-b).length*.45);s=b+(a-b).normalized()*k;e=b+(c-b).normalized()*k
        for i in range(n+1):t=i/n;o.append(tuple(s*(1-t)**2+b*2*t*(1-t)+e*t*t))
    return o+[p[-1]]
def lathe(p,m,loc=(0,0,0),r=.05,seg=64,ang=40):
    p=rnd(p,r) if r else p;v=[];f=[]
    for R,z in p:
        for i in range(seg):a=2*math.pi*i/seg;v.append((R*math.cos(a),R*math.sin(a),z))
    for j in range(len(p)-1):
        for i in range(seg):k=(i+1)%seg;f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    o=mesh('lathe',v,f,m,ang=ang);o.location=loc;return o
def box(w,d,h,m,loc=(0,0,0),bev=.06,taper=1):
    "base centre at loc"
    x,y=w/2,d/2;X,Y=x*taper,y*taper
    o=mesh('box',[(-X,-Y,0),(X,-Y,0),(X,Y,0),(-X,Y,0),(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False);o.location=loc
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='NONE'
        for q in o.data.polygons:q.use_smooth=True
        w_=o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def ball(r,m,loc=(0,0,0),s=(1,1,1),seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc);o=bpy.context.object;o.scale=s;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def pipe(pts,r,m,radii=None,smooth=True):
    c=bpy.data.curves.new('p','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=8;c.use_fill_caps=True;s=c.splines.new('NURBS' if smooth else 'POLY');s.points.add(len(pts)-1)
    for i,q in enumerate(pts):s.points[i].co=(*q,1);s.points[i].radius=radii[i] if radii else 1
    if smooth:s.use_endpoint_u=True;s.order_u=min(4,len(pts))
    return link(bpy.data.objects.new('pipe',c),m)
def text(s,size,m,loc,rot=(math.pi/2,0,0),R=0,depth=.004):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=depth;c.font=bpy.data.fonts.load(FONT,check_existing=True)
    o=link(bpy.data.objects.new('t',c),m);o.location=loc;o.rotation_euler=rot
    if R:# wrap round a cylinder of radius R whose axis is at loc
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.rotation_euler=(0,0,0)
        for v in o.data.vertices:x,y,z=v.co;a=x/R;v.co=((R+z)*math.sin(a),-(R+z)*math.cos(a),y)
    return o
def wraplabel(R,h,deg,m,loc):
    v=[];f=[];n=32;a=math.radians(deg)
    for i in range(n+1):
        t=-a/2+a*i/n
        for z in(0,h):v.append((R*math.sin(t),-R*math.cos(t),z))
    for i in range(n):f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=mesh('lab',v,f,m);o.location=loc;return o
def along(o,d):o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(d).to_track_quat('Z','Y')
def group(objs,loc=(0,0,0),rot=(0,0,0),s=1):
    e=link(bpy.data.objects.new('g',None))
    for o in objs:
        if o.parent is None:o.parent=e
    e.location=loc;e.rotation_euler=rot;e.scale=(s,)*3;return e
class grab:
    "with grab() as g: ... ; g.put(loc,rot,s) groups everything created inside"
    def __enter__(s):s.a=set(sc.collection.objects);return s
    def __exit__(s,*a):s.o=[o for o in sc.collection.objects if o not in s.a]
    def put(s,loc=(0,0,0),rot=(0,0,0),k=1):return group(s.o,loc,rot,k)
def inst(o,loc,scale=(1,1,1),rot=None,parent=None):
    c=o.copy();sc.collection.objects.link(c);c.location=loc;c.scale=scale
    if rot is not None:c.rotation_euler=rot
    c.parent=parent;return c
def meld(objs,m,vox=.04,sm=8,fold=0):
    "fuse parts into one smooth skin"
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join();o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;r.use_smooth_shade=True;s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=sm
    if fold:
        t=bpy.data.textures.new('f','CLOUDS');t.noise_scale=.55;d=o.modifiers.new('d','DISPLACE');d.texture=t;d.strength=fold;d.mid_level=.5
    o.data.materials.clear();o.data.materials.append(m);return o
def light(loc,e,size,col=(1,1,1),to=(0,0,.8)):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col;o=link(bpy.data.objects.new('a',l));o.location=loc;along(o,Vector(loc)-Vector(to));return o
def world(a,b,scale=5,strength=1):
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;tc=N.new('ShaderNodeTexCoord');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=2;q=N.new('ShaderNodeValToRGB');e=q.color_ramp.elements;e[0].position=.35;e[1].position=.72;e[0].color=(*a,1);e[1].color=(*b,1)
    L.new(tc.outputs['Generated'],t.inputs['Vector']);L.new(t.outputs['Fac'],q.inputs['Fac']);L.new(q.outputs['Color'],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=strength
def camera(loc,to,lens=50,focus=None,f=2.8,shift=.1,back=1.22,dx=0):
    loc=tuple(Vector(to)+(Vector(loc)-Vector(to))*back+Vector((dx,0,0)));to=tuple(Vector(to)+Vector((dx,0,0)))
    c=bpy.data.cameras.new('c');o=link(bpy.data.objects.new('c',c));o.location=loc;along(o,Vector(loc)-Vector(to));c.lens=lens;c.shift_x=shift;c.dof.use_dof=True;c.dof.focus_distance=(Vector(loc)-Vector(focus or to)).length;c.dof.aperture_fstop=f;sc.camera=o;return o
def lab(red=False):
    "bench, blurred room, studio light"
    world((.004,.018,.026),(.02,.1,.13),3)
    b=mat('bench',(.012,.045,.055),.22,coat=.4);box(70,46,.4,b,(0,-6,-.4),.05)
    wl=mat('wall',(.015,.085,.105),.8,col2=(.03,.15,.18),scale=.35);w=box(80,.3,30,wl,(0,17,-6),0)
    for i in range(7):# soft out-of-focus glows
        ball(.5,mat('glow%d'%(i%3),[(.2,.6,.7),(.8,.7,.5),(.15,.35,.6)][i%3],emit=.7),(-15+i*5+random.uniform(-1,1),15.5,random.uniform(3.5,8)),seg=16)
    light((-6,-7,9),1100,5,(1,.96,.9));light((9,3,7),1300,3.5,(.7,.85,1));light((3,-10,3),180,6,(.9,.95,1));light((-9,6,5),500,3,(.6,.9,1))
def noglare():
    for o in sc.objects:
        if o.type=='LIGHT' and o.location.x>8:o.visible_glossy=False
def setup(W,H,S):
    sc.render.engine='CYCLES';c=sc.cycles;c.samples=S;c.use_adaptive_sampling=True;c.adaptive_threshold=.1;c.max_bounces=5;c.transparent_max_bounces=24;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.caustics_reflective=False;c.caustics_refractive=False;sc.render.use_persistent_data=True
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.image_settings.file_format='PNG'
def project(A):
    from bpy_extras.object_utils import world_to_camera_view as w;bpy.context.view_layer.update();r={}
    for k,v in A.items():q=w(sc,sc.camera,Vector(v));r[k]=[round(q.x,4),round(1-q.y,4)]
    return r
# ---------- lab objects (base centre at origin, front faces -y) ----------
def bottle(label,liq='clear',cap='teal',size=.42,sub=None):
    lathe([(0,.0),(.8,0),(.8,1.75),(.36,2.15),(.36,2.5)],P('plas'),r=.18)
    lathe([(0,.05),(.75,.05),(.75,1.55),(0,1.55)],P(liq),r=.1);lathe([(0,2.38),(.45,2.38),(.45,2.85),(0,2.85)],P(cap),r=.05)
    for i in range(36):a=i*math.pi/18;o=box(.03,.03,.38,P(cap),(.45*math.cos(a),.45*math.sin(a),2.42),0)
    wraplabel(.812,.95,150,P('paper'),(0,0,.42));text(label,size,P('ink'),(0,0,.93 if not sub else 1.0),R=.816)
    if sub:text(sub,.15,P('ink'),(0,0,.62),R=.816)
def tube(layers,cap='blue',h=2.6):
    "conical tube; layers=[(z0,z1,material)] from the tip upwards"
    R=lambda z:.30 if z>.62 else .06+(.24)*z/.62
    lathe([(0,0),(.09,0),(.34,.62),(.34,h)],P('plas'),r=.04)
    for a,b,m in layers:
        a+=.03;p=[(0,a),(R(a),a)]+([(R(.62),.62)] if a<.62<b else [])+[(R(b),b),(0,b)];lathe(p,m if not isinstance(m,str) else P(m),r=.012)
    if cap:
        lathe([(0,h-.12),(.4,h-.12),(.4,h+.24),(0,h+.24)],P(cap),r=.04)
        for i in range(30):a=i*math.pi/15;box(.025,.025,.28,P(cap),(.4*math.cos(a),.4*math.sin(a),h-.08),0)
def rack(n,gap=1.3):
    w=n*gap+.3
    for z in(.35,1.25):# plates with real openings
        o=box(w,1.1,.08,P('lab'),(0,0,z),.02)
        for i in range(n):
            bpy.ops.mesh.primitive_cylinder_add(radius=.36,depth=1,location=((i-(n-1)/2)*gap,0,z));c=bpy.context.object;c.hide_render=True;b=o.modifiers.new('h','BOOLEAN');b.object=c;b.operation='DIFFERENCE'
    box(w,1.1,.08,P('lab'),(0,0,0),.02)
    for s in(-1,1):box(.1,1.1,1.33,P('lab'),(s*w/2,0,0),.02)
def plate(fill=lambda r,c:None):
    "96 wells, 8 rows x 12 columns"
    pl=mat('plpl',(.78,.83,.86),.3,sss=.15,coat=.5);p=.52;v=[];f=[];n=24
    for r in range(8):# top deck with real holes
        for c in range(12):
            x,y=(c-5.5)*p,(3.5-r)*p;k=len(v)
            for i in range(n):
                a=2*math.pi*i/n;C,S=math.cos(a),math.sin(a);q=p/2/max(abs(C),abs(S));v+=[(x+.205*C,y+.205*S,.74),(x+q*C,y+q*S,.74)]
            for i in range(n):j=(i+1)%n;f.append((k+2*i,k+2*i+1,k+2*j+1,k+2*j))
    mesh('deck',v,f,pl,False)
    for x,y,w,d in((0,2.27,6.9,.38),(0,-2.27,6.9,.38),(-3.29,0,.34,4.5),(3.29,0,.34,4.5)):box(w,d,.74,pl,(x,y,0),.05)
    for x,y,w,d in((0,2.42,7.2,.2),(0,-2.42,7.2,.2),(-3.5,0,.2,5),(3.5,0,.2,5)):box(w,d,.2,pl,(x,y,0),.04)
    cup=lathe([(0,.3),(.03,.3),(.2,.5),(.2,.76),(.235,.76),(.235,.72)],mat('cup',(.86,.9,.92),.3,coat=.4),(0,0,-90),r=.008,seg=28)
    but=lathe([(.104,.392),(.1,.415),(0,.425)],P('cells'),(0,0,-90),r=.01,seg=20);film=lathe([(0,.31),(.03,.31),(.192,.5),(.196,.54)],mat('film',(.72,.12,.13),.55),(0,0,-90),r=0,seg=28)
    for r in range(8):
        for c in range(12):
            q=((c-5.5)*p,(3.5-r)*p,0);inst(cup,q);k=fill(r,c)
            if k:inst(but if k=='neg' else film,q)
    for i in range(8):text('ABCDEFGH'[i],.17,P('ink'),(-3.3,(3.5-i)*p,.745),(0,0,0))
    for i in range(12):text(str(i+1),.15,P('ink'),((i-5.5)*p,2.27,.745),(0,0,0))
def lid():
    g=glass('lidg',(.96,.985,1),.05);box(7.2,5.1,.05,g,(0,0,.3),.02)
    for x,y,w,d in((0,2.5,7.2,.06),(0,-2.5,7.2,.06),(-3.57,0,.06,5),(3.57,0,.06,5)):box(w,d,.3,g,(x,y,0),.02)
def pip8(level=.55):
    "eight-channel pipette, tips end at z=0"
    tip=lathe([(.03,0),(.045,.02),(.17,1.05),(.2,1.3),(.2,1.42)],P('plas'),(0,0,-90),r=.01,seg=28);R=lambda z:.032+.12*z;liq=lathe([(0,.02),(R(.02),.02),(R(level),level),(0,level)],glass('dye',(.35,.65,.95),.25),(0,0,-90),r=0,seg=24);cone=lathe([(0,1.2),(.13,1.2),(.15,1.8),(0,1.8)],P('lab'),(0,0,-90),r=.02,seg=24)
    for i in range(8):
        x=(i-3.5)*.52
        for o in(tip,liq,cone):inst(o,(x,0,0))
    box(4.5,.62,.85,P('blue'),(0,0,1.7),.14);box(4.2,.06,.2,P('white'),(0,-.31,2.0),.02);body(2.5)
def body(z):
    lathe([(0,z),(.24,z),(.27,z+.5),(.33,z+.9),(.33,z+2.6),(.25,z+2.95),(0,z+2.95)],P('blue'),r=.1);lathe([(0,z+2.9),(.09,z+2.9),(.09,z+3.3),(.19,z+3.32),(.19,z+3.46),(0,z+3.46)],P('lab'),r=.03);box(.36,.1,.55,P('dark'),(0,-.3,z+1.8),.04);pipe([(0,.3,z+2.6),(0,.62,z+2.62),(0,.75,z+2.45)],.1,P('blue'))
def pip1():
    lathe([(.02,0),(.035,.02),(.12,1.0),(.14,1.15)],P('plas'),r=.01,seg=28);lathe([(0,1.0),(.1,1.0),(.13,1.9),(.24,2.5),(0,2.5)],P('lab'),r=.04);body(2.45)
def tipbox():
    box(1.5,1.1,.7,P('teal'),(0,0,0),.06);t=lathe([(0,.6),(.07,.6),(.07,1.02),(.05,1.02)],mat('tipm',(.8,.72,.35),.3),(0,0,-90),r=.01,seg=16)
    for i in range(8):
        for j in range(5):inst(t,((i-3.5)*.17,(j-2)*.19,0))
def centrifuge():
    box(4.6,4,1.9,P('lab'),(0,0,.15),.35);box(4.62,.05,.12,P('teal'),(0,-2.0,1.45),.02)
    for x in(-1.7,1.7):
        for y in(-1.4,1.4):lathe([(0,0),(.25,0),(.25,.2),(0,.2)],P('dark'),(x,y,0),r=.04)
    lathe([(1.75,2.0),(1.75,2.25),(1.35,2.5),(0,2.62)],P('lab'),r=.15);lathe([(0,2.615),(1.0,2.6),(1.02,2.56)],glass('lidw',(.35,.5,.55),.3),r=.01);lathe([(1.02,2.52),(1.02,2.61),(1.12,2.61),(1.12,2.5)],P('steel'),r=.01);box(.8,.18,.12,P('dark'),(0,-1.75,2.12),.04)
    box(1.7,.06,.6,P('dark'),(-.9,-2.0,.65),.04);box(1.5,.02,.42,mat('scr',(.03,.35,.4),.3,emit=.6),(-.9,-2.035,.74),.02)
    for x in(.7,1.4):k=lathe([(0,0),(.22,0),(.2,.16),(0,.16)],P('steel'),(x,-1.98,.95),r=.03);k.rotation_euler=(math.pi/2,0,0)
def autoclave():
    box(3.4,3,3.3,P('lab'),(0,0,.15),.2);d=lathe([(0,.28),(.9,.24),(1.2,.12),(1.2,0)],P('steel'),(0,-1.5,1.6),r=.08);d.rotation_euler=(math.pi/2,0,0)
    bpy.ops.mesh.primitive_torus_add(major_radius=.6,minor_radius=.055,location=(0,-1.98,1.6),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(P('dark'));bpy.ops.object.shade_smooth()
    for a in(.5,2.6,4.7):pipe([(0,-1.98,1.6),(.6*math.cos(a),-1.98,1.6+.6*math.sin(a))],.045,P('dark'),smooth=False)
    ball(.13,P('steel'),(0,-1.98,1.6),seg=24);box(2.6,.05,.32,P('dark'),(0,-1.5,3.0),.03)
    for i,c in enumerate([(.05,.6,.2),(.7,.45,.05)]):ball(.055,mat('led%d'%i,c,emit=2),(.8+i*.25,-1.54,3.16),seg=12)
    text('AUTOCLAVE',.2,P('white'),(-.45,-1.535,3.16))
def sharps():
    box(1.7,1.3,1.9,P('yel'),(0,0,0),.12,.85);box(1.85,1.45,.28,P('redp'),(0,0,1.86),.08);box(.9,.35,.03,P('dark'),(0,0,2.13),.01)
    o=box(1.15,.03,.85,P('paper'),(0,-.62,.55),.01);o.rotation_euler=(.05,0,0);text('SHARPS',.25,P('ink'),(0,-.67,1.08),(math.pi/2+.05,0,0))
    pipe([(-.7,-.665,1.5),(.7,-.665,1.5)],.012,P('ink'),smooth=False);text('fill line',.13,P('ink'),(.4,-.68,1.6),(math.pi/2+.05,0,0))
def wastebin():
    box(2.1,1.7,2.2,mat('binr',(.55,.05,.03),.4,coat=.3),(0,0,0),.18,.85);box(2.3,1.9,.3,mat('binl',(.4,.03,.02),.4,coat=.3),(0,0,2.2),.12);box(.7,.2,.12,P('dark'),(0,-.95,2.32),.04)
    o=box(1.5,.03,.9,P('paper'),(0,-.83,.7),.01);o.rotation_euler=(.06,0,0);text('LAB WASTE',.21,P('ink'),(0,-.885,1.28),(math.pi/2+.06,0,0));text('contaminated',.15,P('ink'),(0,-.87,1.0),(math.pi/2+.06,0,0))
def sprayb():
    lathe([(0,0),(.5,0),(.5,1.3),(.18,1.65),(.18,1.85),(0,1.85)],P('white'),r=.1);wraplabel(.508,.6,150,P('blue'),(0,0,.4));text('disinfectant',.14,P('white'),(0,0,.7),R=.512);box(.24,.6,.3,P('blue'),(0,-.08,1.85),.06);pipe([(0,-.3,1.85),(0,-.42,1.65),(0,-.36,1.45)],.04,P('blue'))
def coolbox():
    box(4.2,2.6,2.0,mat('cb',(.03,.24,.36),.4,coat=.4,bump=.05,scale=30),(0,0,0),.2,.95);box(4.4,2.8,.5,P('white'),(0,0,2.0),.15);pipe([(-1.5,-1.35,1.9),(-1.5,-1.75,2.2),(1.5,-1.75,2.2),(1.5,-1.35,1.9)],.07,P('dark'),smooth=False)
    for x in(-1.75,1.75):box(.35,.12,.5,P('steel'),(x,-1.38,1.75),.04)
    box(2.3,.03,1.05,P('paper'),(0,-1.31,.45),.02);text('FARM SAMPLES',.25,P('ink'),(0,-1.335,1.12));text('sealed',.2,P('ink'),(0,-1.335,.78))
def fridge(door=1.9):
    w=P('white');n=mat('inner',(.75,.85,.9),.4)
    box(3.4,.15,6,n,(0,1.4,0),.02)
    for x in(-1.7,1.7):box(.18,2.9,6,w,(x,0,0),.05)
    for z in(0,5.85):box(3.5,2.9,.2,w,(0,0,z),.05)
    for z in(1.6,3.3):box(3.2,2.4,.05,P('plas'),(0,.1,z),.01)
    with grab() as g:box(3.5,.25,6,w,(1.75,0,0),.08);box(.12,.15,1.6,P('steel'),(3.2,-.2,2.6),.04)
    e=g.put((-1.75,-1.5,0),(0,0,-door));light((0,-.6,5.6),60,1.6,(.9,.97,1),(0,0,0))
# ---------- microscopic ----------
def virus(seed=1,n=330,R=1.6,broken=False,generic=False):
    rs=random.Random(seed);E=mat('env',(.16,.1,.42),.35,.3,bump=.5,scale=9,col2=(.28,.17,.6),coat=.4);H=mat('ha',(.75,.42,.08),.3,.25,bump=.35,scale=14,col2=(.9,.6,.2),coat=.5);A=mat('na',(.05,.42,.45),.3,.25,coat=.5)
    if generic:E=mat('envg',(.05,.22,.12),.35,.3,bump=.5,scale=9,col2=(.1,.36,.2),coat=.4)  # plain stand-in, not an influenza model
    e=link(bpy.data.objects.new('v',None));(lathe([(R*math.sin(t),-R*math.cos(t)) for t in [i*math.pi/60 for i in range(36)]]+[(R*.93*math.sin(t),-R*.93*math.cos(t)) for t in [i*math.pi/60 for i in range(35,-1,-1)]],E,r=0,seg=96) if broken else ball(R,E,seg=96)).parent=e
    if 'pr' not in M:
        def pj(t):
            Q=[]
            for a in range(3 if t else 4):
                w=a*(2.0944 if t else 1.5708);c,s=math.cos(w),math.sin(w)
                if t:Q+=[ball(.1,H,(c*.085,s*.085,.62),(1,1,1.7),16),lathe([(0,0),(.045,0),(.045,.55)],H,(c*.045,s*.045,0),r=0,seg=10)]
                else:Q.append(ball(.115,A,(c*.1,s*.1,.56),(1,1,.87),16))
            if not t:Q.append(lathe([(0,0),(.04,0),(.04,.55)],A,r=0,seg=10))
            bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in Q];bpy.context.view_layer.objects.active=Q[0];bpy.ops.object.join();o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.location=(0,0,-90);return o
        M['pr']=(pj(1),pj(0))
    for i in range(n):
        z=1-2*(i+.5)/n;a=i*2.39996;r=math.sqrt(1-z*z)
        if broken and z>.2:continue
        d=(Vector((r*math.cos(a),r*math.sin(a),z))+Vector([rs.gauss(0,.03) for _ in 'abc'])).normalized();o=inst(M['pr'][1 if generic or rs.random()<.14 else 0],d*(R-.03),(.62,)*3,parent=e);along(o,d)
    return e
def redcell(loc,rot=(0,0,0),s=1):
    "bird red cell: oval, flattened, slight central bulge over the nucleus. Proportions 7.7 : 4.0 : 1.85 (Gimsa 2018)"
    m=mat('cell',(.33,.008,.012),.33,.3,bump=.5,scale=7,col2=(.6,.03,.032),coat=.4)
    p=[(math.sin(t)*1.0,-(.26*math.cos(t)*(1+.45*math.exp(-(math.sin(t)/.38)**2)))) for t in [i*math.pi/40 for i in range(41)]];o=lathe(p,m,loc,r=0,seg=80,ang=180);o.scale=(3.0*s,1.56*s,1.91*s);o.rotation_euler=rot;return o
def microlight():
    world((.025,.002,.006),(.17,.012,.026),5);light((-6,-7,8),1500,4,(1,.95,.9));light((8,3,6),1600,3,(.75,.85,1));light((5,-8,2),250,5,(1,.8,.8))
def well(kind,mode,n=1500,seed=1,rec=None,liquid=True,wall='plas'):
    "large see-through well with settled cells. kind V/U, mode neg/pos; tip at z=0"
    rs=random.Random(seed)
    if kind=='V':prof=[(.12,0),(1,1.25),(1,2.9)];R=lambda z:.12+.88*min(1,z/1.25)
    else:prof=[(math.sin(t)*1,1-math.cos(t)) for t in [i*math.pi/32 for i in range(17)]]+[(1,2.9)];R=lambda z:math.sqrt(max(0,1-(1-min(z,1))**2))
    lathe([(0,0)]*(kind=='V')+prof,mat('cup',(.86,.9,.92),.3,coat=.4) if wall=='white' else P(wall),r=.04 if kind=='V' else 0,seg=96);rim=lathe([(1,2.86),(1.0,2.92),(1.14,2.92),(1.14,2.8)],P('frost'),r=.02,seg=96)
    if liquid:lathe([(0,2.3),(.99,2.3)],P('clear'),r=0,seg=96)
    if 'mc' not in M:M['mc']=lathe([(math.sin(t),-.42*math.cos(t)) for t in [i*math.pi/10 for i in range(11)]],P('cells'),(0,0,-90),r=0,seg=14,ang=180)
    for i in range(n if mode=='pos' else n//2):
        a=rs.uniform(0,6.283);s=.036*rs.uniform(.85,1.1)
        if mode=='pos':# diffuse film: cells spread over the whole well bottom
            u=math.sqrt(rs.random());z=1.2*u if kind=='V' else 1-math.sqrt(max(0,1-(u*.93)**2));r=R(z)-.035
        else:# sharp button at the lowest point
            z=.30*rs.random()**.6 if kind=='V' else .1*rs.random();r=(R(z)-.03)*math.sqrt(rs.random())*(1 if kind=='V' else .75)
        o=inst(M['mc'],(r*math.cos(a),r*math.sin(a),z+.03),(s*1.35,s,s),[rs.uniform(-1,1) for _ in 'abc'])
        if rec is not None:
            zs=rs.uniform(max(.35,z),2.2);q=(R(zs)-.06)*math.sqrt(rs.random());b=rs.uniform(0,6.283);stay=rs.random()<.5;u=.12+.62*rs.random()**1.4
            zt=.05+1.25*u;w=.27*(1-u/.8)*rs.uniform(-1,1);rec.append((o,Vector((q*math.cos(b),q*math.sin(b),zs)),o.location.copy(),o.location.copy() if stay else Vector((w,-math.sqrt(max(0,(R(zt)-.04)**2-w*w)),zt+.03)),rs.random()))
# ---------- protective equipment on a faceless display figure ----------
def figure(mask=False,gl=True,coat_only=False):
    sk=mat('dummy',(.42,.47,.5),.45,coat=.2);coat=mat('coat',(.82,.84,.86),.8,bump=.06,scale=40);gv=mat('glove',(.05,.28,.6),.42,.1,coat=.25);tr=mat('trs',(.03,.05,.08),.8)
    h=None if coat_only else meld([ball(.62,sk,(0,.04,7.0),(.84,.98,1.08)),ball(.42,sk,(0,-.12,6.62),(.92,.95,.95)),ball(.1,sk,(0,-.62,6.78),(.7,.8,1.2),16),pipe([(0,.08,5.6),(0,.06,6.6)],.27,sk,smooth=False)],sk,.05,6)
    b=lathe([(0,2.3),(1.02,2.3),(.92,3.6),(.84,4.3),(.98,5.2),(.8,5.72),(.3,5.95),(0,5.97)],coat,r=.35);b.scale=(1,.62,1)
    arms=[pipe([(s*.72,0,5.5),(s*1.12,0,5.1),(s*1.3,-.05,4.2),(s*1.36,-.3,3.35),(s*1.34,-.42,2.95)],.27,coat,[1.1,1.1,.95,.85,.85]) for s in(-1,1)]
    meld([b]+arms,coat,.045,7,.09)
    for s in(-1,1):# collar, hands, legs, shoes
        c=mesh('lap',[(s*.04,-.62,4.75),(s*.42,-.6,5.62),(s*.3,-.36,5.98),(s*.1,-.4,5.8)],[(0,1,2,3)],coat,False);k=c.modifiers.new('s','SOLIDIFY');k.thickness=.05;k=c.modifiers.new('b','BEVEL');k.width=.02
        if coat_only:continue
        x=s*1.34;F=[pipe([(x,-.4,3.1),(x,-.45,2.75)],.2,gv,[1.05,.95],False),ball(.2,gv,(x,-.48,2.62),(.75,1,1.15),20)]
        for j in range(4):y=-.64+j*.105;F.append(pipe([(x,y,2.55),(x,y-.03,2.2),(x-s*.03,y+.02,1.98+.04*abs(j-1.5))],.052,gv))
        F.append(pipe([(x-s*.05,-.62,2.75),(x-s*.12,-.8,2.55),(x-s*.12,-.82,2.35)],.06,gv));meld(F,gv,.025,3)
        pipe([(s*.42,0,2.5),(s*.42,0,.3)],.3,tr,smooth=False);meld([ball(.34,P('dark'),(s*.45,-.28,.2),(.85,1.7,.7),24),pipe([(s*.45,.08,.1),(s*.45,.08,.55)],.3,P('dark'),smooth=False),box(.56,1.15,.14,P('dark'),(s*.45,-.25,0),.05)],P('dark'),.04,3)
    for z in(3.1,3.7,4.3):b_=lathe([(0,0),(.06,0),(.06,.03),(0,.03)],P('lab'),(.05,-.615,z),r=.01,seg=16);b_.rotation_euler=(math.pi/2,0,0)
    if gl and not coat_only:
        for q in(-1,1):o=box(.44,.05,.32,glass('gog',(.62,.86,.95),.35),(q*.25,-.70,6.86),.05);o.rotation_euler=(0,0,q*.25);pipe([(q*.46,-.62,7.06),(q*.60,-.3,7.08),(q*.57,.15,7.02)],.026,P('dark'))
        pipe([(-.47,-.64,7.17),(-.25,-.75,7.2),(.25,-.75,7.2),(.47,-.64,7.17)],.028,P('dark'))
    if mask:
        meld([ball(.36,P('white'),(0,-.45,6.55),(.95,.75,.85),32)],P('white'),.03,3)
        for z in(6.42,6.68):pipe([(-.3,-.45,z),(-.56,0,z+.1),(0,.62,z+.15),(.56,0,z+.1),(.3,-.45,z)],.018,P('yel'))

# ---------- extra models for the moving shots ----------
def chicken():
    w=mat('feather',(.85,.83,.78),.8,.1,bump=.35,scale=9);c=mat('comb',(.65,.02,.02),.45,.2);y=mat('leg',(.8,.5,.08),.5)
    meld([ball(.95,w,(0,0,1.75),(1.25,.82,.88)),ball(.6,w,(.75,0,2.0),(.9,.9,1.05)),pipe([(.8,0,2.0),(1.12,0,2.6),(1.15,0,3.05)],.36,w,[1.3,1,.8]),ball(.33,w,(1.2,0,3.12)),pipe([(-.7,0,1.95),(-1.35,0,2.5),(-1.6,0,3.0)],.42,w,[1.2,1,.55]),pipe([(-.7,.2,1.95),(-1.4,.2,2.3),(-1.75,.15,2.7)],.3,w,[1.2,1,.5]),pipe([(-.7,-.2,1.95),(-1.4,-.2,2.3),(-1.75,-.15,2.7)],.3,w,[1.2,1,.5])],w,.05,6)
    for q in(-1,1):o=ball(.6,w,(-.1,q*.68,1.8),(1.25,.28,.75),32);o.rotation_euler=(0,.25,0)
    meld([ball(.13,c,(1.02+i*.14,0,3.47+[0,.1,.12,.03][i]),(.8,.45,1.5),16) for i in range(4)]+[ball(.13,c,(1.2,0,3.4),(1.9,.45,.8),16)],c,.025,3)
    for q in(-1,1):ball(.1,c,(1.42,q*.07,2.84),(.7,.5,1.5),16);ball(.045,P('ink'),(1.33,q*.27,3.2),seg=16);pipe([(.1,q*.3,1.2),(.15,q*.3,.6),(.1,q*.3,.06)],.07,y);[pipe([(.1,q*.3,.08),(.1+.42*math.cos(a),q*.3+.42*math.sin(a),.04)],.045,y,smooth=False) for a in(-.5,0,.5,3.14)]
    b=lathe([(0,0),(.12,0),(0,.32)],y,(1.48,0,3.1),r=.02,seg=20);b.rotation_euler=(0,1.7,0)
def egg():
    m=mat('egg',(.82,.68,.5),.5,.25,bump=.05,scale=40);p=[]
    for i in range(41):t=i*math.pi/40;p.append((.8*math.sin(t)*(1-.13*math.cos(math.pi-t)),1.05-1.05*math.cos(t)))
    lathe(p,m,(0,0,.12),r=0,ang=180);lathe([(.35,0),(.42,0),(.36,.22),(.3,.22)],P('lab'),r=.02)
def swab():
    pipe([(0,0,.0),(0,0,3.2)],.05,P('white'),smooth=False);ball(.15,mat('cotton',(.88,.88,.85),.95,bump=.5,scale=20),(0,0,3.25),(1,1,1.8),32)
def sink():
    m=P('steel');b=mat('ctr',(.5,.55,.58),.4,coat=.3)
    for x,y,w,d in((0,2.0,7,1.2),(0,-2.0,7,1.2),(-2.75,0,1.5,3),(2.75,0,1.5,3)):box(w,d,1.6,b,(x,y,0),.05)
    box(4.1,2.9,.08,m,(0,0,.25),.02)
    for x,y,w,d in((0,1.41,4.1,.06),(0,-1.41,4.1,.06),(-2.02,0,.06,2.8),(2.02,0,.06,2.8)):box(w,d,1.4,m,(x,y,.25),.01)
    lathe([(0,.0),(.26,0),(.3,.03)],P('dark'),(0,0,.34),r=.01);pipe([(0,1.9,1.6),(0,1.9,3.2),(0,1.5,3.75),(0,.8,3.7),(0,.6,3.2)],.12,m);lathe([(0,0),(.3,0),(.3,.1),(0,.1)],m,(0,1.9,1.6),r=.03)
def clock():
    o=[lathe([(0,0),(1.3,0),(1.3,.22),(1.2,.22),(1.2,.12),(0,.12)],P('white'),r=.03)]
    for i in range(12):a=i*math.pi/6;b=box(.06,.24,.02,P('ink'),(1.0*math.sin(a),1.0*math.cos(a),.12),0);b.rotation_euler=(0,0,-a)
    h=link(bpy.data.objects.new('hand',None));b=box(.07,.85,.03,P('redp'),(0,.38,.15),.01);b.parent=h;lathe([(0,.1),(.09,.1),(.09,.2),(0,.2)],P('ink'),r=.01);return h
def card(head,big,small,col):
    box(2.5,.12,2.9,P('paper'),(0,0,0),.05);box(2.52,.14,.7,P(col),(0,0,2.22),.04);text(head,.36,P('white'),(0,-.08,2.56));text(big,.4,P('ink'),(0,-.07,1.45))
    for i,l in enumerate(small.split('|')):text(l,.22,P('ink'),(0,-.07,.85-i*.32))
