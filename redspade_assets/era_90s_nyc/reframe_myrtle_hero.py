import bpy
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0011.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cdata = bpy.data.cameras.new("CAM_TEASER_BR0ADWAY")
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", cdata)
    scene.collection.objects.link(cam)

# Step out into the wider avenue channel so storefronts + train + abandoned El tower all fit in frame
cam.location = (-16.5, -19.5, 4.8)
direction = mathutils.Vector((-1.2, -0.5, 7.6)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 15.0
scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE: Full multi-tier Myrtle-Broadway hero cut ->", out_img, flush=True)
