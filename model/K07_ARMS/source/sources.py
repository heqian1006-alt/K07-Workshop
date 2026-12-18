"""Remove old exposed struts from the shoulder and bring the ram rings into the pocket."""
def legacy_crop(s,part):
    o=OB[prefix(s)+'.'+part]
    if o.get('a7_trim') or o.get('a7'):return
    me=o.data.copy()
    bm=bmesh.new();bm.from_mesh(me)
    if part=='Gauntlet':
        assert len(me.vertices)==11886
        remove=[v for v in bm.verts if v.index>=3850]
    elif part=='Mantle':
        assert len(me.vertices)==9615
        remove=[v for v in bm.verts if 7941<=v.index<8215 or v.index>=8335]
    else:raise ValueError(part)
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
    me.name='A7 / '+name(s)+' / '+part+' carried over'
    for ob in [o,survey().objects['MS|'+o.name]]:
        ob.data=me;ob['a7_trim']=True
    print(o.name,'kept',len(me.vertices))
