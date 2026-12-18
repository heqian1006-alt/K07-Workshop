"""Wing root trunnion and underwing hydraulic link assembly."""
def hinge(s):
    begin(name(s)+' / Bearing bridge',T,BOOK1,s)
    c=V((12.85,7.24,72.08))
    # annular wing hinge seated behind the raised cooling fairing
    pipe((7.84,7.24,72.08),c+.41*X,1.277,'titan',32)
    turned(c,X,[(2.16,-1.96),(2.38,-1.39),(2.383,-1.09),(2.225,-.91),(2.208,.137),(2.04,.43)],['coat','titan','rib','armor','satin'],48)
    rim(c+.43*X,X,1.94,1.48,.25,'void',56)
    rim(c+.558*X,X,1.78,1.57,.16,'titan',56)
    drum(c+.481*X,X,1.506,.34,'coat',36)
    rim(c+.635*X,X,1.28,1.123,.137,'bronze',48)
    rim(c+.722*X,X,1.189,.96,.145,'alloy',48)
    drum(c+.698*X,X,.978,.212,'void',40)
    drum(c+.778*X,X,.78,.238,'rib',12)
    rim(c+.911*X,X,.537,.34,.093,'titan',24)
    drum(c+.91*X,X,.348,.104,'coat',8)
    finish(.03,3)
    begin(name(s)+' / Wing dogs',T,BOOK1,s)
    bolts(c+.645*X,X,1.385,14,.084,'alloy')
    for i in range(6):
        a=i*tau/6+.2;v=Y*cos(a)+Z*sin(a);w=v.cross(X)
        block(c+v*1.956+.415*X,v,w,.466,.258,.314,'armor')
        bolt(c+v*1.953+.565*X,X,.069,'alloy')
    finish(.009)
def jack(s):
    begin(name(s)+' / Trim jack',T,BOOK1,s)
    # Two transverse pins are built through a web rather than placed on the moving arms.
    a=V((7.91,9.32,62.033));b=V((15.28,15.348,57.91))
    hull([(60.44,6.87,8.2,3,2.1),(61.45,7.322,8.76,3.773,2.98),
         (62.46,7.6,9.05,3.92,2.95),(63.81,7.362,8.358,3.8,3.04)],'armor')
    hull([(56.976,16.027,15.77,2.72,2.51),(58.31,15.696,15.961,2.645,3.681),(59.5,15.632,15.308,2.11,2.72)],'rib')
    d=(b-a).normalized()
    u=d.cross(Z).normalized()
    for q in (a,b):
        drum(q,u,1.286,3.621,'titan',32)
        for v in [u,-u]:
            drum(q+v*1.706,v,1.062,.484,'coat',18)
            rim(q+v*1.944,v,.856,.601,.153,'alloy',28)
            drum(q+v*1.945,v,.565,.187,'bronze',12)
    for o in (-.719,.719):
        ram(a+o*u,b+o*u,.599)
    finish(.032,3)
    begin(name(s)+' / Root piping',T,BOOK1,s)
    for j in [0,1]:
        pts=[(6.99-.39*j,9.74,64.68),(6.21-.19*j,10.14,63.78),(6.63-.34*j,10.55,61.41),
            (8.62-.25*j,12.09,60.51),(10.81-.35*j,13.9,59.39),(11.38-.22*j,13.83,58.95)]
        hose(pts,.157,'hose',14)
        pipe(pts[0],pts[1],.196,'titan')
        pipe(pts[-2],pts[-1],.192,'titan')
    for j in (-.719,.719):
        q=a.lerp(b,.568)+u*j
        v=(-u if j>0 else u)
        pipe(q,q+v*.46,.172,'bronze')
    finish(.014)
