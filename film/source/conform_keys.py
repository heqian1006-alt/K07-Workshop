# Make the in-between shutter trajectory agree with the new integer-frame poses.
def conform_animation():
    rig=[obj(n) for n in ('Spine','Torso','Bridge','Lead.Thigh','Lead.Shin','Lead.Keel','Aft.Thigh','Aft.Shin','Aft.Keel','Port.Mantle','Starboard.Mantle','Port.Humerus','Starboard.Humerus','Port.Gauntlet','Starboard.Gauntlet')]
    seen=set()
    for who in (cam,cam.data,*rig,corelight):
        rot=[]
        for fc in fcset(who):
            if fc in seen or fc.data_path not in ('location','rotation_quaternion','lens','dof.focus_distance','dof.aperture_fstop'):continue
            seen.add(fc)
            keys=fc.keyframe_points
            for i in range(len(keys)-1,-1,-1):
                t=keys[i].co.x
                if who in (cam,cam.data) or t<=632 or (t>=1309 and who!=corelight):
                    if abs(round(t)-t)>.005:
                        keys.remove(keys[i],fast=True)
                        continue
                    keys[i].co.x=round(t)
                    keys[i].interpolation='CONSTANT' if round(t) in (632,782,1080,1308,1800) else 'LINEAR'
            fc.update()
            if fc.data_path=='rotation_quaternion':rot.append(fc)
        if len(rot)==4:
            prev=None
            for group in zip(*(fc.keyframe_points for fc in sorted(rot,key=lambda c:c.array_index))):
                q=Q([k.co.y for k in group])
                if prev and prev.dot(q)<0:
                    q.negate()
                    for k in group:
                        k.co.y*=-1;k.handle_left.y*=-1;k.handle_right.y*=-1
                prev=q
            for fc in rot:fc.update()
conform_animation()
s.frame_set(101)
