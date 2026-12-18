# Single trajectory through the cloud base and into the same ocean. Time zero = first contact.
def approach():
    first=1309
    keep=('Whitecaps','Wild sky','Headlands','Sunbreak','Starboard rim','Cloud bounce','Sea bounce','Horizon','Photoflood','Anchorage','Rescue tug','Sea air','Coastguard','Air patrol')
    for o in list(city.objects):
        label=o.name[5:]
        if label.startswith(keep):
            for k in ['hide_render','hide_viewport']:
                setattr(o,k,False);key(o,1309,k)
        elif label.startswith(('Amber limb','Stratus','Updraft particles','Wake • hot','Upper cloud','Vapour streak','Ballistic spray','Rain0')):
            exclude(o,1309,1518)
    cam.data.clip_end=1560
    for k in ('hide_render',):
        for o,d in sheets[1:]:
            fc=next((q for q in fcset(o) if q.data_path==k),None)
            if fc:
                for pt in fc.keyframe_points:
                    if 1309<=pt.co.x<=1518:pt.co.y=0.
                fc.update()
    seaLight=sceneobj('Sunbreak')
    for o in (sceneobj('Starboard rim'),seaLight,sceneobj('Horizon')):
        full=next(c for c in fcset(o.data) if c.data_path=='energy').evaluate(1519)
        firekeys(o,[(1309,.43*full),(1431,.39*full),(1479,.52*full),(1515,1.26*full)])
    key1=practical('Cloud key',ws(-39,36,255),ws(0,0,214),(.59,.78,1),1850000,(27,38),first,1519,.25)
    key2=practical('Cloud sun',ws(32,7,279),ws(-15,-3,221),(1,.483,.173),890000,(14,26),first,1519,.18)
    key3=practical('Cloud bounce upper',ws(8,-65,226),ws(0,-3,213),(.51,.74,1),215000,(78,52),first,1519,.05)
    for o,w in [(key1,1850000),(key2,890000),(key3,215000)]:
        firekeys(o,[(1309,w),(1364,.96*w),(1426,w*(.21 if o==key2 else 1.12)),(1451,w*.68),(1495,w*.07),(1519,.0)])
    mist4=cloud('Rain in clouds',(.385,.477,.585),(.212,.286,.405),.024,.019)
    for i,(x,y,z,xx,yy,zz) in enumerate([(-67,39,161,93,111,51),(43,87,138,99,122,45),(9,-23,134,89,34,20),(-59,-52,96,45,44,16),(42,6,121,28,48,21),(-42,61,197,54,52,35)]):
        o=mist('Shelf • low scud',mist4);o.scale=(xx,yy,zz);o.location=ws(x,y,z);fixed(o,first,1800)
    actors=[obj(n) for n in ['Spine','Torso','Bridge','Lead.Thigh','Lead.Shin','Lead.Keel','Aft.Thigh','Aft.Shin','Aft.Keel','Port.Mantle','Starboard.Mantle','Port.Humerus','Starboard.Humerus','Port.Gauntlet','Starboard.Gauntlet']]
    # Resolve the actual entry pose, not a second unrelated landing.
    s.frame_set(1519)
    final={o:o.rotation_quaternion.copy() for o in actors}
    rig=obj('Spine')
    def rotkey(o,r,j,blend):quat(o,r.slerp(final[o],blend),j)
    for j in range(first,1519):
        t=(j-1519)/60;phase=t+3.5
        mix=E(t,-1.426,-.018)
        h=ws(2+5.4*t*t*.148,1.5+2.45*t*t,38.9-75.6*t-4.905*t*t)
        rig.location=h-rig.delta_location;key(rig,j,'location')
        rock=Y(-17+14*E(t,-3.3,-1.7))@X(11+18*sin(phase*.93))@Z(-12+26*E(t,-3.45,-1.43))
        rib=Z(-21+16*sin(1.26*phase))@X(19+7*sin(2*phase))
        rotkey(rig,rock,j,mix);rotkey(obj('Torso'),rib,j,mix)
        rotkey(obj('Bridge'),X(-16+3*sin(3*phase))@Z(14-7*phase),j,mix)
        for d,n,leg in [(-1,'Port','Lead'),(1,'Starboard','Aft')]:
            k=E(t,-2.61+.21*d,-1+.26*d)
            arm=Y(-d*(67+20*d+11*sin(1.7*phase)-25*k))@X(-37+21*sin(2.11*phase+d))
            rotkey(obj(n+'.Humerus'),arm,j,mix)
            rotkey(obj(n+'.Mantle'),Q().slerp(arm,.56),j,mix)
            rotkey(obj(n+'.Gauntlet'),X(-23-17*k+7*sin(2*phase+d)),j,mix)
            rotkey(obj(leg+'.Thigh'),Y(-d*(17-13*k))@X(-31+18*d+6*cos(2*phase)-19*k),j,mix)
            rotkey(obj(leg+'.Shin'),X(59+12*sin(phase)+16*k-19*d),j,mix)
            rotkey(obj(leg+'.Keel'),X(-4-7*d+6*k),j,mix)
        for o,(x,y,z) in zip((key1,key2,key3),[(-41,32,45),(34,21,21),(-10,-68,-4)]):
            look(o,h+V((x,y,z)),h+V((0,0,13)));key(o,j,'location','rotation_euler')
    for j in range(1519,1543):
        t=(j-1519)/60
        loc=ws(2,1.5,24.9+14*max(0,1-t/.38)**2)
        rig.location=loc-rig.delta_location;key(rig,j,'location')
    # One uninterrupted tracking move. A little follow-through after the impact.
    marks=[(-3.5,-26,-102,9,8,29.4,-5),(-2.7,-8,-89,.8,13,30.1,-3.2),(-1.85,14,-68,1,16,29,2.7),(-1.26,24,-59,-4,16,27,5.2),(-.76,27,-64,-12,11,26,3.2),(-.28,29,-74,-21,5,28,-.67),(0,31,-79,-24.5,2,30,-2.62),(.235,31.4,-80,-13.3,5.9,29.7,-3.2),(.53,30,-82,-12.5,5.8,29.5,-3),(1.06,25,-85,-15,4.7,29.34,-2.1),(1.84,18,-91,-21.5,5.2,31.6,-.4),(2.68,6,-108,-31.21,4.21,34,.45),(3.7,-8,-120,-31,5,36.1,.91),(4.7,-21,-131,-29.3,5.2,36.7,1)]
    def read(o,name,j):
        ff=sorted([c for c in fcset(o) if c.data_path==name],key=lambda c:c.array_index)
        return [c.evaluate(j)for c in ff]
    for j in range(1309,1801):
        t=(j-1519)/60
        h=V(read(rig,'location',j))+rig.delta_location
        x,y,z,a,l,r=smoothrow(marks,t)
        shake=sum(exp(-5*(t-d))*sin(29*(t-d))if t>d else 0 for d in [0,.3,3.74])
        eye=ws(x+.105*sin(5*t),y+.086*cos(5.3*t),max(11.98,h.z+z)+.21*shake)
        at=h+V((1.2*sin(2*t),-4.3,a+1.53*shake))
        markcam(j,eye,(at-eye).to_track_quat('-Z','Y')@Z(r+2.91*shake),l,(at-eye).length,.93)
    smoothcam(1309,1800,[cam,cam.data]+actors)
approach()
s.frame_set(1420)
