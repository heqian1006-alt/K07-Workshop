"""TYPHOON / curved rain shells, boiler, flybridge and bearing races."""
def shell(rows,m='navy',power=.76,div=48,det=1,tilt=0,fore=0):
    # Radiused hull with local welds on the actual contour. X and Y offsets are ring-specific.
    def fn(a):
        return math.copysign(abs(a)**power,a)
    def p(row,t,k=0):
        z,w,d,x,y=row
        dx=(w*.5+k)*fn(cos(t));dy=(d*.5+k)*fn(sin(t))
        return V((x+dx,y+dy,z+tilt*dx+fore*dy))
    def line(r):return [p(r,j*tau/div) for j in range(div)]
    for k,r in enumerate(rows):
        j=b.verts(line(r))
        if k==0:cap(j,div,m,True)
        else:join(i,j,div,m,True)
        i=j
    cap(i,div,m)
    if not det:return
    for i in [1,len(rows)-2]:
        l=[p(rows[i],k*tau/div,.024) for k in range(div+1)]
        pipe(l,.045,'iron',6)
        for k in range(div//2,div,2):
            a=tau*k/div
            bolt(p(rows[i],a,.024),.078,(V((cos(a),sin(a),0))),'steel')
    for k in [-2.65,-2.61,-2.17,-.98,-.55,-.51,.8,2.41]:
        pipe([p(r,k,.012) for r in rows],.036,'black',6)
    if det==2:
        # A recessed service panel follows the changing radius of the forged plates.
        if len(rows)>=5:
            for theta in [-2.34,-1.51,-.61]:
                t0=theta-.168;t1=theta+.147
                v=1;u=2
                def hatch(t,f):return p(rows[v],t,.08).lerp(p(rows[u],t,.08),f)
                for f in [.12,.89]:
                    pipe([hatch(t0+(t1-t0)*k/9,f) for k in range(10)],.072,'black',5)
                for t in [t0,t1]:
                    beam(hatch(t,.12),hatch(t,.89),.11,'iron')
                    for f in [.24,.72]:bolt(hatch(t,f),.114,V((cos(t),sin(t),0)),'steel')
        # Follow the curved plate with paired reveal lines, bolt strips, straps, three latch wells.
        k=len(rows)//2
        for a,c in [(-2.81,-1.89),(-1.76,-.89),(-.72,-.21)]:
            def seam(t,z):return p(rows[k],t,z)
            r=[seam(a+(c-a)*j/18,.056) for j in range(19)]
            pipe(r,.072,'black',7)
            pipe([v+Z*.11 for v in r],.029,'steel',6)
            for j in [2,4,7,11,15,17]:
                u=a+(c-a)*j/18
                bolt(r[j]+.265*Z,.086,V((cos(u),sin(u),0)),'iron')
        for k in [0,1,2,3]:
            a=[-2.66,-1.97,-1.17,-.51][k]
            i=min(len(rows)-2,len(rows)//2+1)
            u=p(rows[i-1],a,.029);v=p(rows[i],a,.029)
            for dt in [0,.119]:
                pipe([p(rows[g],a+dt,.063) for g in range(1,len(rows)-1)],.049,'iron',7)
            for delta in [-.12,.08]:
                start=u.lerp(v,.47)+Z*delta
                beam(start,p(rows[i-1],a+.18,.085).lerp(p(rows[i],a+.18,.085),.47)+Z*delta,.124,'iron')
        for j in range(10):
            a=rnd(-2.69,-.64)
            e=R.choice((.057,.083,.135,.26));i=R.randint(1,len(rows)-3)
            pipe([p(rows[i],a+e*k/8,.042) for k in range(9)],.032,R.choice(['steel','black','black']),6)
def beacon(v,r=.2,m='arc',ax=-Y):
    v=V(v)
    hub(v,ax,r*1.79,r,'black',16)
    ring(v+ax*.54*r,ax,r*1.38,r*.96,r*.58,'chrome',16,.015)
    hub(v+ax*.63*r,ax,r,r*.26,m,24,.019)
def race(p,ax,r):
    p=V(p)
    for k in range(5):
        ring(p+k*.087*ax,ax,r*(1-k*.063),r*(.939-k*.063),.19,['tooth','gasket','case','navy','tooth'][k],48)
    bolts(p+ax*.11,ax,r*.97,22,.075,'black')
def boiler():
    p=V((0,-13.39,60.6))
    def c(y):return p-Y*y
    hub(c(-1.92),Y,6.46,3.43,'iron',56,.34)
    for y,r,t,l,m in [(-.44,6.86,5.54,1.7,'navy'),(.35,6.44,5.69,.7,'blue'),(.79,5.94,5.67,.32,'steel'),(.46,5.65,4.41,1.11,'navy'),(.75,4.62,4.3,.62,'iron'),(.28,4.3,3.95,.62,'brass'),(-.07,3.99,3.66,.49,'black')]:
        ring(c(y),Y,r,t,l,m,88,.105)
    bolts(c(.72),-Y,6.17,42,.12,'iron')
    bolts(c(1.06),-Y,4.99,52,.092,'steel')
    for j in range(16):
        a=tau*j/16;d=X*cos(a)+Z*sin(a)
        beam(c(1.024)+d*4.31,c(1.024)+d*5.57,.277,'iron',.37)
        bolt(c(1.23)+d*5.32,.11)
        if j%4==0:beacon(c(1.13)+d*5.07,.073,'pilot')
    # Recessed blades, vane, hot channels with a gradient and a dark honeycomb
    hub(c(.025),Y,4.11,.15,'vane',88)
    ring(c(.49),Y,4.16,3.86,.54,'gasket',88,.044)
    for i in [0,4,8,13]:
        a=i*tau/19+.093;d=X*cos(a)+Z*sin(a)
        beam(c(.78)+d*3.25,c(.78)+d*4.66,.286,'case',.37)
        bolt(c(1.03)+d*3.91,.123,-Y,'brass')
    for i in range(12):
        a=3.63+.18*i;d=X*cos(a)+Z*sin(a)
        beam(c(.75)+d*3.93,c(.75)+d*4.19,.164,'vane',.18)
    Batch('Turbine',pivot=p,parent='Torso')
    for j in range(27):
        a=tau*j/27
        poly=[(r*cos(a+t),p.z+r*sin(a+t)) for r,t in [(1.4,0),(2.85,.081),(4.28,.36),(4.28,.486),(2.78,.174),(1.42,.09)]]
        panel(poly,p.y-.46-.08*sin(a*4),.23,'case',.046)
        e=V((cos(a+.28),0,sin(a+.28)));beam(c(.52)+e*2.78,c(.52)+e*3.62,.125,'brass')
    for i in range(23):
        a=tau*i/23;d=V((cos(a),0,sin(a)))
        length=1.97+.22*sin(3*a+.77)+.21*cos(a*7-.8)
        beam(c(.53)+d*1.43,c(.53)+d*length,.091,'fire' if i%4!=1 else 'brass',.093)
    for k in range(4):ring(c(.44+.052*k),Y,1.49+.217*k,1.38+.217*k,.19,'iron' if k!=1 else 'brass',64,.021)
    hub(c(.219),Y,.96,.19,'heart',64)
    ring(c(.39),Y,1.311,.85,.21,'brass',56,.037)
    for x in range(-6,7):
        h=sqrt(1.38**2-(x*.21)**2)
        for v in [X,Z]:beam(c(.699)+x*.21*v-h*(Z if v==X else X),c(.7)+x*.21*v+h*(Z if v==X else X),.028,'iron')
    active(bags[-2])

load('helmet')
load('plating')
def trunk():
    Batch('Spine',pivot=(0,0,37))
    shell([(32,10,8,0,0),(34,16,10,0,0),(37,18.26,11,0,0),(40,13,9,0,0)],'black')
    for j in range(7):
        z=39+j*1.81
        hub((0,0,z),Z,5.55,2,'black')
        ring((0,0,z+.71),Z,5.97,5.37,.46,'iron')
    for s in (-1,1):
        for k in range(3):ram((s*(3.78+k*.71),-2.23+k*2,37.25),(s*(6.98+k*1.03),-4.2+k*2.44,53),.681)
        for k in range(4):
            x=s*(4+k*.61)
            pipe([(x,-3.92,36.92),(x,-4.28,41.23),(x+s*.81,-5.33,47.51),(x+s*2.73,-6.18,51)],.218,'rubber' if k%2 else 'iron')
        panel([(s*x,z) for x,z in [(1,39.23),(5.64,40.3),(10.91,39.46),(9.41,35.49),(5.24,33.92),(1.7,33.46)]],-6.19,5.66,'navy',.29)
        beacon((s*7.35,-6.21,37.27),.189,'pilot')
    plate((0,-6.86,36.3),6.27,6.21,3.42,'navy',.29,.48)
    grille(0,-7.01,37.06,4.29,1.94,12,True)
    for k in range(4):
        z=39.7+k*2.53;w=5.21+k*.57;y=-5.91-.68*k
        shell([(z-1.27,w*1.18,4.33,0,y+1.34),(z-.94,w*1.32,4.88,0,y+1.61),(z+1.12,w*1.51,4.91,0,y+1.42),(z+1.31,w*1.5,4.41,0,y+1.61)],'navy',.71,40,1,0,.42)
        for s in [-1,1]:plate((s*1.22,y-1.14,z-.45),.69,.21,.44,'pilot' if k==1 else 'steel',.1,.02)
    belt();tailstock()
    Batch('Torso',pivot=(0,0,48),parent='Spine')
    shell([(47,14,13,0,-1),(50,20,16,0,-1.2),(56,28,18.5,0,-1.66),(64,31,18.4,0,-2),(67,30,17.44,0,-2.54),(69,20.33,13,0,-2.8)],'black',.8,56)
    for i in range(3):
        z=49+i*3.54
        shell([(z-1,13+i*3.36,13,0,-2.61),(z,16.7+i*3.54,12.3,0,-1.33),(z+3.29,22+i*3.33,13.39,0,-1.2),(z+3.64,20+i*3.23,13.44,0,-1.3)],'navy' if i!=1 else 'iron',.818,60,2,0,.26)
    for s in (-1,1):
        shell([(53,10.64,10.78,s*7,-3.58),(55,13.62,14.18,s*7.23,-3.97),(57.62,15.64,14.21,s*7.37,-3.77),(60.24,16.36,14.24,s*7.49,-3.73),(63.02,16.62,13.44,s*7.41,-3.56),(65.43,16.16,13.02,s*7.12,-3.61),(67.23,14.95,14.23,s*6.87,-3.72),(68.67,12.76,11.91,s*6.67,-3.44)],'navy',.81,64,2,.35*s,.13)
        shell([(65.62,14,9,s*7,-4.79),(66.12,16.5,11.43,s*7.12,-4.21),(68,16.8,12.75,s*7.11,-4.65),(69.52,15.99,10.81,s*6.58,-4.03),(70.32,13.72,9.65,s*6.65,-3.81)],'blue',.615,56,2,-s*.17,.06)
        for i in range(4):
            x=s*(7.43+i*.66)
            pipe([(x,-11.79,65.65),(x,-10.85,67.28),(x,-9.03,69.22),(x,-5,70.25)],.147,'iron')
        for k in range(7):
            x=s*(6.46+.78*k)
            bolt((x,-12.94+.099*k,62.87+.325*k),.139)
        for k in range(3):
            a=s*(8.1+k*.67)
            pipe([(a,-8.17,51.48),(a+s*1.21,-9.41,52.34),(a+s*3.24,-9.43,56.61),(a+s*4.11,-7.17,61)],.295,'steel' if k==0 else 'iron')
        for j in range(4):
            x=s*(4.32+j*.65)
            beacon((x,-11.72,67.28-.13*j),.103,'pilot' if j!=2 else 'black')
        # elevated slotted turbine cowls
        b.space((s*11.51,1,69.82),rot('Y',s*32)@rot('X',-15))
        shell([(-4,8,8,0,0),(-3,9.53,10.16,0,0),(4.55,7.52,7.87,0,0),(5.14,7.14,7.36,0,0)],'navy',.437,48,2)
        block((0,0,5.23),(6.72,6.83,.44),'black',.136,.2)
        for i in range(11):beam((-2.87,-2.86+i*.57,5.41),(2.87,-2.86+i*.57,5.41),.23,'steel',.39)
        for j in range(3):beam((2.8*s,-3.92,1.28+j*.93),(-2.4*s,-4.39,1.19+j*.93),.382,'iron')
        beacon((s*2,-3.73,4.93),.114,'red')
        b.space()
        for k in range(3):
            x=s*(8+.8*k)
            ram((s*(5.24+k*1.42),5.3,51),(x,6.82,65),.61)
        block((s*4.39,6.91,60.2),(8.8,3.12,16.41),'navy',.62)
        for k in range(15):block((s*4.39,8.1,54.3+k*.795),(7.79,1,.43),'iron',.13)
        for k in range(9):
            x=s*(7+.71*k);z=59.72+.32*k;y=-11.34+.067*k*k
            pipe([(x,y+.61,z),(x,y-.16,z+.61),(x,y-.09,z+2.34),(x,y+.6,z+3.86)],.128,'black')
            bolt((x,y-.2,z+.84),.094,-Y,'steel')
        for n in [-1,1]:
            pipe([(s*4.66,-10.76,67+n*.23),(s*8.08,-11.82,66+n*.23),(s*12.52,-10.84,65+n*.23),(s*14.86,-7.45,64+n*.23)],.128,'iron')
        for k in range(4):
            x=s*(3.09+k*1.16)
            bolt((x,-11.89,67.61),.17,-Y,'steel')
    shell([(57.4,11.82,10.23,0,-7.13),(60,14.2,11.54,0,-6.81),(65,15.57,11.81,0,-6.68),(68,13.17,10.36,0,-6.53),(70.19,8.91,8.87,0,-6.1)],'blue',.76,52,2)
    for k in range(5):ring((0,-5.25,68.54+.68*k),Z,4.71,3.81,.54,'iron')
    hub((0,-4.86,70.93),Z,3.62,4.77,'gasket',48,.187)
    for j in range(4):ring((0,-4.86,70.76+.64*j),Z,3.77-.13*j,2.96,.427,'iron',48,.054)
    breast(); sockets();boiler();bridge()
load('limbs')
trunk()
for s in (-1,1):arms(s);legs(s)
