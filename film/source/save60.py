import bpy
s=bpy.context.scene
assert s.name=='K07 • BREAKWATER'
assert s.render.resolution_x*16==s.render.resolution_y*9 and s.frame_end==1800 and s.frame_start==1 and s.render.fps==60
assert len([o for o in s.objects if o.name.startswith('BW|') and o.type=='MESH'])==362
look=bpy.data.collections['K07 • Exposure 337']
for o in look.objects:
    a=s.objects['BW|'+o['sourceK']]
    assert a.data==o.data and all(x.material==y.material for x,y in zip(a.material_slots,o.material_slots))
print('Original meshes and paint verified',len(look.objects))
editor=s.sequence_editor_create()
strip=editor.strips.get('K-07 / Street field')
if strip is not None:
    editor.strips.remove(strip);strip=None
if strip is None:
    strip=editor.strips.new_sound('K-07 / Street field',str(base/'audio'/'K07_Typhoon_60.wav'),channel=1,frame_start=1)
assert strip.frame_final_duration==1800
s.render.use_sequencer=False
s.render.use_motion_blur=True
s.cycles.device='GPU'
s.cycles.samples=10;s.cycles.adaptive_min_samples=5;s.cycles.volume_step_rate=5;s.cycles.volume_max_steps=96
s.render.use_persistent_data=True;s.cycles.use_adaptive_sampling=True;s.cycles.use_denoising=True
s.frame_set(36)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8';s.render.image_settings.color_mode='RGB'
for i in ('shoot60','sound60','master60','verify60','film60','rebuild60','visor_finish','close_stage','close_motion','track05','window_unit','crossing2','rescue','landfall','conform_keys','continuity','trackSea','weather_pass','palm_stage','palm_render'):
    name='K07 / '+i+'.py'
    p=base/'source'/(i+'.py')
    if p.is_file():
        txt=bpy.data.texts.get(name) or bpy.data.texts.new(name)
        txt.clear();txt.write(p.read_text(encoding="utf-8-sig"))
assert [m.frame for m in s.timeline_markers]==[1,337,463,633,783,1081,1309,1435,1495,1519,1585]
for f in (632,633,699,782,783,945,1080):
    s.frame_set(f)
    assert s.objects['VD / South skyline'].hide_render==(1<=f<=1080)
    assert s.objects['VD / Optical insert R'].hide_render!=(783<=f<=1080)
    assert s.objects['BW|R 03   /   Pressure glass'].hide_render==(783<=f<=1080)
    assert s.objects['VD / Hadal • carapace'].hide_render!=(633<=f<=782)
s.frame_set(945)
print('Colour',s.view_settings.view_transform,s.view_settings.look)
print('Maps',[(i.name,i.size[0]) for i in bpy.data.images if 'concrete_' in i.name or 'asphalt_' in i.name])
s.render.filepath='//frames/K07_'
bpy.ops.file.pack_all()
assert strip.sound.packed_file
assert all(i.packed_file for i in bpy.data.images if 'concrete_' in i.name or 'asphalt_' in i.name)
print(strip.frame_final_duration,strip.sound.name,bool(strip.sound.packed_file))
print(s.camera.name,s.frame_start,s.frame_end,s.render.fps,s.cycles.samples)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.overlay.show_overlays=False
        a.spaces.active.region_3d.view_camera_zoom=9
bpy.ops.wm.save_as_mainfile(filepath=str(base/'K07_Victoria_60.blend'),copy=True,compress=True)
