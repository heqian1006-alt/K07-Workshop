"""Cloud Blender script. Open the matched project. Existing frames and editorial rolls are skipped.
Output defaults to a new 'exposure' directory alongside the blend file. Set K07_EXPOSURE to redirect.
"""
import bpy,sys,time,os
from pathlib import Path
s=bpy.context.scene
assert s.name=='K07 • BREAKWATER'
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in pref.devices)
print('RENDER',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
s.cycles.device='GPU';s.render.use_persistent_data=True


cuts=[1,337,463,633,783,1081,1309,1435,1495,1519,1585,1801]
root=Path(os.environ.get("K07_EXPOSURE",str(Path(bpy.path.abspath('//'))/'exposure')))
root.mkdir(parents=True,exist_ok=True)
def filename(roll):
    return root/('cine%02d.mp4'%roll)
from bpy.app.handlers import persistent
import subprocess
dst=root/'frames'
dst.mkdir(exist_ok=True)
s.render.filepath=str(dst)+'/f_'
s.render.use_file_extension=True
s.render.use_overwrite=False
s.render.use_placeholder=False
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=12
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.use_persistent_data=True
s.cycles.samples=10
s.cycles.adaptive_min_samples=5
s.cycles.denoising_quality='FAST'
s.render.use_motion_blur=True
s.cycles.volume_step_rate=5.0;s.cycles.volume_max_steps=96
s.render.resolution_percentage=100
start=time.time()
@persistent
def report(scene,*args):
    i=scene.frame_current
    print('EXPOSED',i,'wall',int(time.time()-start),flush=True)
    # encode after the last render has returned
def encode(last):
    idx=cuts.index(last+1)-1
    first=cuts[idx]
    path=filename(idx+1)
    if path.exists() or not all((dst/('f_%04d.png'%i)).is_file() for i in range(first,last+1)):return
    print('REEL',idx+1,'frames',first,last,flush=True)
    subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-y','-threads','2','-framerate','60','-start_number',str(first),'-i',str(dst)+'/f_%04d.png','-frames:v',str(last-first+1),'-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','3','-crf','15','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(path)],check=True)
bpy.app.handlers.render_write.append(report)
start_frame=s.frame_current;old_path=bpy.path.abspath('//frames/K07_')
assert s.render.fps==60 and s.frame_end==1800
first,last=s.frame_start,s.frame_end
for a,bound in zip(cuts,cuts[1:]):
    if a>last or bound<=first:continue
    for lo,hi,blur in [(a,a,False),(a+1,bound-2,True),(bound-1,bound-1,False)]:
        s.frame_start=1
        s.frame_end=min(hi,last)
        if min(hi,last)<max(lo,first):continue
        s.frame_start=max(lo,first)
        s.render.use_motion_blur=blur or (a in (1,337,463,1309,1435,1495,1519,1585) and lo not in (1,632,1309,1800))
        bpy.ops.render.render(animation=True,scene=s.name)
    encode(bound-1)
s.frame_start=first;s.frame_end=last;s.frame_set(start_frame)
s.render.use_motion_blur=True;s.render.filepath=old_path
bpy.app.handlers.render_write.remove(report)
print('ALL EXPOSED',flush=True)
