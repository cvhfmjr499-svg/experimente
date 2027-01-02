import bpy,sys,math,json,os
import numpy as np
from mathutils import Vector,Matrix,Euler
S=os.path.dirname(os.path.abspath(__file__))+'/'
args=sys.argv[1:]; shot='V'; I0,I1=[int(v) for v in args[0].split('-')]; pct=int(args[1]); spp=int(args[2]); out=args[3]; opt=args[4:]
T=5.0
pv=json.load(open(S+'work/pose_v.json')); NF=pv['n']; fps=30; V=28.; FR=(-3,NF+3)
def posat(k,i): return pv[k][i+3]
def sm(i,seed,fr):    # weiches Zittern, aus der Bildnummer berechnet
    r_=np.random.RandomState(seed); t=i/30.; return sum(math.sin(6.2832*f*(.8+.4*r_.rand())*t+6.28*r_.rand())/f**.5 for f in fr)/len(fr)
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

OPT=dict(a.split('=') for a in opt if '=' in a and a[:2]!='b='); SUN=float(OPT.get('sun',.34)); SEL=math.radians(float(OPT.get('sel',4))); SE=float(OPT.get('se',5)); KEXP=float(OPT.get('k',.5)); LIM=float(OPT.get('lim',1.2))
HIM=json.load(open(S+'work/himmel.json')); LG=float(OPT.get('lg',.82)); KEXP=1.
def tab(n,x,pts):   # Farbtabelle ueber sin(Hoehe)
    q=n('ShaderNodeValToRGB',{0:x}); cr=q.color_ramp; cr.interpolation='LINEAR'
    while len(cr.elements)>1: cr.elements.remove(cr.elements[-1])
    for k,(p,c) in enumerate(pts): e=cr.elements[0] if k==0 else cr.elements.new(p); e.position=p; e.color=(*c,1)
    return q.outputs[0]
def env(n,vec,sat=1.):
    z=n.m('POWER',n.m('MAXIMUM',n('ShaderNodeSeparateXYZ',{0:n('ShaderNodeVectorMath',{0:vec},operation='NORMALIZE').outputs[0]}).outputs[2],0.),.5)
    top=HIM[-1][1:]; P=[(h[0]**.5,h[1:]) for h in HIM]; P=[(0.,P[0][1])]+P+[(.85,[c*.82 for c in top]),(1.,[c*.72 for c in top])]
    base=tab(n,z,P); md=tab(n,z,[((math.sin(math.radians(e)))**.5,(v,)*3) for e,v in ((.5,.48),(3,.64),(6,.70),(10,.64),(20,.45),(35,.31),(60,.21))])
    im=bpy.data.images.load(S+'hdri/syferfontein_0d_clear_puresky.hdr',check_existing=True)
    mp=n('ShaderNodeVectorRotate',{'Vector':vec,'Angle':-.61-math.pi/2-SUN},rotation_type='Z_AXIS'); L=n('ShaderNodeRGBToBW',{0:n('ShaderNodeTexEnvironment',{0:mp.outputs[0]},image=im).outputs[0]}).outputs[0]
    q=n.m('DIVIDE',L,n('ShaderNodeRGBToBW',{0:md}).outputs[0]); q=n.m('MINIMUM',n.m('POWER',n.m('MAXIMUM',q,.05),.22),1.7); q=n.m('MULTIPLY',q,float(OPT.get('g',.9)))
    return n('ShaderNodeHueSaturation',{'Saturation':sat,'Color':n('ShaderNodeVectorMath',{0:base,3:q},operation='SCALE').outputs[0]}).outputs[0]
def haze(n,gain):   # Himmelsfarbe knapp ueber dem Horizont in Blickrichtung
    i=n('ShaderNodeNewGeometry').outputs['Incoming']; q=n('ShaderNodeSeparateXYZ',{0:n('ShaderNodeVectorMath',{0:i,1:(-1,-1,-1)},operation='MULTIPLY').outputs[0]})
    return n('ShaderNodeEmission',{0:n.mix(1.,env(n,n('ShaderNodeCombineXYZ',{0:q.outputs[0],1:q.outputs[1],2:.045}).outputs[0],.62),(1.06,.97,1.02,1),'MULTIPLY'),1:KEXP*gain}).outputs[0]
# ---------- Auto
CAR=empty('CAR'); R90=Matrix.Rotation(math.pi/2,4,'Z')
BODY=empty('BODY'); BODY.parent=CAR; car=load(S+'models/carA/m.glb',R90,lambda o:False,CAR)
def paint():
    m,n=newmat('lack')
    im=bpy.data.images.load(S+'work/a.png'); im.colorspace_settings.name='Non-Color'
    p=n('ShaderNodeTexCoord',object=BODY).outputs['Object']; x=n('ShaderNodeSeparateXYZ',{0:p})
    s=.70; u=n.m('MULTIPLY_ADD',x.outputs[0],1/s,.5-.06/s); v=n.m('MULTIPLY_ADD',x.outputs[2],1/s,.5-.535/s)
    tex=n('ShaderNodeTexImage',{0:n('ShaderNodeCombineXYZ',{0:u,1:v}).outputs[0]},image=im,extension='CLIP')
    f=n.m('MULTIPLY',tex.outputs[0],n.m('LESS_THAN',x.outputs[1],-.6))
    nn=n('ShaderNodeTexNoise',{'Vector':p,'Scale':3.2,'Detail':8.,'Roughness':.62}).outputs[0]; n2=n('ShaderNodeTexNoise',{'Vector':p,'Scale':45.,'Detail':5.,'Roughness':.7}).outputs[0]
    low=n('ShaderNodeMapRange',{0:x.outputs[2],1:.80,2:.12},interpolation_type='SMOOTHSTEP').outputs[0]; rear=n('ShaderNodeMapRange',{0:x.outputs[0],1:-.6,2:-2.2},interpolation_type='SMOOTHSTEP').outputs[0]
    dirt=n.m('MULTIPLY',n.m('ADD',n.m('ADD',n.m('MULTIPLY',low,.62),n.m('MULTIPLY',rear,.30)),.03),n.m('MULTIPLY_ADD',nn,1.5,-.2),clamp=True); dirt=n.m('MULTIPLY',dirt,n.m('MULTIPLY_ADD',n2,.9,.45),clamp=True)
    f=n.m('MULTIPLY',f,n.m('GREATER_THAN',n.m('ADD',n2,n.m('MULTIPLY',nn,.35)),.47))
    col_=n.mix(dirt,n.mix(f,(.020,.023,.029,1),(.72,.018,.016,1)),(.30,.235,.175,1))
    fl=n('ShaderNodeTexNoise',{'Vector':p,'Scale':1.1,'Detail':2.}).outputs[0]; bp=n('ShaderNodeBump',{'Strength':.05,'Distance':.02,'Height':fl})
    b=n('ShaderNodeBsdfPrincipled',{'Base Color':col_,'Metallic':n.m('MULTIPLY',.55,n.m('SUBTRACT',1.,n.m('MAXIMUM',f,dirt))),'Roughness':n.m('MULTIPLY_ADD',dirt,.5,.26),
      'Coat Weight':n.m('SUBTRACT',1.,n.m('MULTIPLY',dirt,1.2),clamp=True),'Coat Roughness':n.m('MULTIPLY_ADD',nn,.10,.02),'Coat Normal':bp.outputs[0],'Emission Color':(.8,.015,.012,1),'Emission Strength':n.m('MULTIPLY',f,.05)})
    outm(n,b.outputs[0]); return m
def glass(name,tint,alpha):
    m,n=newmat(name); t=n('ShaderNodeBsdfTransparent',{0:(*tint,1)}); g=n('ShaderNodeBsdfGlossy',{'Color':(.9,.9,.9,1),'Roughness':.03})
    fr=n('ShaderNodeFresnel',{0:1.5}); mx=n('ShaderNodeMixShader',{0:n.m('MULTIPLY',n.m('MINIMUM',fr.outputs[0],.6),.45),1:t.outputs[0],2:g.outputs[0]}); outm(n,mx.outputs[0]); return m
PAINT=paint(); GL=glass('scheibe',(.80,.82,.84),0); GLL=glass('lampenglas',(.8,.8,.8),0)
BLK=principled('schwarz',(.008,.008,.009),.42); RUB=principled('rad',(.011,.011,.012),.45,.2)
RED=emis('ruecklicht',(1,.07,.05),3.2); RED2=emis('bremslicht',(1,.02,.012),.12); HEAD=emis('scheinwerfer',(1,.8,.25),9.)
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
        elif k.startswith('wheels_chrome'): s.material=s.material; wh=[v.co for v in o.data.vertices]; (o not in wheels and max(a.x for a in wh)-min(a.x for a in wh)<.8 and max(a.y for a in wh)-min(a.y for a in wh)<.6) and wheels.append(o)
TYR=principled('reifen',(.010,.010,.0105),.7)
for o in car:
    if o.data.materials and o.data.materials[0].name.startswith('Scene_-_Root'): o['reifen']=1; wheels.append(o)
for o in wheels:
    q=np.array([v.co for v in o.data.vertices]); c=(q.min(0)+q.max(0))/2; c=Vector((float(c[0]),float(c[1]),.305))
    o.data.transform(Matrix.Translation(-c)); o.location=c; side=-1 if c.y<0 else 1
    if 'reifen' not in o: bpy.ops.mesh.primitive_torus_add(major_radius=.268,minor_radius=.0032,major_segments=96,minor_segments=8,rotation=(math.pi/2,0,0),location=(c.x,side*.94,.305))
    if 'reifen' not in o: bpy.context.object.data.materials.append(RING); bpy.context.object.parent=CAR; print('RAD',[round(v,2) for v in c])
    o.rotation_mode='XYZ'
    for f in FR: o.rotation_euler=(0,(T+f/fps)*V/.384,0); o.keyframe_insert('rotation_euler',frame=100+f)
for o in car:
    if o not in wheels: o.parent=BODY
for i in range(-3,NF+4):   # Federung
    BODY.location=(0,0,.0055*sm(i,1,(1.7,4.3,7.))); BODY.rotation_euler=(.0022*sm(i,2,(1.3,3.7,6.)),.0024*sm(i,3,(1.5,4.1,6.6)),0); BODY.keyframe_insert('location',frame=100+i); BODY.keyframe_insert('rotation_euler',frame=100+i)
# Fahrer
for loc,sca in (((-.17,.36,.98),(.13,.12,.14)),((-.22,.36,.66),(.14,.23,.25))):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc); o=bpy.context.object; o.scale=sca; o.data.materials.append(BLK); o.parent=BODY
    for p in o.data.polygons: p.use_smooth=True
for y in (-.66,.66):
    l=link(bpy.data.objects.new('sw',bpy.data.lights.new('sw','SPOT'))); l.parent=BODY; l.location=(2.3,y*1.0,.52); d=l.data
    d.energy=1000; d.color=(1,.80,.28); d.spot_size=math.radians(66); d.spot_blend=1.; d.shadow_soft_size=.03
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
    if o.name.split('.')[0] in ('Object_30','Object_39','Object_40'):
        c=Vector((3.7,-.003,1.235)); o.data.transform(Matrix.Translation(-c)); o.location=c; o.rotation_mode='XYZ'; o['prop']=1
        for f in FR: o.rotation_euler=(.4+f/fps*218,0,0); o.keyframe_insert('rotation_euler',frame=100+f)
st=[o for o in ces if o.name.startswith('Object_112')][0]; s2=link(st.copy()); s2.data=st.data.copy(); s2.data.transform(Matrix.Scale(-1,4,(0,1,0))); s2.data.flip_normals(); s2.parent=CES
for i in range(-3,NF+4):
    x,y,z,ya,pi,ba=posat('plane',i); CES.location=(x,y+.03*sm(i,7,(.5,1.1)),z+.05*sm(i,8,(.4,.9))); CES.rotation_euler=(ba+.012*sm(i,4,(.5,1.2)),-pi+.005*sm(i,5,(.6,1.3)),ya); CES.keyframe_insert('location',frame=100+i); CES.keyframe_insert('rotation_euler',frame=100+i)
def blink(i): u=(i/30.-.38)%1.2; return 0. if u<.34 else 1.
def key_em(m,st):
    k=[x for x in m.node_tree.nodes if x.type=='EMISSION'][0].inputs[1]
    for i in range(-3,NF+4): k.default_value=st*max(blink(i),.01); k.keyframe_insert('default_value',frame=100+i)
def ball(par,loc,r,color,st,light=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=loc); o=bpy.context.object; o.parent=par; o.data.materials.append(emis('l',color,st))
    if light:
        l=link(bpy.data.objects.new('pl',bpy.data.lights.new('pl','POINT'))); l.data.energy=light; l.data.color=color; l.data.shadow_soft_size=.08; l.location=Vector(loc)+Vector((0,-.12,-.1)); l.parent=par
        if light>10:
            for i in range(-3,NF+4): l.data.energy=light*blink(i); l.data.keyframe_insert('energy',frame=100+i)
    return o
key_em(ball(CES,(1.05,-5.52,2.13),.035,(1,1,1),700.,70).data.materials[0],700.); ball(CES,(1.17,-5.56,2.12),.02,(.1,1,.45),45.)
bpy.ops.mesh.primitive_cylinder_add(radius=.014,depth=.5,rotation=(0,math.pi/2,0),location=(.97,-5.52,2.11)); bpy.context.object.parent=CES; TS=emis('ts',(1,1,1),12.); key_em(TS,12.); bpy.context.object.data.materials.append(TS)
ball(CES,(-3.95,0,2.72),.035,(1,.05,.04),22.,.3); ball(CES,(-3.66,0,1.32),.022,(1,1,1),40.)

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
    for s_ in o.material_slots:
        m=s_.material
        if m and 'dk' not in m and m.node_tree:
            m['dk']=1; b=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED']
            if b:
                q=b[0].inputs['Base Color']; n=N(m.node_tree); v=q.links[0].from_socket if q.links else tuple(q.default_value); m.node_tree.links.new(n.mix(1.,v,(.22,.22,.25,1),'MULTIPLY'),q)
if 1:
    for i in range(-3,NF+4):
        x,y,z,yw,a,ro=posat('jet',i); JET.location=(x,y,z); JET.rotation_mode='QUATERNION'; JET.rotation_quaternion=(Matrix.Rotation(yw,4,'Z')@Matrix.Rotation(a,4,'Y')@Matrix.Rotation(ro,4,'X')).to_quaternion(); JET.keyframe_insert('location',frame=100+i); JET.keyframe_insert('rotation_quaternion',frame=100+i)
    ab=.42
    m,n=newmat('flamme'); g=n('ShaderNodeTexCoord').outputs['Generated']; gx=n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]
    lw=n('ShaderNodeLayerWeight',{0:.5}).outputs[1]; core=n.m('POWER',n.m('SUBTRACT',1.,lw),1.3); al=n.m('MULTIPLY',core,n.m('POWER',n.m('SUBTRACT',1.,gx),.8),clamp=True)
    e=n('ShaderNodeEmission',{0:n.mix(gx,(1,.93,1,1),(.42,.42,1,1)),1:5.}); mx=n('ShaderNodeMixShader',{0:al,1:n('ShaderNodeBsdfTransparent').outputs[0],2:e.outputs[0]}); outm(n,mx.outputs[0])
    for s in (-1,1):
        Ln=8.*ab; bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.27,radius2=.02,depth=Ln,rotation=(0,-math.pi/2,0),location=(-1.20*js-Ln/2+.5,s*.105*js,-.02*js)); o=bpy.context.object; o.parent=JET; o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth=True

# ---------- Boden
from PIL import Image
def hmap(nm): a=np.asarray(Image.open(S+f'tex/{nm}_Displacement.jpg').convert('L').resize((1024,1024)),np.float32)/255; return a-a.mean()
def samp(a,x,y,size,rot=0.):
    c_,s_=math.cos(rot),math.sin(rot); u=(x*c_+y*s_)/size*1024; v=(-x*s_+y*c_)/size*1024; i0=np.floor(u).astype(int); j0=np.floor(v).astype(int); fu,fv=u-i0,v-j0
    g=lambda i,j:a[(-j)%1024,i%1024]; return (g(i0,j0)*(1-fu)+g(i0+1,j0)*fu)*(1-fv)+(g(i0,j0+1)*(1-fu)+g(i0+1,j0+1)*fu)*fv
rs=np.random.RandomState(11); XO=T*V
def welle(x,y,lam,k):
    z=0
    for _ in range(k): a=rs.rand()*6.283; w=6.283/(lam*(.6+rs.rand())); z=z+np.sin(x*w*math.cos(a)+y*w*math.sin(a)+rs.rand()*6.28)
    return z/k**.5
DX=.029; xs=(np.arange(int(math.floor((XO-21+(I0-1)/fps*V)/DX)),int(math.ceil((XO+15+(I1+1)/fps*V)/DX)))*DX-XO); ys=np.arange(-12.4,12,DX)
X,Y=np.meshgrid(xs,ys); GX=X+XO
z=.024*samp(hmap('mud_cracked_dry_03'),GX,Y,1.5)+.030*samp(hmap('dry_ground_01'),GX,Y,2.3,.7)+.005*welle(GX,Y,5.,9)+.003*welle(GX,Y,1.6,10)
TR=np.zeros_like(z)
for y0,sl,w in ((-2.9,.004,.16),(-4.5,.004,.16),(-10.5,.02,.17),(-12.1,.02,.17),(3.6,.01,.16),(5.2,.01,.16),(-19.5,.03,.16),(-21.,.03,.16)):
    q=(Y-(y0+sl*X+.25*np.sin(GX*.09+y0)))/w; d_=np.exp(-q**4); TR=np.maximum(TR,d_); z+=-.011*d_+.005*np.exp(-((np.abs(q)-1.45)/.35)**2)*(1+.5*np.sin(GX*9+y0)); z+=.006*d_*np.sign(np.sin(GX*52+np.abs(q)*3))
ed=np.minimum.reduce([X-xs[0],xs[-1]-X,ys[-1]-Y,np.full_like(X,9.)]); ed=np.clip(ed/2.5,0,1); ed=ed*ed*(3-2*ed); z=z*ed
for wy in (-.77,.77): k_=.75*np.exp(-((Y-wy)/.30)**4); z=z*(1-k_)+.002*k_
z+=-.079; nx,ny=len(xs),len(ys)
me=bpy.data.meshes.new('relief'); me.vertices.add(nx*ny); me.vertices.foreach_set('co',np.stack([GX,Y,z],-1).astype(np.float32).ravel())
I=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None]).ravel(); F_=np.stack([I,I+1,I+nx+1,I+nx],-1).astype(np.int32)
me.loops.add(F_.size); me.loops.foreach_set('vertex_index',F_.ravel()); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start',np.arange(0,F_.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F_),bool))
at=me.attributes.new('spur','FLOAT','POINT'); at.data.foreach_set('value',TR.astype(np.float32).ravel()); print('RELIEF',nx*ny)
g=link(bpy.data.objects.new('relief',me))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=300,y_subdivisions=300,size=1,location=(0,0,-.115)); g2=bpy.context.object; g2.data.transform(Matrix.Scale(60000,4))
for o in (g,g2):
    for f in FR: o.location.x=-(T+f/fps)*V; o.keyframe_insert('location',frame=100+f)
m,n=newmat('boden'); P=n('ShaderNodeTexCoord').outputs['Object']
def img(name,ch,size,rot=0.,cs='Non-Color'):
    im=bpy.data.images.load(S+f'tex/{name}_{ch}.jpg',check_existing=True); im.colorspace_settings.name=cs
    mp=n('ShaderNodeMapping',{'Vector':P,'Scale':(1/size,)*3,'Rotation':(0,0,-rot)}); return n('ShaderNodeTexImage',{0:mp.outputs[0]},image=im).outputs[0]
def noise(scale,det=4.,sx=1.,sy=1.,ro=.5):
    mp=n('ShaderNodeMapping',{'Vector':P,'Scale':(sx,sy,1)}); return n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':scale,'Detail':det,'Roughness':ro}).outputs[0]
def ramp(v,a,b): return n('ShaderNodeMapRange',{0:v,1:a,2:b},interpolation_type='SMOOTHSTEP').outputs[0]
bw=lambda c:n('ShaderNodeRGBToBW',{0:c}).outputs[0]
dist=n('ShaderNodeCameraData').outputs['View Distance']
c1=img('mud_cracked_dry_03','Diffuse',1.5,0,'sRGB'); c2=img('dry_ground_01','Diffuse',2.3,.7,'sRGB')
c=n.mix(ramp(noise(.35,6.,1.,1.,.6),.42,.60),c1,n.mix(1.,c2,(1.15,1.1,1.1,1),'MULTIPLY'))
c=n.mix(ramp(dist,25.,90.),c,(.30,.245,.19,1)); c=n('ShaderNodeHueSaturation',{'Saturation':.72,'Color':c}).outputs[0]
pat=n.m('MULTIPLY_ADD',ramp(noise(.16,7.,.4,1.,.6),.32,.70),.55,.66); far=n.m('MULTIPLY_ADD',ramp(noise(.012,8.,.25,1.,.62),.38,.64),.55,.68); pat=n.m('MULTIPLY',pat,far)
sp=n('ShaderNodeAttribute',attribute_name='spur').outputs['Fac']; pat=n.m('MULTIPLY',pat,n.m('SUBTRACT',1.,n.m('MULTIPLY',sp,.34)))
ft=ramp(noise(.10,3.,.01,1.,.55),.57,.63); pat=n.m('MULTIPLY',pat,n.m('SUBTRACT',1.,n.m('MULTIPLY',n.m('MULTIPLY',ft,ramp(dist,14.,30.)),.35)))
base=n.mix(1.,n.mix(1.,c,pat,'MULTIPLY'),[float(OPT.get('bo',.66))*v for v in (1.12,.98,.93)]+[1],'MULTIPLY')
h=n.m('ADD',n.m('MULTIPLY',bw(img('mud_cracked_dry_03','Displacement',1.5)),.6),n.m('ADD',bw(img('dry_ground_01','Displacement',2.3,.7)),n.m('MULTIPLY',noise(1.3,8.),1.0)))
bp=n('ShaderNodeBump',{'Strength':.75,'Distance':.035,'Height':h})
b=n('ShaderNodeBsdfPrincipled',{'Base Color':base,'Roughness':.9,'Specular IOR Level':.18,'Normal':bp.outputs[0]})
hz=n.m('MULTIPLY',n.m('SUBTRACT',1.,n.m('EXPONENT',n.m('DIVIDE',dist,-1300.))),.97); hz=n.m('MULTIPLY',hz,n('ShaderNodeLightPath').outputs['Is Camera Ray'])
outm(n,n('ShaderNodeMixShader',{0:hz,1:b.outputs[0],2:haze(n,.42)}).outputs[0]); g.data.materials.append(m); g2.data.materials.append(m)
# Steinchen hinter den Raedern
rk=np.random.RandomState(5); NG=2600; LT=.5; gph=rk.rand(NG)*LT; gv=np.stack([-rk.uniform(2,13,NG),rk.normal(0,.9,NG),rk.uniform(.3,4.8,NG)*rk.rand(NG)],-1); gp0=np.stack([np.full(NG,-1.5),rk.choice([-.77,.77],NG)+rk.normal(0,.13,NG),np.full(NG,-.07)],-1)
gq=.0018+.010*rk.rand(NG)**5; gs=rk.normal(0,1,(NG,4,3))*gq[:,None,None]; ms=bpy.data.meshes.new('grit'); k_=np.arange(NG)[:,None]*4
ms.from_pydata(np.zeros((NG*4,3)).tolist(),[],np.concatenate([k_+np.array(a) for a in ((0,1,2),(0,2,3),(0,1,3),(1,2,3))]).tolist()); gr=link(bpy.data.objects.new('grit',ms)); ms.materials.append(principled('grit',(.20,.16,.125),.9)); va=ms.attributes.new('velocity','FLOAT_VECTOR','POINT')
def steine(i):
    t_=(i/fps+gph)%LT; p=gp0+gv*t_[:,None]; p[:,2]-=4.9*t_*t_; vel=gv.copy(); vel[:,2]-=9.8*t_; weg=p[:,2]<-.07; p[weg,2]=-5
    ms.vertices.foreach_set('co',(p[:,None]+gs).astype(np.float32).ravel()); va=ms.attributes['velocity']; va.data.foreach_set('vector',np.repeat(vel,4,0).astype(np.float32).ravel()); ms.update()

# ---------- Berge aus Hoehendaten (Black Rock Desert, Blick nach Westsuedwest)
dz=np.load(S+'work/dem.npz'); DH=dz['H']; mpp=float(dz['mpp']); cx_,cy_,h0=float(dz['cx']),float(dz['cy']),float(dz['h0']); B0=math.radians(235)
yy_=[c[3] for c in pv['cam']]; az=np.linspace(-max(yy_)-.36,-min(yy_)+.36,2000); rr=np.geomspace(3500,46000,620); A_,R_=np.meshgrid(az,rr); be=B0+A_
fx_=cx_+R_*np.sin(be)/mpp; fy_=cy_-R_*np.cos(be)/mpp; i0=np.clip(np.floor(fx_).astype(int),0,DH.shape[1]-2); j0=np.clip(np.floor(fy_).astype(int),0,DH.shape[0]-2); u=np.clip(fx_-i0,0,1); v=np.clip(fy_-j0,0,1); u=u*u*(3-2*u); v=v*v*(3-2*v)
hh=(DH[j0,i0]*(1-u)+DH[j0,i0+1]*u)*(1-v)+(DH[j0+1,i0]*(1-u)+DH[j0+1,i0+1]*u)*v-h0-R_**2/(2*7.4e6); hh=np.where(hh<6,-60,hh*.58)
me=bpy.data.meshes.new('berge'); nx,ny=len(az),len(rr); me.vertices.add(nx*ny); me.vertices.foreach_set('co',np.stack([R_*np.sin(A_),R_*np.cos(A_),hh],-1).astype(np.float32).ravel())
I=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None]).ravel(); F_=np.stack([I,I+1,I+nx+1,I+nx],-1).astype(np.int32)
me.loops.add(F_.size); me.loops.foreach_set('vertex_index',F_.ravel()); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start',np.arange(0,F_.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F_),bool))
o=link(bpy.data.objects.new('berge',me)); m,n=newmat('berge'); d_=n('ShaderNodeCameraData').outputs['View Distance']
gm=n('ShaderNodeNewGeometry').outputs[0]; zz=n('ShaderNodeSeparateXYZ',{0:gm}).outputs[2]
t_=n.m('EXPONENT',n.m('MULTIPLY',n.m('DIVIDE',d_,-21000.),n.m('MULTIPLY_ADD',n.m('EXPONENT',n.m('DIVIDE',zz,-260.)),1.3,.55)))
al=n('ShaderNodeTexNoise',{'Vector':gm,'Scale':.002,'Detail':8.,'Roughness':.65}).outputs[0]
b=n('ShaderNodeBsdfDiffuse',{0:n.mix(al,(.07,.055,.045,1),(.22,.17,.13,1))}); outm(n,n('ShaderNodeMixShader',{0:t_,1:haze(n,.50),2:b.outputs[0]}).outputs[0]); me.materials.append(m)

# ---------- Himmel aus gemessenen Farben
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes.clear(); n=N(W.node_tree)
d=n('ShaderNodeTexCoord').outputs['Generated']; bg=n('ShaderNodeBackground',{0:env(n,d),1:n.m('MULTIPLY_ADD',n('ShaderNodeLightPath').outputs['Is Camera Ray'],1.-LG,LG)}); n('ShaderNodeOutputWorld',{0:bg.outputs[0]}); W.cycles.sampling_method='MANUAL'; W.cycles.sample_map_resolution=1024

# ---------- Staub
def dust(name,x0,x1,y0,y1,z1,dens,fn,step,glow=(.03,4.)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,z1/2-.02)); o=bpy.context.object; o.scale=(x1-x0,y1-y0,z1)
    m,n=newmat(name); gp=n('ShaderNodeNewGeometry').outputs[0]; s=n('ShaderNodeSeparateXYZ',{0:gp}); D=fn(n,gp,*s.outputs)
    v=n('ShaderNodeVolumePrincipled',{'Color':(.90,.80,.68,1),'Density':n.m('MULTIPLY',D,dens),'Anisotropy':.55}); outm(n,vol=v.outputs[0]); o.data.materials.append(m)
    o.visible_shadow=False; return o
def nz(n,gp,sc_,off,det=3.,st=(1,1,1)):
    mp=n('ShaderNodeMapping',{'Vector':gp,'Location':(off,0,0),'Scale':st}); [(setattr(mp.inputs['Location'],'default_value',(off+(T+f/fps)*V*.93*st[0],(T+f/fps)*.35,-(T+f/fps)*.45)),mp.inputs['Location'].keyframe_insert('default_value',frame=100+f)) for f in FR]; return n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':sc_,'Detail':det,'Roughness':.58,'Distortion':1.1}).outputs[0]
def trail(n,gp,x,y,z):
    back=n.m('SUBTRACT',-1.55,x)            # Abstand hinter dem Hinterrad
    n1=nz(n,gp,.55,3.,3.,(.55,1,1)); n2=nz(n,gp,2.3,17.,5.,(.26,1,1)); nn=n.m('MULTIPLY_ADD',n2,.55,n.m('MULTIPLY',n1,.5)); hgt=n.m('MULTIPLY_ADD',n.m('POWER',n.m('MAXIMUM',back,.0),.52),.78,.14); hgt=n.m('MINIMUM',n.m('MULTIPLY',hgt,n.m('MULTIPLY_ADD',nn,1.7,.18)),n.m('MULTIPLY_ADD',nn,2.6,.45))
    vz=n.m('SUBTRACT',1.,n.m('DIVIDE',z,hgt)); vz=n.m('SMOOTH_MIN',n.m('MULTIPLY',n.m('MAXIMUM',vz,0.),1.05),1.,.3)
    wid=n.m('MULTIPLY_ADD',n.m('MAXIMUM',back,0.),.085,1.0); vy=n.m('SUBTRACT',1.,n.m('POWER',n.m('ABSOLUTE',n.m('DIVIDE',y,wid)),2.)); vy=n.m('MAXIMUM',vy,0.)
    st=n.m('MULTIPLY',n.m('MAXIMUM',back,0.),.55,clamp=True); thin=n.m('DIVIDE',1.,n.m('MULTIPLY_ADD',n.m('MAXIMUM',back,0.),.05,1.))
    return n.m('MAXIMUM',0.,n.m('MULTIPLY',n.m('MULTIPLY',n.m('MULTIPLY',vz,vy),n.m('MULTIPLY',st,thin)),n.m('MULTIPLY_ADD',n.m('POWER',nn,2.),4.2,-.15)))
if 'nodust' not in opt:
    dust('spur',-70,-1.5,-7,7,9,float(OPT.get('dd',1.3)),trail,.3)
    if 0:
        y0,h0,x1={'B':(40,4.2,-7.),'D':(36,8.,18.),'F':(36,5.6,13.)}[shot]
        def wolke(n,gp,x,y,z):
            nn=nz(n,gp,.22,11.,6.); ed=n.m('MULTIPLY',n.m('SUBTRACT',x1,x),1/22.,clamp=True)
            hg=n.m('MULTIPLY',n.m('MULTIPLY_ADD',nn,1.5,.25),n.m('MULTIPLY',n.m('POWER',n.m('ADD',ed,1e-4),.75),h0)); vz=n.m('MULTIPLY',n.m('SUBTRACT',hg,z),.30,clamp=True)
            vy=n.m('MULTIPLY',n.m('SUBTRACT',7.,n.m('ABSOLUTE',n.m('SUBTRACT',y,y0))),.3,clamp=True); return n.m('MULTIPLY',vz,vy)
        dust('wolke',-60,x1,y0-7,y0+7,h0*1.6,.34,wolke,.6)

# ---------- Kamera + Render
cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); sc.camera=cam; f=2000.; cam.rotation_mode='QUATERNION'
for i in range(-3,NF+4):
    cx,cy,cz,yw,pt,ro=posat('cam',i); yw+=.0011*sm(i,11,(.6,1.7,3.1)); pt+=.0012*sm(i,12,(.7,1.9,3.7)); ro+=.0016*sm(i,13,(.5,1.3)); cam.location=(cx,cy,cz+.008*sm(i,14,(.8,2.1))); cam.rotation_quaternion=(Matrix.Rotation(yw,3,'Z')@Matrix.Rotation(math.pi/2+pt,3,'X')@Matrix.Rotation(ro,3,'Z')).to_quaternion()
    cam.data.dof.focus_distance=math.hypot(cx,cy+.9); cam.keyframe_insert('location',frame=100+i); cam.keyframe_insert('rotation_quaternion',frame=100+i); cam.data.dof.keyframe_insert('focus_distance',frame=100+i)
cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36; cam.data.lens=f/1080*36; cam.data.clip_end=90000; cam.data.clip_start=.05; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=3.2; cam.data.dof.aperture_blades=9
for a in bpy.data.actions:
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'
for o in wheels+[x for x in ces if 'prop' in x]: o.cycles.motion_steps=5
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=16; c.volume_bounces=3; c.sample_clamp_indirect=3; c.caustics_reflective=False
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.45; sc.render.fps=fps; sc.frame_set(100)
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct
for a in opt:
    if a.startswith('b='): q=[float(v) for v in a[2:].split(',')]; sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=q
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Standard'; sc.render.filepath=out
if 'threads2' in opt: sc.render.threads_mode='FIXED'; sc.render.threads=2

if 'vb' in OPT: c.volume_biased=True; c.volume_step_rate=float(OPT['vb']); c.volume_max_steps=64
if 'vbo' in OPT: c.volume_bounces=int(OPT['vbo'])
import time; sc.render.use_persistent_data=True; os.makedirs(out,exist_ok=True); L_=[int(a[2:]) for a in opt if a.startswith('f=')] or range(I0,I1)
for i in L_:
    p=f'{out}/{i:04d}.exr'
    if os.path.exists(p): continue
    t0=time.time(); steine(i); sc.frame_set(100+i); c.seed=i; sc.render.filepath=p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.rename(p+'.tmp.exr',p); print('FRAME',i,round(time.time()-t0,1),'s',flush=True)
