# Rebuild time in 3D before rendering. Continuous transforms are sampled directly by Cycles.
from bisect import bisect_right
edit60=[1,337,463,633,783,1081,1309,1435,1495,1519,1585,1801]
def realframe(x):
    i=max(0,min(10,bisect_right(cuts,x)-1))
    return edit60[i]+(x-cuts[i])*(edit60[i+1]-edit60[i]-1)/(cuts[i+1]-cuts[i]-1)
def sixty():
    s.frame_start=1;s.frame_end=1800;s.render.fps=60;s.render.fps_base=1.
    data=[s.world.node_tree,cam,cam.data]+[o for o in s.objects if o.name.startswith('BW|') or o.name.startswith('VD / ')]+[o.data for o in city.objects if o.type=='LIGHT']
    done=set()
    for owner in data:
        track=owner.animation_data
        if track is None or track.action is None or track.action in done:continue
        act=track.action;done.add(act)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        ks=fc.keyframe_points
                        for idx in reversed(range(len(ks))):
                            k=ks[idx];f=k.co.x
                            df=realframe(f)-f
                            k.co.x+=df
                            k.handle_left.x+=df;k.handle_right.x+=df
                            if f+1 in cuts and idx+1<len(ks) and abs(ks[idx+1].co.x-realframe(f+1))<.05:
                                k.interpolation='CONSTANT'
                        fc.update()
    # Camera rain falls continuously at the acquisition rate, without interpolation through a wrap.
    for sh,z in sheets:
        for fc in list(sh.animation_data.action.layers[0].strips[0].channelbags[0].fcurves):
            if fc.data_path=='location':
                fc.keyframe_points.clear();fc.keyframe_points.add(1800)
                a=(.275,-1,0)[fc.array_index]*z
                v=[]
                for t in range(1800):v.extend((t+1,a*((t*14/(60*z))%1-.5)))
                fc.keyframe_points.foreach_set('co',v)
                for k in fc.keyframe_points:k.interpolation='CONSTANT'
                fc.update()
    s.timeline_markers.clear()
    for i,v in enumerate(edit60[:-1]):
        s.timeline_markers.new(['01 Avenue','02 Crossing','03 Aft','04 Leviathan','05 Visor','06 Quay','07 Zenith','08 Re-entry','09 Descent','10 Impact','11 Breakwater'][i],frame=v)
    s.cycles.samples=10;s.cycles.adaptive_min_samples=5;s.cycles.adaptive_threshold=.067
    s.cycles.volume_step_rate=5.0;s.cycles.volume_max_steps=96
    s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True
    s.render.motion_blur_shutter=.5
    s.render.use_sequencer=False
    s.frame_set(1)
    print('NATIVE 60 |',len(done),'actions',s.render.fps,s.frame_end)
sixty()
