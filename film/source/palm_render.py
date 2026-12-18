import bpy,os,time,zipfile
from pathlib import Path
sc=bpy.data.scenes["K07 • Palm plate"]
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in pref.devices)
folder=Path(os.environ.get('PALM',str(Path(bpy.path.abspath('//'))/'palm')))
folder.mkdir(exist_ok=True,parents=True)
sc.render.filepath=str(folder)+'/m_'
sc.render.use_overwrite=False
for a,z in [(633,633),(634,781),(782,782)]:
    sc.frame_start=a;sc.frame_end=z;sc.render.use_motion_blur=(z>a)
    bpy.ops.render.render(animation=True,scene=sc.name)
with zipfile.ZipFile(folder.parent/'palm.zip','w') as archive:
    frames=list(folder.glob('m_*.png'));assert len(frames)==150
    for p in frames:archive.write(p,p.name)
sc.frame_start=633;sc.frame_end=782;sc.render.use_motion_blur=True
print('PALM_READY')
