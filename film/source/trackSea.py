"""Camera and foot rig transforms for the spray composite, expressed in metres."""
import bpy, json
from mathutils import Matrix,Vector
def seaviews():
    s=bpy.context.scene
    cam=s.camera;foot=s.objects['BW|Aft.Keel'];dest={}
    def array(m):
        return [[round(v,7)for v in row] for row in m]
    for j in range(1519,1801):
        s.frame_set(j)
        # Local space origin on the water, keep high precision in the virtual camera.
        d=Matrix.Translation((0,-1540,0))
        p=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=720,y=1280)
        dest[j]=[array(p@cam.matrix_world.inverted()@d),array(d.inverted()@foot.matrix_world)]
    (base/'source/sea_camera.json').write_text(json.dumps(dest))
    print('Water line',dest[1715][1])
    s.frame_set(945)
seaviews()
