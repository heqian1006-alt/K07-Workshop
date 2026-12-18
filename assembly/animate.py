import bpy,mathutils
from pathlib import Path
exec((Path(__file__).parent/'timeline.py').read_text(encoding='utf-8-sig'))
assert Path(bpy.data.filepath).resolve()==P.resolve()/'Assembly.blend'
if (P/'K07_Build.blend').exists(): raise FileExistsError('Move the existing K07_Build.blend first')
src=bpy.context.scene
s=bpy.data.scenes.new('K07 • Assembly')
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=60
s.frame_end=2880;s.render.engine='BLENDER_WORKBENCH'
s.display.shading.color_type='MATERIAL';s.display.shading.show_cavity=True
c=bpy.data.cameras.new('Inspection');c.type='ORTHO';c.clip_end=500;c.sensor_fit='AUTO'
cam=bpy.data.objects.new('Inspection',c);s.collection.objects.link(cam);s.camera=cam
for j in range(12):
 s.timeline_markers.new(names[j],frame=beats[j]*60+1)
 for f in sorted(set(list(range(beats[j]*60,beats[j+1]*60,12))+[beats[j+1]*60-1])):
  _,_,(x,y,z,span,az,el)=shot(f/60)
  cam.rotation_euler=(math.radians(90-el),0,math.radians(az))
  cam.location=mathutils.Vector((x,y,z))+cam.rotation_euler.to_matrix()@mathutils.Vector((0,0,160))
  c.ortho_scale=span
  for prop in ['rotation_euler','location']:cam.keyframe_insert(prop,frame=f+1)
  c.keyframe_insert('ortho_scale',frame=f+1)
cols=[]
for j in range(10):
 co=bpy.data.collections.new('%02d  '%(j+1)+names[j]);s.collection.children.link(co);cols.append(co)
for i,(n,*_) in enumerate(parts):
 orig=src.objects[n];mat=orig.matrix_world.copy()
 o=orig.copy();o.animation_data_clear();o.parent=None;cols[g[i]].objects.link(o);o.matrix_world=mat
 for con in list(o.constraints):o.constraints.remove(con)
 for t,d in [(T[i],D[i]),(T[i]+.92,0),(35,0),(37.2,E[i]),(39,E[i]),(40.85,0)]:
  o.location=np.array(mat.translation)+d
  o.keyframe_insert('location',frame=1+60*t)
 for k in ['hide_viewport','hide_render']:
  for t,h in [(T[i]-.02,True),(T[i],False)]:
   setattr(o,k,h);o.keyframe_insert(k,frame=1+60*t)
 if g[i]==9:
  o.rotation_mode='XYZ'
  for t,r in [(31,-4.71),(33.65,0)]:
   o.rotation_euler.y=r;o.keyframe_insert('rotation_euler',frame=t*60+1)
bpy.context.window.scene=s
s.frame_set(2810)
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  ar.spaces.active.region_3d.view_perspective='CAMERA'
  ar.spaces.active.region_3d.view_camera_zoom=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'K07_Build.blend'))
print(len(s.objects),s.frame_end)
