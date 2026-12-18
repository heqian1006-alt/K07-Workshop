# Photometric smoke and debris tied to the contact positions
def cloud(name,rgb,emission,strength,density):
    m=b.materials.new('VD / '+name);m.use_nodes=True;tree=m.node_tree;tree.nodes.clear()
    def nn(tag,x,y):
        n=tree.nodes.new('ShaderNode'+tag);n.location=(x,y);return n
    def L(out,n,k):tree.links.new(out,n.inputs[k])
    tc=nn('TexCoord',-1150,0).outputs['Generated']
    ns=nn('TexNoise',-890,-240);L(tc,ns,0);ns.inputs['Scale'].default_value=5.2;ns.inputs['Detail'].default_value=3.2 if name in ['Incandescence','Aurora','Ground roll'] else 5
    dd=nn('VectorMath',-880,160);dd.operation='DISTANCE';L(tc,dd,0);dd.inputs[1].default_value=(.5,.5,.5)
    def rem(a,x,y,lo,hi):
        n=nn('MapRange',x,y);L(a,n,0);n.inputs[1].default_value=lo;n.inputs[2].default_value=hi;return n.outputs[0]
    def times(a,c,x,y):
        n=nn('Math',x,y);n.operation='MULTIPLY';L(a,n,0)
        if type(c)==float:n.inputs[1].default_value=c
        else:L(c,n,1)
        return n.outputs[0]
    f=times(rem(dd.outputs[1],-653,180,.5,.08),rem(ns.outputs[0],-654,-280,.31,.67),-411,20)
    v=nn('VolumePrincipled',0,0)
    v.inputs['Color'].default_value=(*rgb,1)
    v.inputs['Emission Color'].default_value=(*emission,1)
    L(times(f,density,-209,77),v,'Density');L(times(f,strength,-209,-175),v,'Emission Strength')
    L(v.outputs[0],nn('OutputMaterial',300,0),'Volume')
    return m
smoke=cloud('Residue',(.36,.26,.182),(1,.448,.117),.044,.21)
steam=cloud('Steam',(.42,.69,.9),(.12,.48,1),.032,.083)
def mist(tag,m):
    o=b.objects.new('VD / '+tag,mesh.copy());city.objects.link(o);o.data.materials[0]=m;o.display_type='WIRE';return o
def active(o,start,end):
    for frame,flag in [(1,True),(start,False),(end+1,True)]:
        o.hide_render=flag;o.hide_viewport=flag;key(o,frame,'hide_render','hide_viewport')
def drift(o,j,at,scale):
    o.location=at;o.scale=scale;key(o,j,'location','scale')
def flecks(count,radius,color,spark=False):
    B=Batch()
    for _ in range(count):
        a=R(0,pi*2);r=radius*R(.1,1)
        d=V((cos(a),sin(a),R(.03,.85)))
        v=r*d;w=R(.013,.076) if spark else R(.024,.355)
        if spark:
            B.bar(v,v+d*R(.11,.76),w*.63,pick(color))
        else:B.box(v,(w*.8,w,w*.5),pick(color),Z(R(0,360))@X(R(0,360)))
    return B.finish('Ballistic spray')
ground=cloud('Ground roll',(.27,.445,.62),(.102,.243,.65),.016,.093)
for j0,px,py,n in [(125,-7.2,12.54,9),(190,10.5,-12,7),(432,-10.5,-122,9),(638,0,-65,24)]:
    # Water fans shear out at each impact, the pressure front precedes the vapour.
    if j0==432:px=10.5;py=-100
    if j0==522:px=-10.5;py=-122
    for i in range(2 if j0==638 else 1):
        a=mist('Impact',ground if j0==638 else steam);active(a,j0,j0+76)
        p=V((px+(i-.5)*n*.68 if j0==638 else px,py-i*7,0))
        for k,sz,z in [(0,.03,.1),(6,.8,.15),(20,1.39,.41),(56,1.27,.86),(76,.02,1.24)]:
            drift(a,j0+k,p+V((-.22*k,0,n*z)),(n*sz,n*sz*.79,n*sz*(.64 if j0<638 else 1.21)))
    a=flecks(720,n,['steel','granite','night','trim']);active(a,j0,j0+53)
    for k in range(0,56,3):
        u=k/50;drift(a,j0+k,(px,py,n*(1.64*u-2.92*u*u)),(u*1.79+.42,)*3)
# Airborne sparks and a sliver of orange atmosphere
a=flecks(2250,78,['hot','ember','amber','office','ember'],True);active(a,629,637)
B=Batch()
for i in range(3970):
    x=R(-218,218);y=R(-219,219);z=-104+R(-6,6);B.box((x,y,z),(R(.14,1),R(.24,2),.06),pick(['amber','office','hot','night']))
skydeck=B.finish('Distant coast');active(skydeck,524,588);skydeck.animation_data_clear();skydeck.hide_viewport=True;skydeck.hide_render=True
trail=flecks(366,10,['hot','hot','ember','office'],True);active(trail,254,313)
dust=mist('Tow steam',smoke);active(dust,254,313)
scoop=mist('Tow spray',steam);active(scoop,254,313)
after=mist('Wake',ground);active(after,639,720)
# Paired hard pools reflected in the wet street
xenon=lamp('Lead flood',(.35,.68,1),52100,1.72,.37,'POINT')
tuglight=lamp('Deck lamp',(1,.48,.16),93000,(14,5),.21)
# A curved, emissive cloud deck seen beyond the falling figure.
def limb():
    g,p=mat('Terminator',(.002,.001,.001),0,1)
    g.nodes.clear()
    def node(tag,x,y):
        n=g.nodes.new("ShaderNode"+tag);n.location=(x,y);return n
    def lk(out,n,k):g.links.new(out,n.inputs[k])
    tc=node('TexCoord',-1620,350);split=node('SeparateXYZ',-1380,440)
    lk(tc.outputs['Generated'],split,0)
    sc=node('VectorMath',-1340,40);sc.operation='MULTIPLY';sc.inputs[1].default_value=(3.5,.048,9.3);lk(tc.outputs[0],sc,0)
    tx=node('TexNoise',-1090,12);tx.inputs['Scale'].default_value=6;tx.inputs['Detail'].default_value=6.1;lk(sc.outputs[0],tx,0)
    rem=node('MapRange',-868,0);rem.inputs[1].default_value=.2;rem.inputs[2].default_value=.8;rem.inputs[3].default_value=-.006;rem.inputs[4].default_value=.006;lk(tx.outputs[0],rem,0)
    v=node('Math',-620,280);v.operation='ADD';lk(split.outputs[2],v,0);lk(rem.outputs[0],v,1)
    ramp=node('ValToRGB',-394,300);lk(v.outputs[0],ramp,0)
    elems=ramp.color_ramp.elements;elems.remove(elems[1])
    for i,(pos,c) in enumerate([(0,(.017,.007,.006)),(.23,(.056,.025,.018)),(.326,(.148,.043,.016)),(.357,(.64,.18,.049)),(.373,(4.7,1.88,.57)),(.394,(1.2,.34,.103)),(.46,(.19,.072,.055)),(.59,(.037,.024,.058)),(.81,(.004,.005,.009)),(1,(.0003,.00074,.0014))]):
        e=elems.new(pos) if i else elems[0];e.position=pos;e.color=(*c,1)
    e=node("Emission",0,110);e.inputs[1].default_value=1.4
    dist=node("Math",-410,-80);dist.operation="SUBTRACT";dist.inputs[1].default_value=.393;lk(split.outputs[0],dist,0)
    dam=node("Math",-212,-83);dam.operation='ABSOLUTE';lk(dist.outputs[0],dam,0)
    gain=node("MapRange",10,-195);lk(dam.outputs[0],gain,0);gain.inputs[1].default_value=.022;gain.inputs[2].default_value=.256;gain.inputs[3].default_value=1.64;gain.inputs[4].default_value=.17
    lk(gain.outputs[0],e,1);lk(ramp.outputs[0],e,0);lk(e.outputs[0],node("OutputMaterial",230,120),0)
    P=Batch()
    P.add([(-350,158,-271),(350,158,-271),(350,158,206),(-350,158,206)],[(0,1,2,3)],'Terminator')
    o=P.finish('Amber limb');active(o,524,588);o.visible_shadow=False;o.visible_diffuse=False
    return o
limb_plane=limb()
def nimbus():
    # A rolling low, raked sea of cloud. Use the world-space normal and
    # altitude relative to the sun to shade the broken tops.
    from mathutils import noise
    g,p=mat('Nimbus',(.022,.006,.001),0,1);g.nodes.clear()
    def n(s,x,y):
        a=g.nodes.new('ShaderNode'+s);a.location=(x,y);return a
    def link(x,y,k):g.links.new(x,y.inputs[k])
    tc=n('TexCoord',-900,400)
    tx=n('TexNoise',-630,20);tx.inputs['Scale'].default_value=71;tx.inputs['Detail'].default_value=6.5;link(tc.outputs[0],tx,0)
    dp=n('VectorMath',-673,460);dp.operation='DOT_PRODUCT';dp.inputs[1].default_value=(-.73,.66,.12);link(n('NewGeometry',-950,610).outputs['Normal'],dp,0)
    add=n('Math',-398,320);add.operation='ADD';link(dp.outputs[1],add,0);link(tx.outputs[0],add,1)
    m=n('MapRange',-205,362);link(add.outputs[0],m,0);m.inputs[1].default_value=.23;m.inputs[2].default_value=1.08
    ramp=n('ValToRGB',73,317);r=ramp.color_ramp
    r.elements[0].color=(.006,.005,.012,1);r.elements[1].color=(1.27,.413,.087,1)
    r.elements.new(.61).color=(.092,.032,.019,1)
    r.elements.new(.87).color=(.37,.106,.029,1)
    link(m.outputs[0],ramp,0)
    e=n('Emission',393,310);link(ramp.outputs[0],e,0);link(e.outputs[0],n('OutputMaterial',641,324),0)
    seg=186;v=[];faces=[]
    for j in range(103):
        for i in range(seg+1):
            x=i*2.1-195;y=j*2.36-33
            delta=3.4*noise.fractal(V((x*.053,y*.061,3.31)),.88,2.12,5)
            v.append((x,y,-104+delta))
            k=len(v)-1
            if i and j:faces.append((k-seg-2,k-seg-1,k,k-1))
    G=Batch();G.add(v,faces,'Nimbus')
    ob=G.finish('Stratus');active(ob,524,588)
    ob.visible_diffuse=False;ob.visible_shadow=False
    for f in ob.data.polygons:f.use_smooth=True
    return ob
banks=nimbus()
es=Batch();randomFlame=random.Random(1179)
for i in range(535):
    U=randomFlame.uniform
    x=V((U(-51,51),U(-27,55),U(-65,62)));w=U(.018,.081)
    es.add([x,x+V((w,0,w)),x+V((w*.021,0,w*U(2.1,6.46)))],[(0,1,2)],'hot' if i%9==0 else 'ember')
embers=es.finish('Updraft particles');active(embers,524,628)
aura=cloud('Incandescence',(.233,.056,.01),(1,.128,.013),.41,.053)
layers=[]
for i in range(4):
    q=mist('Wake • hot',aura);active(q,524,638);layers.append(q)
blue_lift=cloud('Aurora',(.067,.133,.244),(.10,.26,.56),.0054,.006)
updraft=mist('Upper cloud',blue_lift);active(updraft,589,638)
# Veils at staggered distances reach the leading edge as the camera follows the descent.
slip_vapor=cloud('Bow wave',(.25,.22,.19),(.42,.105,.045),.050,.021)
slip_ice=cloud('Contrail',(.22,.33,.51),(.08,.24,.56),.026,.014)
slip=[]
for i in range(5):
    ob=mist('Vapour streak',slip_ice if i%2 else slip_vapor)
    active(ob,589,628);slip.append(ob)
def fallFX(j,h,c,aim,t):
    if 589<=j<629:
        for i,(x,y,z,w,d,H) in enumerate([(-18,31,-58,26,22,57),(18,10,-82,17,24,54),(-12,18,-140,15,22,64),(0,32,-158,97,27,49),(22,21,-202,34,23,79)]):
            dz=(j-589)*4.36
            drift(slip[i],j,c+V((x+2.3*sin(i+t*4),y,z+dz)),(w,d,H))
    phase=max(0,min(1,(j-524)/64))
    arc=52-58*(sin(pi*phase)**.85)
    limb_plane.location=h+V((0,0,arc));key(limb_plane,j,'location')
    banks.location=h+V((-16*phase,-9*phase,arc-1));key(banks,j,'location')
    embers.location=h+V((5*phase,0,-38+83*phase if j<589 else -51+2.4*(j-589)));key(embers,j,'location')
    for i,(o,v) in enumerate(zip(layers,[(-13,1,-1),(14,1,-1),(-7,0,-21),(8,1,-23)])):
        d=c+aim@V(v)
        s=6+1.68*sin(8*t+5*i)
        drift(o,j,d+V((-.68,10,8)),(s*.87,4.5,s*2.48))
    drift(updraft,j,h+V((0,31,64)),(128,118,39) if j>=629 else (76,67,19))

def weather(t,j,h,head,c,hand,aim,rot,neck,drag):
    xenon.location=h+V((0,22,8));key(xenon,j,'location')
    xenon.data.energy=6100 if t<5.8 else 400;key(xenon.data,j,'energy')
    if 254<=j<314:
        trail.location=drag+V((3,0,.34));trail.rotation_euler.z=2.54*t;key(trail,j,'location','rotation_euler')
        drift(dust,j,drag+V((4,-8,1)),(19,19,10+sin(4*t)*1.67))
        drift(scoop,j,hand+V((2,0,-6)),(13,11,17))
        look(tuglight,hand+V((20,21,8)),hand+V((0,22,-8)))
        key(tuglight,j,'location','rotation_euler')
    tuglight.data.energy=11400 if 254<=j<314 else 0;key(tuglight.data,j,'energy')
    if j>=639:
        drift(after,j,h+V((6-15*E(t,26.86,30),-30,-3-9*E(t,26.84,28.7))),(23,10,21-15*E(t,26.74,29.86)))
    if 524<=j<639:
        a.location=h+V((0,0,(t-23.8)*15));a.rotation_euler.z=.46*t;key(a,j,'location','rotation_euler')
        fallFX(j,h,c,aim,t)
        skydeck.location=h;key(skydeck,j,'location')

# Breakaway gallery. Keep both landings attached up to contact.
def tear():
    rng2=random.Random(241)
    def section(x0,x1,l,r):
        G=Batch();mid=(x0+x1)*.5
        def span(x,a,z,w,d,h,m):
            lo=max(x0,x-w/2);hi=min(x1,x+w/2)
            if hi-lo>.0001:G.box(((lo+hi)/2-l,a,z-8.7),(hi-lo,d,h),m)
        for z in [7.3,10.1]:
            span(0,0,z,59,3,.32,'granite')
            for side in (-1,1):
                y=side*1.427
                span(0,y,z-.24,59,.116,.61,'steel')
                for offset in [-.555,.06]:span(0,y,z+offset,59,.31,.045,'trim')
                for x in range(-28,29,2):
                    span(x,y,z+.721,.063,.094,1.23,'steel')
                    span(x,y,z-.227,.108,.213,.64,'steel')
                    span(x,y,z+.238,.185,.184,.068,'trim')
                for d in [.45,.615,.78,1.334]:span(0,y,z+d,58,.068,.046,'trim')
                for x in range(-28,29):
                    span(x+.5,y,z+.89,.032,.04,.877,'steel')
            for x in range(-27,29,2):span(x,.01,z-.316,.19,2.71,.312,'steel')
            for y in [-.71,-.34,-.185,.344,.77]:span(0,y,z-.326,58,.084,.084,'steel')
            for j in [-23,-18,-10,-4,2,9,15,22]:
                span(j,.22,z-.392,1.42,.437,.171,'steel')
                span(j,.22,z-.493,1.34,.378,.061,'granite')
                for y in [.14,.29]:span(j,y,z-.531,1.17,.066,.027,'fluor' if j%3 else 'sodium')
                for k in range(7):span(j+(k-3)*.194,.22,z-.542,.018,.37,.04,'steel')
        for x in [-25,25]:span(x,0,5.1,.89,2,10.2,'granite')
        ob=G.finish('Bridge section',.007)
        ob.location=(l,14,8.7)
        active(ob,1,134)
        for j in range(105,136):
            u=.21*E(j,114,134);v=.48*E(j,115,134)
            if r==0:pass
            elif r==1:
                ob.rotation_euler.y=.495*u
                ob.rotation_euler.x=-.218*v
            elif r==2:
                ob.rotation_euler.y=-.266*u
                ob.rotation_euler.x=.14*v
            else:
                ob.rotation_euler=(r*.22*u,-.29*v*r,.212*u)
                ob.location=(l+r*.46*u,14-2.6*u,8.7-4.1*u)
            key(ob,j,'location','rotation_euler')
    bridge.hide_render=True;bridge.hide_viewport=True;bridge.animation_data_clear();bridge.hide_render=True;bridge.hide_viewport=True
    for spec in [(-29.5,-17.5,-20,0),(-17.5,-12,-17.5,1),(-12,-7,-9.5,3),(-7,-2,-4.5,-1),( -2,16.5,16.5,2),(16.5,29.5,20,0)]:section(*spec)
    slag=flecks(365,8,['steel','night','granite','trim']);active(slag,112,134)
    fracture=flecks(156,6,['hot','amber','ember'],True);active(fracture,116,134)
    for j in range(108,135):
        t=(j-108)/24
        drift(slag,j,(-6.72+t*2,14-t*4,9.6-7.55*t*t),(.11+1.46*t,)*3)
        drift(fracture,j,(-6.7,14-2*t,9-9.1*t*t),(.09+.36*t,)*3)
tear()
