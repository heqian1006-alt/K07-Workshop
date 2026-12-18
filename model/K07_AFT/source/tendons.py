def endpoints(s,j):
    a=V((s*(12.089+j*2.411),5.43-j*.193,20.71+j*.257))
    b=V((s*(13.68+j*2.861),7.79,6.31))
    return a,b
def measure_stroke(s,j):
    ob=OB[bone(s,'Keel')]
    fc=ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
    ori=rest(ob);a,b=endpoints(s,j)
    ds=[]
    for frame in range(1,721):
        rot=Quaternion(tuple(f.evaluate(frame) for f in fc)).normalized()
        ds.append((rot@(b-ori)+ori-a).length)
    return min(ds), max(ds),ds.index(min(ds))+1,ds.index(max(ds))+1
def cleats(s):
    begin(name(s)+' / Calf yoke',bone(s,'Shin'),BOOK5,s)
    hull([(18.62,12.1,4.147,4.899,2.90),(19.85,12.1,4.71,6.64,3.242),
          (21.18,12.072,4.11,6.78,4.64),(22.46,11.47,3.93,5.96,2.541)],'armor')
    # Central cooling comb runs down between the two cylinders.
    for k in range(5):
        t=k/4;block((12.054-t*.322,6.185-t*.536,20.14+t*2.31),X,Z,2.404+t*.429,.413,.86,'rib')
    for j in [-1,1]:
        a,b=endpoints(1,j)
        drum(a,X,1.156,2.109,'titan')
        drum(a+X*.925*j,X,.917,.621,'coat')
        rim(a+X*1.28*j,X,.754,.44,.168,'bronze')
        drum(a+X*1.27*j,X,.427,.238,'alloy',8)
        bolts(a+X*1.36*j,X*j,.601,8,.061)
    finish(.024,3)
def footcleats(s):
    begin(name(s)+' / Heel fork',bone(s,'Keel'),BOOK5,s)
    for j in [-1,1]:
        a,b=endpoints(1,j)
        hull([(3.068,b.x,7.815,2.971,2.32),(3.799,b.x,8.18,2.331,3.11),
             (5.271,b.x,7.93,1.892,2.602),(6.34,b.x,7.765,1.643,2.353)],'satin',.205)
        drum(b,X,.941,1.781,'rib',32)
        rim(b+X*.893*j,X,.791,.491,.161,'titan',32)
        drum(b+X*.862*j,X,.459,.283,'bronze',16)
        for i in range(3):
            block((b.x,9.474-.069*i,3.62+.381*i),X,Z,1.91-.256*i,.177,.602,'coat',.16)
    finish(.039)
def socket(label,parent,p):
    ob=OB.get(label)
    if not ob:
        ob=bpy.data.objects.new(label,None);col(BOOK5).objects.link(ob)
        ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.157
    ob['d7']=True
    ob.parent=OB[parent];ob.location=p-rest(parent)
    return ob
def stroke(s,j):
    label=name(s)+(' • outer' if j>0 else ' • inner')
    a,b=endpoints(s,j)
    U=bone(s,'Shin');D=bone(s,'Keel')
    top=socket('D7 / '+label+' / Top pin',U,a)
    heel=socket('D7 / '+label+' / Heel pin',D,b)
    begin(label+' / Cylinder',U,BOOK5,1,a)
    # Local -Z tracks heel. Socket depth exceeds full contraction.
    turned(a,-Z,[(.727,.077),(.842,.59),(.842,1.77),(.733,2.11),(.718,7.438),
                 (.775,7.65),(.779,8.354),(.669,8.624),(.429,8.624),(.429,.757)],
           ['coat','armor','rib','coat','titan','rib','armor','void','void','coat'],32,True)
    for h,r,t,m in [(.981,.914,.198,'titan'),(1.375,.913,.149,'titan'),(2.146,.795,.118,'alloy'),
                 (5.995,.752,.257,'rib'),(6.989,.754,.103,'titan'),(7.869,.817,.203,'alloy'),
                 (8.304,.8,.171,'rib'),(8.65,.609,.209,'bronze'),(8.789,.529,.124,'titan'),(8.872,.478,.078,'void')]:
        rim(a-Z*h,Z,r,(.425 if h<8.75 else .420 if h<8.85 else .429) if h>8.432 else r-.123,t,m,36)
    hose([a+V((.45,.546,-1.173)),a+V((.414,.783,-2.247)),
             a+V((.303,.808,-4.173)),a+V((.27,.793,-6.556)),a+V((.26,.519,-7.732))],.103,'hose',10,3)
    for d in [2.341,5.9,7.133]:
        pipe(a+V((.338,.56,-d)),a+V((.34,.862,-d)),.142,'titan')
    cyl=finish(.019,2)
    begin(label+' / Ram',D,BOOK5,1,b)
    turned(b,Z,[(.415,.806),(.435,1.511),(.524,1.674),(.522,1.873),(.393,2.015),(.394,9.633)],
             ['rib','armor','titan','bronze','shaft'],36)
    rim(b+1.821*Z,Z,.545,.412,.126,'titan')
    shaft=finish(.014)
    for obj,target,axis in [(cyl,heel,'TRACK_NEGATIVE_Z'),(shaft,top,'TRACK_Z')]:
        ct=obj.constraints.get('Hydraulic alignment') or obj.constraints.new(type='DAMPED_TRACK')
        ct.name='Hydraulic alignment';ct.target=target;ct.track_axis=axis
        obj['axis']=axis;obj['align']=target.name
def achilles(s):
    cleats(s);footcleats(s)
    for j in (-1,1):stroke(s,j)
