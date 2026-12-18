# Film clock in 30fps reference frames. The grounded foot remains fixed until toe-off.
def drive(f,j):
    events=[(-54,1,60),(14,-1,43),(65,1,27),(151,-1,-5.1),(230,1,-29.5),(304,-1,-55),(378,1,-76),(449,-1,-98)]
    i=next(k for k in range(len(events)-1) if events[k][0]<=f<events[k+1][0])
    a,hold,y0=events[i];b1,s2,y1=events[i+1];u=(f-a)/(b1-a)
    swing=E(u,.036,.956)
    weight=hold*sin(pi*u)
    # Heel contact sends one damped pulse through the centre of mass.
    load=sum(exp(-((f-ee-6)/8.1)**2) for ee,_,_ in events)
    y,=smoothrow([(-54,67),(14,51.4),(65,35.8),(110,23.54),(151,10.92),(200,-6.68),(230,-17),(304,-42.2),(378,-66),(449,-86)],f)
    h=44.68+1.84*sin(pi*u)**2-1.16*load-.71*E(f,253,316)
    hip=V((2.61*weight+.43*sin(.063*f),y,h))
    spine=obj('Spine');spine.location=hip-spine.delta_location;key(spine,j,'location');quat(spine,Q(),j)
    for side,n in [(-1,'Lead'),(1,'Aft')]:
        if side==hold:
            ankle=V((side*(9.74 if a!=151 else 7.21),y0,6.42));heel=0
        else:
            prev=events[max(0,i-1)][2] if i else 76.
            v=E(u,.016,.986);arc=sin(pi*v)
            kick=arc**.93*(1.24-.56*v)
            height=(11.26 if a==65 else 9.34 if a>=151 else 6.35)*kick
            heel=(18.5-34.5*v)*arc+(7.45*exp(-((u-.135)/.12)**2)-4.7*exp(-((u-.885)/.07)**2))*sin(pi*u)**.45
            if a==65:heel-=12*arc
            w0=9.74 if a==65 else 7.21+2.53*swing if a==230 else 9.74
            x=side*(w0+1.1*arc)
            if side<0 and a==65:x+=3.2*sin(pi*swing)+2.53*E(f,117,139)
            if side>0 and a==151:x-=3.4*arc
            ankle=V((x,prev+(y1-prev)*swing,6.42+height))
        plant(n,hip,ankle,heel,j,side)
    # Shoulder rotation trails pelvic transfer. Wrist and elbow follow on different phases.
    phase=pi*(i+u)
    yaw=10.4*cos(phase-.39)-3.3*E(f,232,300)
    rib=Z(yaw)@X(6.7+2.45*load+1.24*sin(2*phase-.49)+4*E(f,245,311))@Y(-2.72*weight)
    quat(obj('Torso'),rib,j)
    quat(obj('Bridge'),X(-6.6+1.34*load)@Z(-yaw*.68+3.52*sin(f*.037)),j)
    for d,n in [(-1,'Port'),(1,'Starboard')]:
        tension=E(f,255,317) if d>0 else 0
        a1=8.+d*24.5*cos(phase-.42)
        arm=Y(-d*(3.5+2.2*sin(phase*2+.63)+3.6*tension))@X(a1*(1-tension)+24.3*tension)
        elbow=X(-8-10*(1-d*cos(phase-.69))*(1-tension)+11*tension)
        quat(obj(n+'.Humerus'),arm,j);quat(obj(n+'.Gauntlet'),elbow,j);quat(obj(n+'.Mantle'),Q().slerp(arm,.55),j)
    core=hip+obj('Torso').location+rib@obj('Turbine').location
    return hip,core,rib
def tracking():
    # f is the source frame (30 Hz). All columns form ONE C1 path.
    #     f    X  Y Z lens pitch yaw roll focus
    dolly=[
    (0,.6,-11.1,1.16,27.9,21.6,-4.78,-.9,25),
    (18,.35,-10.35,1.19,28.6,28.8,-5.8,-.18,31),
    (44,.03,-8.2,1.32,30.8,41.81,-2.35,.38,41),
    (68,-.16,-6.9,1.36,32.2,50.76,3.84,-.7,46),
    (79,-.39,-5.66,1.33,37.1,53.12,-1.86,-1.64,43),
    (91,-.6,-4.52,1.22,38.7,51.32,-8.1,-1.33,35),
    (105,-1,-3.26,1.2,37.4,47.85,-5.17,-.46,28),
    (118,-1.2,-2.37,1.16,33.6,45.42,-6.5,1.21,21),
    (134,-1.54,-1.7,1.07,29.8,40.84,-8.6,.44,16),
    (148,-1.7,-1.58,1.05,25,34.1,-10.15,-1.2,12),
    (157,-1.98,-1.96,1.02,22.45,27.5,-12.12,-1.68,9),
    (164,-2.14,-2.46,1.12,19.6,21.74,-10.85,-4.36,9),
    (168,-2.05,-2.53,1.28,19.7,23.6,-1.4,-8.84,9.7),
    (175,-1.57,-2.73,1.36,19.36,24.5,47,-25.37,10.6),
    (182,-.57,-2.93,1.41,20.4,42,74,-42.76,11.2),
    (195,.81,-2.34,1.57,23.44,56.9,98,-49,14),
    (207,2,-1.32,1.6,26.47,67.4,117,-41,21),
    (219,3.08,-.66,1.64,29.04,70.4,136,-28,26),
    (230,3.54,-.14,1.57,28.45,74.15,159,-20,33),
    (238,3.84,1.27,1.55,27.28,66.71,174.8,-17.2,40),
    (249,4.02,2.13,1.4,26.4,54.58,181.33,-14.33,46),
    (264,3.8,3.56,1.26,26.41,50.24,185,-7.33,49),
    (281,2.3,5.63,1.17,26.49,45.1,184.3,-2.53,47),
    (301,1.16,7.11,1.06,26.68,38.52,182.8,-.28,49),
    (316,-.5,7.85,1.04,27.1,35.97,181.42,.32,55)]
    for j in range(1,633):
        f=.5*(j-1);hip,core,basis=drive(f,j)
        x,y,z,l,pitch,yaw,roll,d=smoothrow(dolly,f)
        kick=sum(exp(-.148*(f-ee))*sin(.868*(f-ee)) for ee in [14,65,151,230,304] if f>ee)
        t=f/30.
        x+=2.45*(E(f,99,136)-E(f,172,215))
        pitch-=5.58*(E(f,103,138)-E(f,159,181))
        yaw-=10.4*(E(f,102,140)-E(f,163,180))
        eye=V((x+.04*sin(t*2.3),y+.079*cos(1.37*t),z+.023*sin(2.69*t)+kick*.116))
        pitch+=.26*sin(t*4.1)+.048*sin(t*10.7)+kick*1.45
        q=Z(-yaw-.174*sin(3.36*t))@X(90+pitch)@Z(roll+.56*kick+.123*cos(t*3.45))
        markcam(j,eye,q,l,d,.423 if f<170 else .51)
        corelight.location=core+basis@V((0,-2.29,0));key(corelight,j,'location')
    smoothcam(1,632,[cam,cam.data]+[o for o in s.objects if o.name.startswith('BW|') and o.animation_data])
tracking()
# Segmented walkway on deforming supports. Flight of debris starts at contact.
def boulevard2():
    exclude(sceneobj('South skyline'),1,632)
    exclude(sceneobj('Financial district'),1,632)
    exclude(sceneobj('North piers and ductwork'),1,632)
    st=sceneobj('Street architecture')
    exclude(st,1,632)
    street=st.copy();street.data=st.data.copy();street.animation_data_clear();city.objects.link(street)
    street.name='VD / Avenue • cross streets'
    fixed(street,1,632)
    bm=bmesh.new();bm.from_mesh(street.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>4.65 and abs(v.co.y)<218 and abs(v.co.x)>21],context='VERTS')
    bm.to_mesh(street.data);bm.free()
    # Lower, less regular signage. The street behind the machine opens onto the harbour.
    gen=random.Random(878)
    D=Batch()
    for side in (-1,1):
        for r in range(15):
            y=25+gen.uniform(0,130) if r>6 else gen.uniform(-147,-32)
            x=side*gen.uniform(34,47);h=gen.uniform(16,52)
            if y<0 and abs(x/y)<.45:continue
            D.box((x+side*4,y,h*.5),(8,6.2,h),'night')
            for floor in range(3,int(h)-1,3):
                for w in range(5):
                    if gen.random()<.63:continue
                    D.box((x-side*.22,y-2.6+1.2*w,floor),(.43,gen.uniform(.3,.92),gen.uniform(.46,1.13)),gen.choice(['pane','steelblue','steelblue','office','sodium']))
            if r%2==0:
                for k in range(3):
                    D.box((x-side*.75,y+.26*k,10.1),(.152,.09,14.72),gen.choice(['amber','red','ice']))
    for x in [-14.5,13.5]:
        for i in range(180):
            y=gen.uniform(-132,-81)
            D.box((x+gen.uniform(-12,12),y,gen.uniform(.4,14)),(.29,.18,.34),gen.choice(['Filament','amber','pane','office','steelblue','steelblue']))
    fixed(D.finish('Arcade • headlands'),1,632)
    for ob in list(city.objects):
        if ob.name.startswith(('VD / Rain palms and gantries','VD / Ballistic spray','VD / Impact')):exclude(ob,1,632)
    for k in range(6):
        ob=sceneobj('Bridge section'+('.%03d'%k if k else ''));reset(ob);fixed(ob,1,397)
        ax=[-20,-17.5,-9.5,-4.5,16.5,20][k]
        for j in range(186,396,3):
            f=(j-1)*.5
            dt=max(0,(f-(99+abs(k-2)*3.4))/30)
            jerk=E(dt,0,.275)
            c=E(dt,.12,1.26)
            x,y,z=ax,14,8.7
            rx=ry=rz=0.
            if k==1:
                ry=.86*c;rz=-.103*jerk;rx=.094*c
            if k==4:
                ry=-.292*c;rx=.055*jerk
            if k in (2,3):
                sign=k-2.5
                y-=jerk*1.31+dt*3.76;x+=sign*dt*1.43
                z=max(1.43,8.7-4.9*dt*dt+.75*jerk)
                rx=jerk*.41+min(dt,1.3)*sign;ry=sign*1.83*c;rz=sign*.78*c
            ob.location=(x,y,z);ob.rotation_euler=(rx,ry,rz);key(ob,j,'location','rotation_euler')
    chip=random.Random(91)
    for batch in range(39):
        L=Batch()
        size=1.1 if batch<12 else .43
        for i in range(4 if batch<12 else 15):
            q=V((gen.uniform(-1.85,1.85),gen.uniform(-.89,.78),gen.uniform(-1.42,.9)))
            r=size*gen.uniform(.12,.58)
            if i==0 and batch<8:L.box(q,(r*.42,r*3.52,r*.61),'steel',Y(35))
            else:
                verts=[q+V((gen.uniform(-r,r),gen.uniform(-r,r),gen.uniform(-r,r))) for h in range(4)]
                mat0=gen.choice(['granite','trim','steel','night','nickel'])
                if chip.random()<.24:
                    L.add(verts,[(0,1,2),(1,0,3),(2,1,3),(0,2,3)],mat0)
                else:
                    ax=Z(chip.uniform(-172,170))@X(chip.uniform(5,141))@Y(chip.uniform(-87,82))
                    L.box(q,(r*chip.uniform(.23,.64),r*chip.uniform(.38,1.62),r*chip.uniform(.21,.6)),mat0,ax)
                    if chip.random()<.42:L.box(q+V((.36*r,0,.21*r)),(.061*r,.24*r,.11*r),'granite',ax)
        f0=gen.randint(199,254);o=fixed(L.finish('Overpass • shrapnel'),f0,400)
        pt=V((gen.uniform(-11,-3.8),gen.uniform(12.4,15.1),gen.uniform(7,11.03)))
        speed=V((gen.uniform(-5.03,8.9),gen.uniform(-12.23,-2.33),gen.uniform(.5,8.98)))
        spin=V((gen.uniform(1.3,3.4),gen.uniform(-4,3),gen.uniform(-2,2)))
        for j in range(f0,405,4):
            t=(j-f0)/60;at=pt+speed*t+V((0,0,-4.91*t*t))
            at.z=max(-2,at.z)
            o.location=at;o.rotation_euler=spin*t;key(o,j,'location','rotation_euler')
    cloud1=mist('Bridge • crushed concrete',cloud('Mortar',(.4,.36,.31),(.12,.097,.08),.025,.156))
    fixed(cloud1,191,371)
    for j in range(191,373,4):
        dt=(j-191)/60;size=E(dt,.015,1.63)
        drift(cloud1,j,(-7+.83*dt,13-1.46*dt,9-1.7*dt),(1+12*size,1+6*size,2+7.66*size))
    for z in [32,65]:
        fogbank=mist('Bay • monsoon glow',cloud('Silhouette '+str(z),(.25,.36,.52),(.061,.089,.21),.018,.011))
        fogbank.location=(-5,-84,z);fogbank.scale=(105,43,64);fixed(fogbank,1,632)
    # Pin light on the wet armour without a frontal wash in the return angle.
    for label,fac in [('Lightning',.36),('Foundry',.31),('Arc Blue',.39),('Bounce',.61)]:
        obj1=sceneobj(label)
        for fc in fcset(obj1.data):
            if fc.data_path!='energy':continue
            for k in fc.keyframe_points:
                f=k.co.x
                fac0=.87-(.87-fac)*E(f,281,398) if f<=632 else 1.
                k.co.y*=fac0;k.handle_left.y*=fac0;k.handle_right.y*=fac0
            fc.update()
    for o in city.objects:
        if o.name.startswith('VD / Wet bounce') and o.location.y<0:o.data.energy*=.21
    # Port traffic beyond the tower. Tiny lights pick out their depth against the distant water.
    K=Batch()
    for i in range(910):
        x=gen.choice([-1,1])*gen.uniform(10,83);y=gen.uniform(-188,-85);h=gen.uniform(1,39)
        K.box((x,y,h),(.16,.18,.19),gen.choice(['amber','pane','amber','red','office']))
    for x in [-24,24]:
        for z in [13,15,19,26]:
            for i in range(26):
                K.box((x+gen.uniform(-.85,.85),-58-i*1.15,z+gen.uniform(-.35,.35)),(.3,.67,.4),gen.choice(['amber','office','Filament','red','night']))
    fixed(K.finish('Wharf distant markers'),1,632)
    far=practical('Storm break',(-13,-68,116),(4,-3,13),(.165,.374,1),390000,(52,19),348,632,.42)
    firekeys(far,[(360,229000),(458,276000),(479,620000),(504,409000),(608,258000)])
    practical('Cold steam',(13,45,42),(-2,15,1),(.062,.27,1),68000,(10,4),1,334,.38)
    practical('Sidelight',(-22,6,21),(3,4,11),(.34,.023,.74),44200,(7,18),1,632,.34)
    practical('Sidelight',(-32,-54,16),(7,-17,29),(1,.074,.019),42300,(12,4),378,632,.21)
boulevard2()
s.frame_set(109)
