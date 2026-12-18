# Per-shot rigid action. All existing mesh data and paint remains linked.
cuts=[1,135,186,254,314,433,524,589,629,639,680,721]
for o in [obj(k) for k in ['Spine','Torso','Bridge','Lead.Thigh','Lead.Shin','Lead.Keel','Aft.Thigh','Aft.Shin','Aft.Keel','Port.Mantle','Starboard.Mantle','Port.Humerus','Starboard.Humerus','Port.Gauntlet','Starboard.Gauntlet']]:
    reset(o);o.rotation_mode='QUATERNION'
def quat(o,q,j):
    if o.rotation_quaternion.dot(q)<0:q.negate()
    o.rotation_quaternion=q;key(o,j,'rotation_quaternion')
def plant(n,hip,ankle,tilt,j,side):
    a=obj(n+'.Thigh');d=obj(n+'.Shin');e=obj(n+'.Keel')
    v=ankle-hip-a.location
    L=v.length;unit=v.normalized();upper=d.location;lower=e.location
    p=V((side*.14,-1,0));p=(p-unit*p.dot(unit)).normalized()
    c=max(-1,min(1,(L*L+upper.length_squared-lower.length_squared)/(2*L*upper.length)))
    k=upper.length*(unit*c+p*sqrt(1-c*c))
    u=upper.rotation_difference(k);l=lower.rotation_difference(v-k)
    quat(a,u,j);quat(d,u.inverted()@l,j);quat(e,l.inverted()@X(tilt),j)
def actor(t,j):
    flight=524<=j<639
    down=t>=26.57
    if not flight and not down:
        # Feet spaced 22 m apart. First double-support hold, then alternating 44 m steps.
        cycle=(t-2.53)/2.77
        if 433<=j<=523:cycle=5.953+.71*(j-433)/91
        ph=max(0,cycle);u=ph%1;n=int(ph)
        y=43-22*ph+1.41*sin(2*pi*u)+5.4*(1-E(t,0,2.53))
        press=(E(u,0,.15)-E(u,.15,.48)) if ph>1 else 0
        h=45.46-2.87*press+1.44*sin(u*pi)-2.45*(E(t,1.84,2.67)-E(t,2.67,3.49))
        hip=V((2.86*sin(pi*ph)+.72*sin(t*2.08),y,h))
        if j<135:
            # Load the planted leg, bring the advancing knee inward and transfer across the foot.
            hip.x+=1.98*(E(t,1.82,2.48)-E(t,2.56,3.64))-3.38*E(t,3.58,5.33)
            hip.z-=1.69*(E(t,4.82,5.25)-E(t,5.25,5.64))
        yaw=-10.7*cos(pi*ph-.4)+4*sin(t*2.41)+6
        tilt=5+4.6*press+6*E(t,9.5,11.42)+3*(E(t,1.8,2.94)-E(t,2.94,3.41))
        rib=Z(yaw)@X(tilt)@Y(-3.2*sin(pi*ph))
        rot=Q();neck=X(-5+6*press)@Z(-yaw*.77+9*sin(t*1.12))
        tow=E(t,9.63,10.46)
        for side,nm in [(-1,'Lead'),(1,'Aft')]:
            moving=side==(-1 if n%2==0 else 1)
            stride=E(u,.096,.98) if moving else .5
            lift=sin(pi*E(u,.016,1))**.87 if moving else 0
            if n==0 and moving:lift+=.59*(1-E(t,0,1.16))
            heel=15*sin(u*2*pi)*lift
            at=V((side*(10.5+.85*lift),54-22*n-44*stride,6.42+(13.9 if n==0 else 8.24)*lift))
            if j<135:
                if side<0:
                    at.x+=1.61+3.63*E(t,2.48,3.84)-1.87*E(t,4.16,5.18)
                    at.y+=2.56*E(t,3.68,5.19)
                    at.z+=4.36*(E(t,2.46,3.24)-E(t,3.83,4.94))
                    heel-=14*(E(t,2.55,3.26)-E(t,3.65,4.91))
                else:at.x-=1.43
            plant(nm,hip,at,heel,j,side)
    elif flight:
        f=t-21.8
        hip=V((0,-42,1480-42*f-12*f*f))
        glide=E(f,.09,2.75)
        rot=Z(-11+26*glide)@Y(21-27*glide)@X(-10+63*glide)
        if t>=24.5:
            lerp=E(t,24.5,26.07)
            rot=Z(15+16*sin(lerp*pi)-5*lerp)@X(53-52*lerp)@Y(-6+14*lerp)
        if t>=26:rot=Z(18*(26.57-t))@X(21*(t-26))@Y(14*(26.57-t))
        rib=Z(-13+17*cos(3*f))@X(13+9*sin(f*2.4));neck=X(-13)@Z(-16*cos(1.2*t));tow=0
        for side,nm in [(-1,'Lead'),(1,'Aft')]:
            if j<=628:
                lag=E(f,.56+.23*side,2.71+.18*side)
                deploy=E(j,589,627)
                qa=Y(-side*(12+4*sin(1.6*f)))@X((-13-8*side)-lag*(6+2*side))
                qb=Y(-side*(18+11*sin(2*f)))@X(-20+side*31*cos(2.17*f))
                quat(obj(nm+'.Thigh'),qa.slerp(qb,deploy),j)
                quat(obj(nm+'.Shin'),X(((32+17*side)+lag*(29-12*side))*(1-deploy)+deploy*(44+side*32*cos(f*2.17))),j)
                quat(obj(nm+'.Keel'),X(6+lag*8+side*8-deploy*(13+lag*8)),j)
                continue
            quat(obj(nm+'.Thigh'),Y(-side*(18+11*sin(2*f)))@X(-20+side*31*cos(2.17*f)),j)
            quat(obj(nm+'.Shin'),X(44+side*32*cos(f*2.17)),j);quat(obj(nm+'.Keel'),X(-7+side*8),j)
    else:
        lift=E(t,27.12,30.22)
        hip=V((3-4*lift,-64,25.3-3.4*(E(t,26.57,26.83)-E(t,26.83,27.34))+19.3*lift))
        rot=Q();rib=Z(-9+14*lift)@X(57-51*lift)@Y(14-11*lift);neck=X(-25+20*lift)@Z(-11+19*lift);tow=0
        for side,nm in [(-1,'Lead'),(1,'Aft')]:
            plant(nm,hip,V((side*13,-64+side*12,6.42)),0,j,side)
    spine=obj('Spine');spine.location=hip-spine.delta_location;key(spine,j,'location');quat(spine,rot,j)
    quat(obj('Torso'),rib,j);bridge=obj('Bridge');bridge.location=(0,-3.33,16.74);quat(bridge,neck,j)
    base=hip+rot@obj('Torso').location;aim=rot@rib
    face=base+aim@(bridge.location+neck@V((0,-4.25,2.56)));core=base+aim@obj('Turbine').location
    for side,name in [(-1,'Port'),(1,'Starboard')]:
        if flight:
            arc=55+side*20+18*cos(t*3.42)
            arm=Y(-side*arc)@X(-24+29*cos(t*4.1+side))
            elbow=X(-41-20*sin(t*2.6+side))
            if j<=628:
                old_arm,old_elbow=arm,elbow
                ang=E(f,.12+.22*side,2.23+.43*side)
                arm=Y(-side*(82-31*side+11*ang))@X(-9-18*cos(f*2.17+side))
                elbow=X(-36+9*side-13*sin(f*2.04))
                arm=arm.slerp(old_arm,E(j,589,627));elbow=elbow.slerp(old_elbow,E(j,589,627))
        elif down:
            arc=16-11*lift
            arm=X(-50*(1-lift))@Y(-side*arc)@X(-7+side*11)
            elbow=X(-23+15*lift)
        else:
            angle=side*27*sin(ph*pi+.23)+7
            if side>0:angle=angle*(1-tow)+tow*24.5
            arc=4+2.5*cos(2*t)+tow*(5 if side>0 else 0)
            arm=Y(-side*arc)@X(angle)
            elbow=X(-6-13*max(0,-sin(ph*pi)*side)-38*E(t,.12,.91)*(1-E(t,1.14,2.25))*(side>0))
            if side>0:elbow=elbow.slerp(X(3.5),tow)
        a=obj(name+'.Humerus');g=obj(name+'.Gauntlet')
        quat(a,arm,j);quat(g,elbow,j);quat(obj(name+'.Mantle'),Q().slerp(arm,.58),j)
        if side>0:hand=base+aim@(a.location+arm@(g.location+elbow@V((2.3,-8.3,-15.1))))
    return hip,face,core,hand,aim,rot,neck
# Reuse the yard service vessel, enlarged to a salvage tug. Local +X is the bow.
hull=b.objects['Line boat 18 m'].copy();hull.name='VD / Salvage 41';city.objects.link(hull);reset(hull)
hull.data=hull.data.copy()
for v in hull.data.vertices:v.co=Z(11)@(v.co-V((-67,101,.17)))
hull.scale=(4.83,1.64,2.79);hull.rotation_mode='QUATERNION'
# Bridge, quarterdeck and rigging, coordinates in metres along ship's centreline.
# Compress the wheelhouse, preserving the height of the rail.
for v in hull.data.vertices:
    if v.co.z>2.25:v.co.z=2.25+(v.co.z-2.25)*.46
def rig_salvage():
    G=Batch();box=G.box;rail=G.bar;pipe=G.cyl
    for d in [-1,1]:
        for x in range(-12,18,3):
            box((x,d*7.8,8.72),(1.98,.27,1.45),'steel')
            box((x,d*7.969,8.72),(1.74,.083,1.21),'office' if x in (-6,0,12) and d==1 else 'glass')
            rail((x,d*8.05,8.06),(x,d*8.05,9.39),.072,'trim')
        box((2.3,d*7.75,10.56),(31.5,.84,.25),'trim')
        box((2.3,d*7.8,10.18),(31.5,.32,.37),'signal')
        for x in range(-12,18,5):
            pipe((x,d*7.91,6.1),(x,d*7.75,10.4),.078,'trim')
            rail((x,d*10.3,6.2),(x,d*8.1,10.45),.111,'steel')
        for x in range(-4,18,2):
            if d==1:
                box((x,d*6.16,14.43),(1.92,.33,2.69),'steel',X(-4*d))
                box((x,d*6.337,14.43),(1.66,.091,2.42),'office' if x in (-2,0,14) else 'glass',X(-4*d))
                box((x,d*6.403,15.53),(1.58,.033,.093),'amber' if x==0 else 'trim')
            rail((x,d*7.07,17),(x,d*7.07,18.21),.067,'trim')
        for x in range(-35,36,3):
            rail((x,d*10.98,6.1),(x,d*10.98,7.72),.078,'trim')
            if x%2==0:rail((x,d*10.78,6.1),(x+1.78,d*10.78,7.72),.067,'trim')
        for z in [6.78,7.7]:rail((-35,d*10.98,z),(36,d*10.98,z),.083,'trim')
        for z in [17.54,18.21]:rail((-4,d*7.07,z),(16,d*7.07,z),.061,'trim')
        box((7,d*6.747,16.33),(24,.47,.36),'steel')
        for x in [-24,-15,28,33]:
            pipe((x,d*8.6,6.1),(x,d*8.6,7.9),.49,'night',16);pipe((x,d*8.6,7.89),(x,d*8.6,8.16),.67,'trim',16)
        x=-11.64
        pipe((x,d*4.51,10),(x-1.28,d*4.51,18.5),1.52,'steel',16)
        pipe((x-1.28,d*4.51,18.5),(x-1.42,d*4.51,19.48),1.56,'signal',16)
        pipe((x-1.42,d*4.51,19.48),(x-1.59,d*4.51,20.35),1.54,'night',16)
        for x in [-20.1,-19.26]:rail((x,d*7.8,6.13),(x,d*7.8,10.55),.076,'trim')
        for j in range(12):rail((-20.14,d*7.8,6.48+.359*j),(-19.22,d*7.8,6.48+.359*j),.058,'steel')
        rail((-34,d*6,6.2),(.72,0,27.64),.047,'steel')
        rail((34,d*6,6.2),(.72,0,26.18),.047,'steel')
        for x in [-4,12,17]:pipe((x,d*5.91,17),(x,d*5.91,21.32+.09*x),.054,'trim')
    for x in [-28.3,-23.2]:
        box((x,0,7.38),(4.75,10,2.59),'steel')
        for j in range(8):box((x-2.07+.585*j,0,8.68),(.108,9.85,.133),'trim')
    box((.6,0,25.5),(.82,9.12,.39),'trim')
    box((.6,0,27.62),(.82,5.14,.53),'steel')
    G.v=[(v[0]/4.83,v[1]/3.41,(min(v[2],6.27)+.46*max(0,v[2]-6.27))/2.79) for v in G.v]
    det=G.finish('Tug | pilothouse and winches',.006)
    det.parent=hull
    return det
tug_fit=rig_salvage()
def vessel(t,j,p):
    yaw=-79+1.4*sin(3*t)
    pitch=math.asin(max(.08,min(.8,(p.z-10.61)/78.65)))
    a=Z(yaw)@Y(-math.degrees(pitch))@X(1.25*sin(t*6))
    hull.location=p-a@V((42.1,0,6.53));quat(hull,a,j);key(hull,j,'location')
    for k in ['hide_render','hide_viewport']:
        for group in [hull,tug_fit]:setattr(group,k,not (254<=j<524));key(group,j,k)
    return hull.location+a@V((-35,0,-4))
# Quay bollards and foreground service bridge
B=Batch()
for z in [0,5.7,8.1]:
    B.box((42,-55,z+64.5),(1.21,97,.42 if z<8 else .18),'steel')
for k in range(18):
    B.box((42,-101+k*5.8,64),(.63,.56,21),'steel')
    if k%3==0:B.box((41.6,-101+k*5.8,68),(.27,.66,1.34),'amber')
for k in range(10):
    x=19.58;y=-103.86+(k-5)*7.35
    B.cyl((x,y,0),(x,y,3.18),.5,'steel',16);B.cyl((x,y,3.02),(x,y,3.24),.61,'trim',16)
B.finish('Dock hardware',.047)
