# 3D look test: influenza virus on a chicken red cell. python look.py -- outdir W H samples first last step total
import bpy,sys,math,random,time
from mathutils import Vector
a_=sys.argv[sys.argv.index('--')+1:]; out=a_[0]; W,H,S,F0,F1,ST,TOT=map(int,a_[1:8])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,col,rough=.3,sss=0,metal=0,bump=0,scale=6,col2=None,coat=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal
    I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.5,.12,.08);I['Subsurface Scale'].default_value=.25;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.12
    tc=N.new('ShaderNodeTexCoord');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=6;L.new(tc.outputs['Object'],t.inputs['Vector'])
    if col2:
        r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.65;r.color_ramp.elements[0].color=(*col,1);r.color_ramp.elements[1].color=(*col2,1);L.new(t.outputs['Fac'],r.inputs['Fac']);L.new(r.outputs['Color'],I['Base Color'])
    if bump:
        k=N.new('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=.08;L.new(t.outputs['Fac'],k.inputs['Height']);L.new(k.outputs['Normal'],I['Normal'])
    return m
def add(op,m,loc=(0,0,0),scale=(1,1,1),smooth=True,**k):
    getattr(bpy.ops.mesh,op)(location=loc,**k);o=bpy.context.object;o.scale=scale;o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_smooth()
    return o
def along(o,d): o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(d).to_track_quat('Z','Y')
RED=mat('rbc',(.42,.012,.018),.28,.35,bump=.25,scale=3,col2=(.6,.03,.03),coat=.5)
ENV=mat('env',(.16,.1,.42),.35,.3,bump=.5,scale=9,col2=(.28,.17,.6),coat=.4)
HA=mat('ha',(.75,.42,.08),.3,.25,bump=.35,scale=14,col2=(.9,.6,.2),coat=.5)
NA=mat('na',(.05,.42,.45),.3,.25,bump=.3,scale=14,coat=.5)
SIA=mat('sia',(.8,.75,.6),.3,.3,coat=.4)
# big cell surface below, others blurred behind (bird red cells are oval)
CELL=mat('cell',(.33,.008,.012),.33,.3,bump=.9,scale=16,col2=(.62,.035,.035),coat=.35)
cell=add('primitive_uv_sphere_add',CELL,(0,0,-9.6),(15,10,8),segments=192,ring_count=96)
random.seed(4)
for x,y,z,s in [(-9,14,3,2.6),(8,18,5,3),(1,26,8,3.2),(-15,24,8,3),(15,25,1,3)]:
    o=add('primitive_uv_sphere_add',RED,(x,y,z),(s*1.5,s,s*.55),segments=64,ring_count=32);o.rotation_euler=[random.uniform(-1,1) for _ in 'abc']
def sphere(r,d): return Vector(d).normalized()*r
C=Vector((0,0,0)); R=1.6; bpy.ops.object.empty_add(); G=bpy.context.object
add('primitive_uv_sphere_add',ENV,C,(R,)*3,segments=128,ring_count=64).parent=G
# spike prototypes (trimer head on stalk; NA mushroom)
def proto(kind):
    P=[]
    if kind=='HA':
        for a in range(3):
            c,s=math.cos(a*2.094),math.sin(a*2.094)
            P.append(add('primitive_uv_sphere_add',HA,(c*.085,s*.085,.62),(.1,.1,.17),segments=20,ring_count=12)); P.append(add('primitive_cylinder_add',HA,(c*.045,s*.045,.26),(1,1,1),radius=.045,depth=.55,vertices=14))
    else:
        for a in range(4):
            c,s=math.cos(a*1.571),math.sin(a*1.571);P.append(add('primitive_uv_sphere_add',NA,(c*.1,s*.1,.56),(.115,.115,.1),segments=20,ring_count=12))
        P.append(add('primitive_cylinder_add',NA,(0,0,.26),(1,1,1),radius=.04,depth=.55,vertices=14))
    bpy.ops.object.select_all(action='DESELECT')
    for o in P:o.select_set(True)
    bpy.context.view_layer.objects.active=P[0];bpy.ops.object.join();o=bpy.context.object
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.location=(0,0,-50);return o
pr={k:proto(k) for k in('HA','NA')}
n=330
for i in range(n):
    z=1-2*(i+.5)/n;a=i*2.39996;r=math.sqrt(1-z*z);d=Vector((r*math.cos(a),r*math.sin(a),z))
    d=(d+Vector([random.gauss(0,.03) for _ in 'abc'])).normalized()
    o=pr['NA' if random.random()<.14 else 'HA'].copy();sc.collection.objects.link(o);o.location=C+d*(R-.03);along(o,d);o.scale=(.62,)*3;o.parent=G
# receptors (glycan stalks with sialic acid tips) on the cell surface
stalk=add('primitive_cylinder_add',SIA,(0,0,-50),radius=.022,depth=1,vertices=8);tip=add('primitive_uv_sphere_add',SIA,(0,0,-50),segments=12,ring_count=8,radius=.06)
for i in range(900):
    x=random.uniform(-9,9);y=random.uniform(-5.5,8);h=1-(x/15)**2-(y/10)**2;z=-9.6+8*math.sqrt(h);nn=Vector((x/225,y/100,(z+9.6)/64)).normalized();q=Vector((x,y,z))
    l=random.uniform(.22,.34);o=stalk.copy();sc.collection.objects.link(o);o.location=q+nn*l/2;o.scale=(1,1,l);along(o,nn)
    o=tip.copy();sc.collection.objects.link(o);o.location=q+nn*l
def light(loc,e,size,col):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=e;o.data.size=size;o.data.color=col;along(o,Vector(loc)-Vector((0,0,.5)))
light((-6,-7,8),1500,4,(1,.95,.9));light((8,3,6),1600,3,(.75,.85,1));light((5,-8,2),250,5,(1,.8,.8))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links
tc=N.new('ShaderNodeTexCoord');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=5;t.inputs['Detail'].default_value=2;q=N.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.35;q.color_ramp.elements[1].position=.72;q.color_ramp.elements[0].color=(.025,.002,.006,1);q.color_ramp.elements[1].color=(.17,.012,.026,1)
L.new(tc.outputs['Generated'],t.inputs['Vector']);L.new(t.outputs['Fac'],q.inputs['Fac']);L.new(q.outputs['Color'],N['Background'].inputs[0])
bpy.ops.object.camera_add(location=(0,-12,2.4));cam=bpy.context.object;sc.camera=cam;cam.data.lens=42;cam.data.shift_x=.1;cam.data.shift_y=-.03;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.35
print('BUILT',flush=True);sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=S;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.1;cy.max_bounces=4;sc.render.use_persistent_data=True
try: cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
except Exception as e: print('NO DENOISER',e);cy.use_denoising=False
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.image_settings.file_format='PNG'
ease=lambda x:(lambda u:u*u*(3-2*u))(max(0,min(1,x)))
for f in range(F0,F1,ST):
    q=f/max(1,TOT-1);k=ease(q/.62)
    G.location=(-.5*(1-k),.0,.70+1.7*(1-k)+.02*math.sin(f*.12)*(1-k));G.rotation_euler=(.35*(1-k),.5*(1-k),.25*q)
    e=ease(q);cam.location=(1.2*(1-e),-14.2+3.2*e,2.7-1.1*e);tg=Vector((0,0,1.0-.55*e));along(cam,cam.location-tg);cam.data.dof.focus_distance=(cam.location-Vector((0,-1.2,.2))).length
    sc.render.filepath=f'{out}/{f:04d}.png';t=time.time();bpy.ops.render.render(write_still=True);print('RENDER_S',f,round(time.time()-t,1),flush=True)
