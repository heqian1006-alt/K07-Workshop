# Overlapping deep-water swells. Interpolate displacements, never warp picture frames.
def sea_surface():
    g,p=mat('Southern ocean',(.004,.016,.022),.12,.158)
    p.inputs['IOR'].default_value=1.336
    p.inputs['Transmission Weight'].default_value=.065
    p.inputs['Coat Weight'].default_value=.44;p.inputs['Coat IOR'].default_value=1.334
    def node(t,x,y):
        nd=g.nodes.new('ShaderNode'+t);nd.location=x,y;return nd
    def L(out,n,k):g.links.new(out,n.inputs[k])
    pos=node('NewGeometry',-1570,480);z=node('SeparateXYZ',-1320,580);L(pos.outputs[0],z,0)
    def ntex(freq,speed,y):
        a=node('TexNoise',-1300,y);a.noise_dimensions='4D';a.inputs['Scale'].default_value=freq;a.inputs['Detail'].default_value=4.7;a.inputs['Roughness'].default_value=.63
        L(pos.outputs['Position'],a,0)
        for f in (1518,1801):
            w=a.inputs['W'];w.default_value=(f-1519)/60*speed;key(w,f,'default_value')
        return a.outputs[0]
    rip=ntex(1.05,.65,170);foam=ntex(.74,.44,-345);fine=ntex(6.22,.96,-867)
    def mult(x,y,a,v,z):
        m=node('Math',x,y);m.operation='MULTIPLY_ADD';L(a,m,0);m.inputs[1].default_value=v
        if type(z)==float:m.inputs[2].default_value=z
        else:L(z,m,2)
        return m.outputs[0]
    h=mult(-921,692,z.outputs[2],1.,-10.)
    froth=mult(-682,545,foam,4.6,h)
    m=node('MapRange',-473,560);L(froth,m,0);m.inputs[1].default_value=3.57;m.inputs[2].default_value=4.91
    color=node('MixRGB',-257,496);L(m.outputs[0],color,0);color.inputs[1].default_value=(.004,.014,.025,1);color.inputs[2].default_value=(.5,.7,.78,1)
    L(color.outputs[0],p,'Base Color')
    L(mult(-254,254,m.outputs[0],.4,.123),p,'Roughness')
    a=node('Bump',-602,-510);L(fine,a,'Height');a.inputs['Distance'].default_value=.036;a.inputs['Strength'].default_value=.27
    c=node('Bump',-268,-104);L(rip,c,'Height');L(a.outputs[0],c,'Normal');c.inputs['Distance'].default_value=.112;c.inputs['Strength'].default_value=.55
    L(c.outputs[0],p,'Normal');L(c.outputs[0],p,'Coat Normal')
    Xs=np.linspace(-1,1,353);Ys=np.linspace(-1,1,311)
    Xs=66*Xs+264*Xs**7;Ys=-46+104*Ys+np.where(Ys>0,309,29)*Ys**7
    xx,yy=np.meshgrid(Xs,Ys);w=xx.shape[1];xx=xx.reshape(-1);yy=yy.reshape(-1)
    def wave(t):
        x=xx.copy();y=yy.copy();z=np.full_like(x,10.)
        for scale,amplitude,theta,phi in [(44,.805,1.17,1.54),(28,.6,2.09,3.9),(20,.48,2.37,.27),(12.2,.335,1.12,1.2),(8.7,.262,2.02,2.8),(5.3,.187,1.32,3.01),(4.4,.126,2.61,2.4),(2.64,.067,1.87,5.4)]:
            dx=cos(theta);dy=sin(theta);k=2*pi/scale
            a=k*(xx*dx+yy*dy)+sqrt(9.81*k)*t+phi
            z+=amplitude*(np.sin(a)-.154*np.cos(2*a))
            q=.65*amplitude*np.cos(a);x+=dx*q;y+=dy*q
        for sx,sy,t0,A in [(-10,-9,.04,4.77),(11,11,.13,3.45),(11,-31,3.68,4.66)]:
            f=t-t0
            if f>0:
                r=np.hypot(x-sx,y-sy)
                z+=A*min(1,6*f)*np.exp(-.8*f)*np.exp(-.078*(r-8-12*f)**2)*(1+.17*np.sin(x*2+y))
        return np.stack([x,y,z],axis=1).astype(np.float32)
    m=b.meshes.new('Gerstner • water')
    v=wave(0);idx=np.arange(len(xx)-w);idx=idx[idx%w!=w-1]
    faces=np.column_stack([idx,idx+1,idx+w+1,idx+w])
    m.from_pydata(v.tolist(),[],faces.tolist());m.update();m.materials.append(mt['Southern ocean'])
    m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    o=b.objects.new('VD / Whitecaps',m);city.objects.link(o);o.location.y=seaY;only_water(o);o.display_type='BOUNDS'
    o.shape_key_add(name='Still water')
    o.data.shape_keys.use_relative=False
    for i in range(1,22):
        q=o.shape_key_add(name='Swell %02d'%i,from_mix=False)
        q.interpolation='KEY_CATMULL_ROM';q.data.foreach_set('co',wave(.233333*i).ravel())
    shape=o.data.shape_keys
    for f,i in [(1519,0),(1813,210)]:
        shape.eval_time=i;shape.keyframe_insert(data_path='eval_time',frame=f)
    for k in shape.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[0].keyframe_points:k.interpolation='LINEAR'
sea_surface()
