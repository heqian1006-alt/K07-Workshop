"""K-07 — Downpour. Street set in metres. Shared final meshes/materials, new action data."""
import bpy, random, math, bmesh
from math import sin,cos,pi,radians,exp,atan2,sqrt
from mathutils import Vector as V,Quaternion as Q,Matrix as M
b=bpy.data;s=b.scenes['K07 • BREAKWATER']
def obj(k):return s.objects['BW|'+k]
def key(o,f,*ks):
    for k in ks:o.keyframe_insert(data_path=k,frame=f)
def E(t,a,c):
    v=min(1,max(0,(t-a)/(c-a)));return v*v*(3-2*v)
def X(a):return Q((1,0,0),radians(a))
def Y(a):return Q((0,1,0),radians(a))
def Z(a):return Q((0,0,1),radians(a))
def reset(o):
    o.animation_data_clear()
def fresh(name):
    g=b.collections.get(name)
    if not g:
        g=b.collections.new(name);s.collection.children.link(g)
    for o in list(g.objects):
        d=o.data;b.objects.remove(o,do_unlink=True)
        if d and d.users==0:b.batch_remove(ids=[d])
    return g
city=fresh('BW / 05   Victoria Avenue')
stage=b.collections['BW / 03   Rain and light']
for c in [stage,b.collections['BW / 02   Dock']]:
    for o in list(c.objects):
        if o.name.startswith('BW|Squall'):b.objects.remove(o,do_unlink=True);continue
        s.collection.children.get(c.name).objects.unlink(o)
# Material library for the environment only
mt={}
def mat(tag,c,met=.35,rough=.32,emit=0):
    m=b.materials.get('VD / '+tag) or b.materials.new('VD / '+tag)
    mt[tag]=m;m.use_nodes=True;g=m.node_tree;g.nodes.clear()
    p=g.nodes.new('ShaderNodeBsdfPrincipled');out=g.nodes.new('ShaderNodeOutputMaterial');out.location=(450,0)
    g.links.new(p.outputs[0],out.inputs[0])
    for k,v in [('Base Color',(*c,1)),('Roughness',rough),('Metallic',met),('Coat Weight',.65),('Coat Roughness',.146)]:
        p.inputs[k].default_value=v
    m.diffuse_color=(*c,1)
    if emit:
        p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit*(.11 if tag in ('office','steelblue','pane') else .76);m.cycles.emission_sampling='NONE'
    return g,p
for name,col,w in [('moon',(.45,.81,1),23),('arc',(.045,.23,1),5.5),('red',(1,.016,.004),6.7),('rose',(1,.015,.19),6),('amber',(1,.365,.065),10),('pearl',(1,.83,.48),48),('ice',(.01,1,.74),6),('pane',(.49,.62,.85),.56),('office',(1,.67,.36),1.86),('steelblue',(.09,.20,.46),1.21),('hot',(1,.174,.007),52),('ember',(1,.063,.002),10),('strobe',(.45,.71,1),104)]:
    mat(name,col,.28,.25,w)
for name,c,v,r in [('glass',(.011,.022,.039),.62,.225),('granite',(.049,.044,.049),.33,.58),('steel',(.048,.051,.061),.83,.34),('trim',(.19,.21,.25),.8,.24),('night',(.006,.006,.009),.22,.38),('signal',(.42,.026,.003),.42,.25),('paint',(.35,.32,.25),.2,.44),('leaf',(.008,.033,.012),.18,.37),('tread',(.011,.009,.01),.08,.57),('gold',(.29,.148,.013),.48,.46)]:
    mat(name,c,v,r)
g,p=mat('macadam',(.013,.015,.021),.22,.27)
pos=g.nodes.new('ShaderNodeNewGeometry');pos.location=(-1030,0)
def tex(freq,z):
    n=g.nodes.new('ShaderNodeTexNoise');n.location=(-756,z);n.inputs['Scale'].default_value=freq;n.inputs['Detail'].default_value=4
    g.links.new(pos.outputs['Position'],n.inputs[0]);return n.outputs[0]
wet=tex(.39,50);fine=tex(19,-410)
c=g.nodes.new('ShaderNodeMapRange');c.location=(-500,85)
for i,v in enumerate([.423,.591,.075,.44]):c.inputs[1+i].default_value=v
g.links.new(wet,c.inputs[0]);g.links.new(c.outputs[0],p.inputs['Roughness']);g.links.new(c.outputs[0],p.inputs['Coat Roughness'])
d=g.nodes.new('ShaderNodeBump');d.location=(-215,-210);d.inputs['Strength'].default_value=.38;d.inputs['Distance'].default_value=.046
g.links.new(fine,d.inputs['Height']);g.links.new(d.outputs[0],p.inputs['Normal']);g.links.new(d.outputs[0],p.inputs['Coat Normal'])
# Batch static hard surfaces to avoid thousands of object evaluations
rng=random.Random(542);R=rng.uniform;pick=rng.choice
class Batch:
 def __init__(self):
    self.v=[];self.f=[];self.m=[];self.lib=[]
 def add(self,vs,faces,m):
    start=len(self.v);self.v.extend(vs)
    if m not in self.lib:self.lib.append(m)
    self.f.extend([tuple(start+i for i in face) for face in faces]);self.m.extend([self.lib.index(m)]*len(faces))
 def box(self,at,dim,m,q=None):
    x,y,z=at;w,l,h=dim;w*=.5;l*=.5;h*=.5
    vs=[(-w,-l,-h),(w,-l,-h),(w,l,-h),(-w,l,-h),(-w,-l,h),(w,-l,h),(w,l,h),(-w,l,h)]
    self.add([V(at)+q@V(v) for v in vs] if q else [(x+a,y+c,z+d) for a,c,d in vs],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def bar(self,a,c,r,m):
    v=V(c)-V(a);self.box((V(a)+V(c))*.5,(r,r,v.length),m,v.to_track_quat('Z','Y'))
 def cyl(self,a,c,r,m,n=9):
    v=V(c)-V(a);q=v.to_track_quat('Z','Y')
    self.add([V(x)+q@V((r*cos(i*2*pi/n),r*sin(i*2*pi/n),0)) for x in (a,c) for i in range(n)], [tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)],m)
 def finish(self,name,bev=0):
    me=b.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
    for t in self.lib:me.materials.append(mt[t])
    me.polygons.foreach_set('material_index',self.m)
    o=b.objects.new('VD / '+name,me);city.objects.link(o)
    if bev:
        mod=o.modifiers.new('Eased edges','BEVEL');mod.width=bev;mod.segments=2
    return o
B=Batch()
box=B.box
box((0,-12,-.48),(165,470,.96),'macadam')
for x in [-21,-14,-7,-.14,.14,7,14,21]:
    if abs(x)<1:box((x,-18,.006),(.126,390,.01),'gold')
    else:
        for j in range(-25,26):box((x,j*7,.009),(.135,2.52,.015),'paint')
for side in [-1,1]:
    x=side*27
    box((x,-20,.135),(4.9,400,.27),'granite')
    for j in range(-77,71):box((side*24.7,2.5*j,.18),(.31,2.45,.34),'granite')
    for i in range(-7,7):
        x=side*R(31,37)+(27 if side>0 and i<2 else 0);y=i*28+6;h=R(73,172);w=R(20,26.8);skin=pick(['steel','granite','glass'])
        box((x+side*13,y,h/2),(26,w,h),skin)
        sig=pick(['rose','arc','arc','amber','red','ice'])
        for a in range(int(h/3.8)):
            z=2.25+a*3.8
            box((x-.1*side,y,z-1.62),(.45,w,.34),'steel')
            for j in range(9):
                window=pick(['office','pane','steelblue','glass','glass','glass','glass','night','glass']) if R(0,1)<.461 else 'glass'
                box((x-.16*side,y-w*.5+(j+.5)*w/9,z),(.35,w/9-.27,2.64),window)
            if (i%3==2 and a%3==1) or a%9==0:box((x-side*.383,y,z-1.58),(.10,w,.042),sig)
        for j in range(10):
            box((x-.32*side,y-w*.5+j*w/9,h/2),(.27,.16,h),'steel')
        for j in [-1,1]:
            box((x-side*.67,y+j*w*.495,h*.45),(.18,.18,h*.9),sig)
        box((x-side*1,y,6),(3.1,w,1.1),'steel')
        for z in [8,14,22,38,52]:
            a=R(-7,7)
            box((x-side*1.51,y+a,z),(2.4,.68,6.3),'night')
            for j in range(5):box((x-side*1.54,y+a,z-2.24+j*1.12),(1.9,.75,.21),sig)
        for j in range(8):
            box((x-side*1.65,y-10+j*2.84,3.6),(.21,2.44,3.2),pick(['glass','office','steelblue','glass']))
B.finish('Street architecture')
B=Batch();box=B.box
for side in [-1,1]:
    if side==1:
        far_end=B.finish('South skyline')
        for j,v in [(1,False),(253,False),(254,True),(313,True),(314,False)]:
            far_end.hide_render=v;far_end.hide_viewport=v;key(far_end,j,'hide_render','hide_viewport')
        B=Batch();box=B.box
    for k in range(-4,5):
        x=k*23+4;y=side*R(136,165);h=R(58,198);w=R(17,22)
        if k==0 and side==1:h=67
        box((x,y,h/2),(w,21,h),'glass');col=pick(['arc','ice','rose','amber','red'])
        for j in range(int(h/3.9)):
            z=j*3.9+2;front=y-side*10.6
            for u in range(7):
                box((x+w*((u+.5)/7-.5),front,z),(w/7-.63,.22,1.2),pick(['glass','glass','pane','office','steelblue','glass']))
            if (k in (1,-2) and j%2==1) or not j%7:box((x,front-.2*side,z-1.55),(w,.16,.078),col)
        for j in (-1,1):box((x+j*w/2,y-side*10.85,h*.5),(.12,.18,h),col)
# Irregular service cores, mullions, ducts and ventilation screens.
for side in [-1,1]:
    for i in range(-6,7):
        x=side*30;y=i*28+5
        if side>0 and i<2:continue
        for z in range(8,86,8):
            if R(0,1)>.51:
                box((x,y+2,z),(.23,14,.12),'steel')
                for j in range(3):
                    box((x,y-5+6*j,z+1),(.5,1.32,1.29),'steel')
                    for b0 in range(5):box((x-side*.275,y-5+6*j,z+.5+.22*b0),(.09,1.14,.047),'trim')
        for j in [-7.7,-7.36,7.7]:
            B.cyl((x,y+j,4),(x,y+j,83),.111,'steel')
B.finish('North piers and ductwork')
B=Batch();box=B.box
for k in range(-4,5):
    for side in [-1,1]:
        x=k*21+5;y=side*109
        for z in range(6,59,4):
            for j in range(9):
                if j<5 and R(0,1)<.19:
                    box((x+j*2.53,y,z),(R(.36,1.67),.14,R(.42,1.04)),pick(['office','pane','pane','steelblue']))
        box((x+5,y+.172*side,31),(11,.24,62),'glass')
ward=B.finish('Financial district')
for j,d in [(1,False),(432,False),(433,True)]:ward.hide_render=d;ward.hide_viewport=d;key(ward,j,'hide_render','hide_viewport')
B=Batch();box=B.box
# double deck gallery and overhead utility trusses
for y in [14]:
    for z in [7.3,10.1]:
        box((0,y,z),(59,3,.43),'steel');box((0,y-1.32,z-.26),(58,.1,.082),'office')
        for x in range(-28,29):
            box((x,y-1.4,z+.66),(.063,.063,1.15),'trim')
        for a in [.54,1.19]:box((0,y-1.41,z+a),(58,.076,.066),'steel')
        for j in range(-26,27,4):box((j,y-1,z-.27),(1.5,.3,.066),'moon')
    for x in [-25,25]:box((x,y,5.1),(.89,2,10.2),'granite')
bridge=B.finish('Footbridge')
for j,flag in [(1,False),(79,False),(80,True)]:
    bridge.hide_render=flag;bridge.hide_viewport=flag;key(bridge,j,'hide_render','hide_viewport')
B=Batch();box=B.box
# thin fixtures, wind-bent palms, parked traffic
for side in (-1,1):
 for i in range(-11,10):
    x=side*24.82;y=i*13.4+2
    if side==1 and 1<y<106:x+=10.65
    B.cyl((x,y,0),(x,y,9),.105,'steel')
    B.bar((x,y,8.55),(x-side*2.4,y,9.43),.117,'trim')
    box((x-side*2.53,y,9.4),(.96,.39,.13),'steel');box((x-side*2.53,y,9.3),(.83,.32,.07),'pearl')
    box((x,y,1.48),(.46,.42,2.52),'steel')
    h=R(7.6,15);trunk=V((x-side*.6,y+6,h));B.cyl((x,y+6,.02),trunk,.183,'granite')
    for j in range(16):
        a=j*2.4;vv=V((cos(a),sin(a),0));sz=R(2.2,4.7);tangent=V((-sin(a),cos(a),0))*.51
        def p(u):return trunk+vv*u*sz+V((-.72*u,0,sz*(1.06*u-1.3*u*u)))
        for k in range(7):
            u=k/7;w=sin(pi*u)**.6
            B.add([p(u),p(u+.175),p(u+.07)+w*tangent,p(u+.09)-w*tangent],[(0,1,2),(0,3,1)],'leaf')
B.finish('Rain palms and gantries')
B=Batch()
for side in [-1,1]:
 for j in range(-14,16):
    x=side*R(16.7,23.6);y=j*7+R(-2,2)
    if R(0,1)<.26:continue
    tint=pick(['signal','steel','trim','night','night'])
    B.box((x,y,.69),(1.96,4.69,.82),tint);B.box((x,y+.17,1.25),(1.72,2.64,.72),'glass')
    B.box((x,y+.21,1.61),(1.69,2.34,.13),tint)
    for d in [-1,1]:
        B.box((x+d*.68,y-2.36,.83),(.44,.07,.14),'red' if side<0 else 'pearl')
        B.box((x+d*.68,y+2.36,.83),(.44,.07,.15),'red' if side>0 else 'office')
        for k in [-1,1]:B.cyl((x+d*.74,y+k*1.48,.42),(x+d*1.05,y+k*1.48,.42),.413,'tread')
B.finish('Traffic',.056)
# service vehicles bracketing the camera
B=Batch()
for x,y in [(-3.2,4.5),(4.13,9.3),(-4.7,13.25),(2.3,18.4),(-5,27),(-6,-6),(6.7,-9)]:
    B.box((x,y,.62),(1.98,4.68,.83),'night')
    B.box((x,y+.24,1.22),(1.78,2.8,.72),'glass')
    B.box((x,y+.17,1.58),(1.7,2.51,.11),'signal')
    B.box((x,y-2.35,.59),(.59,.07,.23),'paint')
    for side in (-1,1):
        B.box((x+side*.72,y-2.36,.81),(.47,.08,.154),'red' if x<0 else 'pearl')
        for k in [-1,1]:B.cyl((x+side*.74,y+k*1.46,.37),(x+side*1.08,y+k*1.46,.37),.395,'tread')
        B.bar((x+.84*side,y-1.39,1.52),(x+.88*side,y-1.83,.91),.103,'trim')
B.finish('Median parking',.061)
print('City staged',len(city.objects))
