# Practical lighting through the grilles, vehicle beams and spill on the wet road.
for j in [-23,-18,-10,-4,2,9,15,22]:
    for z in [7.3,10.1]:
        o=lamp('Recessed tube',(.79,.884,1) if j%3 else (1,.515,.17),126,(1.17,.14),.15)
        look(o,(j,14.201,z-.574),(j+.65,12.4,z-4.2))
        for i,w in [(1,9),(105,9),(110,10 if abs(j)<12 else 41),(115,0)]:o.data.energy=w;key(o.data,i,'energy')
for o in cars[:5]:
    for side in (-1,1):
        q=o.rotation_euler.to_matrix()
        if o==cars[1]:
            light=lamp('Headlight',(.91,.95,1),798,.094,.45,'SPOT')
            light.data.spot_size=1.02;light.data.spot_blend=.57
            p=o.location+q@V((side*.664,2.58,.88))
            look(light,p,p+q@V((0,10,-1.33)))
        else:
            back=lamp('Brake',(1,.003,.0008),34,(.35,.084),.06)
            p=o.location+q@V((side*.707,-2.646,.759))
            look(back,p,p+q@V((side*.083,-.76,-.65)))
# Atmospheric layers at street level and reflected rows of lights
for idx,(x,y) in enumerate([(-11,40),(10,64),(14,-53),(-14,-72)]):
    ob=mist('Gutter plume',steam);ob.scale=(16,16,5.4);ob.location=(x,y,1.4)
    key(ob,1,'location')
    ob.location.x-=18;key(ob,528,'location')
    active(ob,1,527)
for x,y,c,w in [(-9,35,(.093,.38,1),28300),(16,24,(1,.22,.037),21500),(-11,-58,(.16,.63,1),41000)]:
    o=lamp('Haze',c,w,(4.26,3),.112);look(o,(x,y,6),(0,y-10,.1))

# Traffic island. Deliberately build it in camera space between the two lanes of stopped traffic.
def carriageway():
    P=Batch();R0=random.Random(99).uniform
    for m in range(9):
        P.box((-4.66,2.1+2.46*m,.29),(1.62,2.42,.54),'granite')
        P.box((-3.862,2.1+2.46*m,.446),(.044,2.386,.15),'steel')
    for x,y,h in [(-4.15,5.48,8.41),(-4.67,19.17,11.24),(-4.41,27,10.11)]:
        def trunk(k):return V((x+.55*k*k,y+.081*k,h*k))
        for k in range(14):
            P.cyl(trunk(k/14),trunk((k+1)/14),.209-.06*k/14,'granite',9)
            P.cyl(trunk(k/14),trunk((k+.12)/14),.22-.06*k/14,'steel')
        for k in range(23):
            l=R0(1.57,3.23)
            along=V((sin(k*2.4),cos(k*2.4),0));across=V((along.y,-along.x,0))
            droop=R0(.61,1.96)
            def fr(t):return trunk(1)+along*t*l+V((-.84*t*t,-.24*t*t,l*(.92*t-droop*t*t)))
            for j in range(13):
                t=j/13
                P.bar(fr(t),fr(t+.083),.037,'leaf')
                for sign in (-1,1):
                    w=sign*(.39*sin(pi*t)**.53+.051)
                    P.add([fr(t),fr(t+.087),fr(t+.16)+across*w+V((0,0,-.42*t)),fr(t+.113)+across*w*.95+V((0,0,-.43*t))],[(0,1,2),(0,2,3)],'leaf')
    for x,y in [(-4.68,5.94),(-4.43,16.6),(-4.54,23)]:
        P.cyl((x,y,.35),(x,y,8.2),.094,'steel',12)
        P.box((x,y,8.19),(.57,.81,.216),'trim')
        P.box((x,y,8.08),(.4,.707,.051),'sodium')
    wall=P.finish('Median • windblown canopy')
    active(wall,1,136)
    for j,(x,y,a,k) in enumerate([(-1.08,9.9,-14,5),(1.82,12.6,12,0),(3.55,3.16,165,4),(-.43,15.48,14,1),(5.94,4.63,-167,6),(-5.62,25,26,1),(2.91,27.5,-19,2),(7,14,178,3),(-8.1,11.12,-17,1)]):
        o=cars[k].copy();city.objects.link(o);park(o,x,y,a);active(o,1,134)
    o=lamp('Road spray',(.058,.43,1),12900,(5,1.7),.41)
    look(o,(.31,31,3.17),(0,-13,5.24));o.data.energy=7600;key(o.data,133,'energy');o.data.energy=0;key(o.data,134,'energy')
carriageway()
# The service winch is framed through the ankle and the quay bollard.
def service():
    g=Batch()
    for x in [-14,-9]:
        for y in [-118,-111]:
            g.bar((x,y,0),(x,y,54),.48,'steel')
        for k in range(10):
            y=-111 if k%2 else -118
            g.bar((x,y,k*5.33),(x,-229-y,(k+1)*5.33),.27,'steel')
            g.bar((x,-111,k*5.33),(x,-118,k*5.33),.23,'steel')
        g.box((x,-114,13.4),(1.55,10.3,1.1),'gold')
        g.box((x,-114,23.4),(1.55,10.3,1.1),'gold')
    for i in range(8):
        g.bar((-8.6,-117+.48*i,4.3),(-8.6,-117+.48*i,36),.054,'trim')
    g.box((-11.5,-114.7,16.8),(5.2,7.7,4.16),'gold')
    for y in range(-117,-111):g.box((-8.8,y,17.6),(.33,.87,1.5),'pane')
    gantry=g.finish('Gantry • west apron',.058);active(gantry,433,523)
    for name,p,t,c,w,start,end in [('Dock light',(-8,-113,24),(17,-104,1),(.37,.69,1),18500,433,523),('Hull flare',(4,13,26),(17,-12,42),(1,.53,.21),57000,254,313),('Maintenance',(20,-64,76),(5,-60,72),(1,.73,.41),3300,314,432)]:
        ob=lamp(name,c,w,(4,2),.26)
        look(ob,p,t)
        for j,i in [(1,0),(start-1,0),(start,w),(end,w),(end+1,0)]:
            ob.data.energy=i;key(ob.data,j,'energy')
    for ob in list(city.objects):
        if ob.name.startswith('VD / Arc') and ob.location.y<-65:
            c=ob.data.color[:]
            for j,d in [(432,c),(433,(.21,.54,1)),(523,(.21,.54,1)),(524,c)]:
                ob.data.color=d;key(ob.data,j,'color')
service()
# City-centre landmark, pools at street level and recessed navigation lights.
def boulevard():
    z=Batch()
    for h in [24.5,32.6,41.9,51.1,56,61]:
        for k in range(25):
            def arch(i):
                a=(i/25-.5)*2.31
                return (1+14.1*sin(a),105.16-12.7*cos(a),h)
            z.bar(arch(k),arch(k+1),.225 if h<38 else .113,'ice' if h in [24.5,32.6,41.9] else 'steelblue')
            z.bar(arch(k),V(arch(k))-V((0,0,.58)),.087,'steel')
    active(z.finish('Harbour exchange'),1,134)
    for px,py,pz,power,col,p1,p2 in [(2,71,36,114500,(.14,.5,1),1,134),(-11,24,24,30400,(.46,.046,.58),1,134),(1,-31,52,280000,(.047,.3,1),135,253),(-22,-38,24,139000,(1,.03,.13),144,253)]:
        light=lamp('Wet bounce',col,power,(6.1,5),.49)
        look(light,(px,py,pz),(0,py-21 if p1<135 else py+17,pz-5))
        active(light,p1,p2)
    for side in (-1,1):
        w=Batch()
        for x,z,r in [(side*1.72,3.02,.19),(side*1.9,2.99,.127)]:
            w.cyl((x,-4.37,z),(x,-4.67,z),r,'pearl',12)
        o=w.finish('Deck approach');o.parent=obj('Bridge')
        active(o,1,134)
    for i,x in enumerate([-13,14]):
        q=Batch();q.box((0,0,0),(.6,.47,.32),'steel');q.box((0,-.24,.09),(.48,.27,.174),'strobe')
        o=q.finish('Shoulder beacon');o.parent=obj(('Port' if i==0 else 'Starboard')+'.Mantle');o.location=(.3,-3.03,5.94)
        active(o,1,134)
boulevard()
# Damaged street at the end of the avenue. All items specific to reel 04.
def last_lights():
    G=Batch()
    U=random.Random(105)
    for k in range(295):
        x=U.uniform(-7,29);y=U.uniform(13,74);r=U.uniform(.12,1.23)
        d=U.choice(('granite','night','steel','granite','trim','granite','steel'))
        G.box((x,y,r*.095),(r*U.uniform(.5,1.9),r,r*.64),d,Z(U.uniform(0,180))@Y(U.uniform(-31,21)))
    for y in [29,49]:
        G.cyl((22.9,y,0),(22.9,y,10.2),.083,'steel',14)
        G.cyl((22.9,y,.02),(22.9,y,.89),.214,'steel',14)
        for side in [-1,1]:
            G.bar((22.9,y,10.1),(22.9+side*2,y,11.22),.137,'steel')
            G.box((22.9+side*2,y,11.22),(.89,.38,.19),'steel')
            G.box((22.9+side*2,y,11.13),(.77,.36,.084),'strobe')
            q=lamp('Sodium vapour',(.88,.70,.44),7904,.32,.78,'SPOT')
            q.data.spot_size=1.48;q.data.spot_blend=.8
            look(q,(22.9+side*2,y,11.04),(23+side*6,y+2,.1));active(q,254,313)
    active(G.finish('Median • street lanterns',.019),254,313)
    # The camera passes an elevated walkway at the level of the mech's neck.
    G=Batch()
    for y in [-33,-51,-79,-93]:
        G.box((24,y,66),(.45,.283,28),'steel')
    for z in [59.3,61.6]:
        G.box((24,-57,z),(.37,90,.14),'trim')
    bars=G.finish('Raised parapet • steel',.037);active(bars,314,432)
    for i,y in enumerate([-29,-44,-51,-58,-62,-68,-81,-93]):
        G=Batch()
        col=['amber','pearl','office','ice','hot','moon','amber','office'][i]
        G.box((-27.8,y,73.11),(.18,5.84,3.42),'night')
        for k in range(6):
            G.box((-27.7,y-2.25+.82*k,73.41),(.088,.55,1.17 if k%2 else 1.94),col)
            G.box((-27.7,y-2.15+.82*k,72.03),(.08,.58,.08),'trim')
        active(G.finish('Rainlight • bays'),314,432)
    for n,(p,t,col,w) in enumerate([((11,-54,58),(0,-52,69),(1,.074,.006),37800),((3,-72,77),(0,-58,71),(1,.79,.49),16750),((16,-82,69),(1,-77,69),(.77,.85,1),6820),((5,-109,17),(5,-103,.1),(.088,.38,1),8600)]):
        q=lamp('Passing light',col,w,(7,1.97),.244)
        look(q,p,t);active(q,314 if n<3 else 433,432 if n<3 else 523)
last_lights()
# Distant backlight, blue vapour over the rim and flying aggregate.
def touchdown():
    for x,y,z,col,power in [(-20,-47,62,(.27,.71,1),690000),(12,-92,11,(.24,.082,1),107500)]:
        q=lamp('Impact flood',col,power,(7,14),.42)
        look(q,(x,y,z),(0,-72,27))
        active(q,639,720)
        for j,w in [(639,1),(644,.82),(652,.55),(679,.21 if x>0 else .64),(696,.17 if x>0 else .89),(720,.07 if x>0 else 1.09)]:
            q.data.energy=w*power;key(q.data,j,'energy')
    D=Batch();rg=random.Random(422)
    for i in range(110):
        x,y,z=rg.uniform(-22,22),rg.uniform(-13,13),rg.uniform(-20,19)
        r=rg.uniform(.016,.27)
        D.add([(x,y,z),(x+r*.4,y+r,z+r*.3),(x-r*.91,y+.2*r,z+.45*r),(x-r*.8,y-r*.5,z+r*1.09)],[(2,1,0),(0,1,3),(1,2,3),(2,0,3)],'granite' if i%4 else 'trim')
    o=D.finish('Breach • loose aggregate');active(o,639,691)
    for j in range(639,693,2):
        t=(j-639)/24
        drift(o,j,(6,-94-3*t,9.2+51*t-30*t*t),(.35+t*.69,)*3)
        o.rotation_euler.z=.7*t;key(o,j,'rotation_euler')
touchdown()
# A foreground commuter crossing at the upper level isolates the neck
# against the distant street for a short white-out at 16.2 seconds.
def crossing():
    G=Batch()
    for y in (-4,4):
        G.box((0,y,1.75),(.26,.29,5.1),'steel')
        G.box((.16,y,2.61),(.046,.025,2.25),'trim')
    G.box((0,0,-1.6),(.23,8.0,3.21),'steel')
    for z in (.06,1.19,4.4):G.box((0,0,z),(.17,8.5,.174),'night')
    G.box((0,0,4.54),(.27,8.5,.13),'steel')
    tr=G.finish('Passing tram',.014);active(tr,376,407)
    for j,y in [(376,-55),(386,-66.14),(392,-70.86),(406,-84.65)]:
        tr.location=(24,y,68.46);key(tr,j,'location')
    q=lamp('Pylon flare',(.97,.89,.62),10800,(1.87,.81),.43)
    look(q,(9,-74.9,71.23),(27,-70.5,69))
    for j,w in [(1,0),(384,0),(389,32000),(391,71000),(395,11000),(402,0)]:
        q.data.energy=w;key(q.data,j,'energy')
    # Shallow irregular standing water, a lip of wet concrete, and a reflection card
    # on the far apron, visible specularly only.
    g,p=mat('Pool',(.004,.012,.016),.12,.065)
    p.inputs['Coat Weight'].default_value=1;p.inputs['Coat IOR'].default_value=1.333
    p.inputs['Coat Roughness'].default_value=.035
    tc=g.nodes.new('ShaderNodeNewGeometry');tc.location=(-930,50)
    vec=g.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(18,4,1);vec.location=(-704,-50)
    g.links.new(tc.outputs[0],vec.inputs[0])
    T=g.nodes.new('ShaderNodeTexNoise');T.inputs['Scale'].default_value=1.61;T.inputs['Detail'].default_value=5;T.location=(-486,65)
    g.links.new(vec.outputs[0],T.inputs[0])
    B=g.nodes.new('ShaderNodeBump');B.inputs['Distance'].default_value=.015;B.inputs['Strength'].default_value=.33;B.location=(-260,-240)
    g.links.new(T.outputs[0],B.inputs['Height'])
    for keyname in ['Normal','Coat Normal']:g.links.new(B.outputs['Normal'],p.inputs[keyname])
    G=Batch();G.box((19,-104.3,.012),(10.7,17.2,.028),'Pool')
    for x in [18.69,18.76,20.44,21.41]:G.box((x,-104.3,.036),(.035,17.2,.022),'steel')
    active(G.finish('Quay • drainage'),433,523)
    G=Batch()
    for k in range(4):G.box((7,-109.4+k*1.06,1.7),(.25,.96,2.1),'moon')
    card=G.finish('Apron reflection');card.visible_camera=False;card.visible_shadow=False;card.visible_diffuse=False;active(card,433,523)
crossing()
# Keep the finite street set behind the moving salvage camera on this reverse.
for section in [ward, next(o for o in city.objects if o.name.startswith('VD / Rain palms and gantries'))]:
    for frame,off in [(253,0),(254,26.8),(313,26.8),(314,0)]:
        section.location.y=off;key(section,frame,'location')
    for curve in section.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        if curve.data_path=='location':
            for p in curve.keyframe_points:p.interpolation='CONSTANT'
