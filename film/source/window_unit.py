# Unit B. Maintain velocity through whip pans, keep cut boundaries discontinuous.
def smoothrow(table,f):
    i=next((i for i in range(len(table)-1) if f<table[i+1][0]),len(table)-2)
    a,b,c,d=[table[max(0,min(len(table)-1,i+l))] for l in (-1,0,1,2)]
    dt=c[0]-b[0];u=max(0,min(1,(f-b[0])/dt))
    return [b[z]+(c[z]-b[z])*u*u*(3-2*u)+dt*u*(1-u)*((1-u)*(c[z]-a[z])/(c[0]-a[0])-u*(d[z]-b[z])/(d[0]-b[0])) for z in range(1,len(b))]
def smoothcam(first,last,items):
    for o in items:
        for fc in fcset(o):
            if fc.data_path.startswith('hide_'):continue
            for k in fc.keyframe_points:
                if first<=k.co.x<last:k.interpolation='LINEAR'
                elif k.co.x in (first-1,last):k.interpolation='CONSTANT'
            fc.update()
def markcam(j,p,q,l,dof,stop):
    cam.location=p;key(cam,j,'location');quat(cam,q,j)
    cam.data.lens=l;cam.data.dof.focus_distance=dof;cam.data.dof.aperture_fstop=stop
    key(cam.data,j,'lens');key(cam.data.dof,j,'focus_distance','aperture_fstop')
def fixed(o,start,end):
    for f,z in [(1,True),(start,False),(end+1,True)]:
        o.hide_viewport=z;o.hide_render=z;key(o,f,'hide_viewport','hide_render')
    return o
def exclude(o,start,end):
    for k in ['hide_viewport','hide_render']:
        fc=next((q for q in fcset(o) if q.data_path==k),None)
        sample=lambda j:bool(round(fc.evaluate(j))) if fc else getattr(o,k)
        values=[(j,sample(j)) for j in [start-1,end+1] if j>0]
        if fc:
            keys=fc.keyframe_points
            for i in range(len(keys)-1,-1,-1):
                if start<=keys[i].co.x<=end:keys.remove(keys[i],fast=True)
            fc.update()
        for j,v in values+[(start,True),(end,True)]:setattr(o,k,v);key(o,j,k)
def sceneobj(tag):return s.objects['VD / '+tag]
def practical(tag,p,t,c,w,span,a,b,v=.16):
    o=lamp(tag,c,w,span,v);look(o,p,t);return fixed(o,a,b)
def firekeys(o,seq):
    for t,v in seq:o.data.energy=v;key(o.data,t,'energy')

# Continuous dolly past the mooring bit. Start on the plinth and open the view toward the ankle.
def quay2():
    for fc in fcset(blast.data):
        if fc.data_path=='energy':
            for k in fc.keyframe_points:
                if 1081<=k.co.x<=1308:
                    k.co.y*=.095;k.handle_left.y*=.095;k.handle_right.y*=.095
            fc.update()
    slip=mist('Spindrift • foot',cloud('Rising off the pier',(.34,.43,.53),(.12,.165,.23),.061,.16));fixed(slip,1081,1308)
    for j in range(1081,1310,4):
        t=(j-1081)/227;u=E(t,.019,.48)
        drift(slip,j,(16.21+.47*t,-106.36+6*t,.4),(1.6+1.6*u,6+1.26*t,1.05+.79*u))
    gan=sceneobj('Gantry • west apron')
    gan.location.y=4.06
    exclude(sceneobj('Street architecture'),1081,1308)
    D=Batch();D.box((2,-104,-.2),(180,230,.39),'macadam')
    for delta in (-1.4,-.667,.9,1.04):
        D.box((21.24+delta,-104,.023),(.019,36,.034),'steel')
    for z in (5.8,10.2,16.7):
        for delta in (-1,0,1):D.bar((-12,-132+delta*.3,z),(-12,-88,z+2.34+delta*.34),.04,'steel')
    for i in range(6):
        D.bar((-19,-116+i*4,0),(-19,-116+i*4,60),.18,'steel')
        D.bar((-19,-116+i*4,14),(-19,-112+i*4,25),.14,'steel')
    fixed(D.finish('Apron • flooded'),1081,1308)
    flood=mist('Offshore fog',cloud('Apron dawn',(.28,.32,.49),(.19,.123,.044),.069,.05))
    flood.location=(-31,-108,18);flood.scale=(14,75,66);fixed(flood,1081,1308)
    bounce=practical('Dock • whitecap',(8,-101,4),(21,-105,0),(.56,.77,1),4820,(4,.76),1081,1308,.04)
    a=practical('Dock • relief',(23,-108,11),(12,-102,3),(.16,.38,.76),1050,(1.9,7.1),1081,1308,.04)
    for o in [ob for ob in city.objects if ob.name.startswith(('VD / Ballistic spray','VD / Impact'))]:exclude(o,1081,1308)
    for ob in list(city.objects):
        if ob.name.startswith(('VD / Financial district','VD / North piers','VD / South skyline','VD / Rain palms','VD / Median • windblown','VD / Arc.00','VD / Rainlight')):exclude(ob,1081,1308)
    # Add a mushroom lip, base gussets and a worn rope groove to the quayside bollard.
    G=Batch()
    for sign in [-1,1]:
        for i in range(4):
            x,y=19.58,-103.86
            a=i*pi/2+sign*.39
            G.box((x+.45*cos(a),y+.45*sin(a),.17),(.45,.079,.34),'night',Z(math.degrees(a)))
            G.cyl((x+.69*cos(a),y+.69*sin(a),.11),(x+.69*cos(a),y+.69*sin(a),.181),.062,'nickel',6)
    for z,z2,r,m in [(0,.133,.835,'steel'),(.131,.198,.629,'night'),(.191,.243,.577,'steel'),(2.93,3.06,.537,'steel'),(3.15,3.23,.627,'night')]:
        G.cyl((x,y,z),(x,y,z2),r,m,48)
    fixed(G.finish('Cleat lip',.026),1081,1308)
    for i in range(4):
        lit=practical('Quay running lights',(17.76,-107.43+i*1.69+.45*sin(i*2.5),.37+.194*sin(i)),(21.17,-105,.06),(.59,.8,1),119 if i%2 else 47,(.58+.11*i,.26),1081,1308,.005)
        lit.visible_camera=False
    wash=practical('Apron cloud',(-1,-106,14),(12,-101,3),(.17,.64,.93),11300,(3,7),1081,1308,.78)
    rim1=practical('Sodium gantry',(-5,-116,18),(-10,-107,15),(1,.56,.19),29000,(8,5),1081,1308,.35)
    K=Batch()
    for y in (-110,-104,-100):
        for z in [4.34,8.67,13.22,24.6,30]:
            K.box((-9,y,z),(.16,1.27,.33),'night')
            K.box((-8.901,y,z),(.04,.94,.145),'sodium')
        for k in range(7):
            K.bar((-12,y+k*.063,8),(-14,y-21,25+k*.524),.055,'steel')
    fixed(K.finish('Quay • yard lamps'),1081,1308)
    for j in range(1081,1309):
        u=(j-1081)/227
        r=E(u,0,.5)
        eye=V((22.96+.32*u,-103.17-3.25*E(u,-.08,.58),.449+.052*cos(5*u)))
        aim=V((10.5,-108.11+3.82*r+.32*u,4.82-.41*r))
        markcam(j,eye,(aim-eye).to_track_quat('-Z','Y')@Z(.94-.87*r),26.5-1.4*r,5.1+6.96*E(u,.04,.41),.55)
    smoothcam(1081,1308,[cam,cam.data])
quay2()
