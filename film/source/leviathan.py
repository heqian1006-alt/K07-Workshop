# Distant animal moving up the flooded street, built in metres. Local forward +Y.
def leviathan():
    from mathutils import noise
    for f,val in [(253,False),(254,True),(314,False)]:
        ward.hide_render=val;ward.hide_viewport=val;key(ward,f,'hide_render','hide_viewport')
    # Physical rain-wet shale, irregular pearlescent raised scutes.
    for name,basecol,shine in [('Hide',(.012,.019,.023),.29),('Scute',(.022,.036,.041),.22),('Bone',(.076,.071,.051),.32)]:
        g,p=mat(name,basecol,.23,shine)
        p.inputs['Coat Weight'].default_value=.93;p.inputs['Coat Roughness'].default_value=.12
        co=g.nodes.new('ShaderNodeTexCoord');co.location=(-1010,30)
        t=g.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.8;t.inputs['Detail'].default_value=6.3;t.inputs['Roughness'].default_value=.71;t.location=(-810,-100)
        g.links.new(co.outputs['Object'],t.inputs[0])
        v=g.nodes.new('ShaderNodeTexVoronoi');v.location=(-795,360);v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=2.2
        g.links.new(co.outputs['Object'],v.inputs[0])
        a=g.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.location=(-520,60);a.inputs[1].default_value=.74
        g.links.new(v.outputs['Distance'],a.inputs[0]);g.links.new(t.outputs[0],a.inputs[2])
        bump=g.nodes.new('ShaderNodeBump');bump.location=(-235,-24);bump.inputs[0].default_value=.64;bump.inputs[1].default_value=.19
        g.links.new(a.outputs[0],bump.inputs['Height'])
        for k in ('Normal','Coat Normal'):g.links.new(bump.outputs[0],p.inputs[k])
    mat('Gill',(.013,.42,.89),.19,.25,9)
    mat('Retina',(.01,.75,1),.34,.19,145)
    r=random.Random(436)
    def tube(G,pts,material='Hide',fac=1,n=15):
        # Catmull-Rom axial sections with a damped transported frame
        pts=[V(t)for t in pts];rings=[]
        for i in range(len(pts)-1):
            a,c,d,e=[pts[max(0,min(len(pts)-1,i+k))] for k in (-1,0,1,2)]
            for j in range(3):
                q=j/3
                rings.append(.5*(2*c+(-a+d)*q+(2*a-5*c+4*d-e)*q*q+(-a+3*c-3*d+e)*q**3))
        rings.append(pts[-1]);v=[];f=[];norm=V((1,0,0))
        for j,pt in enumerate(rings):
            t=(V(rings[min(len(rings)-1,j+1)][:3])-V(rings[max(0,j-1)][:3])).normalized()
            if abs(t.dot(norm))>.992:norm=t.orthogonal()
            norm=(norm-t*t.dot(norm)).normalized();side=t.cross(norm).normalized()
            for k in range(n):
                q=2*pi*k/n
                P=V(pt[:3])+(norm*cos(q)+side*fac*sin(q))*max(.009,pt[3])
                if material in ('Hide','Scute'):
                    P+=(P-V(pt[:3]))*(.19*noise.fractal(P*.73,.9,2.21,3))
                v.append(P)
                if j:
                    l=(j-1)*n+k;m=(j-1)*n+(k+1)%n
                    f.append((l,m,m+n,l+n))
        f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
        G.add(v,f,material)
    def group(g,name):
        ob=g.finish(name);active(ob,254,313)
        for p in ob.data.polygons:p.use_smooth=True
        return ob
    torso=Batch();face=Batch()
    tube(torso,[(0,-5,15,4),(0,-4,21,7),(0,-2,29,9),(0,1,32,10),(0,6,33,6),(0,9,33,3)],fac=.86,n=27)
    # Receding row of crest spines and counter-curved claws.
    for i in range(9):
        h=37.4-1.67*max(0,i-3);y=3-i*1.68
        tube(torso,[(0,y,h-4,3.1),(0,y,h,1.22),(0,y-3,h+6-abs(i-3),.65),(0,y-6,h+8.5-abs(i-2),.04)],'Scute',.65)
    for d in (-1,1):
        def sym(G,ls,*a,**kw):tube(G,[(x*d,y,z,r)for x,y,z,r in ls],*a,**kw)
        sym(torso,[(3,-4,19,5),(6,-3,13,4.6),(7,2,8,3.2),(8,-1,3,2),(8,0,.7,2.6),(9,5,.4,.23)])
        sym(torso,[(4,0,31,5.7),(11,1,31,6.1),(15,1,26,4),(19,-1,17,3.41),(20,5,11,4.1),(18,11,7,2.26)])
        for k in range(4):
            x=16+k*1.51
            sym(torso,[(x,9,8,1.31),(x,12,4,1.18),(x+.36,15,2,.47),(x-.4,16,.5,.03)],'Bone')
        for i in range(6):
            x=5+i*1.83;h=35-abs(i-2)*.9
            sym(torso,[(x,2,h-5,3.27),(x,-.4,h,2.42),(x+3,-4,h+5,.83),(x+4.8,-7,h+8-i*.66,.05)],'Scute',.7)
            sym(torso,[(x-1,6.73,h-3,.035),(x,6.06,h-.9,.32),(x+2,4.31,h-.45,.04)],'Gill')
        for k in range(5):
            sym(torso,[(1,6,27-1.79*k,.38),(6,5.8,30-1.64*k,1.12),(9,0,30-2*k,.22)],'Scute')
        sym(face,[(2,10,34,3.16),(5,12,34,2.42),(8,9,36,1.45),(12,3,42,.16),(13,2,42.5,.01)],'Scute',.76)
        sym(face,[(1.33,16.34,34,.22),(3.37,15,34.4,1.23),(6.2,11,36,.74),(6,9,38,.03)],'Scute')
        sym(face,[(1.58,16.51,33.62,.032),(3.12,16.45,33.42,.41),(4.85,14.4,34.25,.052)],'Retina',.58)
        for k in range(5):
            sym(face,[(3.5,13-k*.91,29,.063),(5.42,12-k*.95,31,.39),(5.61,10-k*.96,34,.054)],'Gill')
        for k in range(9):
            x=2.68+.68*sin(k/3.4)
            sym(face,[(x,17.36-k*.729,31.57,.29),(x+.21,17.55-k*.729,30.2-.35*sin(k),.03)],'Bone')
        sym(face,[(3.3,11,30,1),(3.4,16,28,.87),(2.9,18.2,30,.06)],'Bone')
    tube(face,[(0,4,34,3.2),(0,9,34,5.68),(0,14,33.75,4.38),(0,17.1,32.81,3.6),(0,18.5,32,.78)],'Scute',.7,27)
    tube(face,[(0,7,31,3.88),(0,12,29,4.13),(0,16,28,3.4),(0,17.74,28.76,.44)],'Hide',.43)
    tube(face,[(0,17.5,33.4,.05),(0,12,37,1.61),(0,6,40,.77),(0,1,43,.06)],'Bone',.73)
    chest=group(torso,'Hadal • carapace');jaw=group(face,'Hadal • mandibles')
    chest.scale=jaw.scale=(1.24,1.24,1.24)
    for j in range(254,314,1):
        t=(j-254)/59
        chest.location=(15.71+sin(t*4.7)*.52,-105+6*t,-.38+.48*sin(5*t))
        chest.rotation_euler.z=radians(-9+9*t);key(chest,j,'location','rotation_euler')
        q=Z(-10+24*t)@X(-6+14*E(t,.12,.74));pivot=V((0,5,32))*1.24
        jaw.location=chest.location+chest.rotation_euler.to_quaternion()@pivot-q@pivot
        jaw.rotation_euler=q.to_euler();key(jaw,j,'location','rotation_euler')
    for x,y,z,col,w,span in [(8,-136,58,(.24,.67,1),350000,(32,14)),(31,-79,43,(.95,.66,.38),32500,(12,17)),(-5,-111,54,(.12,.46,1),164000,(8,21))]:
        o=lamp('Distant thunder',col,w,span,.38)
        look(o,(x,y,z),(15,-102,39));active(o,254,313)
    o=mist('Mist behind beast',cloud('Backscatter',(.24,.57,.84),(.083,.25,.54),.068,.046));active(o,254,313);o.scale=(44,19,51);o.location=(14,-133,36)
leviathan()
# A clear lateral view along the hull. Keep a single working light close to the lens.
for ob in city.objects:
    if ob.name.startswith(('VD / Median • street lantern','VD / Rain palms and gantries','VD / Median • windblown canopy')):
        for j,v in [(253,False),(254,True),(313,True),(314,False)]:
            ob.hide_render=v;key(ob,j,'hide_render')
for j,v in [(253,.46),(254,3.6),(313,3.6),(314,.46)]:
    cam.data.dof.aperture_fstop=v;key(cam.data.dof,j,'aperture_fstop')
for j,x in [(253,1.64),(254,1.34),(313,1.34),(314,1.64)]:
    hull.scale.y=x;key(hull,j,'scale')
