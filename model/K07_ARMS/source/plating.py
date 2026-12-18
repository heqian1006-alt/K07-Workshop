"""Radial armour drafted over tapered castings. Angles start at the anterior centreline."""
def section(rows,h):
    if h<=rows[0][0]:return rows[0][1:]
    if h>=rows[-1][0]:return rows[-1][1:]
    for a,b in zip(rows,rows[1:]):
        if a[0]<=h<=b[0]:
            t=(h-a[0])/(b[0]-a[0])
            return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]
def armpt(shape,theta,h,delta=0):
    a,b,x,y,e=section(shape,h)
    theta=radians(theta)
    return V((x+(a+delta)*signed(sin(theta),e),y-(b+delta)*signed(cos(theta),e),-h))
def norm(shape,theta,h):
    dr=armpt(shape,theta+.035,h)-armpt(shape,theta-.035,h)
    up=armpt(shape,theta,h-.005)-armpt(shape,theta,h+.005)
    return dr.cross(up).normalized()
def barrel(shape,levels,delta,mat,n=32):
    loft([[armpt(shape,360*i/n,h,delta) for i in range(n)]for h in levels],mat)
def wrap(shape,track,m,deep=.61,k=4,edge='rib',back='coat',crown=.027):
    # Each row has two boundary angles, axial heights and optional offsets.
    top=[];under=[]
    for row in track:
        a,h,b,j=row[:4];c=row[4] if len(row)>4 else 0;d=row[5] if len(row)>5 else c
        tx=[];ux=[]
        for step in range(k+1):
            t=step/k
            th=a+(b-a)*t; z=h+(j-h)*t; lift=c+(d-c)*t+crown*sin(pi*t)
            tx.append(armpt(shape,th,z,lift));ux.append(armpt(shape,th,z,lift-deep))
        top.append(tx);under.append(ux)
    closed(top,under,m,edge,back)
def patch(shape,p,m,depth=.14,edge='rib'):
    top=[armpt(shape,*q) for q in p]
    base=[armpt(shape,q[0],q[1],q[2]-depth) for q in p]
    loft([top,base],m)
def piping(shape,route,r,m,n=10):
    hose([armpt(shape,*point) for point in route],r,m,n,3)
def skins(names=None):
    global skin_accel
    skin_accel=None
    if not names:return
    from mathutils.bvhtree import BVHTree
    pts=[];polys=[]
    for n in names:
        ob=OB[n];me=ob.data;orig=rest(ob)
        off=len(pts)
        pts.extend([orient.transposed()@(match(flip,orig+v.co)-origin) for v in me.vertices])
        polys.extend([tuple(k+off for k in f.vertices) for f in me.polygons])
    skin_accel=BVHTree.FromPolygons(pts,polys)
skin_accel=None
def flush(shape,a,h,lift,r=.073,k='titan'):
    p=armpt(shape,a,h,lift);n=norm(shape,a,h)
    if skin_accel:
        q,no,idx,d=skin_accel.ray_cast(p+.607*n,-n,1.663)
        if q!=None and abs(no.dot(n))>.5:
            p=q-.065*r*n
            n=no if no.dot(n)>0 else -no
    inset_bolt(p,n,r,k)
FARM=[(-.8,2.926,3.034,-.196,.31,.944),(1.73,3.547,3.526,-.109,.255,.88),
      (3.88,3.967,4.028,-.014,.143,.832),(5.48,4.02,4.217,.025,.056,.853),
      (7.33,3.774,3.98,.089,-.092,.861),(9.35,3.171,3.422,.078,-.136,.856),
      (10.947,2.861,2.961,.038,-.033,.896),(12.46,2.721,2.708,.003,.019,.88),
      (13.09,2.594,2.583,.011,.042,.889)]
UPPER=[(2.25,2.395,2.424,.018,0,.934),(4.18,2.892,3.183,-.026,.11,.858),
       (5.917,3.224,3.427,-.095,.167,.844),(7.24,3.265,3.343,-.048,.066,.855),
       (8.272,2.945,3.157,-.026,-.045,.861),(9.374,2.46,2.648,.018,-.166,.893),
       (10.175,2.05,2.054,.0,.013,.943)]
def forecore(s):
    basearm(s,'F','Forearm skeleton',own='Gauntlet')
    turned(O,-Z,[(1.48,.1),(1.842,1.214),(2.081,2.45),(2.166,4.155),(2.191,8.309),
                (1.784,11.576),(1.744,13.195)],['rib','void','satin','void','rib','coat'],32)
    barrel(FARM,[2.29,3.764,5.29,7.291,9.31,10.851,12.407],-.479,['void','coat','void','rib','coat','void'])
    for h,r,k in [(2.49,3.197,'titan'),(3.51,3.578,'rib'),(7.876,3.441,'coat'),(10.922,2.595,'rib'),(11.727,2.389,'titan')]:
        headband(-Z*h,Z,r,.214,r-.715,k)
    # Stepped wrist socket. The bridge of the palm is seated beneath the lip.
    turned(-Z*12.497,Z,[(2.011,-.64),(2.218,-.536),(2.274,-.334),(2.294,-.01),
                     (2.364,.145),(2.365,.557),(2.144,.824)],['titan','rib','void','titan','coat','rib'],36)
    headband(-Z*12.856,Z,2.307,.125,2.03,'alloy')
    finish(.041,3)
    basearm(s,'W','Cuff jaws',(0,0,.633))
    for j in range(12):
        a=tau*(j+.5)/12
        u=V((sin(a),-cos(a),0));v=V((cos(a),sin(a),0))
        block(u*2.233+.572*Z,v,Z,.868,.404,.404,'rib' if j%3 else 'satin')
        if j%3==0:inset_bolt(u*2.435+.572*Z,u,.082)
    drum(O,-Z,1.986,.29,'void',24)
    headband(Z*.435,Z,2.163,.413,1.604,'rib',40)
    finish(.018,2)
def vanbrace(s):
    basearm(s,'F','Forearm shell',own='Gauntlet   /   Vambrace')
    f=FARM
    # Paired asymmetric nose panels. The machined break wanders across the centreline.
    wrap(f,[(-5.78,2.431,21.17,1.485,-.097,.056),(-13.616,3.366,32.211,2.117,.101,.137),
         (-9.382,4.566,45.1,3.397,.183,.284),(-13.383,5.841,45.33,4.997,.206,.296),
         (-12.611,6.412,39.614,6.457,.194,.325),(-4.3,7.983,35.237,7.363,.122,.347),
         (-5.213,8.466,31.224,8.713,.139,.29),(-.811,9.52,22.473,9.797,.157,.286),
         (.032,10.536,18.309,10.163,.125,.23)],'armor',.864,6,'coat','void',.112)
    wrap(f,[(-44.112,3.316,-7.288,2.465,.029,-.083),(-51,3.907,-15.039,3.388,.071,.094),
         (-49.6,5.232,-10.68,4.598,.168,.111),(-41,6.573,-14.766,5.875,.124,.189),
         (-36.4,7.084,-13.921,6.418,.051,.156),(-32,7.637,-5.61,7.968,.112,.113),
         (-27.2,8.727,-6.591,8.474,.131,.118),(-23.97,10.605,-2.05,9.586,.04,.137),
         (-17.38,10.987,-1.078,10.545,.002,.074)],'coat',.809,5,'rib','void',.115)
    # Convex lateral bow and long outer roll returning into the wrist.
    wrap(f,[(24.9,1.525,58.1,.827,-.036,-.032),(33.7,2.167,66.2,1.126,.101,.194),
        (46.4,3.352,69.1,2.897,.252,.394),(46.818,4.99,68.9,4.212,.276,.312),
        (41.016,6.545,70.28,6.236,.295,.368),(36.65,7.471,71.035,7.783,.329,.38),
        (32.54,8.811,70.012,9.339,.287,.347),(23.51,9.909,71.43,10.331,.241,.272),
        (17.93,10.395,70.773,11.357,.159,.244),(17.754,12.155,64.553,12.726,.114,.107)],
         'satin',.927,5,'coat','void',.075)
    wrap(f,[(60.512,.758,88.717,2.247,.107,-.109),(67.718,1.131,88.838,3.116,.171,.147),
        (70.753,2.921,89.012,4.165,.351,.236),(70.526,4.23,89.178,5.113,.343,.285),
        (71.968,6.342,88.981,6.261,.333,.321),(72.463,7.806,89.218,7.656,.346,.337),
        (71.57,9.399,89.315,9.146,.337,.297),(72.986,10.373,89.241,10.588,.253,.253),
        (72.484,11.46,89.078,11.789,.197,.216),(66.282,12.713,88.984,13.128,.106,.105)],
        'armor',.918,3,'titan','void',.051)
    # Inboard surfaces expose a hydraulic service gap at the elbow.
    wrap(f,[(-96.646,2.287,-71.284,2.146,.104,.122),(-111.12,2.604,-54.72,3.971,.186,.102),
        (-102.59,4.361,-52.08,5.247,.207,.125),(-94.116,6.606,-42.79,6.588,.174,.116),
        (-98.27,7.436,-39.021,7.023,.201,.111),(-112.69,9.435,-34.3,7.803,.16,.101),
        (-109.061,10.478,-29.09,8.864,.219,.113),(-102.684,11.803,-26.322,10.726,.101,.099),
        (-87.193,12.405,-21.822,11.093,.028,.055)],'armor',.801,7,'rib','coat',.063)
    # Rear-facing blade with rising hard tip at the outer elbow.
    wrap(f,[(107.611,.941,127.692,-.473,-.206,.136),(104.571,1.589,136.175,.201,.003,.308),
        (96.31,3.019,138.232,1.098,.036,.294),(95.879,3.873,135.36,2.224,.201,.326),
        (96.193,5.136,142.782,3.606,.308,.334),(96.814,6.454,148.62,5.328,.286,.146),
        (96.751,7.556,141.172,6.697,.319,.11),(96.934,8.823,143.25,8.485,.293,.157),
        (96.782,10.436,139.391,10.538,.27,.168),(96.895,11.876,141.29,11.682,.194,.19),
        (96.142,13.014,123.359,12.379,.133,.152)],'armor',.913,6,'coat','void',.072)
    wrap(f,[(-143.216,3.046,-113.218,2.737,-.052,.056),
        (-154.027,4.463,-104.363,4.377,.139,.154),(-146.994,6.361,-95.726,6.576,.136,.146),
        (-141.893,7.505,-100.042,7.478,.152,.213),(-140.832,9.973,-114.51,9.478,.103,.085),
        (-129.867,11.727,-111.383,10.579,.001,.129)],'coat',.764,4)
    finish(.044,3,.29)
