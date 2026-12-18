'''Run in the Blender 5.3 Text Editor. Creates a separate scene, never saves.'''
import bpy,bmesh
from mathutils import Vector as V
from math import sin,cos,radians,tau
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
R=V((0,0,0))
N=-Y
scene=bpy.data.scenes.new('K07 | Induction')
bpy.context.window.scene=scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_cavity=True
scene.frame_end=120
palette={'heart':(1,.86,.41),'fire':(1,.18,.018),'vane':(.6,.04,.003),'amber':(1,.42,.03),'bronze':(.25,.112,.045),'alloy':(.38,.42,.46),'titan':(.22,.26,.29),'void':(.004,.006,.009),'armor':(.072,.097,.12),'rib':(.025,.036,.047),'satin':(.1,.13,.16),'coat':(.036,.053,.072),'oxide':(.3,.045,.01)}
materials={}
for key,rgb in palette.items():
 m=bpy.data.materials.new('K07 | '+key)
 m.diffuse_color=(*rgb,1)
 m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=m.diffuse_color
 b.inputs['Metallic'].default_value=.74
 if key in ('heart','fire','vane','amber'):
  b.inputs['Emission Color'].default_value=m.diffuse_color
  b.inputs['Emission Strength'].default_value=5 if key=='heart' else 1.6
 materials[key]=m
def begin(label,*args,**kwargs):
 global verts,faces,mkeys,title
 verts,faces,mkeys,title=[],[],[],label
def loop(row):
 start=len(verts)
 verts.extend(row)
 return list(range(start,len(verts)))
def end(width,flag,segments=3):
 mesh=bpy.data.meshes.new(title)
 mesh.from_pydata(verts,[],faces)
 for m in materials.values():mesh.materials.append(m)
 for poly,key in zip(mesh.polygons,mkeys):poly.material_index=list(materials).index(key)
 bm=bmesh.new()
 bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(mesh)
 bm.free()
 obj=bpy.data.objects.new(title,mesh)
 scene.collection.objects.link(obj)
 bev=obj.modifiers.new('Machined edge','BEVEL')
 bev.width=width
 bev.segments=segments
 obj.modifiers.new('Normals','WEIGHTED_NORMAL')
 if title=='Induction wheel':
  obj.keyframe_insert('rotation_euler',frame=1)
  obj.rotation_euler.y=tau
  obj.keyframe_insert('rotation_euler',frame=120)
def face(inds,mat):
    faces.append(tuple(inds));mkeys.append(mat)
def loft(rows,mat,closed=False):
    r=[loop(row) for row in rows]
    mats=[mat]*len(r) if isinstance(mat,str) else mat
    for k in range(len(r) if closed else len(r)-1):
        a,b=r[k],r[(k+1)%len(r)];assert len(a)==len(b)
        for j in range(len(a)):face((a[j-1],a[j],b[j],b[j-1]),mats[k])
    if not closed:
        face(r[0][::-1],mats[0]);face(r[-1],mats[-1])
def axes(n):
    n=V(n).normalized();a=(Z if abs(n.z)<.9 else X).cross(n).normalized()
    return a,n.cross(a),n
def turned(p,n,profile,m,N=32,hole=False,phase=0):
    a,b,k=axes(n);p=V(p)
    dirs=[cos(tau*i/N+phase)*a+sin(tau*i/N+phase)*b for i in range(N)]
    loft([[p+e*r+k*z for e in dirs] for r,z in profile],m,hole)
def drum(p,n,r,h,m,N=28):
    turned(p,n,[(r,-h*.5),(r,h*.5)],m,N)
def rim(p,n,r,inside,h,m,N=40):
    turned(p,n,[(r,-h*.5),(r,h*.5),(inside,h*.5),(inside,-h*.5)],m,N,True)
def bolt(p,n,r=.09,mat='alloy'):
    p=V(p);n=V(n).normalized()
    drum(p,n,r*1.33,.56*r,'void',12)
    drum(p+.48*r*n,n,r,.76*r,mat,6)
def inset_bolt(p,n,r=.075,body='titan',count=12):
    n=V(n).normalized();p=V(p)
    drum(p-.254*r*n,n,1.39*r,.932*r,'void',count)
    rim(p+.155*r*n,n,r*1.223,r*.896,r*.445,body,count)
    drum(p+.216*r*n,n,.879*r,.439*r,'rib',6)
    drum(p+.399*r*n,n,.405*r,.105*r,'void',6)
def polar(a,r,d):
    return R+V((r*sin(radians(a)),-d,r*cos(radians(a))))
def annulus(a,b,rows,m,k=8):
    loft([[polar(a+(b-a)*i/k,r,d) for r,d in rows] for i in range(k+1)],m)
def rotor():
    begin('Induction wheel',0,own='Turbine')
    drum(R-.57*N,N,.773,.869,'rib',36)
    turned(R,N,[(3.205,-.326),(3.302,-.172),(3.288,.049),(2.956,.062),(1.38,.109),(.987,.1)],['void','rib','bronze','oxide','fire'],96)
    rim(R+.103*N,N,3.214,3.086,.181,'coat',96)
    for i in range(24):
        a=i*15
        # Curved hollow vane shadows cut through the warm diffuser.
        loft([[polar(a+w,r,z),polar(a+w+span,r,z),polar(a+w+span*.81,r,d-.047),polar(a+w+span*.08,r,d)] for r,w,span,z,d in [(1.11,0,7.19,.005,.365),(1.48,5.3,6.36,.073,.461),(2.19,9.15,4.8,.034,.519),(2.786,9.94,4.27,.027,.583),(3.204,9.02,5.18,.072,.614)]],['bronze','coat','armor','rib'])
        loft([[polar(a+w,r,.024),polar(a+w+span,r,.024),polar(a+w+span-.28,r,d),polar(a+w+.21,r,d+.077)] for r,w,span,d in [(1.286,9.64,5.432,.121),(1.702,13.319,7.462,.183),(2.307,15.145,7.976,.141),(2.841,15.275,5.733,.106),(3.094,16.009,2.696,.108)]],['fire','vane','vane','oxide'])
        loft([[polar(a+w,r,.054),polar(a+w+span,r,.065),polar(a+w+span-.087,r,d),polar(a+w+.161,r,d+.043)] for r,w,span,d in [(1.296,10.73,2.77,.223),(1.764,15.463,3.52,.291),(2.153,17.329,2.934,.253),(2.671,18.603,1.039,.211)]],'fire')
    turned(R,N,[(1.28,-.045),(1.345,.19),(1.31,.416),(1.184,.528),(.959,.529),(.885,.387),(.825,.104)],['void','rib','coat','titan','bronze','void','bronze'],56,True)
    rim(R+.539*N,N,1.196,1.149,.079,'bronze',64)
    for i in range(18):
        a=i*20
        annulus(a+.977,a+11,[(.787,.253),(.871,.253),(.994,.532),(.947,.593),(.833,.598)],'armor',3)
    turned(R,N,[(.848,.064),(.861,.327),(.809,.521),(.679,.578),(.593,.623),(.44,.689),(.236,.725)],['bronze','fire','fire','amber','heart','heart'],48)
    rim(R+.54*N,N,.787,.745,.106,'bronze',56)
    for j in range(12):
        t=j*30
        annulus(t+1.6,t+23.417,[(.642,.504),(.773,.486),(.762,.592),(.694,.651),(.641,.617)],'coat',4)
    drum(R+.685*N,N,.34,.103,'heart',40)
    end(.016,False,2)
def chamber():
    begin('Pressure vessel',0,pivot=R)
    turned(R,N,[(4.232,-2.92),(4.828,-1.762),(4.912,-.536),(4.436,.487),(3.942,.88),(3.517,.904),(3.36,.475),(3.325,-.632),(2.92,-1.344)],['coat','armor','rib','armor','coat','void','bronze','coat','void'],88,True)
    drum(R-.81*N,N,3.753,.921,'void',84)
    for k in range(3):
        rim(R+N*(.092+k*.167),N,3.43,3.31,.096,'titan' if k==2 else 'rib',80)
    end(.033,True)
    begin('Throat seal',0,pivot=R)
    turned(R,N,[(3.92,.3),(3.921,.975),(3.863,1.184),(3.724,1.277),(3.492,1.277),(3.383,1.154),(3.347,.886),(3.342,.473)],['void','armor','rib','titan','coat','rib','void','void'],96,True)
    rim(R+1.249*N,N,3.667,3.619,.102,'alloy',96)
    rim(R+.734*N,N,3.391,3.282,.122,'bronze',96)
    for k in range(12):
        a=30*k
        annulus(a+.626,a+29.374,[(3.794,.712),(4.147,.611),(4.189,.868),(4.069,1.166),(3.958,1.207),(3.85,1.133)],'armor' if k%3 else 'satin',7)
        for t in [a+5,a+25]:
            inset_bolt(polar(t,3.984,1.186),N,.071,'titan')
    end(.016,True,2)
    begin('Rotor locks',0,pivot=R)
    for k in range(8):
        a=22.5+k*45
        annulus(a-3.07,a+3.07,[(3.178,.724),(3.469,.693),(3.487,1.031),(3.254,1.052)],'coat',3)
        bolt(polar(a,3.347,1.036),N,.071,'titan')
    end(.012,False,2)
rotor()
chamber()
cam=bpy.data.objects.new('Inspection',bpy.data.cameras.new('Inspection'))
scene.collection.objects.link(cam)
cam.location=(3,-19,3)
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=11.7
scene.camera=cam
scene.render.resolution_x=scene.render.resolution_y=960
scene.frame_set(1)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active
  v.shading.type='SOLID'
  v.shading.color_type='MATERIAL'
  v.shading.show_cavity=True
  v.overlay.show_overlays=False
  v.region_3d.view_perspective='CAMERA'
print('K07 demo ready',len(scene.objects))
