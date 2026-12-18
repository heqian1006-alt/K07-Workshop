"""Run once from the Blender 5.3 Text Editor on a copy of K07_Legs_Slim_v3, in Object Mode.
Rebuilds the front only. Does not frame-set, render, save, or touch the previous file.
"""
from pathlib import Path
import bpy
CR=Path(__file__).resolve().parent.parent
for modname in ('structure','tools','preserve','hull','rotor','breast','clavicle','ribs','abdomen','pelvis'):
    p=CR/'source'/(modname+'.py')
    exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),globals())
assert not any(o.get('c7') for o in OB) and not OB[T].get('front_refit'), 'Start from the unmodified V3'
assert abs(pos(T).z-58.9248)<.001 and abs(pos('Aft.Thigh').z-49.19)<.001
assert all(OB[n].data==ref(n).data and OB[n].data.users==2 for n in legacy)
saved_rear={n:rear(n) for n in legacy}
protected=manifest()
for n in (plate,bib,T):carve(n)
build(rotor,chamber,nacelle,cuirass,mantle,clasp,pennant)
carve(WA)
build(ribs,bezbrace,sternum,bridge,scales,skirt,abdomen_keel,flanks,girdle,hipwings)
assert protected==manifest() and saved_rear=={n:rear(n) for n in legacy}
print('K07 front rebuild complete')
