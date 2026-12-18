# Spectrum on black paint. Locked viewing transform from the approved still.
world=s.world;world.animation_data_clear();world.node_tree.animation_data_clear()
bg=world.node_tree.nodes['Background']
bg.inputs[1].default_value=.035
s.view_settings.exposure=-1.38
def lamp(tag,c,energy,dim,vol=.05,typ='AREA'):
    a=b.lights.new('VD / '+tag,typ);o=b.objects.new('VD / '+tag,a);city.objects.link(o)
    a.color=c;a.energy=energy;a.volume_factor=vol
    if typ=='AREA':a.shape='RECTANGLE';a.size=dim[0];a.size_y=dim[1]
    else:a.shadow_soft_size=dim
    return o
def look(o,p,t):
    o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
cold=(.11,.31,1);ice=(.54,.8,1);fire=(1,.162,.013);red=(1,.018,.009);purple=(.49,.027,1)
for side in [-1,1]:
    for i in range(-4,4):
        y=i*32
        o=lamp('Arc',pick([cold,ice,fire,red,purple]),8100,(7,3),.14)
        look(o,(side*23,y,11),(side*10,y-2,0))
rim=lamp('Lightning',ice,726000,(14,22),.22)
redrim=lamp('Foundry',red,186000,(6,30),.03)
edge=lamp('Arc Blue',cold,142000,(7,23),.07)
silk=lamp('Bounce',ice,48000,(21,7),.015)
blast=lamp('Scrape',fire,23500,2,.36,'POINT')
pilot=lamp('Underwater',(.22,.68,1),37000,(8,6),.037)
corelight=lamp('Plasma',fire,1310,1.12,0,'POINT')
fogmat=b.materials['Rain / 04 • Maritime vapor'].copy();fogmat.name='VD / Air'
node=next(n for n in fogmat.node_tree.nodes if n.type=='VOLUME_SCATTER')
node.inputs['Density'].default_value=.00068;node.inputs['Anisotropy'].default_value=.61
mesh=b.meshes.new('Mist');bm=bmesh.new();bmesh.ops.create_cube(bm,size=2);bm.to_mesh(mesh);bm.free()
fog=b.objects.new('VD / Spray cloud',mesh);city.objects.link(fog)
fog.scale=(86,200,94);fog.location=(0,-34,50);mesh.materials.append(fogmat);fog.display_type='WIRE'
def setlight(t,j,h,eye,c,hand,aim,r,neck,drag):
    flash=sum(k*exp(-((t-time)/length)**2) for time,length,k in [(1.25,.25,.9),(5.41,.086,2.5),(7.97,.28,1.4),(10.22,.114,.8),(12.69,.10,1),(16.64,.155,1.9),(20.18,.32,1.43),(26.66,.09,2),(28.18,.22,.78)])
    sky=524<=j<639;end=t>=26.57
    rear=7.31<t<10.542
    for o,col,p,d,w in [
      (rim,fire if sky else ice,(-18,34 if not rear else -23,51),(0,0,14),466000*(1+flash)),
      (redrim,fire if sky or t>10.73 else red,(28,4,16),(0,0,15),232000 if t<18 else 380000),
      (edge,purple if 6<t<10.7 else cold,(-30,-3,9),(0,0,15),213000),
      (silk,fire if sky else (.47,.66,1),(-3,-33,43),(0,0,21),23500*(1+.52*flash)),
      (pilot,fire if t>10.52 else (.11,.34,1),(-16,-13,-38),(0,0,-11),64000 if not sky else 307000)]:
        if end:
            if o==rim:p=(13,27,49);w*=1.16
            elif o==edge:w=123000
            else:w*=.094
        look(o,h+V(p),h+V(d));o.data.energy=w*(1.29 if sky else (.56 if j<=134 else 1));o.data.color=col
        if j<=134:
            if o==pilot:o.data.energy*=.083
            if o==rim:o.data.energy*=.61
            if o==redrim:o.data.energy*=.86
        if 589<=j<629:
            if o==edge:o.data.color=(.33,.58,1);o.data.energy*=.38
            if o==rim:look(o,h+V((-37,27,13)),h)
            if o==redrim:o.data.energy*=.47
            if o==pilot:o.data.energy*=.59
        if 524<=j<589:
            if o==edge:o.data.color=(.59,.73,1);o.data.energy*=.44
            if o==rim:look(o,h+V((-42,27,9)),h);o.data.energy*=1.5
            if o==redrim:o.data.energy*=.36
            if o==pilot:o.data.energy*=.56
        if 254<=j<314:
            o.data.energy*=.34 if o!=rim else 1.3
            o.data.color=ice if o==rim else (.26,.52,1)
        if 314<=j<433:
            o.data.energy*=.36 if o==rim else .23
        if 433<=j<524:
            o.data.color=ice if o!=edge else cold
            o.data.energy*=.11 if o!=rim else .34
        key(o,j,'location','rotation_euler');key(o.data,j,'energy','color')
    if rear:
        look(silk,h+V((3,37,39)),h+V((0,0,16)));silk.data.energy=119500;silk.data.color=(.56,.74,1)
        key(silk,j,'location','rotation_euler');key(silk.data,j,'energy','color')
    corelight.location=c+aim@V((0,-2.29,0));key(corelight,j,'location')
    blast.location=drag+V((4,0,3)) if 254<=j<524 else h+V((7,-16,-33))
    blast.data.energy=(14400+5500*sin(21*t)) if 254<=j<314 else (24900+9200*sin(21*t)) if 314<=j<433 else (120000 if sky else 350)
    key(blast,j,'location');key(blast.data,j,'energy')
    bg.inputs[1].default_value=(.007 if 589<=j<629 else .112 if sky else .012 if end else .021)*(1+flash*.73);key(bg.inputs[1],j,'default_value')
# Animated streak sheets
cam=obj('A');reset(cam);reset(cam.data);cam.rotation_mode='QUATERNION';cam.data.clip_end=428
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.46
s.camera=cam;s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.cycles.volume_step_rate=4.5;s.cycles.volume_max_steps=90
s.cycles.samples=10;s.cycles.adaptive_min_samples=5;s.cycles.adaptive_threshold=.063
s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
s.cycles.denoising_prefilter='FAST';s.cycles.use_animated_seed=False
s.render.image_settings.compression=6
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.28
s.cycles.denoising_quality='FAST'
s.timeline_markers.clear()
for i,v in enumerate(cuts[:-1]):s.timeline_markers.new(['01 Avenue','02 Crossing','03 Aft','04 Salvage','05 Visor','06 Quay','07 Zenith','08 Re-entry','09 Collision','10 Through smoke','11 Stand'][i],frame=v)
def sheet(index,dist,span,n):
    v=[];f=[]
    for i in range(n):
        z=R(.82,1.18)*dist
        c=V((R(-.64,.64)*z,R(-.5,.5)*dist,-z))
        h=R(.045,.31)
        d=V((R(-.39,-.18)*h,h,0));w=V((R(.000064,.00043)*min(44,z),0,0))
        for k in (-1,0,1):
            p=c+V((-.275*k*dist,k*dist,0))
            a=len(v);v.extend((p-d,p+w,p+d,p-w));f.append((a,a+1,a+2,a+3))
    me=b.meshes.new('Gale');me.from_pydata(v,[],f);me.update()
    o=b.objects.new('VD / Rain'+str(index),me);city.objects.link(o);o.parent=cam
    rm=b.materials['Rain / 05 • Wind shear'].copy()
    emit=next(n for n in rm.node_tree.nodes if n.type=='EMISSION')
    emit.inputs[0].default_value=(.68,.8,1,1)
    rng_node=emit.inputs[1].links[0].from_node;rng_node.inputs[4].default_value=2.07
    me.materials.append(rm)
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_volume_scatter=False;o.display_type='BOUNDS'
    return o
sheets=[(sheet(i,z,0,n),z) for i,(z,n) in enumerate([(7,1120),(19,2880),(46,6400)])]
