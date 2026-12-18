"""Front armour only. Original drive pivots in the neutral survey are the datum."""
def carve(n):
    ob=OB[n]
    if ob.get('front_refit'):return
    assert ob.data.users==2 and ref(n).data==ob.data
    living=rear(n)
    cut=[]
    for i,c,m,l,h,vs in groups(n):
        if h[1]>=-.001:continue
        trim=n in [plate,bib]
        if n==WA:trim=l[1]<-2.08 or i>=9086
        if n==T:
            trim=((i>=50800 and (l[1]<-5.52 or i>=85000)) or (i<47000 and l[1]<-7.15 and h[2]<75.55) or 43473<=i<47142)
        if trim:cut+=vs
    old=ob.data
    me=old.copy()
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[j] for j in cut],context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
    for q in [ob,ref(n)]:q.data=me
    if rear(n)!=living:
        for q in [ob,ref(n)]:q.data=old
        raise ValueError('rear mismatch '+n)
    me.name='C7 retained / '+n
    ob['front_refit']=True
    print(n,'retained',len(me.vertices),'rear matches',len(living))
def begin(label,zone=1,s=0,pivot=None,own=None):
    global verts,faces,mkeys,anchor,group,par,flip,tag,orient,origin,original,partname
    verts,faces,mkeys=[],[],[]
    nm='01G   /   C7   /   '+['01  Reactor','02  Breastplate','03  Costal braces','04  Abdominal girdle','05  Waist'][zone]
    group=bpy.data.collections.get(nm)
    if not group:
        group=bpy.data.collections.new(nm);SC.collection.children.link(group)
    flip=s or 1
    par=OB[T if zone<3 else WA]
    origin,orient=O,Matrix.Identity(3)
    tag=own or 'C7 / '+(name(s) if s else 'CTR')+' / '+label
    partname=label;original=bool(own)
    anchor=pos(tag) if original else (pos(par.name) if pivot==None else match(flip,V(pivot)))
def end(r=.041,smooth=False,k=3,angle=.366):
    ob=finish(r,k,angle)
    ob['c7_smooth']=smooth
    weight_radii(ob)
    return ob
def build(*funcs):
    for f in funcs:f()
    survey().view_layers[0].update();SC.view_layers[0].update();redraw()
    print('C7 mesh parts:',sum(1 for o in OB if o.get('c7')))
def panel(rows,mat='armor',depth=.65,edge='rib',back='coat',dx=0):
    closed(rows,[[V(v)+V((dx,depth,0)) for v in row] for row in rows],mat,edge,back)
def stamp(points,depth=.354,m='satin'):
    flat(points,(0,depth,0),m)
def studs(targets,coords):
    skins(targets)
    for x,z,r in coords:
        p,n,_,_=skin_accel.ray_cast(V((x,-20,z)),Y,19.98)
        assert p!=None,(x,z)
        if n.y>0:n=-n
        inset_bolt(p-(.081 if partname=="Belt retainer" else .053)*r*n,n,r)
    skins()
def prove():
    before=json.loads((CR/'qa/baseline.json').read_text(encoding='utf8'))
    current=manifest()
    changed=[k for k,h in before['keep'].items() if current.get(k)!=h]
    blocked=[n for n in legacy if before['rear'][n]!=rear(n)]
    print('other meshes',len(current),'changes',changed[:10],'rear issues',blocked,'actions retained',before['anim']==sig())
    assert not changed and not blocked and before['anim']==sig()
    assert all(ref(o.name).data==o.data for o in OB if o.get('c7'))
