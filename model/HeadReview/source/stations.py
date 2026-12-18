"""Transfer the sculpted components to the reference joint positions before binding.
Measurements are relative to a 829-pixel standing figure, 80 m at the crown.
Only rigid transforms are animated. Joint centers are shared, with each transverse section
measured independently of the distance between its pivots."""
def station_map():
    rest={g.name:g.piv.copy() for g in bags}
    def F(p):
        return V((p.x*.694,p.y*.714,66.34+(p.z-60.6)*.702))
    def A(p):
        return V((p.x*.782,p.y*.807,47.76+(p.z-37.7)*.963))
    targets={'Spine':A(rest['Spine']),'Torso':F(rest['Torso']),'Turbine':F(rest['Turbine']),'Bridge':V((0,-3.47,73.828))}
    binding={}
    def lengthmap(a,b,u,v,sx,sy):
        m=limb_frame(a,b);n=limb_frame(u,v)
        return n@M.Diagonal((sx,sy,(v-u).length/(b-a).length))@m.transposed()
    for s,arm,leg in [(-1,'Port','Lead'),(1,'Starboard','Aft')]:
        I=arm+'.Mantle';J=arm+'.Humerus';K=arm+'.Gauntlet'
        L=leg+'.Thigh';N=leg+'.Shin';P=leg+'.Keel'
        targets[I]=targets[J]=V((s*13.19,-.97,69.81))
        targets[K]=V((s*16.04,1.92,58.77))
        targets[L]=V((s*5.88,0,47.76))
        targets[N]=V((s*10.31,-4.43,29.15))
        targets[P]=V((s*13.91,1.21,6.61))
        w=V((s*22.1,-6.1 if s<0 else -9.2,31.43 if s<0 else 32.2))
        binding[I]=M.Diagonal((.713,.734,.706))
        binding[J]=lengthmap(rest[J],rest[K],targets[J],targets[K],.713,.723)
        binding[K]=lengthmap(rest[K],w,targets[K],V((s*18.07,-4.27,47.43)),.729,.738)
        binding[L]=lengthmap(rest[L],rest[N],targets[L],targets[N],.812,.92)
        binding[N]=lengthmap(rest[N],rest[P],targets[N],targets[P],.913,.941)
        binding[P]=M.Diagonal((.94,1.025,1.322))
    for g in bags:
        name=g.name.split('   /   ')[0]
        if g.group==hat:name='Bridge'
        if name not in targets:continue
        new=targets[name]
        if name=='Torso':g.v=[F(q+g.piv)-new for q in g.v]
        elif name=='Spine':g.v=[A(q+g.piv)-new for q in g.v]
        else:
            transform=binding.get(name,M.Diagonal((.694,.714,.702)))
            if name=='Bridge':transform=M.Diagonal((.797,.755,.595))
            g.v=[transform@p for p in g.v]
        if name.endswith('.Shin'):
            # Retain the calf housing and taper the two side plates above the ankle.
            ankle=targets[name.split('.')[0]+'.Keel']-new
            for pt in g.v:
                u=max(0,min(1,pt.z/ankle.z))
                weight=max(0,min(1,(u-.37)/.28,(1.0-u)/.18))
                pt.x-=.225*weight*weight*(3-2*weight)*(pt.x-ankle.x*u)
                # Limit the length of the protruding lower bearing inside the foot cup.
                if pt.z<ankle.z:pt.z=ankle.z+.823*(pt.z-ankle.z)
        if name.endswith('.Keel'):
            for pt in g.v:pt.z=max(pt.z,-6.61)
        g.piv=new.copy()
    for g in bags:
        if not g.name.startswith('Sheet'):continue
        dim=(.797,.755,.595) if g.par=='Bridge' else (.713,.734,.706)
        trans=M.Diagonal(dim)
        g.v=[trans@v for v in g.v]
        g.piv=targets[g.par].copy()
    for tag in ('Bridge','Torso','Port.Mantle','Port.Gauntlet','Lead.Thigh','Lead.Shin','Lead.Keel'):
        print('Station',tag,targets[tag])
station_map()

def dimensions():
    def points(test):
        return [v+g.piv for g in bags if test(g) for v in g.v]
    def span(v):
        return tuple(round(max(p[k] for p in v)-min(p[k] for p in v),4) for k in range(3))
    armor=points(lambda g:g.group.startswith('01'))
    face=points(lambda g:g.group==hat and not ('Collar' in g.name or 'Seals' in g.name or g.name=='Bridge'))
    bells=points(lambda g:'Mantle' in g.name)
    hand=points(lambda g:'Gauntlet' in g.name)
    print('BODY EXTENTS',span(armor),'CROWN TO MANDIBLE',span(face),'SHOULDER WIDTH',span(bells)[0])
    print('HAND LOW',min(q.z for q in hand),'FLOOR',min(q.z for q in armor),'TOP',max(q.z for q in armor))
dimensions()
