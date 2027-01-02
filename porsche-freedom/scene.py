import bpy,sys,math,json,os
import numpy as np
from mathutils import Vector,Matrix,Euler
S=os.path.dirname(os.path.abspath(__file__))+'/'
args=sys.argv[1:]; shot=args[0]; pct=int(args[1]); spp=int(args[2]); out=args[3]; opt=args[4:]
T={'A':6.2,'B':9.0,'C':.1,'D':11.5,'E':18.3,'F':9.8}[shot]
pose=json.load(open(S+'work/pose.json'))
lin=lambda h:[((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4))]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def link(o): col.objects.link(o); return o
def empty(n): return link(bpy.data.objects.new(n,None))
def load(path,Tm,skip,root):
    old=set(bpy.data.objects); olda=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    for a in list(bpy.data.actions):
        if a not in olda: bpy.data.actions.remove(a)
    bpy.context.view_layer.update()
    new=[o for o in bpy.data.objects if o not in old]; res=[]
    for o in new:
        if o.type=='MESH' and not skip(o):
            o.data=o.data.copy(); o.data.transform(Tm@o.matrix_world); res.append(o)
    for o in res: o.parent=None; o.matrix_world=Matrix(); o.parent=root
    for o in new:
        if o not in res: bpy.data.objects.remove(o)
    return res
class N:  # kleine Knoten-Hilfe
    def __init__(s,tree): s.t=tree
    def __call__(s,typ,inp=None,**kw):
        n=s.t.nodes.new(typ)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in (inp or {}).items():
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,n.inputs[k])
            else: n.inputs[k].default_value=v
        return n
    def m(s,op,a,b=0.,c=0.,clamp=False):
        return s('ShaderNodeMath',{0:a,1:b,2:c},operation=op,use_clamp=clamp).outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=blend
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[2]
def newmat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes.clear(); return m,N(m.node_tree)
def outm(n,surf=None,vol=None):
    o=n('ShaderNodeOutputMaterial')
    if surf: n.t.links.new(surf,o.inputs[0])
    if vol: n.t.links.new(vol,o.inputs[1])
def principled(name,color,rough,metal=0.,**kw):
    m,n=newmat(name); b=n('ShaderNodeBsdfPrincipled',{'Base Color':(*color,1),'Roughness':rough,'Metallic':metal,**kw}); outm(n,b.outputs[0]); return m
def emis(name,color,st):
    m,n=newmat(name); outm(n,n('ShaderNodeEmission',{0:(*color,1),1:st}).outputs[0]); return m

# ---------- Auto
CAR=empty('CAR'); R90=Matrix.Rotation(math.pi/2,4,'Z')
car=load(S+'models/carA/m.glb',R90,lambda o:False,CAR)
def paint():
    m,n=newmat('lack')
    im=bpy.data.images.load(S+'work/a.png'); im.colorspace_settings.name='Non-Color'
    p=n('ShaderNodeTexCoord',object=CAR).outputs['Object']; x=n('ShaderNodeSeparateXYZ',{0:p})
    s=.70; u=n.m('MULTIPLY_ADD',x.outputs[0],1/s,.5-.06/s); v=n.m('MULTIPLY_ADD',x.outputs[2],1/s,.5-.535/s)
    tex=n('ShaderNodeTexImage',{0:n('ShaderNodeCombineXYZ',{0:u,1:v}).outputs[0]},image=im,extension='CLIP')
    f=n.m('MULTIPLY',tex.outputs[0],n.m('LESS_THAN',x.outputs[1],-.6))
    fl=n('ShaderNodeTexNoise',{'Vector':p,'Scale':900.}).outputs[0]
    b=n('ShaderNodeBsdfPrincipled',{'Base Color':n.mix(f,(.0065,.0085,.012,1),(.62,.012,.014,1)),'Metallic':n.m('MULTIPLY',.35,n.m('SUBTRACT',1.,f)),'Roughness':n.mix(f,(.33,)*3+(1,),(.5,)*3+(1,)),
      'Coat Weight':.3,'Coat Roughness':.12,'Emission Color':(.75,.01,.012,1),'Emission Strength':n.m('MULTIPLY',f,.19)})
    outm(n,b.outputs[0]); return m
def glass(name,tint,alpha):
    m,n=newmat(name); t=n('ShaderNodeBsdfTransparent',{0:(*tint,1)}); g=n('ShaderNodeBsdfGlossy',{'Color':(.9,.9,.9,1),'Roughness':.03})
    fr=n('ShaderNodeFresnel',{0:1.5}); mx=n('ShaderNodeMixShader',{0:n.m('MULTIPLY',n.m('MINIMUM',fr.outputs[0],.6),.45),1:t.outputs[0],2:g.outputs[0]}); outm(n,mx.outputs[0]); return m
PAINT=paint(); GL=glass('scheibe',(.80,.82,.84),0); GLL=glass('lampenglas',(.8,.8,.8),0)
BLK=principled('schwarz',(.008,.008,.009),.42); RUB=principled('rad',(.011,.011,.012),.45,.2)
RED=emis('ruecklicht',(1,.06,.045),5.); RED2=emis('bremslicht',(1,.02,.012),.12); HEAD=emis('scheinwerfer',(1,.8,.25),9.)
RING=principled('felgenring',(.75,.76,.78),.3,.6,**{'Emission Color':(.8,.85,.9,1),'Emission Strength':.05})
wheels=[]
for o in car:
    for s in o.material_slots:
        k=s.material.name.replace('TwiXeR_992_','')
        if k.startswith('carPaint.008'): s.material=GL
        elif k.startswith('carPaint'): s.material=PAINT
        elif k.startswith('glass.004') or k.startswith('glass_int'): s.material=GL
        elif k.startswith('glass.002'): s.material=GLL
        elif k.startswith('taillight'): s.material=RED
        elif k.startswith('brakelight'): s.material=RED2
        elif k.startswith('headlight_high'): s.material=HEAD
        elif k.startswith('wheels_chrome'): s.material=RUB; wh=[v.co for v in o.data.vertices]; (o not in wheels and max(a.x for a in wh)-min(a.x for a in wh)<.8 and max(a.y for a in wh)-min(a.y for a in wh)<.6) and wheels.append(o)
        elif k.startswith(('red','ID08_fabric_002_B6','seat_leather','ID05_leather')): s.material=BLK
        elif k.startswith('amdb11_caliper'): s.material=BLK
V=40.; fps=30
TYR=principled('reifen',(.010,.010,.0105),.7)
for o in car:
    if o.data.materials and o.data.materials[0].name.startswith('Scene_-_Root'): o.data.materials[0]=TYR; wheels.append(o)
for o in wheels:
    q=np.array([v.co for v in o.data.vertices]); c=(q.min(0)+q.max(0))/2; c=Vector((float(c[0]),float(c[1]),.305))
    o.data.transform(Matrix.Translation(-c)); o.location=c; side=-1 if c.y<0 else 1
    if o.data.materials[0]!=TYR: bpy.ops.mesh.primitive_torus_add(major_radius=.268,minor_radius=.0032,major_segments=96,minor_segments=8,rotation=(math.pi/2,0,0),location=(c.x,side*.94,.305))
    if o.data.materials[0]!=TYR: bpy.context.object.data.materials.append(RING); bpy.context.object.parent=CAR; print('RAD',[round(v,2) for v in c])
    o.rotation_mode='XYZ'
    for f in (-10,10): o.rotation_euler=(0,(T+f/fps)*V/.384,0); o.keyframe_insert('rotation_euler',frame=100+f)
# Fahrer
for loc,sca in (((-.17,.36,.98),(.13,.12,.14)),((-.22,.36,.66),(.14,.23,.25))):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc); o=bpy.context.object; o.scale=sca; o.data.materials.append(BLK); o.parent=CAR
    for p in o.data.polygons: p.use_smooth=True
for y in (-.66,.66):
    l=link(bpy.data.objects.new('sw',bpy.data.lights.new('sw','SPOT'))); l.location=(2.3,y*1.0,.52); d=l.data
    d.energy=2100; d.color=(1,.88,.28); d.spot_size=math.radians(58); d.spot_blend=.8; d.shadow_soft_size=.03
    l.rotation_euler=Vector((1,-y*.05,-.40)).to_track_quat('-Z','Y').to_euler()
rl=link(bpy.data.objects.new('rl',bpy.data.lights.new('rl','AREA'))); rl.data.shape='RECTANGLE'; rl.data.size=1.3; rl.data.size_y=.05; rl.data.energy=.5; rl.data.color=(1,.05,.03); rl.location=(-2.32,0,.75); rl.rotation_euler=(0,math.radians(75),0); rl.visible_camera=False

# ---------- Cessna
CES=empty('CES'); drop={'remove_before_flight','Concrete'}
sk={'Object_17','Object_22','Object_114','Object_79'}
ces=load(S+'models/cessna/m.glb',Matrix.Scale(3,4)@R90,lambda o:o.name.split('.')[0] in sk or any(s.material and s.material.name.split('.')[0] in drop for s in o.material_slots),CES)
for o in ces:
    for s in o.material_slots:
        m=s.material
        if m.name.startswith('Window'): s.material=glass('cw',(.25,.27,.3),0) if 'cw' not in bpy.data.materials else bpy.data.materials['cw']
        if m.name.split('.')[0] in ('Tyre','Disk'): s.material=BLK; continue
        if m.name.split('.')[0]=='Body' and 'fix' not in m:
            m['fix']=1; t=m.node_tree; b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]; L=b.inputs['Base Color'].links
            if L:
                src=L[0].from_socket; n=N(t); h=n('ShaderNodeSeparateColor',{0:src},mode='HSV'); 
                sat=n.m('MULTIPLY',h.outputs[1],3.,clamp=True)   # blau -> fast schwarz
                oz=n('ShaderNodeSeparateXYZ',{0:n('ShaderNodeTexCoord',object=CES).outputs['Object']}).outputs[2]; hi=n.mix(n.m('GREATER_THAN',oz,1.62),(.012,.013,.018,1),(.34,.34,.37,1))
                pxyz=n('ShaderNodeSeparateXYZ',{0:n('ShaderNodeTexCoord',object=CES).outputs['Object']}); px_,pz_=pxyz.outputs[0],pxyz.outputs[2]
                mk=n.m('MULTIPLY',n.m('MULTIPLY',n.m('GREATER_THAN',px_,-1.08),n.m('LESS_THAN',px_,-.25)),n.m('MULTIPLY',n.m('GREATER_THAN',pz_,.88),n.m('LESS_THAN',pz_,1.25)))
                src=n.mix(mk,src,(.252,.250,.246,1)); sat=n.m('MULTIPLY',sat,n.m('SUBTRACT',1.,mk))
                t.links.new(n.mix(n.m('POWER',sat,1.5),n.mix(1.,src,(1.35,1.35,1.4,1),'MULTIPLY'),hi),b.inputs['Base Color'])
    if o.name.startswith('Object_30'):
        c=Vector((0,0,0)); bb=[Vector(v) for v in o.bound_box]; c=sum(bb,Vector())/8; o.data.transform(Matrix.Translation(-c)); o.location=c
        o.rotation_mode='XYZ'
    for f in (-10,10): o.rotation_euler=(.4+f/fps*38,0,0); o.keyframe_insert('rotation_euler',frame=100+f)
st=[o for o in ces if o.name.startswith('Object_112')][0]; s2=link(st.copy()); s2.data=st.data.copy(); s2.data.transform(Matrix.Scale(-1,4,(0,1,0))); s2.data.flip_normals(); s2.parent=CES
x,y,z,ya,pi,ba=pose['plane'][shot]; CES.location=(x,y,z); CES.rotation_euler=(ba,-pi,ya)
def ball(par,loc,r,color,st,light=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=loc); o=bpy.context.object; o.parent=par; o.data.materials.append(emis('l',color,st))
    if light:
        l=link(bpy.data.objects.new('pl',bpy.data.lights.new('pl','POINT'))); l.data.energy=light; l.data.color=color; l.data.shadow_soft_size=.08; l.location=Vector(loc)+Vector((0,-.12,-.1)); l.parent=par
ball(CES,(1.05,-5.52,2.13),.035,(1,1,1),700. if shot!='E' else 60.,70 if shot!='E' else 15)
bpy.ops.mesh.primitive_cylinder_add(radius=.014,depth=.5,rotation=(0,math.pi/2,0),location=(.97,-5.52,2.11)); bpy.context.object.parent=CES; bpy.context.object.data.materials.append(emis('ts',(1,1,1),12. if shot!='E' else 2.))
ball(CES,(-3.95,0,2.72),.035,(1,.05,.04),60.,4); ball(CES,(-3.66,0,1.32),.022,(1,1,1),40.)

# ---------- Jet
JET=empty('JET'); js=6.85; off=Matrix.Translation((0,0,-.15))
def jskip(o):
    mn=[s.material.name.split('.')[0] for s in o.material_slots if s.material]
    if any(k in ('material_11','Tyre','White_disk','Rocket_Main','Rocket_Blue','Rocket_Black') for k in mn): return True
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]; 
    return max(b.z for b in bb)<.105 or max(b.x for b in bb)>1.3 or 'material' in mn
jet=load(S+'models/jetA/m.glb',Matrix.Scale(js,4)@R90@off,jskip,JET)
JM=principled('jet',(.007,.007,.010),.36,.2)
for o in jet:
    for s in o.material_slots: s.material=JM
if shot in 'ABF':
    cam=pose['cam'][shot]; px={'A':((688,716),(330,790),1080/1022),'B':((869,741),(483,895),1080/1022),'F':((798,597),(520,678),1.35)}[shot]
    a,b=[np.array(p)*px[2] for p in px[:2]]; mid=(a+b)/2; L=np.linalg.norm(a-b); ang=math.atan2(-(a-b)[1],(a-b)[0])
    dep=cam[6]*17.9*.97/L; yw,pt=cam[3],cam[4]
    fw=Vector((-math.sin(yw)*math.cos(pt),math.cos(yw)*math.cos(pt),math.sin(pt))); rt=Vector((math.cos(yw),math.sin(yw),0)); up=rt.cross(fw)
    P=Vector(cam[:3])+fw*dep+rt*((mid[0]-540)/cam[6]*dep)-up*((mid[1]-960)/cam[6]*dep)
    JET.location=P; JET.rotation_euler=Matrix.Rotation(yw-.05,4,'Z').to_3x3().to_4x4().__matmul__(Matrix.Rotation(-ang,4,'Y')@Matrix.Rotation(-.06,4,'X')).to_euler()
    ab={'A':.25,'B':.5,'F':1.}[shot]
    m,n=newmat('flamme'); g=n('ShaderNodeTexCoord').outputs['Generated']; gx=n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]
    lw=n('ShaderNodeLayerWeight',{0:.5}).outputs[1]; core=n.m('POWER',n.m('SUBTRACT',1.,lw),1.3); al=n.m('MULTIPLY',core,n.m('POWER',n.m('SUBTRACT',1.,gx),.8),clamp=True)
    e=n('ShaderNodeEmission',{0:n.mix(gx,(1,.93,1,1),(.42,.42,1,1)),1:5.}); mx=n('ShaderNodeMixShader',{0:al,1:n('ShaderNodeBsdfTransparent').outputs[0],2:e.outputs[0]}); outm(n,mx.outputs[0])
    for s in (-1,1):
        Ln=8.*ab; bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.27,radius2=.02,depth=Ln,rotation=(0,-math.pi/2,0),location=(-1.20*js-Ln/2+.5,s*.105*js,-.02*js)); o=bpy.context.object; o.parent=JET; o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth=True
else:
    for o in jet: bpy.data.objects.remove(o)

# ---------- Boden
bpy.ops.mesh.primitive_grid_add(x_subdivisions=300,y_subdivisions=300,size=1,location=(0,0,-.079)); g=bpy.context.object; g.data.transform(Matrix.Scale(9000,4))
for f in (-10,10): g.location.x=-(T+f/fps)*V; g.keyframe_insert('location',frame=100+f)
m,n=newmat('boden'); P=n('ShaderNodeTexCoord').outputs['Object']
def img(name,ch,scale,rot=0.,cs='Non-Color'):
    im=bpy.data.images.load(S+f'tex/{name}_{ch}.jpg',check_existing=True); im.colorspace_settings.name=cs
    mp=n('ShaderNodeMapping',{'Vector':P,'Scale':(scale,)*3,'Rotation':(0,0,rot)}); return n('ShaderNodeTexImage',{0:mp.outputs[0]},image=im).outputs[0]
def noise(scale,det=4.,sx=1.,sy=1.,ro=.5):
    mp=n('ShaderNodeMapping',{'Vector':P,'Scale':(sx,sy,1)}); return n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':scale,'Detail':det,'Roughness':ro}).outputs[0]
def ramp(v,a,b): return n('ShaderNodeMapRange',{0:v,1:a,2:b},interpolation_type='SMOOTHSTEP').outputs[0]
bw=lambda c:n('ShaderNodeRGBToBW',{0:c}).outputs[0]
c1=bw(img('mud_cracked_dry_riverbed_002','Diffuse',.33,0,'sRGB')); c2=bw(img('aerial_sand','Diffuse',.075,math.pi/2+.06,'sRGB'))
c=n.mix(ramp(noise(.05),.4,.62),c1,n.m('MULTIPLY',c2,.72))
pat=n.m('MULTIPLY_ADD',ramp(noise(.11,6.,.35,1.),.3,.72),.75,.5)
tr=ramp(noise(.33,2.,.012,1.,.5),.55,.64); pat=n.m('MULTIPLY',pat,n.m('SUBTRACT',1.,n.m('MULTIPLY',tr,.62)))
yy=n.m('ADD',n('ShaderNodeSeparateXYZ',{0:P}).outputs[1],n.m('MULTIPLY',noise(.02,2.),3.5))
for y0,wd,st in ((-3.1,.20,.42),(-4.8,.22,.42),(-9.2,.30,.5),(-11.2,.30,.45),(-17.5,.35,.45),(5.5,.3,.4),(7.4,.3,.4)):
    q=n.m('DIVIDE',n.m('ABSOLUTE',n.m('SUBTRACT',yy,y0+1.75)),wd); pat=n.m('MULTIPLY',pat,n.m('SUBTRACT',1.,n.m('MULTIPLY',n.m('EXPONENT',n.m('MULTIPLY',n.m('POWER',q,2.),-1.)),st)))
base=n.mix(1.,n.mix(1.,c,(1.30,1.0,.90,1),'MULTIPLY'),pat,'MULTIPLY'); base=n.mix(1.,base,(.76,.73,.69,1),'MULTIPLY')
wp=n('ShaderNodeSeparateXYZ',{0:n('ShaderNodeNewGeometry').outputs[0]})
fx=n('ShaderNodeMapRange',{0:n.m('ABSOLUTE',wp.outputs[0]),1:2.5,2:1.5},interpolation_type='SMOOTHSTEP').outputs[0]; fy=n('ShaderNodeMapRange',{0:n.m('ABSOLUTE',wp.outputs[1]),1:2.0,2:.95},interpolation_type='SMOOTHSTEP').outputs[0]
base=n.mix(n.m('MULTIPLY',n.m('MULTIPLY',fx,fy),.92),base,(.002,.002,.002,1))
h=n.m('ADD',bw(img('mud_cracked_dry_riverbed_002','Displacement',.33)),n.m('MULTIPLY',noise(.8,5.),1.2))
bp=n('ShaderNodeBump',{'Strength':.28,'Distance':.04,'Height':h})
b=n('ShaderNodeBsdfPrincipled',{'Base Color':base,'Roughness':.82,'Specular IOR Level':.35,'Normal':bp.outputs[0]})
dist=n('ShaderNodeCameraData').outputs['View Distance']
hz=n.m('SUBTRACT',1.,n.m('EXPONENT',n.m('DIVIDE',dist,-95.))); hz=n.m('MULTIPLY',hz,n.m('LESS_THAN',0.,n('ShaderNodeLightPath').outputs['Is Camera Ray']))
e=n('ShaderNodeEmission',{0:n.mix(ramp(dist,60.,700.),(*lin('63564a'),1),(*lin('8a7664'),1)),1:1.})
outm(n,n('ShaderNodeMixShader',{0:hz,1:b.outputs[0],2:e.outputs[0]}).outputs[0]); g.data.materials.append(m)

# ---------- Berge (3 Ketten)
import random
for li,(D,H,hx,hx2) in enumerate(((5200,178,'9c8267','8d7a68'),(4300,112,'8f7861','8a7766'))):
    rnd=np.random.RandomState(7+li); az=np.linspace(-1.6,1.6,900); pr=np.zeros(900)
    for o in range(1,8):
        fr=2.2*2**o/2; k=int(fr*3.2)+3; pr+=np.interp(az,np.linspace(-1.6,1.6,k),rnd.rand(k))*(.55**o) if o>2 else np.interp(az,np.linspace(-1.6,1.6,k*4),np.convolve(np.interp(np.linspace(0,1,k*4),np.linspace(0,1,k),rnd.rand(k)),np.ones(4)/4,'same'))*(.55**o)
    pr=(pr-pr.min())/(pr.max()-pr.min()); vs=[];fs=[]
    for i,a in enumerate(az): X,Y=D*math.sin(a),D*math.cos(a); vs+=[(X,Y,-5),(X,Y,H*(.42+.58*pr[i]))]
    fs=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(899)]; me=bpy.data.meshes.new('berg'); me.from_pydata(vs,[],fs); o=link(bpy.data.objects.new('berg',me))
    m,n=newmat('berg'); zz=n('ShaderNodeSeparateXYZ',{0:n('ShaderNodeNewGeometry').outputs[0]}).outputs[2]
    fl=n('ShaderNodeTexNoise',{'Vector':n('ShaderNodeNewGeometry').outputs[0],'Scale':.006,'Detail':6.}).outputs[0]
    cc=n.mix(n('ShaderNodeMapRange',{0:zz,1:0.,2:H*.8}).outputs[0],(*lin(hx2),1),(*lin(hx),1)); cc=n.mix(1.,cc,n.m('MULTIPLY_ADD',fl,.16,.92),'MULTIPLY')
    outm(n,n('ShaderNodeEmission',{0:cc}).outputs[0]); me.materials.append(m); o.visible_diffuse=False; o.visible_shadow=False

# ---------- Himmel aus gemessenen Farben
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes.clear(); n=N(W.node_tree)
sk=json.load(open(S+'work/sky.json'))
d=n('ShaderNodeTexCoord').outputs['Generated']; xyz=n('ShaderNodeSeparateXYZ',{0:d}); el=n('ShaderNodeMapRange',{0:xyz.outputs[2],1:0.,2:.8}).outputs[0]
r=n('ShaderNodeValToRGB',{0:el}); cr=r.color_ramp
for i,(ev,c) in enumerate(sk):
    p=max(0,min(1,math.sin(ev)/.8)); q=cr.elements[i] if i<2 else cr.elements.new(p); q.position=p; q.color=(*c,1)
az=n.m('MULTIPLY_ADD',n.m('ADD',xyz.outputs[1],n.m('MULTIPLY',xyz.outputs[0],.25)),.5,.5,clamp=True); az=n.m('POWER',n.m('ADD',az,.0001),.9)
back=n.mix(az,(.050,.062,.088,1),r.outputs[0]); lp=n('ShaderNodeLightPath').outputs['Is Camera Ray']
bg=n('ShaderNodeBackground',{0:n.mix(lp,back,r.outputs[0]),1:1.}); o=n('ShaderNodeOutputWorld',{0:bg.outputs[0]})

# ---------- Staub
def dust(name,x0,x1,y0,y1,z1,dens,fn,step,glow=(.03,4.)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,z1/2-.02)); o=bpy.context.object; o.scale=(x1-x0,y1-y0,z1)
    m,n=newmat(name); gp=n('ShaderNodeNewGeometry').outputs[0]; s=n('ShaderNodeSeparateXYZ',{0:gp}); D=fn(n,gp,*s.outputs)
    v=n('ShaderNodeVolumePrincipled',{'Color':(.93,.82,.70,1),'Density':n.m('MULTIPLY',D,dens),'Anisotropy':.4}); kz=n('ShaderNodeMapRange',{0:s.outputs[2],1:.1,2:glow[1],3:.015,4:glow[0]}).outputs[0]
    em=n('ShaderNodeEmission',{0:(1,.80,.60,1),1:n.m('MULTIPLY',n.m('MULTIPLY',D,dens),kz)}); outm(n,vol=n('ShaderNodeAddShader',{0:v.outputs[0],1:em.outputs[0]}).outputs[0]); o.data.materials.append(m)
    o.visible_shadow=False; return o
def nz(n,gp,sc_,off,det=3.,st=(1,1,1)):
    mp=n('ShaderNodeMapping',{'Vector':gp,'Location':(off+T*9,T*.4,-T*.5),'Scale':st}); return n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':sc_,'Detail':det,'Roughness':.5,'Distortion':.3}).outputs[0]
def trail(n,gp,x,y,z):
    back=n.m('SUBTRACT',-1.55,x)            # Abstand hinter dem Hinterrad
    nn=nz(n,gp,.55,3.,4.,(.55,1,1)); hgt=n.m('MULTIPLY_ADD',n.m('POWER',n.m('MAXIMUM',back,.0),.52),.78,.14); hgt=n.m('MINIMUM',n.m('MULTIPLY',hgt,n.m('MULTIPLY_ADD',nn,1.7,.18)),n.m('MULTIPLY_ADD',nn,2.6,.45))
    vz=n.m('SUBTRACT',1.,n.m('DIVIDE',z,hgt)); vz=n.m('SMOOTH_MIN',n.m('MULTIPLY',n.m('MAXIMUM',vz,0.),1.05),1.,.3)
    wid=n.m('MULTIPLY_ADD',n.m('MAXIMUM',back,0.),.085,1.0); vy=n.m('SUBTRACT',1.,n.m('POWER',n.m('ABSOLUTE',n.m('DIVIDE',y,wid)),2.)); vy=n.m('MAXIMUM',vy,0.)
    st=n.m('MULTIPLY',n.m('MAXIMUM',back,0.),.55,clamp=True); thin=n.m('DIVIDE',1.,n.m('MULTIPLY_ADD',n.m('MAXIMUM',back,0.),.05,1.))
    return n.m('MAXIMUM',0.,n.m('MULTIPLY',n.m('MULTIPLY',n.m('MULTIPLY',vz,vy),n.m('MULTIPLY',st,thin)),n.m('MULTIPLY_ADD',n.m('POWER',nn,2.),4.2,-.15)))
if 'nodust' not in opt:
    dust('spur',-70,-1.5,-7,7,9,.95,trail,.3,(.24,1.9))
    if shot in 'BDF':
        y0,h0,x1={'B':(40,4.2,-7.),'D':(36,6.6,17.),'F':(36,5.6,13.)}[shot]
        def wolke(n,gp,x,y,z):
            nn=nz(n,gp,.16,11.,4.); ed=n.m('MULTIPLY',n.m('SUBTRACT',x1,x),1/22.,clamp=True)
            hg=n.m('MULTIPLY',n.m('MULTIPLY_ADD',nn,1.5,.25),n.m('MULTIPLY',n.m('POWER',n.m('ADD',ed,1e-4),.75),h0)); vz=n.m('MULTIPLY',n.m('SUBTRACT',hg,z),.30,clamp=True)
            vy=n.m('MULTIPLY',n.m('SUBTRACT',7.,n.m('ABSOLUTE',n.m('SUBTRACT',y,y0))),.3,clamp=True); return n.m('MULTIPLY',vz,vy)
        dust('wolke',-60,x1,y0-7,y0+7,h0*1.6,.34,wolke,.6)

# ---------- Kamera + Render
cx,cy,cz,yw,pt,ro,f=pose['cam'][shot]; yw+={'A':.014}.get(shot,0); cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); sc.camera=cam
cam.location=(cx,cy,cz); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(Matrix.Rotation(yw,3,'Z')@Matrix.Rotation(math.pi/2+pt,3,'X')@Matrix.Rotation(ro,3,'Z')).to_quaternion()
cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36; cam.data.lens=f/1080*36; cam.data.clip_end=20000; cam.data.clip_start=.05
for a in bpy.data.actions:
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'
for o in wheels+[x for x in ces if x.name.startswith('Object_30')]: o.cycles.motion_steps=5
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=16; c.volume_bounces=3; c.sample_clamp_indirect=3; c.caustics_reflective=False
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.fps=fps; sc.frame_set(100)
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct
for a in opt:
    if a.startswith('b='): q=[float(v) for v in a[2:].split(',')]; sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=q
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Standard'; sc.render.filepath=out
if 'threads2' in opt: sc.render.threads_mode='FIXED'; sc.render.threads=2
import time; t0=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',shot,round(time.time()-t0,1),'s')
