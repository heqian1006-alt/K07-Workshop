"""Keel 07 | metre-scale hard surface kit. Right handed. The ship faces -Y."""
import bpy, os, sys, random, math, time
from math import cos,sin,pi,tau,radians,sqrt,atan2
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from collections import defaultdict
import numpy as np
R=random.Random(309)
rnd=R.uniform
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['final']
mode=args[0]
clay=mode in ('clay','proof')
movie=mode in ("film","bench","test","rush")
work=os.path.abspath(os.path.join(root,"../../work/helmet"))
os.makedirs(os.path.join(work,"frames"),exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
cfg=bpy.context.preferences.addons['cycles'].preferences
for backend in ['OPTIX','CUDA','CPU']:
    if backend=='CPU': break
    try:
        cfg.compute_device_type=backend
        cfg.refresh_devices()
        for d in cfg.devices:d.use=(d.type==backend)
        if any(d.use for d in cfg.devices):
            sc.cycles.device='GPU'
            break
    except Exception:pass
print('ACCELERATION',backend,flush=True)
sc.render.fps=24
sc.frame_start=1;sc.frame_end=720
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPTIX' if movie and backend=='OPTIX' else 'OPENIMAGEDENOISE'
sc.cycles.denoising_use_gpu=True
sc.cycles.max_bounces=3 if movie else 5
sc.cycles.diffuse_bounces=1 if movie else 2
sc.cycles.glossy_bounces=2
sc.cycles.transmission_bounces=2
sc.cycles.volume_bounces=0
sc.cycles.volume_step_rate=4.1 if movie else 1.3
sc.cycles.volume_max_steps=96 if movie else 320
sc.cycles.sample_clamp_indirect=6
sc.cycles.use_adaptive_sampling=not movie
sc.cycles.adaptive_threshold=.018
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=15
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
mats={};groups={};objs={};links={}
def coll(s):
    if s not in groups:
        groups[s]=bpy.data.collections.new(s)
        sc.collection.children.link(groups[s])
    return groups[s]
def add(name,data,group):
    ob=bpy.data.objects.new(name,data)
    coll(group).objects.link(ob);objs[name]=ob
    return ob
def at(ob,frm,*paths):
    for p in paths:ob.keyframe_insert(data_path=p,frame=frm)
def rot(axis,deg):return M.Rotation(radians(deg),3,axis)
def aim(o,t):o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
class Batch:
    def __init__(self,name,group='01   /   TITAN     •     K-07',pivot=O,parent=None):
        global b
        b=self
        self.name=name; self.group=group;self.piv=V(pivot);self.par=parent
        self.v=[];self.f=[];self.i=[];self.s=[];self.slots={}
        self.mat=M.Identity(3);self.off=O
        bags.append(self)
    def coord(self,p):return self.mat@V(p)+self.off
    def space(self,p=O,mat=None):self.mat=M.Identity(3) if mat is None else mat;self.off=V(p)
    def verts(self,pts):
        i=len(self.v);self.v.extend([self.coord(p)-self.piv for p in pts]);return i
    def face(self,idx,m,sm=False):
        self.f.append(idx);self.i.append(self.slots.setdefault(m,len(self.slots)));self.s.append(sm)
    def finish(self):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.v,[],self.f)
        for m in self.slots:me.materials.append(mats[m])
        me.polygons.foreach_set('material_index',np.asarray(self.i,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.asarray(self.s,dtype=bool))
        me.update()
        ob=add(self.name,me,self.group)
        if self.par:ob.parent=objs[self.par];ob.location=self.piv-links[self.par]
        else:ob.location=self.piv
        links[self.name]=self.piv
        self.v=[];self.f=[];self.i=[];self.s=[]
        return ob
bags=[]
def active(g):
    global b
    b=g
def join(i,j,n,m,smooth=False,flip=False):
    for k in range(n):
        l=(k+1)%n;f=(i+k,i+l,j+l,j+k)
        b.face(f[::-1] if flip else f,m,smooth)
def cap(i,n,m,rev=False):b.face(tuple(range(i+n-1,i-1,-1) if rev else range(i,i+n)),m)
def section(w,d,c=.22):
    u=w*.5;v=d*.5;a=min(u*.85,v*.85,min(w,d)*c)
    return [(-u+a,-v),(u-a,-v),(u,-v+a),(u,v-a),(u-a,v),(-u+a,v),(-u,v-a),(-u,-v+a)]
def hull(rows,m,c=.22,edge=None):
    # horizontal rings (z, width, depth, x, y)
    for k,(z,w,d,x,y) in enumerate(rows):
        j=b.verts([(x+a,y+t,z) for a,t in section(w,d,c)])
        if not k:cap(j,8,m,True)
        else:join(i,j,8,edge if edge and k in (1,len(rows)-1) else m)
        i=j
    cap(j,8,m)
def block(p,dims,m,e=.1,c=.15):
    x,y,z=p;w,d,h=dims;e=min(e,h*.34,w*.24,d*.24)
    if e<=.001:
        i=b.verts([(x+dx*w*.5,y+dy*d*.5,z+dz*h*.5) for dz in (-1,1) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        cap(i,4,m,True);join(i,i+4,4,m);cap(i+4,4,m)
    else:hull([(z-h*.5,w-e*2,d-e*2,x,y),(z-h*.5+e,w,d,x,y),(z+h*.5-e,w,d,x,y),(z+h*.5,w-e*2,d-e*2,x,y)],m,c)
def panel(poly,y,depth,m,bev=.095,slant=0,ed=None):
    # XZ armour plate, face at y, positive depth goes aft
    n=len(poly)
    if sum(x*poly[(k+1)%n][1]-z*poly[(k+1)%n][0] for k,(x,z) in enumerate(poly))<0:poly=poly[::-1]
    u=sum(a for a,t in poly)/n;v=sum(t for a,t in poly)/n
    w=max(abs(x-u) for x,z in poly);h=max(abs(z-v) for x,z in poly)
    e=min(bev,depth*.43,w*.4,h*.4)
    for k,(dy,l) in enumerate([(0,e),(e,0),(depth,0)] if e>0 else [(0,0),(depth,0)]):
        j=b.verts([(x-l*(x-u)/w,y+dy+slant*(z-v),z-l*(z-v)/h) for x,z in poly])
        if not k:cap(j,n,m)
        else:join(i,j,n,ed if ed and k==1 else m,flip=True)
        i=j
    cap(j,n,m,True)
def plate(p,w,h,d,m,c=.18,e=.08):
    x,y,z=p;panel([(x+a,z+t) for a,t in section(w,h,c)],y,d,m,e)
def basis(a):
    a=V(a).normalized();u=(Z if abs(a.z)<.96 else X).cross(a).normalized()
    return u,a.cross(u),a
def shaft(p,q,r,m,n=16,r2=None,e=0,sm=True):
    p=V(p);q=V(q);u,v,a=basis(q-p)
    if r2==None:r2=r
    e=min(e,r*.4,r2*.4,(q-p).length*.4)
    pts=[u*cos(k*tau/n)+v*sin(k*tau/n) for k in range(n)]
    for k,(center,radius) in enumerate([(p,r-e),(p+a*e,r),(q-a*e,r2),(q,r2-e)] if e else [(p,r),(q,r2)]):
        j=b.verts([center+radius*x for x in pts])
        if k==0:cap(j,n,m,True)
        else:join(i,j,n,m,sm and n>8 and (not e or k==2))
        i=j
    cap(i,n,m)
def hub(p,ax,r,l,m,n=24,e=.045):
    off=V(ax)*l*.5;shaft(V(p)-off,V(p)+off,r,m,n,e=e)
def ring(p,ax,r,ri,l,m,n=48,e=.035):
    p=V(p);u,v,a=basis(ax)
    pts=[u*cos(k*tau/n)+v*sin(k*tau/n) for k in range(n)]
    hh=l*.5;e=min(e,(r-ri)*.4,hh*.7)
    for k,(z,s) in enumerate([(-hh,r-e),(-hh+e,r),(hh-e,r),(hh,r-e),(hh,ri+e),(hh-e,ri),(-hh+e,ri),(-hh,ri+e)]):
        j=b.verts([p+a*z+t*s for t in pts])
        if not k:start=j
        else:join(i,j,n,m,k in [2,6] and n>12)
        i=j
    join(j,start,n,m)
def beam(a,d,w,m,h=None):
    a=V(a);d=V(d);u,v,_=basis(d-a)
    u*=w*.5;v*=(h or w)*.5
    i=b.verts([p+t for p in (a,d) for t in [-u-v,u-v,u+v,-u+v]])
    cap(i,4,m,True);join(i,i+4,4,m);cap(i+4,4,m)
def bolt(p,r=.115,ax=-Y,m='steel'):
    p=V(p);ax=V(ax);shaft(p-ax*r*.18,p+ax*r*.66,r,m,6)
def bolts(p,ax,r,n,size,m='steel'):
    u,v,a=basis(ax)
    for k in range(n):bolt(V(p)+r*(u*cos(k*tau/n)+v*sin(k*tau/n)),size,ax,m)
def pipe(pts,r=.115,m='rubber',n=10):
    pts=list(map(V,pts));norm=None
    for k,p in enumerate(pts):
        a=(pts[min(len(pts)-1,k+1)]-pts[max(k-1,0)]).normalized()
        if norm==None:norm=basis(a)[0]
        v=a.cross(norm).normalized();norm=v.cross(a)
        j=b.verts([p+r*(norm*cos(l*tau/n)+v*sin(l*tau/n)) for l in range(n)])
        if k:join(i,j,n,m,True)
        else:cap(j,n,m,True)
        i=j
    cap(i,n,m)
def ram(a,d,r):
    a=V(a);d=V(d);v=d-a
    for t,T,s,m in [(0,.995,.68,'chrome'),(.02,.5,1,'iron'),(.075,.43,1.035,'steel'),(.06,.1,1.13,'black'),(.42,.5,1.14,'black'),(.5,.53,.95,'brass'),(.87,.97,.91,'iron'),(.9,.92,.94,'brass')]:
        shaft(a+t*v,a+T*v,r*s,m,16,e=.03)
    for p in [a,d]:hub(p,X,r*1.22,r*2.3,'iron',16)
def gear(p,ax,r,t=24):
    p=V(p);u,v,a=basis(ax)
    ring(p,a,r*.93,r*.68,.48,'case',48)
    for k in range(t):
        d=u*cos(k*tau/t)+v*sin(k*tau/t)
        beam(p+d*.84*r,p+d*r,r*2.9/t,'tooth',.51)
    hub(p,a,.66*r,.58,'gasket',32)
    hub(p+a*.25,a,.49*r,.45,'case',12)
    ring(p+a*.54,a,.27*r,.11*r,.154,'gasket',24)
    bolts(p+a*.672,a,.228*r,7,.039*r,'tooth')
    ring(p+a*.47,a,.39*r,.33*r,.15,'tooth',24)
    bolts(p+a*.31,a,r*.785,12,.043*r)
def grille(x,y,z,w,h,n,vertical=False):
    plate((x,y,z),w,h,.38,'black',.12,.03)
    for k in range(n):
        f=(k+.5)/n-.5
        if vertical:block((x+w*f*.9,y-.05,z),(.42*w/n,.18,h*.78),'iron',.02)
        else:block((x,y-.07,z+h*f*.88),(w*.88,.24,.43*h/n),'iron',.025)
def stripe(x,y,z,w,h,N,m='ochre'):
    a=w/(N+.5)
    for k in range(N):
        u=x-w*.5+k*a
        panel([(u,z-h/2),(u+a*.54,z-h/2),(u+a*1.04,z+h/2),(u+a*.5,z+h/2)],y,.038,m,0)
def label(txt,pos,h,m='chalk',yaw=0,stretch=.9):
    cu=bpy.data.curves.new('Type','FONT');cu.body=txt;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=h;cu.extrude=.008;cu.offset=h*.012;cu.space_character=1.04
    tmp=bpy.data.objects.new('mark',cu)
    coll('09   /   MARKS').objects.link(tmp)
    me=tmp.to_mesh();mat=rot('Z',yaw)@rot('X',90)
    i=b.verts([V(pos)+mat@V((v.co.x*stretch,v.co.y,v.co.z)) for v in me.vertices])
    for p in me.polygons:b.face(tuple(i+j for j in p.vertices),m)
    tmp.to_mesh_clear();bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cu)
