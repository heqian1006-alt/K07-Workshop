# Tow: reconstruct the skyline, boom height and contact patch from two screen landmarks.
def rescue():
    for ob in list(city.objects):
        if ob.name.startswith(('VD / Street architecture','VD / Rain palms','VD / North piers','VD / Median • street lanterns','VD / Saloon','VD / SUV','VD / Taxi','VD / Van','VD / GT','VD / Sodium vapour','VD / Gutter plume','VD / Brake','VD / Arc','VD / Distant thunder.001')):exclude(ob,633,782)
    for j in [633,782]:
        hull.scale.y=.977;key(hull,j,'scale')
    G=Batch();G.box((13,34,-.41),(134,302,.82),'macadam')
    U=random.Random(42)
    for row in [-.37,.37]:
        for k in range(45):
            G.box((16.82+row,-24+k*3.45,.147),(.41,3.43,.3),'granite')
            G.box((16.82+row,-24+k*3.45,.224),(.428,3.21,.044),'gold')
    for k in range(410):
        x=U.uniform(-2,21);y=U.uniform(27,90);r=U.uniform(.023,.5)
        G.box((x,y,r*.16),(.91*r,1.2*r,.52*r),U.choice(['night','granite','trim']),Z(U.uniform(0,180))@Y(U.uniform(-40,40)))
    fixed(G.finish('Low quay • scattered asphalt'),633,782)
    for x,y,h in [(15.5,65,10.3),(16.7,23,11.27),(17,-7,12.11),(17,-35,10.98)]:
        D=Batch()
        D.cyl((x,y,0),(x,y,h),.088,'steel',12)
        D.cyl((x,y,.15),(x,y,.86),.19,'steel',12)
        for side in [-1,1]:
            D.bar((x,y,h-.83),(x+side*2.64,y,h),.093,'steel')
            D.box((x+2.87*side,y,h),(.897,.33,.125),'nickel')
            D.box((x+2.87*side,y,h-.08),(.848,.31,.052),'pearl')
            q=practical('Tungsten through rain',(x+side*2.94,y,h-.19),(x+side*3.84,y+1,.06),(1,.78,.461),860,(.6,.22),633,782,.86)
        fixed(D.finish('Paired flood standards',.019),633,782)
    for x,y,h in [(24.57,62,7.26),(22.98,32,6.46),(22.5,-1,7.4),(22.9,-18,7.4)]:
        G=Batch()
        def point(t):return V((x-.38*t*t,y+.37*t,h*t))
        for i in range(19):G.cyl(point(i/19),point((i+1)/19),.18-.049*i/19,'granite',7)
        for k in range(31):
            d=V((sin(k*2.4),cos(k*2.4),0));across=V((d.y,-d.x,0))
            l=U.uniform(1.26,2.78);drop=U.uniform(.79,2.15)
            def v(u):return point(1)+l*(d*u+V((-.13*u*u,.056*u*u,1.03*u-drop*u*u)))
            for a in range(15):
                u=a/15;G.bar(v(u),v(u+.07),.028,'leaf')
                for side in [-1,1]:
                    w=side*(.35*sin(pi*u)**.6+.049)
                    G.add([v(u),v(u+.083),v(u+.16)+w*across+V((0,0,-.17)),v(u+.116)+w*across+V((0,0,-.23))],[(0,1,3),(1,2,3)],'leaf')
        fixed(G.finish('Bent palms • foreland'),633,782)
    for x,y in [(17.4,25),(12.8,47),(23.6,-9)]:
        ob=cars[3].copy();city.objects.link(ob);ob.animation_data_clear();park(ob,x,y,11+U.uniform(-35,35));fixed(ob,633,782)
    for o in list(city.objects):
        if o.name.startswith(('VD / Distant thunder','VD / Hull flare')):o.data.energy*=.31
    for name in ['Hadal • carapace','Hadal • mandibles']:
        animal=sceneobj(name)
        animal.delta_location.x=-8.69
        animal.delta_location.y=4.
    pulse=practical('Hadal • blue backlight',(17,-118,37),(10,-92,25),(.24,.64,1),303000,(18,7),633,782,.57)
    practical('Hadal • top bounce',(21,-71,47),(9,-91,37),(.35,.61,1),61300,(17,11),633,782,.21)
    rime=mist('Slipstream • wheel spray',cloud('Bight',(.19,.39,.51),(.035,.136,.24),.015,.041));fixed(rime,633,782)
    for j in range(633,783,5):
        u=(j-633)/149
        drift(rime,j,(-3,-2-17*u,23),(21,15,26))
    for name,factor in [('Lightning',.161),('Foundry',.29),('Bounce',.265),('Arc Blue',.14),('Underwater',.35)]:
        for fc in fcset(sceneobj(name).data):
            if fc.data_path!='energy':continue
            for k in fc.keyframe_points:
                if 633<=k.co.x<=782:
                    k.co.y*=factor;k.handle_left.y*=factor;k.handle_right.y*=factor
            fc.update()
    for j in [633,782]:
        hull.scale.z=2.2;key(hull,j,'scale')
    for j in [632,783]:
        hull.scale.z=2.79;key(hull,j,'scale')
    D=Batch()
    for d in [-1,1]:
        for v in range(-29,26,4):
            D.box((v/4.83,d*2.94,2.119),(.71,.065,.079),'night')
            D.cyl((v/4.83,d*2.96,1.99),(v/4.83,d*3.03,2.02),.057,'amber',12)
    o=fixed(D.finish('Quarterdeck lights'),633,782);o.parent=hull
    steam2=mist('Stern • salt mist',cloud('Hot friction',(.51,.38,.22),(.49,.233,.045),.094,.114));fixed(steam2,633,782)
    horizon2=mist('Cold upstream',cloud('Heavy rainfall',(.29,.48,.68),(.024,.059,.112),.019,.009))
    fixed(horizon2,633,782);horizon2.location=(4,-50,51);horizon2.scale=(99,54,76)
    wash=practical('Wet backsplash',(24,38,30),(7,43,5),(1,.51,.195),4600,(6,15),633,782,.6)
    sky=practical('Aerial reflected light',(0,-3,88),(5,41,6),(.38,.76,1),94000,(18,12),633,782,.71)
    firekeys(sky,[(633,29000),(680,52000),(702,40000),(729,41000),(742,140000),(750,119000),(782,85000)])
    def values(o,k):
        ff=sorted([c for c in fcset(o)if c.data_path==k],key=lambda c:c.array_index)
        return lambda j:[c.evaluate(j) for c in ff]
    H=values(hull,'location');R=values(hull,'rotation_quaternion')
    for j in range(633,783):
        u=(j-633)/149;f=(j-1)*.5
        origin=V(H(j));rot=Q(R(j)).normalized()
        hand=origin+rot@V((42.1,0,6.53));drag=origin+rot@V((-35,0,-4))
        p=drag+V((19.43-6.18*u,78.3-11.1*u,0));p.z=1.64+.13*sin(4.31*u)
        # Fast forward parallax against a gradual yaw of the hull. Horizon remains level.
        x1,y1,x2,y2=smoothrow([(316,.119,.222,.829,.873),(328,.147,.19,.941,.889),(345,.171,.157,1.017,.851),(356,.176,.141,1.023,.875),(371,.131,.246,.931,.907),(390.5,.132,.282,.861,.93)],f)
        x1+=.026*(1-u);y1+=.019+.029*sin(u*pi);x2-=.046
        def basis(x,y):
            i=x.normalized();k=i.cross(y).normalized();return M([i,k.cross(i),k]).transposed()
        ang=(hand-p).angle(drag-p)
        lo,hi=8,140
        for _ in range(14):
            l=(lo+hi)*.5
            v1,v2=[V(((xx-.5)*20.25/l,(.5-yy)*36/l,-1)).normalized() for xx,yy in [(x1,y1),(x2,y2)]]
            if v1.angle(v2)>ang:lo=l
            else:hi=l
        q=(basis(hand-p,drag-p)@basis(v1,v2).transposed()).to_quaternion()@Z(.17*sin(u*15)+.071*sin(u*42))
        markcam(j,p,q,l,(p-origin).length*.94,.81)
        drift(steam2,j,drag+V((3,-8,3.61)),(12+3*sin(7*u),22,9.7+7*E(u,.24,.79)))
        blast.data.energy=2200+800*sin(u*32);key(blast.data,j,'energy')
        tuglight.data.energy=1900;key(tuglight.data,j,'energy')
    smoothcam(633,782,[cam,cam.data])
rescue()
s.frame_set(671)
