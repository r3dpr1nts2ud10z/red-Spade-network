import bpy
import math
import mathutils
from pathlib import Path

def point_at(obj, target):
    direction = mathutils.Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

print("[1/2] Updating CAM_TEASER_GRAFF_R0QQ in 00_bushwick_rink_teaser.blend...", flush=True)
rink_path = Path.home() / "redspade_assets/era_90s_nyc/stages/00_bushwick_rink_teaser.blend"
bpy.ops.wm.open_mainfile(filepath=str(rink_path))
scene = bpy.context.scene

cam_rink = bpy.data.objects.get("CAM_TEASER_GRAFF_R0QQ")
if not cam_rink:
    cdata = bpy.data.cameras.new("CAM_TEASER_GRAFF_R0QQ")
    cam_rink = bpy.data.objects.new("CAM_TEASER_GRAFF_R0QQ", cdata)
    scene.collection.objects.link(cam_rink)
cam_rink.location = (0.0, -24.5, 7.2)
point_at(cam_rink, (0.0, 4.0, 1.2))
scene.camera = cam_rink
bpy.ops.wm.save_as_mainfile(filepath=str(rink_path))

print("[2/2] Updating CAM_TEASER_BR0ADWAY in 01_myrtle_broadway_stage.blend...", flush=True)
bway_path = Path.home() / "redspade_assets/era_90s_nyc/stages/01_myrtle_broadway_stage.blend"
bpy.ops.wm.open_mainfile(filepath=str(bway_path))
scene = bpy.context.scene

cam_bway = bpy.data.objects.get("CAM_TEASER_BR0ADWAY")
if not cam_bway:
    cdata = bpy.data.cameras.new("CAM_TEASER_BR0ADWAY")
    cam_bway = bpy.data.objects.new("CAM_TEASER_BR0ADWAY", cdata)
    scene.collection.objects.link(cam_bway)
cam_bway.location = (-24.0, -18.0, 3.2)
point_at(cam_bway, (-38.0, -28.0, 2.0))
scene.camera = cam_bway
bpy.ops.wm.save_as_mainfile(filepath=str(bway_path))

print("DONE: Teaser cameras saved to both stage .blend files", flush=True)
