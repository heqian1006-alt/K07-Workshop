# 05 • isolate only the side tracking pass. Original assets remain linked in all other shots.
F1,F2=783,1080
def cut05(o):active(o,F1,F2);return o
def fcset(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [f for a in o.animation_data.action.layers[0].strips[0].channelbags for f in a.fcurves]
def wipe05(o,keys):
    for c in fcset(o):
        if c.data_path not in keys:continue
        pts=c.keyframe_points
        for i in range(len(pts)-1,-1,-1):
            if F1-.01<=pts[i].co.x<=F2+.01:pts.remove(pts[i],fast=True)
        c.update()
def blackout(o):
    for k in ('hide_viewport','hide_render'):
        f=next((fc for fc in fcset(o) if fc.data_path==k),None)
        v0,v1=[bool(round(f.evaluate(j))) if f else getattr(o,k) for j in [F1-1,F2+1]]
        wipe05(o,[k])
        for j,z in [(F1-1,v0),(F1,True),(F2,True),(F2+1,v1)]:
            setattr(o,k,z);key(o,j,k)
for o in list(city.objects):
    if not o.name.startswith('VD / Rain0') and o.name!='VD / Rain2':blackout(o)
for o in [sh for sh,z in sheets]:blackout(o)
# A hero insert for the visor: keep the perimeter bead, take out only the three cross braces and pilot decals.
def visor():
    g,p=mat('Laminated amber',(.045,.022,.001),.69,.088)
    p.inputs['Coat Weight'].default_value=1;p.inputs['Coat Roughness'].default_value=.047
    tc=g.nodes.new('ShaderNodeTexCoord');tc.location=(-1160,300)
    a=g.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY';a.location=(-934,300);a.inputs[1].default_value=(5.7,3.8,1.6);g.links.new(tc.outputs[0],a.inputs[0])
    n=g.nodes.new('ShaderNodeTexNoise');n.location=(-710,50);n.inputs['Scale'].default_value=1.73;n.inputs['Detail'].default_value=5.2;g.links.new(a.outputs[0],n.inputs[0])
    e=g.nodes.new('ShaderNodeValToRGB');e.location=(-465,370);g.links.new(n.outputs[0],e.inputs[0])
    el=e.color_ramp.elements;el[0].position=.24;el[0].color=(.023,.007,.001,1);el[1].position=.79;el[1].color=(1,.622,.025,1)
    el.new(.57).color=(.243,.144,.005,1)
    g.links.new(e.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=4.7
    bump=g.nodes.new('ShaderNodeBump');bump.location=(-268,-153);bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.014
    g.links.new(n.outputs[0],bump.inputs['Height']);g.links.new(bump.outputs[0],p.inputs['Coat Normal'])
    for side in ('L','R'):
        o=obj(side+' 03   /   Pressure glass');v=o.copy();v.data=o.data.copy();v.animation_data_clear()
        v.name='VD / Optical insert '+side;city.objects.link(v)
        m=bmesh.new();m.from_mesh(v.data);m.verts.ensure_lookup_table()
        assert len(m.verts)==448
        bmesh.ops.delete(m,geom=list(m.verts)[304:],context='VERTS')
        m.to_mesh(v.data);m.free();v.data.update()
        v.material_slots[0].link='DATA';v.material_slots[0].material=mt['Laminated amber']
        blackout(o);cut05(v)
        seal=next(o for o in obj("Bridge").children_recursive if o.name.startswith("BW|"+side+" 08"))
        lean=seal.copy();lean.data=seal.data.copy();lean.animation_data_clear()
        lean.name='VD / Perimeter gaskets '+side;city.objects.link(lean)
        m=bmesh.new();m.from_mesh(lean.data);m.verts.ensure_lookup_table()
        vv=list(m.verts)
        bmesh.ops.delete(m,geom=vv[7608:7640]+vv[7720:7752],context='VERTS')
        m.to_mesh(lean.data);m.free();lean.data.update()
        blackout(seal);cut05(lean)
visor()
mat('Beacon face',(1,.843,.56),.1,.126,136)
mat('Mercury',(.42,.7,1),.2,.25,14)
mat('Obstruction',(1,.009,.002),.2,.25,41)
mat('Lime',(.232,.92,.018),.1,.37,17)
mat('Filament',(1,.66,.24),.24,.27,23)
mat('Smog',(.004,.005,.009),0,1,.24)
def housing():
    G=Batch()
    for x,z,r,ma in [(-5.66,-5.886,.451,'night'),(-5.876,-5.924,.36,'nickel'),(-5.928,-5.955,.328,'night'),(-5.94,-5.979,.27,'Beacon face')]:
        G.cyl((.09,x,3.9),(.09,z,3.9),r,ma,28)
    o=cut05(G.finish('Bow lantern',.013));o.parent=obj('Bridge')
    # Insert the blue-white telltales along the leading shoulder lip.
    G=Batch()
    G.box((4.52,.07,2.59),(1.47,3.64,1.24),'night',Y(-21))
    for i in range(5):
        y=-1.31+.69*i
        G.box((5.13,y,2.78),(.71,.516,.921),'night',Y(-23))
        G.box((5.46,y,2.92),(.048,.122,.496),'Mercury',Y(-23))
    for y in [-2.21,2.21]:
        G.cyl((4.12,y,1.55),(5.39,y,1.55),.134,'night',14)
        G.cyl((5.39,y,1.55),(5.425,y,1.55),.068,'Obstruction',14)
    global ember05
    g,ember05=mat('Reflected fire',(.787,.032,.001),.91,.153,1)
    for i in range(96):
        aa=(i+.045)*2*pi/96
        bb=(i+.955)*2*pi/96
        G.add([(x,.014+r*cos(d),.49+.96*r*sin(d)) for x,r in [(5.38,1.873),(5.43,1.81),(5.445,1.736),(5.402,1.685)] for d in [aa,bb]],
        [(0,1,3,2),(2,3,5,4),(4,5,7,6)],'Reflected fire' if i not in [31,32,61,62,82,83] else 'night')
    o=cut05(G.finish('Shoulder light cluster',.054));o.parent=obj('Starboard.Mantle')
housing()
def bg05():
    U=random.Random(1827)
    G=Batch();G.box((-105,-60,59),(1,720,380),'Smog')
    # Stagger tiny tungsten windows in depth. Leave open patches of black sky.
    for z in range(19,146,3):
        for i in range(48):
            y=U.uniform(-210,96)
            if abs(y+50)<11 or sin(.057*y+.79*z)<-.16:continue
            t=U.choices(['Filament','steelblue','sodium','pearl','moon','pane','office'],weights=[2,5,6,1,1,6,2])[0]
            for j in range(U.randint(1,4)):
                G.box((U.uniform(-92,-83),y+.72*j,z+U.uniform(-.36,.36)),(.35,U.uniform(.22,.85),U.uniform(.11,.58)),t)
    for y in range(-130,68,12):
        G.box((-49,y,92),(.65,.89,.18),'red')
        for k in range(3):G.box((-48.9,y-.046,90-k*.14),(.62,3.6,.024),'pane')
    cut05(G.finish('Distant points'))
    # Distant signage is seen past the head and contracts to bokeh as focus moves.
    G=Batch()
    for y,z,w,h,m in [(-23,82,15,4,'Lime'),(-47,76,19,5,'Filament'),(-89,87,19,2.4,'Mercury'),(-60,83,13,1.7,'Mercury')]:
        G.box((-37,y,z),(.61,w+2,h+2),'night')
        for i in range(9):
            h1=h*U.uniform(.52,.99);y1=y-w/2+(i+.54)*w/9
            for a in [-1,1]:G.box((-36.45,y1+a*w/36,z),(.18,.61,h1*.43),m)
            for a in []:G.box((-36.45,y1,z+a*h1),(.18,w/18,.24),m)
    cut05(G.finish('Out of focus lettering'))
bg05()
# Localised steam in the beam, suspended rain drops lit by the work lamps.
vap=cloud('Night vapour',(.43,.48,.55),(.028,.036,.043),.001,.0043)
mist05=cut05(mist('Gale volume',vap));mist05.scale=(38,51,19);mist05.location=(12,-67,73)
lensfog=cloud('Lamp bloom',(.55,.5,.38),(.854,.785,.51),.46,.045)
bloom05=cut05(mist('Dazzle',lensfog))
beam05=cut05(lamp('Search • brow',(1,.9,.605),135000,.34,.9,'SPOT'))
beam05.data.spot_size=1.32;beam05.data.spot_blend=.98
brow=cut05(lamp('Brow spill',(1,.757,.405),88,.53,.94,'POINT'))
red05=cut05(lamp('Furnace',(1,.028,.004),6500,(1.48,8),.15))
sun05=cut05(lamp('White sodium',(1,.815,.56),25500,(2.57,7.2),.47))
edge05=cut05(lamp('Glass rim',(.4,.68,1),37500,(4,2.1),.24))
glint05=cut05(lamp('Glancing specular',(1,.86,.68),7330,(1.04,8.41),.011))
flare05=cut05(lamp('Work lamp',(.667,.89,1),45000,(5,7),.34))
def deckwash():
    mat('Mizzle',(.52,.578,.697),.01,.55,1.23)
    G=Batch();U=random.Random(13)
    for i in range(7950):
        pt=V((U.uniform(-2,17),U.uniform(-23,22),U.uniform(-9.5,9.5)))
        v=V((.009,.74,-1))*U.uniform(.038,.281);a=V((0,1,.63))*U.uniform(.0012,.005)
        mm=U.choice(['pane','Mizzle','steelblue','Mercury','Mizzle','sodium','pane','Mizzle'])
        for h in [-1,0,1]:
            w=pt+V((0,.74,-1))*(19*h)
            G.add([w-v,w+a,w+v,w-a],[(0,1,2,3)],mm)
    ob=cut05(G.finish('Lit squall'));ob.visible_shadow=False;ob.visible_glossy=False;ob.visible_diffuse=False
    return ob
rain05=deckwash()
# Passing unlit beam and balustrade. Parallax just in front of the camera.
def rail05():
    G=Batch()
    G.box((0,0,0),(.21,2.23,21),'night')
    G.box((.12,1.42,0),(.05,.1,18),'nickel')
    for z in [-2.7,-.74,1.05]:
        G.box((0,6.55,z),(.15,11,.3 if z<0 else .287),'night')
        G.box((.06,6.55,z+.11),(.13,11,.02),'nickel')
    G.box((0,6.55,-6.22),(.13,11,7.11),'night')
    G.box((0,6.55,4.03),(.15,11,.41),'night')
    o=cut05(G.finish('Parallax'));o.parent=cam;return o
rail05=rail05()

def lightshaft():
    # Volume of entrained spray in front of the optics, soft radial scatter with a tapered falloff.
    m=b.materials.new('VD / Projector spray');m.use_nodes=True;g=m.node_tree;g.nodes.clear()
    def new(t,x,y):
        q=g.nodes.new('ShaderNode'+t);q.location=x,y;return q
    def L(a,n,k):g.links.new(a,n.inputs[k])
    def op(what,a,b,x,y):
        q=new('Math',x,y);q.operation=what;L(a,q,0)
        if type(b)==float:q.inputs[1].default_value=b
        else:L(b,q,1)
        return q.outputs[0]
    tex=new('TexCoord',-1500,100)
    vec=new('VectorMath',-1290,43);vec.operation='MULTIPLY';vec.inputs[1].default_value=(1,1,0);L(tex.outputs[0],vec,0)
    d=new('VectorMath',-1050,0);d.operation='DISTANCE';d.inputs[1].default_value=(.5,.5,0);L(vec.outputs[0],d,0)
    z=new('SeparateXYZ',-1290,403);L(tex.outputs[0],z,0)
    length=z.outputs[2]
    h=op('ADD',op('MULTIPLY',length,.485,-1070,420),.056,-856,476)
    rr=op('DIVIDE',d.outputs[1],h,-684,218)
    sm=op('MAXIMUM',op('SUBTRACT',op('MULTIPLY',rr,-1.,-487,247),-1.,-278,269),0.,-49,269)
    side=op('POWER',sm,2.42,148,292)
    curve=op('ADD',op('MULTIPLY',length,-1.,-707,711),1.,-413,728)
    a=op('MULTIPLY',side,curve,339,503)
    hh=op('MULTIPLY',a,0.385,558,510)
    n=new('VolumePrincipled',817,443);n.inputs['Density'].default_value=.0;n.inputs['Emission Color'].default_value=(1,.916,.662,1)
    freq=new('TexNoise',202,-137);L(tex.outputs[0],freq,0);freq.inputs['Scale'].default_value=4;freq.inputs['Detail'].default_value=5
    L(op('MULTIPLY',hh,freq.outputs[0],721,43),n,'Emission Strength');L(n.outputs[0],new('OutputMaterial',1137,393),1)
    ob=b.objects.new('VD / Headlamp • forward spray',mesh.copy());city.objects.link(ob);ob.data.materials[0]=m;ob.display_type='WIRE';ob.scale=(6.8,6.8,6.35)
    return cut05(ob)
shaft05=lightshaft()
# Vertical glints in the two optical laminates.
fresnel05=cut05(lamp('Iris glint',(1,.74,.23),362,(.36,3.72),.0))
