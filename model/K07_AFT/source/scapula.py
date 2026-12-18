"""Compound shoulder fairing with four recessed rescue/transport locks."""
def saddle(s):
    begin(name(s)+' / Scapular raft',T,BOOK3,s)
    hull([(59.12,4.36,5.67,5.11,3.45),(60.9,4.93,6.76,6.12,5.55),
          (64.11,5.62,6.76,7.08,7.24),(67.21,5.83,7.54,7.63,7.74),
          (70.66,5.8,6.35,7.37,6.38),(74.1,6.47,4.69,6.27,5.02),
          (75.42,6.39,3.76,5.42,3.73)],['coat','armor','coat','coat','armor','rib'],.256)
    # Recesses for the shoulder spindle, upper brace and recovery wells.
    block((8.39,6.17,69.26),X,Y,5.39,5.44,5.19,'void',.19)
    block((6.81,5.66,70.4),X,(0,.73,-.685),6.74,8.91,4.56,'rib',.22)
    block((5.41,8.52,71.18),X,(0,.586,-.81),6.43,9.4,1.16,'coat',.13)
    # Upper bow plates meet the shoulder exhaust fairing.
    sheet([[(3.07,3.77,75.03),(4.7,1.95,75.71),(7.34,1.52,76.57),(9.36,2.48,75.28)],
           [(2.69,5.79,74.54),(4.8,4.53,75.59),(7.86,4.25,76.07),(9.97,4.36,74.37)],
           [(2.75,7.69,73.31),(4.16,6.84,74.37),(7.78,6.79,74.46),(9.77,7.18,73.23)]],
           (-.07,-.31,-1.55),'armor','coat')
    finish(.114,3)
def scales(s):
    begin(name(s)+' / Laminated plastron',T,BOOK3,s)
    for j in range(3):
        z=67.77-2.51*j
        d=12.12-j*.79
        a=1.35+.143*j;b=10.32-.71*j
        sheet([[(a,d-2.43,z+.33),(a+1.43,d-.54,z+.18),(5.57,d,z+.22),(b-.94,d-1.07,z-.26),(b,d-2.93,z-.48)],
               [(a+.32,d-2.12,z-1.33),(a+1.16,d-.41,z-1.31),(5.54,d-.24,z-1.2),(b-.77,d-1.47,z-1.66),(b+.14,d-2.86,z-1.34)],
               [(a+.73,d-2.83,z-2.14),(a+1.59,d-1.21,z-2.44),(5.31,d-1.18,z-2.87),(b-1.08,d-2.04,z-2.67),(b-.44,d-3.36,z-2.15)]],
              (0,-2.24,.07),'satin' if j==1 else 'armor','coat')
    finish(.053,3)
def ribs(s):
    begin(name(s)+' / Outboard heat sinks',T,BOOK3,s)
    # Deep horizontal returns wind around the scapular armour towards the ram.
    for j in range(3):
        z=67.77-2.51*j
        d=12.12-j*.79
        a=1.35+.143*j;b=10.32-.71*j
        panel=[(a+.84,d-.31,z-.17),(a+1.3,d+.08,z-.03),(5.52,d+.48,z+.122),(b-1.01,d-.44,z-.35),(b+.32,d-2.61,z-.68)]
        sheet([panel,[(x,y-.04,w-.47) for x,y,w in panel]],(0,-1.02,.022),'titan','coat')
        line=[(x,y+.013,w-.111) for x,y,w in panel[2:]]
        line[-1]=V(line[-1]).lerp(V(line[-2]),.062)
        sheet([line,[(x,y,w-.078) for x,y,w in line]],(0,-.061,0),'edge','titan')
        for k in [.11,.26,.71,.86]:
            p=V(panel[1]).lerp(V(panel[2]),k)
            bolt(p-.291*Z,Y,.064,'alloy')
        # Inlet slits with metal lips.
        for k in range(2):
            x=4.126+1.05*k
            block((x,d-.225,z-.911),X,Z,.844,.258,.42,'void')
            block((x,d-.002,z-.864),X,Z,.766,.077,.064,'titan')
    finish(.012)
def shroud(s):
    begin(name(s)+' / Lateral coolers',T,BOOK3,s)
    # Behind the axle, seven deep vanes on a tapered cheek.
    hull([(64.92,11.86,9.9,2.97,3.74),(65.98,12.7,9.31,3.11,5.64),
          (70.13,12.98,8.74,3.0,5.85),(71.38,12.26,8.68,3.31,4.21)],'void',.2)
    for j in range(7):
        u=j/6
        z=70.85-j*.872
        d=sin(pi*u)
        x=14.38+.71*d-.33*u
        y=8.28+u*1.34
        front=[(x-1.65,y-2.9,z-.04),(x-.21,y-2.16,z+.12),(x+.24,y-.34,z+.07),
               (x+.24,y+1.36,z-.11),(x-.36,y+2.48,z-.3),(x-1.51,y+3.06,z-.51)]
        bottom=[(px-.018,py-.053,pz-.4) for px,py,pz in front]
        sheet([front,bottom],(-1.61,0,-.153),'rib','armor')
        if j not in [1,4]:
            lip=[V(p)+V((.012,-.008,-.079)) for p in front[2:]]
            sheet([lip,[q-.077*Z for q in lip]],(-.05,0,0),'edge','coat')
    finish(.027)
