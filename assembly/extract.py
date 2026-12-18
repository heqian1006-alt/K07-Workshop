import bpy,numpy as np,json
from pathlib import Path
P=Path(__file__).parent
assert Path(bpy.data.filepath)==P/'Assembly.blend'
s=bpy.context.scene
root=s.objects['BW|Spine']
parts=[root]+list(root.children_recursive)
for o in parts:
 if o.animation_data:
  o.animation_data_clear()
  o.rotation_quaternion=(1,0,0,0)
  o.rotation_euler=(0,0,0)
  o.delta_location=(0,0,0)
  o.delta_rotation_euler=(0,0,0)
root.location=(0,0,47.0859)
for o in s.objects:
 if o not in parts:o.hide_set(True)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def arr(seq,attr,n,dtype=np.float32):
 x=np.empty(len(seq)*n,dtype);seq.foreach_get(attr,x);return x.reshape(-1,n)
meta=[];mats=[];tot=0
with open(P/'hull.bin','wb') as file:
 for o in parts:
  if o.type!='MESH':continue
  ev=o.evaluated_get(dg);m=ev.data
  if not len(m.polygons):continue
  mat=np.array(ev.matrix_world)
  xyz=(arr(m.vertices,'co',3)@mat[:3,:3].T+mat[:3,3]).astype('f')
  tr=m.loop_triangles
  idx=arr(tr,'vertices',3,np.int32).flatten()
  l=arr(tr,'loops',3,np.int32).flatten()
  norm=arr(m.corner_normals,'vector',3)[l]@np.linalg.inv(mat[:3,:3])
  names=[a.name.split('•')[-1].strip() if a else 'void' for a in m.materials] or ['void']
  for a in names:
   if a not in mats:mats.append(a)
  mi=np.array([mats.index(a) for a in names])[arr(tr,'material_index',1,np.int32).flatten()].repeat(3)
  np.column_stack([xyz[idx],norm,mi,np.full(len(idx),len(meta))]).astype('f').tofile(file)
  meta.append([o.name,o.parent.name if o.parent else '',xyz.min(0).tolist(),xyz.max(0).tolist(),len(idx)//3])
  tot+=len(idx)//3
(P/'parts.json').write_text(json.dumps([meta,mats]))
print(len(meta),tot,mats)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.show_cavity=True
  r=v.region_3d;r.view_location=(0,0,40);r.view_distance=83;r.view_rotation=(.7071,.7071,0,0);r.view_perspective='ORTHO'
