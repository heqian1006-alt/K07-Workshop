# Optical foreground plate for reel 04. Use the very same camera and lens animation.
def island():
    global city
    main=city
    label='K07 • Palm plate'
    old=b.scenes.get(label)
    if old:
        for ob in list(old.objects):
            if ob!=cam:b.objects.remove(ob,do_unlink=True)
        b.scenes.remove(old)
    unit=b.scenes.new(label)
    city=unit.collection
    city.objects.link(cam)
    unit.camera=cam
    unit.world=b.worlds.new('Night garden')
    unit.world.color=(.008,.011,.015)
    unit.render.engine='CYCLES';unit.cycles.device='GPU'
    unit.cycles.samples=5;unit.cycles.use_denoising=False
    unit.cycles.max_bounces=1;unit.cycles.transparent_max_bounces=3
    unit.render.use_persistent_data=True
    unit.render.use_motion_blur=True;unit.render.motion_blur_shutter=.59
    unit.render.fps=60;unit.frame_start=633;unit.frame_end=782
    unit.view_settings.view_transform='AgX';unit.view_settings.look='AgX - High Contrast'
    unit.render.resolution_x=720;unit.render.resolution_y=1280;unit.render.resolution_percentage=100
    unit.render.film_transparent=True;unit.render.image_settings.file_format='PNG'
    unit.render.image_settings.color_mode='RGBA';unit.render.image_settings.color_depth='8'
    unit.render.use_border=True;unit.render.use_crop_to_border=True
    unit.render.border_min_x=0;unit.render.border_max_x=.5;unit.render.border_min_y=0;unit.render.border_max_y=.4
    unit.render.filepath='//palm/m_'
    rr=random.Random(136)
    G=Batch()
    base0=V((18.72,28.5,0))
    def trunk(q):return base0+V((-.57*q**2,.27*q,6.28*q))
    for i in range(33):
        t=i/33
        G.cyl(trunk(t),trunk(t+.031),.167-.062*t,'granite')
    G.finish('Windward palm • trunk')
    for i in range(23):
        G=Batch()
        phi=i*2.4014
        u=V((sin(phi),cos(phi),0));l=V((u.y,-u.x,0))
        L=rr.uniform(1.38,2.29);z=rr.uniform(.41,1.51);c=rr.uniform(.7,1.54)*(z+.18)
        def stem(q):return q*L*u+V((-.81*q*q,.043*q,z*q-c*q*q))
        for m in range(24):
            t=m/24
            G.bar(stem(t),stem(t+.043),.032-.019*t,'leaf')
            for side in (-1,1):
                out=side*l*(.25*sin(pi*t)**.61+.033)
                tip=out+V((-.056,0,-rr.uniform(.18,.34)*sin(pi*t)))
                G.add([stem(t),stem(t+.036),stem(t+.119)+tip,stem(t+.095)+tip],[(0,1,2,3)],'leaf')
        fr=G.finish('Windward palm • frond');fr.location=trunk(1)
        for j in range(630,789,4):
            t=(j-633)/60
            fr.rotation_euler=(.096*sin(t*6+i),.15*sin(5*t+.38*i)+.047*cos(t*10.25+i),.13*cos(6*t+.42*i))
            key(fr,j,'rotation_euler')
    for i,(p,tint,energy) in enumerate([((27,19,12),(.32,.62,1),1800),((10,24,2),(1,.42,.19),1100),((17,54,7),(.28,.42,.76),420)]):
        data=b.lights.new('Palm lantern','AREA');data.energy=energy;data.color=tint;data.shape='DISK';data.size=3
        light=b.objects.new('Palm sky',data);city.objects.link(light)
        look(light,p,trunk(.8))
    unit.frame_set(662)
    city=main
island()
