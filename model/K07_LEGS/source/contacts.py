from mathutils.bvhtree import BVHTree
def contact(s,evalmesh=True):
    objs=list(selectedleg(s))
    points=[];tri=[];islands=[];items=[]
    for nm in objs:
        o=survey().objects[nm]
        bm=qa_check._mesh_world(o,evalmesh)
        base=len(points)
        points.extend(v.co.copy() for v in bm.verts)
        bm.faces.ensure_lookup_table()
        inds=qa_check._islands(bm)
        i0=len(items)
        for i in range(max(inds)+1):
            vs=[v.co for v in bm.verts if inds[v.index]==i]
            items.append((nm[3:],len(vs),[round(x,3) for x in sum(vs,V((0,0,0)))/len(vs)]))
        for a,b,c in bm.calc_loop_triangles():
            tri.append((a.vert.index+base,b.vert.index+base,c.vert.index+base))
            islands.append(inds[a.vert.index]+i0)
        bm.free()
    tree=BVHTree.FromPolygons(points,tri,all_triangles=True)
    parent=list(range(len(items)))
    def find(a):
        while a!=parent[a]:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    for i,j in tree.overlap(tree):
        if i<j and islands[i]!=islands[j]:
            a,b=find(islands[i]),find(islands[j])
            if a!=b:parent[a]=b
    groups={}
    for i in range(len(items)):groups.setdefault(find(i),[]).append(items[i])
    parts=sorted(groups.values(),key=len,reverse=True)
    print(s,evalmesh,'connected components',len(parts),len(parts[0]),'of',len(items),str([g[:2] for g in parts[1:]])[:940])
    (LR/'qa'/('connections_'+str(s)+'_'+str(evalmesh)+'.json')).write_text(json.dumps(parts),encoding='utf8')
    return parts
