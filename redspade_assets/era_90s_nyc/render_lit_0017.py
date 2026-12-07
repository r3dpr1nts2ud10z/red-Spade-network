import bpy, mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0017.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

# Add a dedicated street-level bounce/fill light under the viaduct so facades & mezzanine read clearly
lname = "Under_Viaduct_Fill"
old = bpy.data.objects.get(lname)
if old:
    bpy.data.objects.remove(old, do_unlink=True)
ldata = bpy.data.lights.new(lname, type="AREA")
ldata.energy = 4800.0
ldata.size = 11.0
ldata.color = (1.0, 0.84, 0.62)
lobj = bpy.data.objects.new(lname, ldata)
lobj.location = (-1.5, -9.5, 4.4)
lobj.rotation_euler = (mathutils.Vector((-0.5, 2.0, 4.2)) - lobj.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(lobj)

cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", bpy.data.cameras.new("CAM_TEASER_BR0ADWAY"))
    scene.collection.objects.link(cam)

cam.location = (-1.8, -15.8, 2.65)
cam.rotation_euler = (mathutils.Vector((-0.4, 2.2, 4.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 15.0
cam.data.clip_start = 0.2
scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))
out_img.parent.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 640
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE:", out_img, flush=True)
