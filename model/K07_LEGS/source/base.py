"""K-07 lower chassis, neutral world modelling space, X outboard on Aft leg, Y aft."""
H=V((5.88,0,47.76));K=V((10.31,-4.43,29.15));A=V((13.91,1.21,6.61))
FR=Matrix.Rotation(radians(14.95),3,'Z')
def leg(s,b):return ('Aft.' if s>0 else 'Lead.')+b
def part(s,b,label,own=None,pivot=None):
    global verts,faces,mkeys,anchor,group,par,flip,tag,orient,origin,original,partname
    verts,faces,mkeys=[],[],[]
    parent=('Thigh','Shin','Keel')[b]
    nm='01F   /   L7   /   '+name(s)+'   /   '+('01  Hip and thigh','02  Knee and calf','03  Foot')[b]
    group=bpy.data.collections.get(nm)
    if not group:
        group=bpy.data.collections.new(nm);SC.collection.children.link(group)
    flip=s
    par=OB[leg(s,parent)]
    origin,orient=(V((A.x,A.y,0)),FR) if b==2 else (O,Matrix.Identity(3))
    tag=leg(s,parent)+own if own!=None else 'L7 / '+name(s)+' / '+label
    partname=label;original=own!=None
    anchor=rest(OB[tag]) if original else (rest(par) if pivot==None else match(s,origin+orient@V(pivot)))
def pack(*fs):
    for f in fs:both(f)
def pinface(p,axis,r,d=1,cover='armor',accent='titan'):
    # stack recessed yaw locks into a hollow annular bearing
    k=V(axis).normalized()
    def at(a):return p+r*d*a*k
    turned(p,k,[(r*t,r*d*u) for t,u in [(.93,-.48),(1,-.36),(1,-.19),(.96,-.13),(.936,-.05),(.887,0),(.744,0),(.718,-.21),(.69,-.48)]],['coat',cover,cover,'rib',cover,cover,'rib','void','coat'],40,True)
    drum(at(-.26),k,.757*r,.347*r*d,'void',40)
    rim(at(-.08),k,r*.685,r*.618,.132*r*d,accent,40)
    turned(p,k,[(r*t,r*d*u) for t,u in [(.548,-.17),(.575,-.09),(.559,.01),(.471,.063),(.37,.063),(.34,.017)]],['coat','armor','satin','titan','coat'],24)
    drum(at(.039),k,r*.337,.095*r*d,'armor',10)
    block(at(.079),Y,Z,r*.521,r*.102,.062*r*d,'void',.21)
    bolts(at(.003),k,r*.812,8,r*.039,'titan',pi/8)
def runplate(f,pts,m='armor',depth=.59,n=6,c=.041):
    wrap(f,pts,m,depth,n,'rib','coat',c)
def rail(f,track,w=.055,m='coat',lift=.08):
    piping(f,[(u,v,lift) for u,v in track],w,m)
def zone(side=1):
    sv=survey()
    if bpy.context.window.scene!=sv:return
    for o in sv.objects:
        q=o.get('sourceK','')
        if not q:
            if o.name=='SRV / Ground':o.hide_set(bool(side))
            continue
        ok=not side or any(q.startswith((leg(s,''),'L7 / '+name(s),'D7 / '+name(s)+' / Knee','D7 / '+name(s)+' / Calcaneal','D7 / '+name(s)+' / Calf','D7 / '+name(s)+' •','D7 / '+name(s)+' / Heel','D7 / '+name(s)+' / Shin')) for s in ([-1,1] if side==2 else [side]))
        o.hide_set(not ok)
    sv.view_layers[0].update();redraw()
def sig():
 return dict(cam=SC.camera.name,frames=[SC.frame_start,SC.frame_end,SC.frame_current],actions=sorted([[o.name,o.animation_data.action.name] for o in OB if o.animation_data and o.animation_data.action]),arms=sorted([[o.name,o.data.name,len(o.data.vertices)] for o in OB if o.get('a7')]))
def checkpoint(fn):
    fp=LR/fn
    assert not fp.exists()
    assert sig()==json.loads((LR/'qa/before.json').read_text(encoding='utf-8'))
    print(bpy.ops.wm.save_as_mainfile(filepath=str(fp),copy=True,compress=True,relative_remap=True),fp.stat().st_size)
