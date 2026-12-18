"""Articulating heat shields on the posterior thigh, shin and heel."""
def thigh(s):
    begin(name(s)+' / Femoral bolster',bone(s,'Thigh'),BOOK5,s)
    def mid(z):
        return V((8.41-.237*(z-37.31),3.878+.236*(z-37.31),z))
    # The original rest-pose lugs stay load bearing under this inclined channel.
    u=V((.974,-.014,.228)).normalized()
    d=V((.237,-.236,-1)).normalized()
    n=u.cross(d).normalized()
    # Casting with an open-looking lapped lip.
    hull([(33.616,9.304,2.124,3.516,1.736),(34.517,9.207,2.313,4.799,2.193),
          (39.772,7.908,3.499,5.107,2.331),(41.685,7.493,3.723,5.23,2.212),
          (43.601,7.003,3.227,3.767,1.703)],['rib','void','coat','armor'],.164)
    for j in (-1,1):
        rail=[]
        for z,w,k,h in [(33.925,1.573,-.376,.311),(35.216,2.523,.074,.59),(39.179,2.641,.083,.679),(42.251,2.454,-.318,.757),(43.35,1.707,-.796,.49)]:
            p=mid(z)+X*w*j+Y*k
            rail.append([p-X*j*h,p+Y*.095-X*j*.146,p-X*j*.03-Y*.513,p+X*j*.33-Y*.893])
        sheet(rail,(-j*.261,-.709,-.052),'armor','rib')
    finish(.053,3)
    begin(name(s)+' / Femoral louvres',bone(s,'Thigh'),BOOK5,s)
    for k in range(5):
        z=40.566-k*1.552
        w=2.355-.07*k
        p=mid(z)+n*(.493-.119*abs(k-2)**1.4)
        def strip(v,sweep,depth,taper):
            return [p+u*(f*w*taper)+d*(v+abs(f)*sweep)+n*(depth-f**2*.387)
                for f in (-1.,-.77,-.424,0,.424,.77,1.)]
        sheet([strip(-.756,.131,.071,.931),strip(-.467,.128,.245,.998),
               strip(.223,-.073,.301,1),strip(.672,-.255,.19,.952)],-.657*n+.047*d,
               'satin' if k in (0,4) else 'armor','coat')
        front=strip(.367,-.069,.337,.875)
        sheet([front,[q+.084*d for q in front]],-.192*n,'rib','void')
        for j in [-1,1]:
            q=p+u*(j*w*.748)-d*.223+n*.049
            bolt(q,n,.081,'titan')
        if k==0:
            block(p-d*.249+n*.306,u,d,1.274,.304,.131,'void',.153)
            for j in (-1,0,1):block(p-d*.239+n*.372+j*.322*u,u,d,.221,.095,.042,'edge',.07)
    finish(.016,3)
    begin(name(s)+' / Femoral bypass',bone(s,'Thigh'),BOOK5,s)
    for j in (-1,1):
        p=[mid(z)+X*j*w+Y*y for z,w,y in [(43.473,1.38,-1.741),(42.253,2.521,-.849),(40.891,2.753,-.556),
            (38.812,2.812,-.586),(35.876,2.577,-.418),(34.722,2.282,-.426),(33.795,1.415,-1.353)]]
        hose(p,.226,'hose',16,4)
        for ix in (1,2,4,5):
            v=(p[ix+1]-p[ix-1]).normalized()
            drum(p[ix],v,.291,.36 if ix in (1,5) else .204,'titan',16)
            if ix in (1,5):drum(p[ix]+v*.196,v,.267,.093,'bronze',20)
            pipe(p[ix],p[ix]-.48*j*X,.17,'rib')
    finish(.016,2)
def calf(s):
    begin(name(s)+' / Shin cooler',bone(s,'Shin'),BOOK5,s)
    # Central heat exchanger between two articulated cylinders.
    hull([(9.862,13.57,4.111,1.732,1.26),(12.424,13.11,4.463,2.614,1.788),
          (15.385,12.673,4.367,2.721,1.957),(17.33,12.41,4.124,2.995,2.204),
          (18.904,12.137,3.977,2.724,2.536),(20.285,12.046,4.165,2.729,2.472)],['coat','void','void','armor','rib'])
    # Formed guards return along the spine of the heat exchanger.
    for j in [-1,1]:
        strip=[]
        for z,x,y,w,sz in [(10.04,13.58,4.83,.544,.22),(12.369,13.238,5.536,.854,.333),
                          (16.51,12.42,5.396,1.006,.319),(17.514,12.403,5.152,1.015,.231),
                          (19.611,12.103,5.442,.749,.323)]:
            strip.append([(x+j*w,y,z),(x+j*(w+sz),y+.062,z-.111),(x+j*(w+.517),y-.552,z+.047)])
        sheet(strip,(0,-.705,-.018),'satin','coat')
    for h in range(7):
        p=V((13.068-h*.087,5.469-h*.025,12.604+.58*h))
        u=V((1,.008,.142));v=V((.141,0,-1))
        block(p,u,v,1.819+h*.044,.327,.487,'rib',.127)
        block(p+.243*Y+.067*Z,u,v,1.766+h*.025,.072,.084,'titan')
    hull([(16.913,12.61,5.076,1.995,1.193),(17.64,12.29,5.238,2.111,1.224),
          (18.959,12.139,5.055,2.356,1.53),(19.582,12.061,4.933,2.117,1.774)],'armor')
    # Lapped housing above the ram head, beneath the knee block.
    hull([(21.913,11.893,3.564,4.121,1.868),(22.814,11.527,3.454,4.274,1.871),
          (24.516,11.141,2.945,3.898,1.785),(24.929,11.037,2.77,3.381,1.591)],'coat')
    for i in range(4):
        x=11.497-.073*i;y=4.572-.159*i;z=22.45+i*.541
        strip=[(x+j*2.16,y-.463*abs(j)**1.6,z-.062*abs(j)+.123*j) for j in [-1,-.695,0,.695,1]]
        sheet([strip,[V(v)+Z*.303+Y*.117 for v in strip]],(0,-.75,.136),'rib','titan')
    finish(.028)
    begin(name(s)+' / Calf service',bone(s,'Shin'),BOOK5,s)
    p=V((12.288,5.831,18.35))
    drum(p,Y,.559,.398,'void',24)
    rim(p+Y*.166,Y,.479,.276,.202,'titan',28)
    drum(p+Y*.231,Y,.263,.156,'bronze',12)
    block(p+Y*.297,X,Z,.348,.098,.079,'void')
    bolts(p+Y*.271,Y,.381,6,.056,'alloy')
    # Twin dark pipes with clamped ends, clear of the polished shaft.
    for j in (-1,1):
        pts=[(13.45+.564*j,4.262,9.581),(13.308+.65*j,5.065,10.682),(13.262+.823*j,5.281,11.58),
            (13.08+1.143*j,5.417,13.448),(12.579+1.246*j,5.232,16.011),(12.453+1.213*j,4.871,17.973)]
        hose(pts,.13,'hose',12)
        for i in (1,2,4): drum(pts[i],V(pts[i+1])-V(pts[i-1]),.166,.268,'titan',16)
    finish(.009)
def ankle(s):
    begin(name(s)+' / Heel pads',bone(s,'Keel'),BOOK5,s)
    # Armoured traction blocks across the original two offset heel castings.
    for i in (0,1):
        x=9.36+5.542*i
        y=8.781+1.488*i
        u=V((.963,.268,0));v=Z
        n=Z.cross(u).normalized()
        for k in range(3):
            q=V((x+.045*k,y-.178*k,.642+.679*k))
            block(q,u,v,3.277-k*.176,.531,.552,'armor',.162)
            for j in range(5):
                e=q+u*(j-2)*(.572-.036*k)+n*.267
                block(e,u,v,.37-.024*k,.433,.151,'void',.15)
        q=V((x+.143,y-.489,2.676))
        block(q,u,v,2.995,.694,.711,'coat')
        for j in [-1,1]: bolt(q+u*j*1.038+.342*n,n,.126,'titan')
    finish(.028,2)
