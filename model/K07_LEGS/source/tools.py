import json
from math import copysign
def match(s,p):return V((s*p.x,p.y,p.z))
def loop(pts):
    idx=len(verts)
    for q in pts:
        p=origin+orient@V(q); p.x*=flip;verts.append(p-anchor)
    return list(range(idx,len(verts)))
def update_data(obj,mesh):
    oldmesh=obj.data
    objects=[obj]
    cp=survey().objects.get('MS|'+obj.name)
    if cp:objects.append(cp)
    for ob in objects:
        ob.data=mesh
        for st in ob.material_slots:st.link='DATA'
    if oldmesh.users==0 and oldmesh.get('l7'):bpy.data.meshes.remove(oldmesh)
def smooth_edge(o,rad,count,limit=.42):
    bevel=next((m for m in o.modifiers if m.type=='BEVEL'),None)
    if not bevel and rad:bevel=o.modifiers.new('L7 / Edge radius','BEVEL')
    if bevel:
        bevel.width=rad;bevel.segments=count;bevel.limit_method='ANGLE';bevel.angle_limit=limit
        bevel.harden_normals=True;bevel.use_clamp_overlap=True
    if rad:
        wn=next((m for m in o.modifiers if m.type=='WEIGHTED_NORMAL'),None) or o.modifiers.new('L7 / Normals','WEIGHTED_NORMAL')
        wn.keep_sharp=True
def finish(rad=.028,segments=2,limit=.42):
    assert len(faces)==len(mkeys) and verts
    mats=list(dict.fromkeys(mkeys))
    ml=[ink(k) for k in mats]
    me=bpy.data.meshes.new('L7 build')
    me.from_pydata(verts,[],faces)
    for m in ml:me.materials.append(m)
    mp={key:i for i,key in enumerate(mats)}
    me.polygons.foreach_set('material_index',[mp[m] for m in mkeys])
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free();me.update()
    me['l7']=True
    o=OB.get(tag)
    if not o:
        assert not original
        o=bpy.data.objects.new(tag,me);group.objects.link(o)
    else:
        assert original or o.get('l7')
        update_data(o,me)
    me.name='L7 / '+name(flip)+' / '+partname
    if not original:o.parent=par;o.location=anchor-rest(par)
    o['l7']=True
    o['assembly']=partname
    cp=survey().objects.get('MS|'+tag)
    if not cp:
        cp=o.copy();cp.parent=None;cp.animation_data_clear();cp.constraints.clear()
        cp.name='MS|'+tag;cp['sourceK']=tag
        cabinet(survey(),'09  /  Legs '+name(flip)).objects.link(cp)
        cp.matrix_parent_inverse=Matrix.Identity(4)
        cp.rotation_mode='QUATERNION';cp.rotation_quaternion=Quaternion();cp.scale=(1,1,1)
    cp['l7']=True;cp['assembly']=partname;cp.location=anchor
    for ob in (o,cp):smooth_edge(ob,rad,segments,limit)
    return o
def both(fn,*a):
    for sign in (1,-1):fn(sign,*a)
    survey().view_layers[0].update();SC.view_layers[0].update();redraw()
    print('L7',fn.__name__,'L/R',sum(int(bool(o.get('l7'))) for o in OB),'leg parts')
def closed(rows,deep,mat,edge='rib',back='coat'):
    # Patch with independent thickness at every sample and solid sealed returns.
    r=[[loop(row) for row in plane] for plane in (rows,deep)]
    for j,plane in enumerate(r):
        for u in range(1,len(plane)):
            a,b=plane[u-1],plane[u]
            for k in range(1,len(a)):face([a[k-1],a[k],b[k],b[k-1]],mat if j==0 else back)
    edges=[pl[0]+[a[-1] for a in pl[1:-1]]+pl[-1][::-1]+[a[0] for a in pl[-2:0:-1]] for pl in r]
    a,b=edges
    for i in range(len(a)):face((a[i-1],a[i],b[i],b[i-1]),edge)
def inset_bolt(p,n,r=.075,body='titan',count=12):
    n=V(n).normalized();p=V(p)
    drum(p-.254*r*n,n,1.39*r,.932*r,'void',count)
    rim(p+.155*r*n,n,r*1.223,r*.896,r*.445,body,count)
    drum(p+.216*r*n,n,.879*r,.439*r,'rib',6)
    drum(p+.399*r*n,n,.405*r,.105*r,'void',6)
def vessel(rows,m,side=24,power=.86):
    # r=(height,xCenter,yCenter,X radius,Y radius)
    rr=[]
    for h,x,y,a,b in rows:
        rr.append([(x+a*signed(sin(j*tau/side),power),y-b*signed(cos(j*tau/side),power),-h) for j in range(side)])
    loft(rr,m)
def signed(x,e):return copysign(abs(x)**e,x)
def headband(p,n,r,width,bore,mat='titan',N=36):
    f=.14*width;w=width*.5
    turned(p,n,[(r-f,-w),(r,-w+f),(r,w-f),(r-f,w),(bore,w),(bore,-w)],mat,N,True)
def mark_between(a,b,axis,w,h,m,cut=.15):
    d=V(b)-V(a);u=d.normalized();v=V(axis).cross(u).normalized()
    block((V(a)+V(b))/2,u,v,d.length,w,h,m,cut)
def bkview(loc=(15,-2,58),direction=(.25,-1,.05),sz=58):
    ar=max((a for a in bpy.context.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height)
    sp=ar.spaces.active;rv=sp.region_3d
    rv.view_perspective='ORTHO';rv.view_rotation=(-V(direction)).to_track_quat('-Z','Y')
    rv.view_location=loc;rv.view_distance=sz;ar.tag_redraw()
"""Radial armour drafted over tapered castings. Angles start at the anterior centreline."""
def section(rows,h):
    if h<=rows[0][0]:return rows[0][1:]
    if h>=rows[-1][0]:return rows[-1][1:]
    for a,b in zip(rows,rows[1:]):
        if a[0]<=h<=b[0]:
            t=(h-a[0])/(b[0]-a[0])
            return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]
def armpt(shape,theta,h,delta=0):
    a,b,x,y,e=section(shape,h)
    theta=radians(theta)
    return V((x+(a+delta)*signed(sin(theta),e),y-(b+delta)*signed(cos(theta),e),h))
def norm(shape,theta,h):
    dr=armpt(shape,theta+.035,h)-armpt(shape,theta-.035,h)
    up=armpt(shape,theta,h+.005)-armpt(shape,theta,h-.005)
    return dr.cross(up).normalized()
def barrel(shape,levels,delta,mat,n=32):
    loft([[armpt(shape,360*i/n,h,delta) for i in range(n)]for h in levels],mat)
def wrap(shape,track,m,deep=.61,k=4,edge='rib',back='coat',crown=.027):
    # Each row has two boundary angles, axial heights and optional offsets.
    top=[];under=[]
    for row in track:
        a,h,b,j=row[:4];c=row[4] if len(row)>4 else 0;d=row[5] if len(row)>5 else c
        tx=[];ux=[]
        for step in range(k+1):
            t=step/k
            th=a+(b-a)*t; z=h+(j-h)*t; lift=c+(d-c)*t+crown*sin(pi*t)
            tx.append(armpt(shape,th,z,lift));ux.append(armpt(shape,th,z,lift-deep))
        top.append(tx);under.append(ux)
    closed(top,under,m,edge,back)
def patch(shape,p,m,depth=.14,edge='rib'):
    top=[armpt(shape,*q) for q in p]
    base=[armpt(shape,q[0],q[1],q[2]-depth) for q in p]
    loft([top,base],m)
def piping(shape,route,r,m,n=10):
    hose([armpt(shape,*point) for point in route],r,m,n,3)
def skins(names=None):
    global skin_accel
    skin_accel=None
    if not names:return
    from mathutils.bvhtree import BVHTree
    pts=[];polys=[]
    for n in names:
        ob=OB[n];me=ob.data;orig=survey().objects["MS|"+n].location
        off=len(pts)
        pts.extend([orient.transposed()@(match(flip,orig+v.co)-origin) for v in me.vertices])
        polys.extend([tuple(k+off for k in f.vertices) for f in me.polygons])
    skin_accel=BVHTree.FromPolygons(pts,polys)
skin_accel=None
def flush(shape,a,h,lift,r=.073,k='titan'):
    p=armpt(shape,a,h,lift);n=norm(shape,a,h)
    if skin_accel:
        q,no,idx,d=skin_accel.ray_cast(p+.607*n,-n,1.663)
        if q!=None and abs(no.dot(n))>.5:
            p=q-.038*r*n
            n=no if no.dot(n)>0 else -no
    inset_bolt(p,n,r,k)
"""Variable edge radii by forged piece. Leave each individual chamfer editable."""
from collections import defaultdict
def weight_radii(o,bias=1.0):
    mod=next((m for m in o.modifiers if m.type=='BEVEL'),None)
    if not mod or not mod.width:return
    m=o.data
    bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
    # Allocate a small radius on micro-detail independent of the major armour bends.
    typ=bm.edges.layers.float
    wt=typ.get('bevel_weight_edge') or typ.new('bevel_weight_edge')
    limit=mod.angle_limit;w=mod.width
    soft=['Femoral mantle','Outer rail','Hip fin','Inner shell','Front cuisse','Hamstring plates','Knee shield','Patellar keel','Shin fairing','Greave back','Outrigger','Tibial blade','Calf plates','Instep','Crown band','Toe guards','Forearm shell','Forearm skeleton','Skin returns','Dorsal track','Tapered biceps','Rotor casing','Brachial rails','Shoulder cheek','Ulnar actuators','Proximal damper','Triceps shell','Cuff jaws','Socket liner','Recessed rail']
    if o.get('assembly') in soft:
        for f in bm.faces:f.smooth=True
        for e in bm.edges:
            e.smooth=e.is_manifold and e.calc_face_angle(pi)<.451 and e.link_faces[0].material_index==e.link_faces[1].material_index
    for e in bm.edges:
        if not e.is_manifold or e.calc_face_angle(0.)<limit:
            e[wt]=0;continue
        others=[f.calc_length() for v in e.verts for f in v.link_edges if f!=e]
        adj=min(others) if others else 0.
        a=max(.085,min(.325,.33*abs(math.tan((pi-e.calc_face_angle(0.))*.5))))
        e[wt]=min(1.,a*adj/w, .36*e.calc_length()/w)*bias
    bm.to_mesh(m);bm.free();m.update()
    for ob in (o,survey().objects['MS|'+o.name]):
        mod=next(m for m in ob.modifiers if m.type=='BEVEL')
        mod.limit_method='WEIGHT'
        wn=next((m for m in ob.modifiers if m.type=='WEIGHTED_NORMAL'),None)
        if wn and o.get('assembly') in soft:wn.mode='CORNER_ANGLE';wn.weight=47;wn.keep_sharp=True
def polish(filter_fn=lambda o:True,bias=1.0):
    for o in OB:
        if o.get('l7') and filter_fn(o):weight_radii(o,bias)
    survey().view_layers[0].update()
    SC.view_layers[0].update()
    redraw()
