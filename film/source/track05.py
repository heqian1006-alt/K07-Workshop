from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
import json
def record_track():
    s=bpy.context.scene;c=s.camera
    h=s.objects['BW|Bridge'];m=s.objects['BW|Starboard.Mantle']
    def uv(point):
        x,y,z=project(s,c,point)
        return [round(x,5),round(1-y,5)]
    samples={}
    for j in list(range(783,1080,4))+[1080]:
        s.frame_set(j)
        samples[j]=[uv(h.matrix_world@V((.09,-6.08,3.91))),uv(h.matrix_world@V((1.25,-4.43,2.58))),uv(m.matrix_world@V((5.425,.014,.49)))]
    (base/'source/lamp_track.json').write_text(json.dumps(samples))
    print('Lamp, visor, shoulder',len(samples),samples[943])
    s.frame_set(945)
record_track()
