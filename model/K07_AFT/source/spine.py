"""Articulated dorsal torque spine and line routing. Separate Thorax/Pelvis transforms."""
vertebra=[(72.36,8.852,3.93),(70.73,10.123,4.471),(69.04,11.161,4.24),
          (67.31,11.798,4.044),(65.57,11.67,4.07),(63.87,11.066,3.991),
          (62.18,10.44,3.79),(60.49,9.54,3.611),(58.83,8.457,3.56),
          (57.04,6.651,3.261),(55.36,6.51,3.44),(53.68,6.266,3.527),
          (52,6.054,3.84),(50.32,6.172,4.281),(48.64,6.51,4.59),(46.96,6.69,4.36)]
def vertebrae(upper):
    lbl='Thoracic' if upper else 'Lumbar';parent=T if upper else WA
    ids=range(9) if upper else range(9,len(vertebra))
    begin(lbl+' / Spinal harness',parent,BOOK4)
    # Mild C curve. Backbone deliberately recessed behind each moving plate.
    ranks=[]
    for i in ids:
        z,d,w=vertebra[i];ranks.append((z,0,d-2.233,w*.769,3.171))
    hull(ranks[::-1],'void',.269)
    for i in ids:
        z,d,w=vertebra[i]
        q=V((0,d-1.084,z-.065))
        drum(q,X,.813,w*.931,'rib',20)
        for s in [-1,1]:
            end=q+X*s*w*.433
            drum(end,X,.664,.496,'void',24)
            rim(end+s*.236*X,X,.594,.312,.127,'titan',28)
            drum(end+.292*s*X,X,.247,.125,'bronze',12)
        hull([(z-.849,0,d-.881,w*.552,1.371),(z-.481,0,d-.842,w*.788,1.775),
              (z+.386,0,d-.984,w*.848,1.904),(z+.723,0,d-1.083,w*.705,1.574)],'armor',.174)
    finish(.038,3)
    begin(lbl+' / Segmented plates',parent,BOOK4)
    for i in ids:
        z,d,w=vertebra[i]
        def arch(zz,width,f,fall):
            return [(x*w*.5*width,d+f-depth,z+zz-fall*abs(x)) for x,depth in
                 [(-1,.714),(-.72,.232),(-.298,.008),(.298,.008),(.72,.232),(1,.714)]]
        shell=[arch(.765,.714,.0,.211),arch(.497,.973,.175,.222),arch(-.156,1,.218,.308),
               arch(-.711,.588,.039,.043)]
        sheet(shell,(0,-.747,.081),'armor' if i not in (0,7,10,14) else 'satin','coat')
    finish(.041,3)
    begin(lbl+' / Spinal ferrules',parent,BOOK4)
    for i in ids:
        z,d,w=vertebra[i]
        def channel(dx,y):
            return [[(-dx,d+y+off,z+dz),(dx,d+y+off,z+dz)] for off,dz in [(-.022,.743),(.143,.568),(.218,-.167),(.047,-.674)]]
        sheet(channel(.214,.04),(0,-.147,.02),'void')
        if i<8:
            sheet(channel(.055,.07),(0,-.076,.011),'white')
        else:
            sheet(channel(.107,.066),(0,-.067,.01),'titan')
        for j in [-1,1]:
            for t in [-.17,.26]:
                bolt((j*w*.2921,d+.02,z+t),(j*.224,1,-.08),.087,'titan')
            if i in [1,5,8,11,14]:
                block((j*w*.29,d-.044,z+.056),(.914,-j*.245,0),Z,.535,.087,.191,'edge',.096)
            else:
                block((j*w*.333,d-.141,z+.072),(.914,-j*.245,0),Z,.653,.139,.181,'coat',.173)
    finish(.009)
def flex(s):
    begin(name(s)+' / Lumbar bank',WA,BOOK4,s)
    for i in range(2):
        a=V((2.37+i*1.37,4.886-.57*i,49.22+i*.272))
        b=V((3.153+2.001*i,6.062-i*.685,59.090+i*.871))
        ram(a,b,.642-i*.079)
        for p in [a,b]:
            drum(p,X,.828,1.67,'coat',28)
            drum(p+.814*X,X,.59,.221,'titan',20)
        hull([(48.57+i*.26,a.x,a.y-.226,1.15,1.98),(49.414+i*.26,a.x,a.y-.489,1.772,2.46),
              (50.50+i*.236,a.x,a.y-.437,1.55,1.742)],'armor')
        for j in range(5):
            q=a.lerp(b,.213+.039*j)
            rim(q,b-a,.693-i*.064,.534,.118,'rib',20)
    hull([(58.27,3.856,4.687,4.18,2.511),(59.38,4.11,4.29,4.681,4.615),(60.304,4.26,3.941,4.05,4.089)],'rib')
    finish(.033)
def conduit(s):
    begin(name(s)+' / Hose comb',WA,BOOK4,s)
    for i in range(4):
        p=[(3.27+i*.583,3.249,47.812),(3.62+i*.62,4.31,48.84),
           (3.611+i*.618,5.32-i*.247,50.103+i*.433),
           (2.877+i*.801,5.968-i*.405,52.767+i*.286),
           (2.761+i*.852,6.351-.378*i,55.67+i*.469),
           (3.32+i*.85,6.361-.196*i,57.791+i*.37),
           (3.73+i*.821,5.273-.225*i,60.209)]
        hose(p,.210 if i!=2 else .253,'hose',16,5)
        for j in [1,3,5]:
            axis=(V(p[j+1])-V(p[j-1])).normalized();r=.252 if i!=2 else .308
            drum(p[j],axis,r,.338 if j!=3 else .156,'titan',16)
            if j!=3:drum(V(p[j])-.186*axis,axis,r*.979,.088,'bronze' if i==1 else 'rib',16)
        if i==3: hose([V(a)+V((.343,-.26,.105)) for a in p],.119,'titan',12,5)
    finish(.014)
def rails(s):
    begin(name(s)+' / Dorsal fluid lines',T,BOOK4,s)
    for i in range(2):
        seq=[]
        for j in [0,1,2,3,4,5,6,7,8]:
            z,y,w=vertebra[j]
            seq.append((w*.48+.22*i,y-.59-.25*i,z-.04))
        seq=[(1.98,6.67,74.01)]+seq+[(2.36+.569*i,5.639,58.56)]
        hose(seq,.146 if i==0 else .187,'titan' if i==0 else 'hose',12)
        for j in range(1,len(seq)-1):
            if j%2==i:
                drum(seq[j],V(seq[j+1])-V(seq[j-1]),.219 if i==0 else .239,.319,'rib',16)
    finish(.013)
