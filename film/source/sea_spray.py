def sea_spray():
    r=random.Random(821)
    g,p=mat('Spindrift',(.24,.41,.46),.035,.29,.32)
    p.inputs['Coat Weight'].default_value=.58
    vapor=cloud('White water',(.76,.89,.99),(.259,.488,.71),.049,.107)
    air=cloud('Brume',(.16,.32,.46),(.19,.35,.52),.0038,.0025)
    veil=only_water(mist('Sea air',air));veil.scale=(196,212,47);veil.location=ws(0,3,13)
    for x,y,f,scale in [(-10,-9,1519,1.4),(11,11,1526,1.05),(11,10,1694,.66),(11,-31,1736,1.04)]:
        # Separate the aerated curtain from the outer ballistic drops.
        for side in (-1,1):
            o=only_water(mist('Shoal • atomised sea',vapor),f,min(f+187,1800))
            for dt,size,h in [(0,.04,0),(8,.33,1.5),(28,.81,5.84),(59,1,9.25),(94,1.12,6.73),(133,1.16,3.41),(187,.21,.71)]:
                q=scale*size
                drift(o,f+dt,ws(x+side*(7+size*12)-.038*dt,y-5+.031*dt,10+h*scale),(q*13,q*10,q*(12 if dt<=94 else 8)))
        G=Batch()
        for j in range(48):
            a=pi*2*j/48;v=V((cos(a),sin(a),0));b=V((-sin(a),cos(a),0))
            w=r.uniform(.54,2.6);h=r.uniform(.19,1)**1.12*10.6
            # Slivers of breaking opaque water, rising out of the pressure ring.
            for k in range(214):
                s1=r.uniform(-.11,.11);st=r.random();z=r.uniform(.4,1.26)*(h+3.4)*st
                c=v*r.uniform(7,14)+b*r.uniform(-1.65,1.65)+V((0,0,z))
                a1=r.uniform(.018,.181)*(1.36-st);hd=v*(a1*1.38)+V((0,0,a1*2.22))
                G.add([c-b*a1,c-v*.76*a1,c+b*a1,c+hd],[(0,1,3),(1,2,3),(2,0,3),(0,2,1)],'Spindrift')
        o=only_water(G.finish('Wave • torn crests'),f,min(1800,f+113))
        for dt,k in [(0,.012),(7,.417),(23,.82),(40,1),(66,.73),(95,.32),(113,.08)]:
            w=.68+.012*dt
            drift(o,f+dt,ws(x-.025*dt,y,9.78-.00043*dt*dt),(w,w,k*scale))
    # Narrow helicopter lamps fade in and out behind the rain.
    for d in [-1,1]:
        g=Batch()
        g.box((0,0,0),(2.46,3.87,1.39),'steel')
        g.bar((-2.7,-.21,.17),(2.7,-.21,.17),.17,'steel')
        for a in [-1,1]:
            g.cyl((a*2.41,-.21,-.32),(a*2.41,-.21,.71),.4,'night')
            g.box((a*2.41,-.59,.11),(.13,.1,.21),'red' if a<0 else 'ice')
            g.box((a*.82,-1.19,-.61),(.32,.34,.31),'night')
        g.box((0,-1.14,.38),(2.1,2.5,.91),'glass')
        g.bar((0,1,0),(0,8,1),.46,'steel')
        g.cyl((0,0,.55),(0,0,1.5),.122,'trim');g.bar((-5,0,1.5),(5,0,1.5),.09,'steel')
        g.box((0,-1.92,-.54),(.64,.54,.64),'strobe');g.box((0,8.1,1.1),(.27,.25,.24),'red')
        craft=only_water(g.finish('Coastguard'))
        lamp1=only_water(lamp('Air patrol',(.62,.81,1),176000,.32,1.,'SPOT'))
        lamp1.data.spot_size=.189;lamp1.data.spot_blend=.68
        for k in range(7):
            loc=ws(d*(29+3*cos(k*.81))-1.4*k,39-5*k,56+d*7+3.1*sin(k))
            craft.location=loc;key(craft,1519+k*52,'location')
            look(lamp1,loc+V((0,-2,-.56)),ws(-7+sin(k)*7,-24,28+d*12+sin(k*.8)*9))
            key(lamp1,1519+k*52,'location','rotation_euler')
sea_spray()
s.frame_set(1692)
print('Offshore unit complete',len(s.objects))

# Recede the nearest streaks and restore subject focus for the long seascape.
for i in (0,):
    sh=sheets[i][0]
    act=sh.animation_data.action
    for c in act.layers[0].strips[0].channelbags[0].fcurves:
        if c.data_path=='hide_render':
            for p in c.keyframe_points:
                if p.co.x>=1519:p.co.y=1
            c.update()
for j,v in [(1518,.46),(1519,.91),(1800,.91)]:cam.data.dof.aperture_fstop=v;key(cam.data.dof,j,'aperture_fstop')
s.frame_set(1743)
