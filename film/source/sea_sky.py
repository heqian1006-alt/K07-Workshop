# Blue-hour storm front. Keep a slit of last light beneath the bank of cloud.
def sky_sea():
    g,p=mat('Shelf cloud',(.1,.1,.1),0,.8);g.nodes.clear()
    def node(t,x,y):
        a=g.nodes.new('ShaderNode'+t);a.location=(x,y);return a
    def L(out,n,k):g.links.new(out,n.inputs[k])
    def expr(op,a,b,x,y):
        n=node('Math',x,y);n.operation=op;L(a,n,0)
        if type(b)==float:n.inputs[1].default_value=b
        else:L(b,n,1)
        return n.outputs[0]
    co=node('TexCoord',-1810,100)
    tc=node('SeparateXYZ',-1600,520);L(co.outputs[0],tc,0)
    def fBm(ch,span,u,y,det):
        a=node('VectorMath',-1610,y);a.operation='MULTIPLY';a.inputs[1].default_value=(*span,);L(co.outputs[0],a,0)
        n=node('TexNoise',-1320,y);n.inputs['Scale'].default_value=u;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=.66;n.inputs['Distortion'].default_value=.34
        L(a.outputs[0],n,0);return expr('SUBTRACT',n.outputs[0],.5,-1060,y)
    low=fBm(1,(1,.03,1.93),7.5,-80,7)
    high=fBm(1,(1,.03,1.25),26,-560,5)
    h=expr('ADD',tc.outputs[2],expr('MULTIPLY',low,.212,-831,40),-646,448)
    z=expr('ADD',h,expr('MULTIPLY',high,.053,-842,-278),-406,423)
    a=node('ValToRGB',-178,460);L(z,a,0)
    r=a.color_ramp;r.elements.remove(r.elements[1])
    for i,(pos,c) in enumerate([(0,(.025,.055,.086)),(.059,(.135,.29,.51)),(.084,(.73,1.24,1.78)),(.10,(2.13,2.18,2.06)),(.116,(.72,1.29,1.84)),(.17,(.146,.32,.51)),(.216,(.051,.103,.192)),(.282,(.192,.314,.525)),(.446,(.014,.032,.072)),(.497,(.069,.125,.22)),(.696,(.038,.059,.102)),(1,(.011,.023,.057))]):
        el=r.elements.new(pos)if i else r.elements[0];el.position=pos;el.color=(*c,1)
    x=expr('SUBTRACT',tc.outputs[0],.49,-840,680)
    x=expr('ABSOLUTE',x,0.,-608,730)
    pm=node('MapRange',-322,802);L(x,pm,0);pm.inputs[1].default_value=.0;pm.inputs[2].default_value=.205;pm.inputs[3].default_value=1.93;pm.inputs[4].default_value=.29
    e=node('Emission',236,227);L(a.outputs[0],e,0);L(pm.outputs[0],e,1)
    L(e.outputs[0],node('OutputMaterial',472,195),0)
    P=Batch();P.add([ws(-923,418,-46),ws(923,418,-46),ws(923,418,792),ws(-923,418,792)],[(0,1,2,3)],'Shelf cloud')
    sky=only_water(P.finish('Wild sky'));sky.visible_shadow=False;sky.visible_diffuse=False
    # Distant black headlands recede into the haze.
    from mathutils import noise
    for j in range(2):
        m='Haze ridge '+str(j);mat(m,[(.024,.062,.099),(.014,.034,.058)][j],.1,.6,.94)
        g=Batch();v=[];f=[]
        for i in range(801):
            x=(i-400)*1.05
            z=13+4*(1-j)+min(47,abs(x+26)/4.7)*(.49+.45*noise.fractal(V((x*.024,4.2,j+.045)),.9,2.15,6))
            v.extend([ws(x,285-74*j,-10),ws(x,285-74*j,z)])
            if i:f.append((2*i-2,2*i,2*i+1,2*i-1))
        g.add(v,f,m);only_water(g.finish('Headlands '+str(j)))
    for name,pos,at,col,energy,span,scatter in [
        ('Sunbreak',(-59,62,61),(0,0,32),(.47,.77,1),1540000,(29,21),.15),
        ('Starboard rim',(58,6,81),(1,-19,45),(1,.81,.58),904000,(12,42),.12),
        ('Cloud bounce',(-27,-71,102),(0,-14,59),(.45,.66,.93),158000,(52,29),.028),
        ('Sea bounce',(2,-51,22),(0,-8,52),(.29,.45,.68),41500,(36,8),.039),
        ('Horizon',(13,145,44),(0,-24,2),(.54,.81,1),759000,(66,10),.29),
        ('Photoflood',(42,-42,48),(0,-12,55),(1,.29,.074),164000,(6,6),.09)]:
        o=only_water(lamp(name,col,energy,span,scatter));look(o,ws(*pos),ws(*at))
        if name in ('Sunbreak','Starboard rim','Horizon'):
            for f,k in [(1519,1.8),(1527,1.02),(1594,.96),(1655,1),(1658,2.1),(1664,1.29),(1668,2.57),(1684,1),(1800,.81)]:
                o.data.energy=k*energy;key(o.data,f,'energy')
    g=Batch();R1=random.Random(17)
    for i in range(490):
        x=R1.uniform(-263,246)
        if R1.random()<.53 and -29<x<41:continue
        g.box(ws(x,190+R1.uniform(-10,10),R1.uniform(10.6,14.4)),(R1.uniform(.24,.98),.12,.22),R1.choice(['pearl','amber','amber','moon','sodium']))
    only_water(g.finish('Anchorage • far lights'))
    for sign in (-1,1):
        P=Batch()
        x=sign*52;y=47+sign*13
        def block(dx,z,w,h,m):P.box(ws(x+dx,y,z),(w,6,h),m)
        block(0,11.6,34,3.3,'night');block(5,14,13,3.4,'steel');block(6,16.4,8,1.66,'granite')
        for i in range(6):P.box(ws(x+3+i*1.13,y-3.21,16.23),(.78,.2,.62),'pearl'if i%4 else 'moon')
        for dx in [7,-9]:
            P.cyl(ws(x+dx,y,13),ws(x+dx,y,25),.143,'night')
            P.box(ws(x+dx,y,25),(.32,.35,.28),'red')
            P.bar(ws(x+dx,y,23),ws(x+dx-5,y,13),.066,'steel')
            P.bar(ws(x+dx,y,23),ws(x+dx+5,y,13),.066,'steel')
            P.box(ws(x+dx,y-.7,21),(.63,.5,.43),'strobe')
        only_water(P.finish('Rescue tug'))
sky_sea()
