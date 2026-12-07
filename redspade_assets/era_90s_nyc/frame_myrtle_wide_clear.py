import bpy
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0008.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

# Place camera cleanly inside the intersection avenue corridor (no block occlusion)
cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cdata = bpy.data.cameras.new("CAM_TEASER_BR0ADWAY")
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", cdata)
    scene.collection.objects.link(cam)

cam.location = (-14.8, -18.2, 4.1)
direction = mathutils.Vector((-5.0, -3.2, 6.4)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 17.0
scene.camera = cam

# Add clear street-level sodium fill + elevated train rim fill
for lname, lloc, lenergy, lsize, lcol in [
    ("Broadway_Street_Fill", (-10.0, -13.0, 6.5), 2400.0, 9.0, (1.0, 0.78, 0.52)),
    ("Broadway_Train_Fill", (-6.0, -8.5, 13.5), 2800.0, 12.0, (0.65, 0.85, 1.0)),
]:
    old = bpy.data.objects.get(lname)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ldata = bpy.data.lights.new(lname, type="AREA")
    ldata.energy = lenergy
    ldata.size = lsize
    ldata.color = lcol
    lobj = bpy.data.objects.new(lname, ldata)
    lobj.location = lloc
    scene.collection.objects.link(lobj)

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 800
scene.render.resolution_y = 450
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE: Unobstructed wide street + elevated train cut ->", out_img, flush=True)
