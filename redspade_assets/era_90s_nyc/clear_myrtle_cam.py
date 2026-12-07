import bpy
import mathutils
from pathlib import Path

base = Path.home() / "redspade_assets/era_90s_nyc"
bway_path = base / "stages/01_myrtle_broadway_stage.blend"
out_img = base / "renders/01_myrtle_broadway_0012.png"

bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

cam_loc = mathutils.Vector((-12.2, -13.8, 3.6))

# Hide any legacy block object sitting right on top of or immediately in front of the camera
for obj in bpy.data.objects:
    if obj.type == "MESH" and not obj.name.startswith((
        "Popeyes_", "Checkers_", "Dunkin_", "North_", "MTA_", "BigBoyz_",
        "Mezzanine_", "Mezz_Win_", "Yellow_Steel_Col_", "Active_",
        "R42_", "Abandoned_", "Interlocking_", "Tower_", "BR0ADWAY_"
    )):
        if "brick" in obj.name.lower() or "block" in obj.name.lower():
            d = (obj.location - cam_loc).length
            if d < 9.5:
                obj.hide_render = True
                obj.hide_viewport = True

cam = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam:
    cdata = bpy.data.cameras.new("CAM_TEASER_BR0ADWAY")
    cam = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", cdata)
    scene.collection.objects.link(cam)

cam.location = cam_loc
direction = mathutils.Vector((-0.8, 0.2, 8.0)) - cam.location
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
print("DONE: Unobstructed full-stack Myrtle-Broadway cut ->", out_img, flush=True)
