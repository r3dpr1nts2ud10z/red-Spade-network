import bpy
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
rink_path = base / "stages/00_bushwick_rink_teaser.blend"
out_path = base / "renders/00_bushwick_rink_0004.png"

print("[1/2] Repositioning CAM_TEASER_GRAFF_R0QQ inside rink walls...", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(rink_path))
scene = bpy.context.scene

cam = bpy.data.objects.get("CAM_TEASER_GRAFF_R0QQ")
if not cam:
    cdata = bpy.data.cameras.new("CAM_TEASER_GRAFF_R0QQ")
    cam = bpy.data.objects.new("CAM_TEASER_GRAFF_R0QQ", cdata)
    scene.collection.objects.link(cam)

cam.location = (0.0, -13.2, 3.8)
direction = mathutils.Vector((0.0, 5.0, 1.1)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 24.0
scene.camera = cam

# Ensure interior rink light illuminates skaters and DJ booth clearly
fill = bpy.data.objects.get("Rink_Teaser_Key")
if not fill:
    ldata = bpy.data.lights.new("Rink_Teaser_Key", type="AREA")
    ldata.energy = 1800.0
    ldata.size = 10.0
    ldata.color = (1.0, 0.86, 0.72)
    fill = bpy.data.objects.new("Rink_Teaser_Key", ldata)
    scene.collection.objects.link(fill)
fill.location = (0.0, 0.0, 7.5)

bpy.ops.wm.save_as_mainfile(filepath=str(rink_path))

print("[2/2] Re-rendering 00_bushwick_rink_0004.png...", flush=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.filepath = str(out_path)
bpy.ops.render.render(write_still=True)
print("DONE: Interior rink cut saved ->", out_path, flush=True)
