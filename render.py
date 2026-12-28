"""Blender 4.5.10, background. -- proof 1 60 77 etc or -- final SH010."""
import bpy,sys
from pathlib import Path
s=bpy.context.scene
d=Path(bpy.data.filepath).resolve().parent.parent
import os
args=sys.argv[sys.argv.index('--')+1:]
proof=args[0]=='proof'
assert proof or args[0]=='final'
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='OPTIX';p.refresh_devices()
    for dev in p.devices:dev.use=dev.type=='OPTIX'
    if any(dev.use for dev in p.devices):s.cycles.device='GPU'
except (ValueError,TypeError,RuntimeError):s.cycles.device='CPU'
s.render.use_persistent_data=True
if proof:
    s.render.resolution_percentage=50;s.cycles.samples=6;s.render.image_settings.color_depth='8'
    for t in map(int,args[1:]):
        s.frame_set(t);bpy.context.view_layer.update()
        print('SHOT',t,s.camera.name,flush=True)
        s.render.filepath=str(d.parent/f'proof_{t:03d}.png')
        bpy.ops.render.render(write_still=True)
else:
    for key in args[1:]:
        a,b={'SH010':(1,44),'SH020':(45,80),'SH030':(81,115),'SH040':(116,151),'SH050':(152,192)}[key]
        s.frame_start=a;s.frame_end=b;s.frame_set(a)
        assert s.camera.name.startswith(key)
        path=Path(os.environ.get('PRISM_RENDER_DIR',d/'04_render'))/key
        path.mkdir(exist_ok=True,parents=True)
        s.render.filepath=str(path/'PA_')
        s.render.use_overwrite=False
        bpy.ops.render.render(animation=True)
