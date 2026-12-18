"""Run in Blender 5.3 on BW_Base.blend. Rebuild the animation from modules and save a packed copy."""
from pathlib import Path
import bpy
base=Path(bpy.data.filepath).resolve().parent
assert Path(bpy.data.filepath).name=='BW_Base.blend'
assert bpy.context.scene.name=='K07 • BREAKWATER'
modules=["avenue","surfaces","vehicles","action","lights","extra","practicals","leviathan","camera","sixty","sea_action","sea_surface","sea_sky","sea_spray","close_stage","close_motion","window_unit","crossing2","rescue","landfall","conform_keys"]
source=base/'source'
body='\n'.join((source/(n+'.py')).read_text(encoding='utf-8-sig').strip('\r\n') for n in modules)
body=body.replace("mapdir=Path('/content/maps') if bpy.app.background else base/'maps'","mapdir=base/'maps'")
(source/'shoot60.py').write_text(body,encoding='utf8')
exec(compile(body,'shoot60.py','exec'),globals())
exec(compile((source/'palm_stage.py').read_text(encoding='utf8'),'palm_stage.py','exec'),globals())
exec(compile((source/'track05.py').read_text(encoding='utf8'),'track05.py','exec'),globals())
exec(compile((source/'continuity.py').read_text(encoding='utf8'),'continuity.py','exec'),globals())
exec(compile((source/'trackSea.py').read_text(encoding='utf8'),'trackSea.py','exec'),globals())
exec(compile((source/'save60.py').read_text(encoding='utf8'),'save60.py','exec'),globals())
