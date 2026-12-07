import bpy
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0007.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if cam:
    cam.location = (-21.5, -24.5, 4.4)
    direction = mathutils.Vector((-2.5, -1.5, 6.2)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 20.0
    scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 800
scene.render.resolution_y = 450
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE:", out_img, flush=True)
