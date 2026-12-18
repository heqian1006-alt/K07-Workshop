"""Individually pinned three-segment digits. Local positive X is the back of each hand."""
FINGERS=[
    ('Index', -1.96,1.167, [(1.857,4.187),(.984,5.79),(-.721,5.817),(-1.309,4.495)]),
    ('Middle',-.654,1.242, [(2.081,4.167),(1.141,6.079),(-.851,6.107),(-1.363,4.514)]),
    ('Ring',.668,1.215,    [(2.041,4.066),(.977,5.984),(-.909,5.971),(-1.356,4.453)]),
    ('Little',1.911,1.102,[(1.728,3.858),(.67,5.601),(-.884,5.606),(-1.246,4.123)])]
def joint(p,axis,r,w,visible=0,thumb=False):
    axis=V(axis).normalized();p=V(p)
    k=.074 if not thumb else .101
    drum(p,axis,r,w-.04,'void',24)
    for j in [-1,1]:
        side=axis*j
        q=p+side*(w*.5-.058)
        drum(q,side,r*(.668 if thumb and j>0 else .799),k+.03,'coat',16)
        if visible==j:
            headband(q+side*k*.341,side,r*.653,k*1.649,r*.456,'armor',24)
            drum(q+side*k,side,r*.484,k*.962,'coat',16)
            drum(q+side*k*1.37,side,r*.251,k*.704,'titan' if thumb else 'rib',8)
            drum(q+side*k*1.706,side,r*.142,k*.167,'void',6)
def clamp_link(A,B,axis,r,rr,w,kind,thumb=False):
    # A and B sit on the hinge axles; projecting shoulders hide the tangs.
    p=V(A);b=V(B);di=(b-p).normalized();L=(b-p).length
    n=di.cross(V(axis)).normalized()
    if thumb:n=-n
    g=n.cross(di).normalized()
    def ctr(t):return p+di*t
    r0=r*.83;r1=rr*.85
    def sect(t,u,v,shift=0):
        a=ctr(t)+n*shift
        return [a+x*g+z*n for x,z in rect(u,v,.193)]
    t0=.137*r;t1=.414*r;t4=L+(.294*rr if kind==2 else -.093*rr);t3=L-.456*rr
    loft([sect(t0,w*.766,r*1.397),sect(t1,w*.94,r*1.503),
          sect(t3,w*.913,rr*1.547),sect(t4,w*.763,rr*1.264)],
         ['rib','coat' if kind!=1 else 'rib','void'])
    # Broad upper shell, subtle ridge, double bevel on free edge.
    def cap(t,wi,h,offset):
        a=ctr(t)+offset*n
        return [a+g*(x*wi)+n*(y*h) for x,y in [(-.51,-.56),(-.51,-.1),(-.372,.281),(-.109,.431),(.253,.368),(.471,.161),(.511,-.191),(.492,-.565)]]
    q0=.401*r if kind==0 else .562*r
    qf=L-(.484*rr if kind<2 else -.523*rr)
    vv=1.19 if thumb else 1.
    loft([cap(q0,w*.846,.564*vv,r*.739),cap(q0+.162*vv,w*.995,.607*vv,r*.847),
          cap(qf-.199*vv,w*.965,.578*vv,rr*.892),cap(qf,w*.787,.472*vv,rr*.729)],
             ['satin','armor' if kind!=1 else 'coat','rib'])
    # Faceted cheek plate covers the link, creating a concave break at each hinge.
    for sd in (-1,1):
        rt=.167*r if kind==2 else .491*r
        end=L+rr*.474 if kind==2 else L-rr*.512
        def cheek(h,girth,v,z):
            q=ctr(h)+g*sd*(w*.501)+n*z
            return [q-n*girth*.52,q+g*sd*.041+n*.097,q+n*girth*.48]
        rows=[cheek(rt,.834*r,.001,.045),cheek(rt+.169*vv,1.284*r,.051,.004),
              cheek(end-.157*vv,1.21*rr,.046,.058),cheek(end,rr*.861,.001,.015)]
        sheet(rows,-g*sd*.176,'armor' if kind==0 else 'coat','rib')
    # Compliant dark pads on the inside bend.
    loft([sect(t1,w*.614,r*.467,-r*.524),
          sect(t1+.14*vv,w*.856,r*.567,-r*.614),sect(t3-.065,w*.831,rr*.668,-rr*.561),
          sect(t3+.027,w*.671,rr*.598,-rr*.544)],'hose')
    if kind==2:
        # Rounded end pad, closing the fingertip.
        loft([sect(L-.166*rr,w*.723,rr*1.553),sect(L+.402*rr,w*.846,rr*1.465),
              sect(L+.777*rr,w*.652,rr*1.118),sect(L+.993*rr,w*.454,rr*.788)],'coat')
    if kind==0:
        for j in (-1,1):
            p0=ctr(q0+.363*vv)+n*(r*.845+.178*vv)+g*j*.216*w
            block(p0,di,g,.571*vv,.075*vv,.117*vv,'rib',.18)
    if kind==1:
        t=.572*L
        c=ctr(t)+n*(r*.872+.201*vv)
        block(c,g,di,.634*w,.112*vv,.144*vv,'rib')
def digit(s,i):
    label,y,w,q=FINGERS[i];ps=[V((x,y,-z)) for x,z in q]
    basearm(s,'H','Finger '+label,ps[0])
    radii=[.488*w,.501*w,.437*w,.419*w]
    for k,p in enumerate(ps[:3]):
        joint(p,Y,radii[k],w,-1 if i==0 else 1 if i==3 else 0)
        clamp_link(p,ps[k+1],Y,radii[k],radii[k+1],w,k)
    # Transverse sliding knuckle root under the metacarpal shield.
    a=V((1.13,y,-3.086));b=ps[0]
    pipe(a,b,.358*w,'rib',16)
    o=finish(.021,3)
    o['joint_axis']=tuple(match(s,RH@Y))
    o['pivot']='MCP'
def fingers(s):
    for k in range(4):digit(s,k)

def thumb(s):
    # Offset trapezial joint and opposed lateral throw.
    a=V((-.604,-1.401,-1.489));b=V((-1.666,-2.637,-2.239));c=V((-2.541,-3.317,-3.732));d=V((-1.201,-3.452,-4.946))
    basearm(s,'H','Thumb root',a)
    drum(a,Y,.992,1.843,'rib',32)
    rim(a-.916*Y,Y,.864,.447,.163,'coat',28)
    drum(a-1.008*Y,Y,.438,.167,'titan',16)
    drum(a-1.079*Y,Y,.262,.052,'void',8)
    sleeve=[[(.051,-1.282,-.744),(-.512,-1.236,-.543),(-1.116,-1.419,-.733)],
            [(.296,-2.176,-1.114),(-.418,-2.454,-.839),(-1.223,-2.344,-1.084)],
            [(.168,-2.521,-1.691),(-.412,-2.593,-1.317),(-1.27,-2.431,-1.56)]]
    sheet(sleeve,(0,.204,-.328),'armor','rib')
    finish(.036,3)
    basearm(s,'H','Thumb',a)
    for i,(u,v,r,rr,w) in enumerate([(a,b,.782,.697,1.518),(b,c,.694,.636,1.429),(c,d,.623,.493,1.31)]):
        if i>0:joint(u,Y,r,w,-1,True)
        clamp_link(u,v,Y,r,rr,w,i,True)
    # Flexion actuator and a protective side scale on the proximal segment.
    hose([(-.845,-.837,-1.824),(-1.393,-1.032,-2.131),(-2.072,-2.116,-2.651),(-2.422,-2.937,-3.558)],.193,'hose',12)
    pipe((-1.041,-.756,-1.851),(-1.858,-1.214,-2.535),.238,'rib',16)
    sheet([[(-1.435,-2.582,-1.651),(-1.193,-2.563,-1.75),(-1.038,-2.567,-2.011)],
           [(-1.205,-2.645,-1.182),(-.893,-2.704,-1.305),(-.816,-2.723,-1.736)],
           [(-.771,-2.561,-1.107),(-.584,-2.585,-1.278),(-.644,-2.704,-1.579)]],
          (0,.516,-.076),'satin','coat')
    o=finish(.02,3)
    o['joint_axis']=tuple(match(s,RH@Y));o['pivot']='CMC'

def mitt(s):
    # Asymmetric guards around the thumb web and the leading knuckle.
    basearm(s,'H','Thumb web',(-1.51,-2.744,-2.446))
    sheet([[(-1.671,-2.757,-1.546),(-1.277,-2.733,-1.294),(-.244,-2.452,-1.398)],
           [(-2.124,-3.312,-1.871),(-1.443,-3.448,-1.873),(-.682,-3.113,-2.214)],
           [(-2.081,-3.532,-2.224),(-1.533,-3.599,-2.423),(-.913,-3.074,-2.673)],
           [(-1.934,-3.443,-2.72),(-1.607,-3.545,-2.89),(-1.29,-3.056,-2.931)]],
           (-.029,.619,-.044),'armor','coat')
    sheet([[(-2.659,-3.47,-3.789),(-2.339,-3.661,-3.353),(-2.001,-3.509,-3.291)],
           [(-2.561,-3.769,-4.292),(-2.048,-3.997,-4.035),(-1.393,-3.884,-3.825)],
           [(-2.212,-3.991,-4.827),(-1.774,-4.067,-4.564),(-1.048,-3.982,-4.336)],
           [(-1.685,-4.046,-5.014),(-1.425,-4.083,-4.928),(-1.082,-4.059,-4.688)]],
            (-.036,.396,-.117),'armor','rib')
    # Flexible thumb web enters the palm above the grip opening.
    hull([(-3.765,-1.118,-1.994,.603,1.073),(-3.343,-1.382,-1.887,1.244,1.49),
          (-2.862,-1.514,-1.835,1.464,1.648),(-2.247,-1.218,-1.83,1.469,1.551),
          (-1.809,-.807,-1.829,.957,1.008)],['hose','void','hose','coat'],.254)
    finish(.019,3)
    basearm(s,'H','Radial guard',(1.184,-2.41,-2.963))
    sheet([[(.39,-2.618,-2.652),(1.149,-2.818,-2.126),(1.873,-2.58,-2.039)],
          [(.317,-2.62,-3.219),(1.131,-2.87,-2.981),(2.113,-2.777,-2.733)],
          [(.298,-2.557,-3.586),(1.047,-2.802,-3.789),(2.099,-2.819,-3.419)],
          [(.449,-2.513,-3.798),(1.146,-2.739,-4.392),(1.838,-2.741,-3.737)]],
           (0,.427,.019),'armor','coat')
    # Reinforced lip at the base of the index knuckle.
    sheet([[(1.669,-2.619,-3.89),(2.262,-2.687,-3.752),(2.332,-2.406,-3.951)],
           [(1.375,-2.757,-4.205),(2.049,-2.818,-4.233),(2.47,-2.341,-4.509)],
           [(1.094,-2.688,-4.767),(1.701,-2.79,-5.031),(2.168,-2.398,-5.352)],
           [(.987,-2.597,-5.138),(1.433,-2.705,-5.246),(1.837,-2.466,-5.441)]],
          (-.078,.399,.023),'satin','rib')
    for i in range(2):
        p=V((1.186+.156*i,-2.842,-2.821-.239*i))
        mark_between(p,p+V((.543,.062,.175)),-Y,.086,.132,'rib')
    finish(.022,3)
