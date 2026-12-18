# Final 282 frames • impact, recovering from the trough, then one long planted stride
import numpy as np
seaY=-1540.
def ws(x,y,z):return V((x,y+seaY,z))
start_water=1519
foot_l=ws(-10,-9,6.36);foot_r=ws(11,11,6.35)
def only_water(o,start=1519,end=1800):
    active(o,start,end);return o
def sea_figure():
    actors=[obj(n)for n in ['Spine','Torso','Bridge','Lead.Thigh','Lead.Shin','Lead.Keel','Aft.Thigh','Aft.Shin','Aft.Keel','Port.Mantle','Starboard.Mantle','Port.Humerus','Starboard.Humerus','Port.Gauntlet','Starboard.Gauntlet']]
    # Preserve the last flight pose, with an actual cut in the camera and subject curves.
    used=set()
    for who in [*actors,cam,cam.data]:
        act=who.animation_data.action
        if act in used:continue
        used.add(act)
        for bag in act.layers[0].strips[0].channelbags:
            for curve in bag.fcurves:
                pts=curve.keyframe_points
                for i in range(len(pts)-1,-1,-1):
                    if pts[i].co.x>=start_water:pts.remove(pts[i],fast=True)
                if pts:pts[-1].interpolation='CONSTANT'
                curve.update()
    for j in range(start_water,1801):
        t=(j-start_water)/60
        fall=1-E(t,0,.38);rise=E(t,.47,2.58);step=E(t,2.02,4.14);u=sin(pi*step)
        sink=E(t,4.03,4.29)-E(t,4.29,4.96)
        # Right foot unweights after the left foot has taken the load.
        h=ws(2-9*E(t,.82,2.52)+9*E(t,2.8,4.56),1.5-4*rise-19*E(t,2.1,4.58),24.9+14*fall+19.65*rise+2.37*u-3.56*sink)
        obj('Spine').location=h-obj('Spine').delta_location;key(obj('Spine'),j,'location');quat(obj('Spine'),Q(),j)
        rot=Z(-15+29*rise-31*step)@X(57-51*rise-23*fall+6*sink)@Y(12-8*rise-11*step)
        quat(obj('Torso'),rot,j);quat(obj('Bridge'),X(-29+24*rise-2*sink)@Z(12-26*rise+25*step),j)
        plant('Lead',h,foot_l,0,j,-1)
        plant('Aft',h,foot_r+V((1.3*u,-42*step,17*u)),9*sin(2*pi*step),j,1)
        for d,n in [(-1,'Port'),(1,'Starboard')]:
            a=X(-49*(1-rise)+d*22*(2*step-1)+d*14*fall)@Y(-d*(33-23*rise+8*u))@X(-6+3*sin(5*t+d))
            quat(obj(n+'.Humerus'),a,j);quat(obj(n+'.Mantle'),Q().slerp(a,.52),j)
            quat(obj(n+'.Gauntlet'),X(-18-11*u-18*(1-rise)),j)
        core=h+obj('Torso').location+rot@obj('Turbine').location
        face=h+obj('Torso').location+rot@obj('Bridge').location
        shake=sum(exp(-6*(t-p))*sin(28*(t-p)) if t>p else 0 for p in [.065,.36,4.095])
        if j<1585:
            a=t/1.1
            eye=ws(-30-8*a,-70-7*a,14.4+3*a+.44*shake)
            aim=h.lerp(core,.37-.09*a)+V((1,0,-4+1.4*shake))
            lens=35.4+5*a;roll=8-6.5*a+3.6*shake
        else:
            a=(j-1585)/215
            eye=ws(32-51*a,-77-46*a,12.65+.49*cos(5*t)+1.86*a+.27*shake)
            aim=h.lerp(core,.38-.2*a)+V((-1.9+3*a,0,-3.1+shake*2.3))
            lens=28.8+6.8*a;roll=-4+6.05*a+1.2*shake
        eye+=V((.137*sin(4*t),.13*cos(4.5*t),.177*cos(4.67*t)))
        cam.location=eye;key(cam,j,'location')
        quat(cam,(aim-eye).to_track_quat('-Z','Y')@Z(roll),j)
        cam.data.lens=lens;cam.data.dof.focus_distance=(core-eye).length
        key(cam.data,j,'lens');key(cam.data.dof,j,'focus_distance')
    for bag in cam.animation_data.action.layers[0].strips[0].channelbags:
        for fc in bag.fcurves:
            for k in fc.keyframe_points:
                if k.co.x>=1518:k.interpolation='CONSTANT' if int(k.co.x) in (1518,1584) else 'LINEAR'
            fc.update()
sea_figure()
