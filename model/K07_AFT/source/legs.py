"""Rear-facing bronze drum brakes and a pair of two-piece articulated rams per heel."""
def bone(s,part):return ('Aft.' if s>0 else 'Lead.')+part
def wheel(s,knee=True):
    parent=bone(s,'Shin' if knee else 'Keel')
    label=name(s)+' / '+('Knee' if knee else 'Calcaneal')
    q=V((10.48,6.494,28.66)) if knee else V((13.68,8.97,6.31))
    r=2.48 if knee else 2.151
    n=V((0,1,.121 if knee else .138)).normalized()
    begin(label+' casting',parent,BOOK5,s)
    a=q-1.18*Y
    # The transverse pin transfers load into the existing joint.
    if knee:
        hull([(26.23,10.996,.42,4.63,4.51),(27.62,10.839,1.969,6.51,5.78),
              (30.43,10.394,1.473,6.421,5.813),(31.036,10.19,.017,4.11,3.82)],'coat')
        # Reinforced floating saddle on the bisector of the knee.
        turned(q,n,[(1.627,-4.863),(2.116,-3.244),(2.375,-2.682),(2.128,-1.008)],['void','titan','rib'],32)
        for j in [-1,1]:
            fin=[(10.48+j*x,y,z) for x,y,z in [(2.017,1.138,30.576),(1.374,4.051,30.984),(1.245,5.037,29.268),(1.836,4.322,28.221),(2.281,2.519,27.764)]]
            flat(fin,(j*.594,0,0),'armor')
            pipe(q+V((1.449*j,-1.26,-1)),q+V((2.464*j,-1.9,-4.12)),.733,'rib')
    else:
        hull([(2.526,13.612,6.219,8.19,3.341),(4.558,13.706,6.02,8.474,4.38),
              (6.046,13.644,6.51,7.66,4.19),(7.368,13.739,5.99,4.43,3.46)],'armor')
    drum(a,X,r*.69,r*3.079,'void',32)
    for j in [-1,1]:
        k=X*j
        drum(a+1.267*r*k,k,.751*r,.674*r,'rib',24)
        rim(a+1.595*r*k,k,.624*r,.431*r,.11*r,'titan',36)
        drum(a+1.621*r*k,k,.447*r,.159*r,'bronze',24)
        rim(a+1.694*r*k,k,.377*r,.259*r,.121*r,'alloy',32)
        drum(a+1.739*r*k,k,.253*r,.099*r,'coat',10)
    turned(q,n,[(r*.868,-r*.812),(r*1.094,-r*.516),(r*1.085,-r*.181),
                (r*.999,r*.115),(r*.962,r*.182)],['coat','armor','rib','titan'],48)
    finish(.057,3)
    begin(label+' drum',parent,BOOK5,s)
    def b(t):return q+n*r*t
    turned(q,n,[(.989*r,.107*r),(.984*r,.208*r),(.91*r,.287*r),
                (.784*r,.287*r),(.772*r,.123*r)],['void','bronze','bronze','coat','titan'],64,True)
    rim(b(.267),n,.932*r,.903*r,.062*r,'bronze5',56)
    drum(b(.178),n,.794*r,.184*r,'void',48)
    for j in range(32):
        t=tau*j/32;u=X*cos(t)+n.cross(X)*sin(t)
        k=n.cross(u)
        block(b(.244)+u*r*.668,u,k,.213*r,.072*r,.112*r,'titan' if j%4 else 'bronze',.141)
    turned(q,n,[(.589*r,.235*r),(.574*r,.312*r),(.507*r,.371*r),
                 (.422*r,.369*r),(.411*r,.279*r)],['bronze','bronze','bronze5','coat','rib'],48,True)
    drum(b(.303),n,.415*r,.117*r,'coat',32)
    drum(b(.376),n,.324*r,.068*r,'bronze',12)
    drum(b(.416),n,.21*r,.034*r,'titan',16)
    block(b(.428),X,n.cross(X),.225*r,.075*r,.051*r,'void',.19)
    finish(.019,3)
    begin(label+' locking plates',parent,BOOK5,s)
    bolts(b(.284),n,r*.848,16,r*.037,'alloy',pi/16)
    bolts(b(.346),n,r*.51,10,r*.032,'titan',0)
    for j in [-1,1]:
        p=a+j*(1.657 if knee else 1.666)*r*X
        if knee:bolts(p,j*X,r*.521,10,r*.031,'titan')
        else:
            # leave the moving rod a clearance zone at twelve o'clock
            for kk in range(10):
                ang=tau*kk/10
                if sin(ang)>.84:continue
                bolt(p+r*.514*(Y*cos(ang)+Z*sin(ang))-.041*X*j,j*X,r*.033,'titan')
        for k in [-1,1]:
            y=.37*k
            block(q+V((j*r*.96,0,y*r)),Y,X,.69,.64,r*.407,'armor')
    finish(.008)
def footpair(s):
    wheel(s,True);wheel(s,False)
def aim_knee(s):
    shin=OB[bone(s,'Shin')];target=OB[bone(s,'Thigh')]
    for lab in ['casting','drum','locking plates']:
        o=OB['D7 / '+name(s)+' / Knee '+lab]
        mod=o.constraints.get('Knee bisector') or o.constraints.new(type='COPY_ROTATION')
        mod.name='Knee bisector';mod.target=target
        mod.owner_space='WORLD';mod.target_space='WORLD';mod.influence=.475
        o.rotation_mode='QUATERNION'
