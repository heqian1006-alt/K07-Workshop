import bpy,math,json
from mathutils import Vector, Quaternion
s=bpy.context.scene
def channels(o,path):
    return sorted([c for bag in o.animation_data.action.layers[0].strips[0].channelbags for c in bag.fcurves if c.data_path==path],key=lambda c:c.array_index)
def vector(o,path,j):
    return tuple(c.evaluate(j) for c in channels(o,path))
def traj(i):
    cam=s.camera
    q=Quaternion(vector(cam,'rotation_quaternion',i)).normalized()
    return (Vector(vector(cam,'location',i)),q,vector(cam.data,'lens',i)[0],Vector(vector(s.objects["BW|Spine"],'location',i)))
def differences(i):
    a,b,c,d=traj(i-1);e,f,g,h=traj(i)
    return [round(float(x),5) for x in ((a-e).length,math.degrees(2*math.acos(min(1,abs(b.dot(f))))),abs(c-g),h.y-d.y,h.z-d.z)]
def audit():
    report={}
    for a,b in [(1,632),(633,782),(783,1080),(1081,1308),(1309,1800)]:
        diffs=[differences(i) for i in range(a+1,b+1)]
        high=[(max(v),a+1+v.index(max(v))) for v in zip(*diffs)]
        report[str(a)]=high
        print(a,'to',b,'max delta + frame',high)
    for f in [337,463,1435,1495,1519,1585]:
        report['boundary '+str(f)]=differences(f)
        print(f, differences(f))
    (base/'trajectory_check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
audit()
