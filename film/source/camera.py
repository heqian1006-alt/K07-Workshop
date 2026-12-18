def framing(t,j,k,u,h,head,c,hand,aim,rot,neck,drag):
    def pt(x,y,z):return V((x,h.y+y,z))
    def sw(a,b):return V(a).lerp(V(b),u)
    roll=0;A=1;v=None
    if k==0:
        # Screen-space landmarks measured on the supplied portrait edit.
        # Each row gives time, bridge top, reactor x, focal length and roll.
        marks=[(0,.55,.579,28,-1.4),(.25,.612,.565,28.9,-.62),(.75,.724,.541,30.4,.1),(1.25,.819,.482,32,.24),(1.75,.942,.465,33.9,.18),(2.24,1.044,.516,36.2,-.63),(2.75,1.118,.626,39.5,-1.6),(3.05,1.054,.718,38.4,-1.7),(3.45,.925,.731,35.2,-1.2),(3.86,.813,.68,31.6,-.33),(4.26,.747,.616,28.7,.22),(4.76,.66,.49,25.91,1.46),(5.15,.569,.42,23,-1.8),(5.41,.512,.35,20,-5.8),(5.62,.59,.52,18,-19)]
        def curve(z):
            i=next((i for i in range(len(marks)-1) if t<marks[i+1][0]),len(marks)-2)
            a,b,c0,d=[marks[max(0,min(len(marks)-1,i+l))] for l in [-1,0,1,2]]
            dt=c0[0]-b[0];r=(t-b[0])/dt
            return b[z]+(c0[z]-b[z])*r*r*(3-2*r)+dt*r*(1-r)*((1-r)*(c0[z]-a[z])/(c0[0]-a[0])-r*(d[z]-b[z])/(d[0]-b[0]))
        bridge_y,core_x,l,roll=[curve(z) for z in range(1,5)]
        l+=2.5*E(t,1.5,2.37)+14.61*E(t,2.36,3.11)-4.25*E(t,3.73,4.35)-5.4*E(t,4.65,5.28)
        l-=5.22*E(t,2.79,3.57)+3.1*E(t,4.19,4.81)
        p=V((.46-1.27*u-1.72*E(t,3.95,5.37),-11.11+10.64*u+1.9*E(t,2.22,4.33)-4.1*E(t,3.41,5.28),1.26+.117*sin(t*3.41)))
        angle=math.atan2(10.14-p.z,14-p.y)+math.atan((bridge_y-.5)*36/l)
        yaw=math.atan2(c.x-p.x,c.y-p.y)-math.atan((core_x-.5)*20.25/l/max(.48,cos(angle)))
        yaw=yaw*(1-E(t,2.97,4.45))+.008*E(t,2.97,4.45)-.074*E(t,4.49,5.28)+.14*E(t,5.3,5.6)
        angle-=.073*E(t,4.19,5.16)+.061*E(t,5.18,5.47)
        at=p+V((sin(yaw),cos(yaw),math.tan(angle)))*30;A=.61
    elif k==1:
        p=V((-8.28+11.8*u+4.02*max(0,(151-j)/16)**1.46,1.42+9.46*u,1.52));at=pt(-8.5+8.9*u,0,8+41*E(u,0,.95));l=25+4*sin(pi*u);roll=-57+43*u+24*sin(pi*u*2.17)
    elif k==2:
        p=sw((9,18,2),(-1,31,2.1));at=pt(0,0,34-1*u);l=27.4+1.5*u;roll=-27+28*E(u,0,.64)
    elif k==3:
        p=V((drag.x+21.42-1.26*u,drag.y+52.4+3.5*u,1.1));at=hand.lerp(drag,.61);l=48;roll=0;A=.71
    elif k==4:
        # Set the line of sight relative to the swinging collar, bringing
        # the shoulder bell in and out of the foreground on alternating strides.
        cross=E(u,.05,.32)-E(u,.34,.536)+.96*E(u,.775,1)
        centre=E(u,0,.36)
        az=-.18+.465*cross+.08*centre
        p=head+aim@V((36.9,36.9*az,-4.34-.65*cross))
        l=57.4+6.6*centre;roll=-3.4+4.2*u;A=.32
        at=head+aim@V((0,-5.43+5.72*centre+.84*E(u,.45,.63)-1.87*E(u,.68,.89),-4.92+.76*sin(10*u)))
    elif k==5:
        p=V((22.75,-104.05-3.2*E(u,0,.45),.53));at=V((10.5,-103.34+1.64*E(u,.06,.57),4.9+.21*u));l=27+1.9*u;roll=.21;A=.32
    elif k==6:
        p=h+V((12-21*u,-87-9*sin(pi*u)+16*u,1+5*u));at=h+V((-1.32+u*1.7,-3,-2+6.5*u));l=26.6;roll=1-4*u;A=.44
    elif k==7:
        p=c+rot@V((-24+37*u,-42+16*u,2.1-6.5*u))
        at=c.lerp(head,.251+.045*u)+rot@V((1.95*sin(4.1*u),0,-4.29+6.01*u))
        l=22.6+2.3*u;roll=-13+24*u
    elif k==8:
        p=h+V((0,-51+28*u,-152+149*u));at=h+V((0,0,8));l=31+3*u;roll=25*sin(5*u)
    elif k==9:
        p=pt(21+6*u,-40-6*u,28+5*u);at=head.lerp(c,.12)+V((0,.62,1.17*sin(5*u)));l=54+6*u;roll=-9+12*u;A=.6
    else:
        p=pt(21.5+5*u,-53-11*u,4.8);at=h+V((0,-10,3+4*u));l=29+2*u;roll=-7+6*u
    kick=sum(exp(-(t-m)*6)*sin(28*(t-m)) for m in [5.31,8.07,10.86,13.61,16.38,18.02,21.77,26.59] if t>m)
    p+=A*V((.092*sin(2.3*t),.15*sin(1.41*t),.081*cos(2.75*t)+kick*.21))
    at+=A*V((.34*sin(2.6*t)+kick*.45,0,.26*sin(2.2*t)+.1*cos(t*6.14)+kick*1.93))
    roll+=A*(.47*sin(t*2.3)+2.53*kick)
    q=(at-p).to_track_quat('-Z','Y')@Z(roll)
    if k==3:
        # Match the two measured screen anchors (hand / stern), solving
        # focal length from the angle subtended by the 3D line.
        ang=(hand-p).angle(drag-p)
        def rays(f):
            return [V(((x-.5)*20.25/f,(.5-y)*36/f,-1)).normalized() for x,y in [(.298+.035*sin(pi*u),.182+.046*u),(1.24-.12*u,.829+.031*u)]]
        lo=12;hi=96
        for _ in range(16):
            mid=(lo+hi)/2;v1,v2=rays(mid)
            if v1.angle(v2)>ang:lo=mid
            else:hi=mid
        l=mid
        def basis(x,y):
            i=x.normalized();k=i.cross(y).normalized();return M([i,k.cross(i),k]).transposed()
        q=(basis(hand-p,drag-p)@basis(v1,v2).transposed()).to_quaternion()@Z(roll*.4)
    cam.location=p;quat(cam,q,j);key(cam,j,'location');cam.data.lens=l
    cam.data.dof.focus_distance=19+20*E(t,0,1.9)-23*E(t,3,4.8) if k==0 else max(5,(p-at).length);key(cam.data,j,'lens');key(cam.data.dof,j,'focus_distance')
    for sh,z in sheets:
        step=((t*14/z)%1)-.5
        sh.location=V((.275,-1,0))*z*step;key(sh,j,'location')
        sh.hide_render=524<=j<639;key(sh,j,'hide_render')
def sequence():
    for k,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
        for j in range(lo,hi):
            t=(j-1)/24;u=(j-lo)/(hi-lo)
            h,head,c,hand,aim,rot,neck=actor(t,j)
            drag=vessel(t,j,hand)
            weather(t,j,h,head,c,hand,aim,rot,neck,drag)
            setlight(t,j,h,head,c,hand,aim,rot,neck,drag)
            framing(t,j,k,u,h,head,c,hand,aim,rot,neck,drag)
    for o in [cam,cam.data,*[q for q,_ in sheets]]:
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for keyp in fc.keyframe_points:
                keyp.interpolation='CONSTANT' if int(keyp.co.x)+1 in cuts or (o!=cam and o!=cam.data) else 'LINEAR'
            fc.update()
    s.frame_set(29);print('Victoria ready',len(s.objects),flush=True)
sequence()
