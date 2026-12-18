"""K07 • paired arm study, in metres. Load keel.py, studio.py then these modules in Blender 5.3 UI."""
import json
from math import atan2, copysign, exp
S=V((13.19,-.97,69.81))
E=V((16.04,1.92,58.77))
W=V((18.07,-4.27,47.43))
UL=(E-S).length
FL=(W-E).length
RU=(-Z).rotation_difference((E-S).normalized()).to_matrix()
RF=(-Z).rotation_difference((W-E).normalized()).to_matrix()
RH=RF@Matrix.Rotation(radians(-10),3,'Z')@Matrix.Rotation(radians(7),3,'Y')@Matrix.Rotation(radians(3.8),3,'X')
REF={'S':(S,Matrix.Identity(3)),'B':(S,RU),'E':(E,RU),'F':(E,RF),'H':(W,RH),'W':(W,RF)}
UCLASS='01  Upper arm'
FCLASS='02  Vambrace'
HCLASS='03  Manipulator'
def prefix(s):return 'Starboard' if s==1 else 'Port'
def match(s,p):return V((s*p.x,p.y,p.z))
def pt(space,p):
    origin,rot=REF[space]
    return origin+rot@V(p)
def armbook(s,group):
    bnm='01E   /   A7   /   '+name(s)+'   /   '+group
    c=bpy.data.collections.get(bnm)
    if not c:
        c=bpy.data.collections.new(bnm);SC.collection.children.link(c)
    return c
def basearm(s,space,label,pivot=None,own=None,master=None):
    global verts,faces,mkeys,anchor,group,par,flip,tag,orient,origin,original,partname
    verts,faces,mkeys=[],[],[]
    parent={'S':'Mantle','B':'Humerus','E':'Humerus','F':'Gauntlet','H':'Gauntlet','W':'Gauntlet'}[space]
    group=armbook(s,UCLASS if space in ('B','S','E') else HCLASS if space in ('H','W') else FCLASS)
    origin,orient=REF[space]
    flip=s
    tag=prefix(s)+'.'+own if own else 'A7 / '+name(s)+' / '+label
    partname=label;original=bool(own)
    par=OB[master or prefix(s)+'.'+parent]
    anchor=rest(OB[tag]) if original else (rest(par) if pivot==None else match(s,pt(space,pivot)))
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
    if oldmesh.users==0 and oldmesh.get('a7'):bpy.data.meshes.remove(oldmesh)
def smooth_edge(o,rad,count,limit=.42):
    bevel=next((m for m in o.modifiers if m.type=='BEVEL'),None)
    if not bevel and rad:bevel=o.modifiers.new('A7 / Edge radius','BEVEL')
    if bevel:
        bevel.width=rad;bevel.segments=count;bevel.limit_method='ANGLE';bevel.angle_limit=limit
        bevel.harden_normals=True;bevel.use_clamp_overlap=True
    if rad:
        wn=next((m for m in o.modifiers if m.type=='WEIGHTED_NORMAL'),None) or o.modifiers.new('A7 / Normals','WEIGHTED_NORMAL')
        wn.keep_sharp=True
def finish(rad=.028,segments=2,limit=.42):
    assert len(faces)==len(mkeys) and verts
    mats=list(dict.fromkeys(mkeys))
    ml=[ink(k) for k in mats]
    me=bpy.data.meshes.new('A7 build')
    me.from_pydata(verts,[],faces)
    for m in ml:me.materials.append(m)
    mp={key:i for i,key in enumerate(mats)}
    me.polygons.foreach_set('material_index',[mp[m] for m in mkeys])
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free();me.update()
    me['a7']=True
    o=OB.get(tag)
    if not o:
        assert not original
        o=bpy.data.objects.new(tag,me);group.objects.link(o)
    else:
        assert original or o.get('a7')
        update_data(o,me)
    me.name='A7 / '+name(flip)+' / '+partname
    if not original:o.parent=par;o.location=anchor-rest(par)
    o['a7']=True
    o['assembly']=partname
    cp=survey().objects.get('MS|'+tag)
    if not cp:
        cp=o.copy();cp.parent=None;cp.animation_data_clear();cp.constraints.clear()
        cp.name='MS|'+tag;cp['sourceK']=tag
        cabinet(survey(),'08  /  Arms '+name(flip)).objects.link(cp)
        cp.matrix_parent_inverse=Matrix.Identity(4)
        cp.rotation_mode='QUATERNION';cp.rotation_quaternion=Quaternion();cp.scale=(1,1,1)
    cp['a7']=True;cp['assembly']=partname;cp.location=anchor
    for ob in (o,cp):smooth_edge(ob,rad,segments,limit)
    return o
def both(fn,*a):
    for sign in (1,-1):fn(sign,*a)
    survey().view_layers[0].update();SC.view_layers[0].update();redraw()
    print('A7',fn.__name__,'L/R',sum(int(bool(o.get('a7'))) for o in OB),'arm parts')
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
def isolate(side=1):
    s=survey()
    if bpy.context.window.scene!=s:return
    for o in s.objects:
        q=o.get('sourceK','')
        if not q:
            if o.name=='SRV / Ground':o.hide_set(bool(side),view_layer=s.view_layers[0])
            continue
        ok=not side or ((q.startswith(('Starboard.','K07 SB','A7 / STB')) and side==1) or (q.startswith(('Port.','K07 PT','A7 / PORT')) and side==-1))
        o.hide_set(not ok,view_layer=s.view_layers[0])
    s.view_layers[0].update()
    redraw()
