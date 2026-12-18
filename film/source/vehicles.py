# Each coachwork family has its own beltline, roof, wheelbase and light cluster.
def motor(kind,paint,index):
    G=Batch()
    van=kind=='Van';suv=kind=='SUV';taxi=kind=='Taxi';coupe=kind=='GT'
    W,L,H,baseZ,r,wb,tail,nose,deck={
        'Van':(1.02,2.78,2.48,1.26,.392,1.82,-2.62,1.91,1.25),
        'SUV':(1.0,2.46,1.86,1.02,.43,1.51,-2.32,1.39,.88),
        'Taxi':(.90,2.36,1.51,.91,.34,1.42,-1.74,1.33,.67),
        'Saloon':(.943,2.52,1.46,.995,.364,1.50,-1.82,1.39,.652),
        'GT':(.984,2.27,1.29,.824,.363,1.36,-1.91,1.31,.62)}[kind]
    box=G.box;bar=G.bar;cyl=G.cyl
    def loop(z,w,rear,front,rad,crown):
        vs=[]
        for x,y,a in [(w-rad,front-rad,0),(-w+rad,front-rad,90),(-w+rad,rear+rad,180),(w-rad,rear+rad,270)]:
            for k in range(5):
                th=radians(a+22.5*k)
                vs.append((x+rad*cos(th),y+rad*sin(th),z+(crown if k in (2,3) else 0)))
        return vs
    def shell(rows,ms):
        vs=[v for row in rows for v in loop(*row)]
        for k,m in enumerate(ms):
            a=k*20;G.add(vs[a:a+40],[(u,(u+1)%20,(u+1)%20+20,u+20) for u in range(20)],m)
        G.add(vs[-20:],[tuple(range(20))],ms[-1])
    w=W
    # Suspended lower body and wrap-around rear bumper
    shell([(.195,.795*w,-L+.19,L-.21,.18,0),(.264,.896*w,-L+.057,L-.10,.154,0),(.41,.913*w,-L,L,.191,0),(.61,.944*w,-L+.024,L-.032,.224,.012),(baseZ-.124,.993*w,-L+.051,L-.103,.217,0),(baseZ-.048,w*.966,-L+.09,L-.17,.215,.012),(baseZ,w*.914,-L+.15,L-.23,.24,0)],['nitrile',paint,paint,paint,paint,paint])
    # Curved roof and dark glazing
    reartop=tail+(.12 if van else .31 if suv else .88 if coupe else .707)
    fronttop=nose-(.55 if van else .68 if suv else .79)
    rw=.85*W if van else .766*W
    shell([(baseZ-.025,.92*w,tail-.075,nose+.044,.124,0),(baseZ+.035,.921*w,tail,nose,.105,0),(H-.12,rw+.031,reartop,fronttop,.114,0),(H-.058,rw,reartop+.034,fronttop-.054,.129,0),(H-.014,rw-.077,reartop+.081,fronttop-.102,.136,0),(H,rw-.22,reartop+.259,fronttop-.174,.14,0)],['nickel','cabglass',paint,paint,paint])
    for i in [-1,1]:
        for y,yt,m,d in [(nose,fronttop,paint,.083),(tail,reartop,paint,.139),(-.17,-.19,'night',.101)]:
            bar((i*(.922*w),y,baseZ),(i*rw,yt,H-.084),d,m)
        bar((i*.914*w,tail,baseZ+.035),(i*.914*w,nose,baseZ+.035),.028,'nickel')
        for y in [-.17,-1.18]:
            box((i*.99*w,y,baseZ-.114),(.043,.203,.04),'nickel')
        # rain gutters, door seams, mirrors
        for y in [-.173,1.066]:
            bar((i*.979*w,y,baseZ-.095),(i*.936*w,y,.423),.011,'night')
        bar((i*.90*w,nose-.211,baseZ+.042),(i*1.058*w,nose-.196,baseZ+.09),.057,'night')
        box((i*1.081*w,nose-.195,baseZ+.112),(.183,.208,.121),paint,Z(11*i))
        box((i*1.081*w,nose-.3,baseZ+.123),(.151,.016,.08),'cabglass',Z(11*i))
        if van or suv:bar((i*.69*w,reartop+.22,H+.03),(i*.69*w,fronttop-.079,H+.03),.059,'steel')
        for axle in [-wb,wb]:
            z=r+.013
            cyl((i*.74*w,axle,z),(i*1.003*w,axle,z),r,'nitrile',28)
            cyl((i*w,axle,z),(i*1.022*w,axle,z),r*.71,'steel',24)
            cyl((i*1.022*w,axle,z),(i*1.034*w,axle,z),r*.56,'night',24)
            cyl((i*1.034*w,axle,z),(i*1.05*w,axle,z),r*.21,'nickel',12)
            for n in range(8):
                a=n*pi/4
                bar((i*1.038*w,axle,z),(i*1.034*w,axle+r*.627*sin(a),z+r*.627*cos(a)),.032,'trim')
            for n in range(12):
                def arc(a):return (i*W*.994,axle+(r+.046)*cos(a),z+(r+.046)*sin(a))
                bar(arc(n*pi/12),arc((n+1)*pi/12),.052,'night' if suv else paint)
        # Rectangular headlight wells with round projector lenses, reflector strip and indicators
        box((i*.639*W,L-.048,deck),(.497,.113,.191),'cabglass',Z(i*8))
        for j in range(2):
            x=i*(.527+.162*j)*W
            cyl((x,L-.034,deck),(x,L+.014,deck),.073,'trim',16);cyl((x,L+.014,deck),(x,L+.024,deck),.039,'projector' if j==0 else 'fluor',16)
        box((i*.844*W,L-.029,deck),(.081,.103,.081),'indicator')
        box((i*.67*W,-L+.031,.379),(.218,.052,.026),'tail')
        cyl((i*.671*W,-L+.21,.242),(i*.671*W,-L-.013,.242),.065,'nickel',12)
        cyl((i*.671*W,-L,.242),(i*.671*W,-L-.016,.242),.052,'night',12)
        if van or suv:
            box((i*.825*W,-L+.084,baseZ-.12),(.169,.215,.47),'tail')
            for n in range(4):box((i*.836*W,-L-.033,baseZ-.257+n*.085),(.148,.033,.038),'brake' if n<3 else 'indicator')
        elif coupe:
            for k in range(2):
                x=i*(.51+.211*k)
                cyl((x,-L+.112,.647),(x,-L-.049,.647),.086,'tail',20)
                cyl((x,-L-.049,.647),(x,-L-.055,.647),.059,'brake',20)
        else:
            z=baseZ-.184
            box((i*.599,-L+.044,z),(.514,.12,.157),'tail')
            for k in range(3):box((i*.56,-L-.024,z+.036-k*.036),(.384,.032,.016),'brake')
            box((i*.8,-L-.011,z+.009),(.056,.025,.098),'indicator')
    box((0,-L+.031,.534),(.629,.102,.201),'night');box((0,-L-.024,.547),(.477,.021,.112),'plate')
    for k in [-3,-2,-1,0,1,2,3]:box((k*.052,-L-.038,.551),(.032,.005,.066),'steel')
    box((0,-L-.022,.445),(1.52,.03,.024),'trim')
    box((0,L-.035,.484),(.84,.096,.24),'night')
    for k in range(5):box((0,L+.021,.388+.047*k),(.81,.025,.011),'trim')
    if taxi:box((0,.039,H+.102),(.54,.294,.191),'sodium')
    if not van:box((0,reartop-.014,H-.139),(.29,.053,.024),'brake')
    return G.finish(kind+' '+str(index),.009)
cars=[motor(kind,col,i) for i,(kind,col) in enumerate([('Saloon','plum'),('SUV','pewter'),('Van','cream'),('GT','ink'),('Taxi','oxblood'),('Saloon','ink'),('SUV','cream')])]
def park(o,x,y,a):
    o.location=(x,y,0);o.rotation_euler.z=radians(a)
for o,(x,y,a) in zip(cars,[(-2.69,4.51,-30),(4.25,9.6,161),(-7.64,18.71,10),(1.31,20.92,-7),(-5.1,-6,13),(5.86,-10,166),(5.88,29.81,-4)]):
    park(o,x,y,a)
for i in range(32):
    d=(-1,1)[i%2]
    o=pick(cars).copy();city.objects.link(o)
    park(o,d*R(16.6,22.3),-129+14.9*(i//2)+R(-2,2),R(-13,13)+(180 if d>0 else 0))
    if o.location.y<-83 and d==1:o.location.x=26.5
    if o.location.y>28 and d==1:
        for j,flag in [(253,False),(254,True),(314,False)]:o.hide_render=flag;o.hide_viewport=flag;key(o,j,'hide_render','hide_viewport')
for n in ['Traffic','Median parking']:
    for ob in list(city.objects):
        if ob.name.startswith('VD / '+n):city.objects.unlink(ob)
