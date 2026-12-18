"""K07 Dorsal refit / Mk II • metres, +Y aft, Z up. Run from Blender 5.3 UI only."""
from pathlib import Path
import bpy, bmesh, math, os
from mathutils import Vector as V, Matrix, Quaternion
from math import pi,cos,sin,sqrt,radians,tau,atan2
assert not bpy.app.background, 'Run in a live Blender window'
SC=bpy.data.scenes['Scene']; OB=SC.objects
assert 'Torso' in OB and 'Spine' in OB and bpy.context.mode=='OBJECT'
T='Torso';WA='Spine'
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
BOOK1='01  /  Flight';BOOK2='02  /  Citadel';BOOK3='03  /  Recovery';BOOK4='04  /  Spine';BOOK5='05  /  Articulation'
def rest(o):
    if isinstance(o,str):o=OB[o]
    if o.name==WA:return V((0,0,47.0859))
    if o.name=='Bridge':return V((0,-3.47,73.828))
    return rest(o.parent)+o.location if o.parent else o.location.copy()
def redraw():
    bpy.context.view_layer.update()
    for ar in bpy.context.screen.areas:
        if ar.type=='VIEW_3D':ar.tag_redraw()
def focus(pt,direction,distance,lens=54,parent=T,ortho=False):
    ar=max((a for a in bpy.context.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height)
    sp=ar.spaces.active
    rv=sp.region_3d;rv.view_perspective='ORTHO' if ortho else 'PERSP';sp.lens=lens
    p=OB[parent]
    rv.view_location=p.matrix_world@(V(pt)-rest(p))
    rv.view_rotation=p.matrix_world.to_quaternion()@(-V(direction)).to_track_quat('-Z','Y')
    rv.view_distance=distance
    ar.tag_redraw()
def col(label):
    nm='01D   /   K07   •   '+label
    c=bpy.data.collections.get(nm)
    if c is None:
        c=bpy.data.collections.new(nm);SC.collection.children.link(c)
    return c
def ink(key):
    return bpy.data.materials.get('AFT • '+key) or bpy.data.materials[key]
def begin(label,parent=T,book=BOOK1,side=1,pivot=None):
    global verts,faces,mkeys,anchor,group,par,flip,tag
    verts,faces,mkeys=[],[],[]
    tag='D7 / '+label
    group=col(book);par=OB[parent]
    anchor=rest(par) if pivot is None else V(pivot)
    flip=side
def finish(rad=.03,segments=2):
    me=bpy.data.meshes.new(tag+' / Shell')
    me.from_pydata(verts,[],faces)
    pal=list(dict.fromkeys(mkeys))
    for key in pal:me.materials.append(ink(key))
    mp={key:i for i,key in enumerate(pal)}
    me.polygons.foreach_set('material_index',[mp[m] for m in mkeys])
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free();me.update()
    old=OB.get(tag)
    if old:
        assert old.get('d7',False)
        data=old.data
        for o in list(bpy.data.objects):
            if o.data==data and o.get('d7',False):o.data=me
        if data.users==0:bpy.data.meshes.remove(data)
        me.name=tag+' / Shell'
        ob=old
    else:
        ob=bpy.data.objects.new(tag,me);group.objects.link(ob);ob['d7']=True
    ob.parent=par
    ob.location=anchor-rest(par)
    if rad:
        u=ob.modifiers.get('Rolled steel') or ob.modifiers.new('Rolled steel','BEVEL')
        u.width=rad;u.segments=segments;u.limit_method='ANGLE';u.angle_limit=.42;u.harden_normals=True
        m=ob.modifiers.get('Normals') or ob.modifiers.new('Normals','WEIGHTED_NORMAL');m.keep_sharp=True
    print(tag,len(me.polygons))
    return ob
def flare(z):
    return .362*max(0,z-75.72)+.522*max(0,65.0-z)
def xx(x,z):
    return x+flare(z) if tag.split(' / ')[-1] in ['Keel spar','Sweep','Breaker cap','Tip spars','Split rudder','Fin covers','Pressure hatches','Tail ribs','Spill plates'] else x
def loop(pts):
    a=len(verts)
    verts.extend((flip*xx(x,z)-anchor.x,y-anchor.y,z-anchor.z) for x,y,z in pts)
    return list(range(a,len(verts)))
def face(inds,mat):
    faces.append(tuple(inds));mkeys.append(mat)
def loft(rows,mat,closed=False):
    r=[loop(row) for row in rows]
    mats=[mat]*len(r) if isinstance(mat,str) else mat
    for k in range(len(r) if closed else len(r)-1):
        a,b=r[k],r[(k+1)%len(r)];assert len(a)==len(b)
        for j in range(len(a)):face((a[j-1],a[j],b[j],b[j-1]),mats[k])
    if not closed:
        face(r[0][::-1],mats[0]);face(r[-1],mats[-1])
def rect(w,d,f=.17):
    a=w*.5;b=d*.5;l=min(w,d)*f
    return [(-a+l,-b),(a-l,-b),(a,-b+l),(a,b-l),(a-l,b),(-a+l,b),(-a,b-l),(-a,-b+l)]
def hull(rings,m,cut=.19):
    loft([[(x+i,y+j,z) for i,j in rect(w,d,cut)] for z,x,y,w,d in rings],m)
def flat(points,extrude,m):
    loft([points,[V(pt)+V(extrude) for pt in points]],m)
def sheet(rows,off,m,edge=None):
    rows=[[V(c) for c in pts] for pts in rows]
    r=[[loop([pt+V(off)*i for pt in lr]) for lr in rows] for i in range(2)]
    for j,plane in enumerate(r):
        for u in range(1,len(plane)):
            a,b=plane[u-1],plane[u]
            for k in range(1,len(a)):face([a[k-1],a[k],b[k],b[k-1]],m if j==0 else edge or m)
    edges=[pl[0]+[a[-1] for a in pl[1:-1]]+pl[-1][::-1]+[a[0] for a in pl[-2:0:-1]] for pl in r]
    a,b=edges
    for i in range(len(a)):face((a[i-1],a[i],b[i],b[i-1]),edge or m)
def axes(n):
    n=V(n).normalized();a=(Z if abs(n.z)<.9 else X).cross(n).normalized()
    return a,n.cross(a),n
def block(p,u,v,w,d,h,m,cut=.17):
    u=V(u).normalized();v=V(v).normalized();n=u.cross(v).normalized()
    loft([[V(p)+u*a+v*b+n*z for a,b in rect(w,d,cut)] for z in [-h/2,h/2]],m)
def turned(p,n,profile,m,N=32,hole=False,phase=0):
    a,b,k=axes(n);p=V(p)
    dirs=[cos(tau*i/N+phase)*a+sin(tau*i/N+phase)*b for i in range(N)]
    loft([[p+e*r+k*z for e in dirs] for r,z in profile],m,hole)
def drum(p,n,r,h,m,N=28):
    turned(p,n,[(r,-h*.5),(r,h*.5)],m,N)
def rim(p,n,r,inside,h,m,N=40):
    turned(p,n,[(r,-h*.5),(r,h*.5),(inside,h*.5),(inside,-h*.5)],m,N,True)
def pipe(a,b,r,mat,N=16):
    a,b=V(a),V(b);drum((a+b)*.5,b-a,r,(b-a).length,mat,N)
def bolt(p,n,r=.09,mat='alloy'):
    p=V(p);n=V(n).normalized()
    drum(p,n,r*1.33,.56*r,'void',12)
    drum(p+.48*r*n,n,r,.76*r,mat,6)
def bolts(p,n,r,count,d=.076,mat='alloy',phase=0):
    a,b,k=axes(n)
    for i in range(count):
        t=i*2*pi/count+phase
        bolt(V(p)+r*(a*cos(t)+b*sin(t)),k,d,mat)
def name(s):return 'STB' if s>0 else 'PORT'
def pair(f,*args):
    for s in (1,-1):f(s,*args)
    redraw()
def hose(pts,r,m='hose',N=14,d=4):
    pts=[V(q) for q in pts];path=[]
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1];c=pts[max(0,i-1)];e=pts[min(i+2,len(pts)-1)]
        for j in range(d):
            t=j/d
            path.append(a+(b-c)*(.5*t)+(c*2-a*5+b*4-e)*(.5*t*t)+(-c+a*3-b*3+e)*(.5*t*t*t))
    path.append(pts[-1])
    t=(path[1]-path[0]).normalized();u,v,_=axes(t);rows=[]
    for i,q in enumerate(path):
        k=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        u=(u-k*u.dot(k)).normalized();v=k.cross(u)
        rows.append([q+r*(u*cos(j*tau/N)+v*sin(j*tau/N)) for j in range(N)])
    loft(rows,m)
def ram(a,b,r):
    a,b=V(a),V(b);u=(b-a).normalized();h=(b-a).length
    def p(k):return a.lerp(b,k)
    pipe(a,p(.595),r,'coat',24)
    pipe(p(.535),b,r*.555,'shaft',24)
    for k,fac,l,key in [(.07,1.123,.077,'titan'),(.16,1.02,.027,'alloy'),(.453,1.071,.031,'rib'),(.55,1.12,.081,'titan'),(.601,.859,.037,'bronze'),(.9,.78,.06,'titan'),(.97,.82,.08,'coat')]:
        drum(p(k),u,r*fac,h*l,key,24)
def get_mech():
    return [o for o in OB if o.type=='MESH' and any(c.name.startswith('01') for c in o.users_collection)]
