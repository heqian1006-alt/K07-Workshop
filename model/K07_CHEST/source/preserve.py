from collections import defaultdict,Counter
import hashlib, struct
import numpy as np
plate='Torso   /   Cuirass';bib='Torso   /   Lower rib cover';belt='Spine   /   Pelvic fins'
legacy=[T,WA,plate,bib,belt,'Turbine']
def ref(n):return survey().objects['MS|'+n]
def pos(n):return ref(n).location.copy()
def groups(n):
    o=OB[n];m=o.data
    parent=list(range(len(m.vertices)))
    def find(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for e in m.edges:
        a,b=e.vertices
        parent[find(b)]=find(a)
    islands=defaultdict(list)
    for i in range(len(parent)):islands[find(i)].append(i)
    pts=np.empty(len(parent)*3,dtype=np.float32)
    m.vertices.foreach_get('co',pts);pts=pts.reshape((-1,3))+np.array(pos(n))
    result=[]
    mats={find(f.vertices[0]):f.material_index for f in m.polygons}
    for k,vs in islands.items():
        a=pts[vs]
        result.append((vs[0],len(vs),mats.get(k,-1),a.min(0),a.max(0),vs))
    return result
def snap(n):
    o=OB[n];m=o.data
    v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v)
    ix=np.empty(len(m.loops),dtype=np.int32);m.loops.foreach_get('vertex_index',ix)
    h=hashlib.sha256(v.tobytes()+ix.tobytes())
    for x in (o,ref(n)):
        h.update(str((list(map(tuple,x.matrix_world)),[s.material.name if s.material else '' for s in x.material_slots],[(m.name,m.type,getattr(m,'width',0)) for m in x.modifiers])).encode())
    return h.hexdigest()
def manifest():
    return {o.name:snap(o.name) for o in OB if o.type=='MESH' and 'MS|'+o.name in survey().objects and not o.get('c7') and o.name not in legacy}
def rear(n):
    d=[]
    for i,nn,m,lo,hi,vs in groups(n):
        if hi[1] >= -.001:
            d.append(hashlib.sha256(b''.join(struct.pack('3f',*OB[n].data.vertices[k].co) for k in vs)).hexdigest())
    return sorted(d)
def describe(n):
    entries=groups(n)
    print(n,len(entries),'islands')
    def show(a):return ' '.join(str(round(float(x),2)) for x in a)
    for i,c,m,l,h,_ in entries:
        if (h[0]+l[0])<-.1 or l[1]>0:continue
        if n in (T,WA) and max(h-l)<3.15:continue
        print(i,c,m,show(l),'/',show(h))
