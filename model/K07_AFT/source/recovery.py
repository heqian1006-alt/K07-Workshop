"""Four recessed rigging points on the aft handling deck. Open bores, profiled cable shoes."""
N=V((0,.81,.586)).normalized()
H=V((0,-.586,.81)).normalized()
def basis(top):
    q=V((6.06 if top else 5.21,10.89,71.74))+H*(2.41 if top else -2.41)
    return q,(1 if top else .911)
def well(s):
    begin(name(s)+' / Recovery deck',T,BOOK3,s)
    for top in [True,False]:
        p,f=basis(top)
        # The inner edge of each sloped casting lofts to a true circular opening.
        def throat(r,h,w=0,ht=0,cut=.17):
            rows=[]
            for i in range(64):
                a=tau*(i+.5)/64
                x=cos(a);y=sin(a)
                R=(min(w*.5/abs(x),ht*.5/abs(y),(w*.5+ht*.5-ht*cut)/(abs(x)+abs(y))) if w else r*f)
                rows.append(p+X*(R*x)+H*(R*y)+N*h)
            return rows
        width=6.44 if top else 6.06
        loft([throat(0,-2.83,width-.2,4.36),throat(0,-.85,width,4.813,.135),
              throat(0,-.705,width-.217,4.76,.14),throat(0,-.669,width-.223,4.724,.153),
              throat(0,-.21,width-.55,4.54,.146),throat(0,-.087,width-.78,4.417,.18),
              throat(2.031,-.065),throat(1.933,.013),throat(1.45,.013),
              throat(1.45,-1.5),throat(1.5,-2.83)],
             ['coat','rib','void','armor','satin','armor','rib','coat','void','coat','coat'],True)
        drum(p-1.28*N,N,1.526*f,.323,'void',60)
        drum(p-1.107*N,N,1.13*f,.116,'coat',48)
        # Retaining flange, brushed lip and a recessed double seal.
        turned(p,N,[(2.003*f,-.16),(2.003*f,.099),(1.917*f,.201),(1.638*f,.201),
                    (1.516*f,.112),(1.49*f,-.045),(1.48*f,-.152)],
                   ['void','rib','titan','alloy','rib','void','coat'],60,True)
        rim(p-.38*N,N,1.5*f,1.377*f,.61,'titan',48)
        rim(p-.203*N,N,1.395*f,1.351*f,.083,'alloy',48)
        rim(p-.76*N,N,1.482*f,1.366*f,.302,'coat',48)
    finish(.021,3)
def sling(s):
    begin(name(s)+' / Forged anchor rings',T,BOOK3,s)
    for top in (True,False):
        p,f=basis(top)
        origin=p-H*.62*f-N*.629
        # Transverse pin in opposed cheek blocks. The bail is stowed in the depression.
        drum(origin,X,.18*f,2.59*f,'alloy',32)
        for j in [-1,1]:
            K=origin+j*.954*f*X
            block(K-.19*N,X,H,.401,.802,.778,'rib')
            drum(K,X,.339,.38,'bronze',28)
            drum(K-j*.19*X,X,.257,.11,'titan',24)
            drum(origin+j*.697*f*X,X,.279,.254,'alloy',24)
        pts=[origin+X*f*.68,origin+X*f*.694+H*f*.364+N*.171]
        for j in range(15):
            a=pi*j/14
            pts.append(origin+X*f*.707*cos(a)+H*f*(.882+.634*sin(a))+N*(.345+.223*sin(a)))
        pts+=[origin-X*f*.694+H*f*.364+N*.171,origin-X*f*.68]
        hose(pts,.15*f,'shaft',20,2)
    finish(.011)
def fairing(s):
    begin(name(s)+' / Recovery hardware',T,BOOK3,s)
    for top in [True,False]:
        q,f=basis(top)
        bolts(q+.198*N,N,1.777*f,16,.084,'alloy',.125)
        # Recessed latch indicators and wire locks.
        for edge in [-1,1]:
            L=q+X*edge*(2.372 if top else 2.21)
            block(L-.075*N,H,X,2.353,.483,.126,'void')
            for i in [-1,1]:
                block(L+H*.825*i-.016*N,H,X,.43,.32,.127,'rib')
                bolt(L+H*.825*i+N*.041,N,.094,'titan')
            block(L,H,X,.972,.198,.094,'titan',.16)
            block(L+.023*N,H,X,.46,.107,.097,'edge')
        for sign in [-1,1]:
            for j in range(3):
                e=q+H*(2.067 if top else -1.966)+X*sign*(.733+j*.283)-N*.067
                block(e,(X+.35*H),H,.152,.204,.057,'edge',.04)
        for l in (-1,1):
            for t in (-1,1):bolt(q+X*l*2.027+H*t*1.52-.105*N,N,.078,'alloy')
    finish(.009)
