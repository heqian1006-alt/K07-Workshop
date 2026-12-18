def studio_motion():
    def path(o,prop):
        channels=sorted([f for f in fcset(o) if f.data_path==prop],key=lambda q:q.array_index)
        return lambda j:[c.evaluate(j)for c in channels]
    # Brake the turn a few frames before the shoulder, let the visor briefly catch the lens, let it pass.
    head0=obj('Bridge')
    pose=path(obj('Torso'),'rotation_quaternion');hip=path(obj('Spine'),'location')
    wipe05(cam,['location','rotation_quaternion','lens','dof.focus_distance','dof.aperture_fstop'])
    wipe05(head0,['rotation_quaternion'])
    rail05.rotation_euler=M(((0,-1,0),(0,0,1),(-1,0,0))).to_euler()
    for j in range(F1,F2+1):
        ref=391+(j-F1)*.5;t=(j-F1)/60
        def window(a,c,d,e):return E(ref,a,c)-E(ref,d,e)
        glance=window(459,471,475,489)
        cross=window(398,434,439,469)+E(ref,501,534)*.941
        heat=window(404,428,442,473)
        flare=window(477,488,495,506)
        h=V(hip(j))+obj('Spine').delta_location
        R=Q(pose(j)).normalized()
        root=h+obj('Torso').location+R@head0.location
        # Tight tracking. Separation from the shoulder is controlled by azimuth, not object scaling.
        az=-.236+.4185*cross-.017*glance+.031*sin(2.1*t)
        p=root+R@V((40,40*az,.63+.42*sin(t*3.16)-5.17*cross))
        turn=2.1+3.6*cross+glance*10.65+1.17*sin(t*2.1)
        neck=Z(turn)@X(-6.1+sin(t*3.6)*2.65+4.28*glance)@Y(2.6*sin(t*1.7)-3.8*glance)
        quat(head0,neck,j);A=R@neck
        F=root+A@V((1.25,-4.43,2.58))
        # Canted side profile through wet glass.
        l=71+19.5*E(ref,393,462)-6*cross+1.66*glance-7*E(ref,508,535)
        d=(F-p).length
        cx=.96-.45*E(ref,390,432)+.065*heat-.083*window(430,444,448,460)+.015*glance-.14*E(ref,511,539)
        cy=.258+.026*window(406,440,457,475)+.082*E(ref,489,515)+.023*sin(3*t)+.010*glance
        lookq=(F-p).to_track_quat('-Z','Y')@Z(-2.17+1.74*sin(1.56*t))
        offset=V(((cx-.5)*20.25/l,(.5-cy)*36/l,-1)).normalized()
        q=lookq@offset.rotation_difference(V((0,0,-1)))
        p+=V((.043*sin(10*t),.095*sin(7*t),.062*cos(9.5*t)))
        cam.location=p;key(cam,j,'location');quat(cam,q,j)
        cam.data.lens=l;cam.data.dof.aperture_fstop=.244+.089*cross
        cam.data.dof.focus_distance=d-11.17*window(413,432,441,455)-12.54*E(ref,513,537)
        key(cam.data,j,'lens');key(cam.data.dof,j,'focus_distance','aperture_fstop')
        # Two hard light sources reflected in the curved panels, with a warm arc low on the cheek.
        L=root+A@V((.09,-6.08,3.91))
        beam05.location=L;beam05.rotation_euler=(A@V((.014,-1,-.018))).to_track_quat('-Z','Y').to_euler()
        beam05.data.energy=(15800+3840*sin(3.77*t))*(1-.98*flare)
        key(beam05,j,'location','rotation_euler');key(beam05.data,j,'energy')
        shaft05.location=L+A@V((0,-6.4,0));shaft05.rotation_euler=(A@V((0,-1,0))).to_track_quat('Z','Y').to_euler()
        key(shaft05,j,'location','rotation_euler')
        eye=F+A@V((-3+2.5*sin(5.1*t),-4.8,.35));look(fresnel05,eye,F);fresnel05.data.energy=541+1520*glance
        key(fresnel05,j,'location','rotation_euler');key(fresnel05.data,j,'energy')
        brow.location=L+A@V((.13,-.52,.04));brow.data.energy=163+97*cos(t*3.11)+1280*glance+910*flare
        key(brow,j,'location');key(brow.data,j,'energy')
        drift(bloom05,j,L+A@V((0,-1.9,0)),(2.95+3.3*flare+.7*glance,3.4+5.35*flare,2.36+3.8*flare+.88*glance))
        for o,fr,to,w in [
          (red05,(26,-6.6,-10),(10,-1,-5),455+9300*heat),
          (sun05,(-7,-15,4.85),(0,-2,1.6),3680+5400*window(403,422,469,501)+39800*flare),
          (edge05,(2,8,12),(0,-1,1),24200+48530*E(ref,504,538)),
          (glint05,(18,-12-8*sin(2.5*t),6.63+4*cos(2.95*t)),(3,-4,1),134+290*window(439,466,471,482)),
          (flare05,(-11,8,3),(12,0,-3),9500+123000*E(ref,523,540))]:
            look(o,root+R@V(fr),root+R@V(to));key(o,j,'location','rotation_euler')
            o.data.energy=w;key(o.data,j,'energy')
        ember05.inputs['Emission Strength'].default_value=.002+3.2*window(415,441,452,465)
        ember05.inputs['Emission Strength'].keyframe_insert(data_path='default_value',frame=j)
        rain05.location=F+V((0,0,-4))+V((0,.74,-1))*(t*12%19-9);key(rain05,j,'location')
        rail05.location=((ref-480.4)*.426,.5,-17);key(rail05,j,'location')
    for ob in [cam,head0,rail05,rain05]:
        for c in fcset(ob):
            for k in c.keyframe_points:
                if int(k.co.x) in (782,1080):k.interpolation='CONSTANT'
                elif 783<=k.co.x<1080:k.interpolation='CONSTANT' if ob==rain05 else 'LINEAR'
            c.update()
studio_motion()
s.frame_set(981)
print('Optics ready')
# Window reveals: a continuous row of mullions plus a pair of slanted interior reflections.
def lintels():
    glass=Batch()
    for x in [0,.122]:
        glass.box((x,0,-5),(.108,9,.28),'night')
        glass.box((x+.049,0,-5.14),(.016,9,.033),'steel')
    glass.box((-.147,.04,-5.17),(.19,.32,.067),'nickel')
    glass.box((.03,0,-5.18),(.29,.33,.14),'night')
    glass.box((0,-1.18,-5),(16,.125,.36),'night')
    glass.box((0,-1.114,-5),(16,.028,.34),'steel')
    ob=cut05(glass.finish('Glazing • intermediate stile',.012));ob.parent=cam
    for j in range(F1,F2+1):
        t=(j-1)*.5
        xx=-1.77+.132*(t-391) if t<419 else -3.7+.122*(t-419)
        ob.location=(xx,.035*sin(.15*t),0);key(ob,j,'location')
    for fc in fcset(ob):
        for k in fc.keyframe_points:k.interpolation='CONSTANT' if int(k.co.x)==838 else 'LINEAR'
lintels()
