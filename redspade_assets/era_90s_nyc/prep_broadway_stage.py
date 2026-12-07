import bpy
import math
from pathlib import Path

print("[1/3] Opening 01_myrtle_broadway_stage.blend...", flush=True)
blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/01_myrtle_broadway_stage.blend"
bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene
scene["teaser_title"] = "BR0ADWAY"
scene["studio_entity"] = "R3DPR1NT_S2UD10Z"

print("[2/3] Placing BR0ADWAY cast anchors & teaser rim light...", flush=True)
col_cast = bpy.data.collections.get("BR0ADWAY_Cast") or bpy.data.collections.new("BR0ADWAY_Cast")
if col_cast.name not in scene.collection.children:
    scene.collection.children.link(col_cast)

anchors = [
    ("ANCHOR_BR0ADWAY_Lead", (-38.0, -28.0, 0.0), -0.65),
    ("ANCHOR_BR0ADWAY_CoStar_01", (-34.5, -25.5, 0.0), -0.55),
    ("ANCHOR_BR0ADWAY_CoStar_02", (-41.5, -31.0, 0.0), -0.75),
]
for name, loc, yaw in anchors:
    empty = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
    empty.empty_display_type = "ARROWS"
    empty.empty_display_size = 1.2
    empty.location = loc
    empty.rotation_euler = (0.0, 0.0, yaw)
    if empty.name not in col_cast.objects:
        col_cast.objects.link(empty)

rim_name = "BR0ADWAY_Viaduct_Rim"
rim = bpy.data.objects.get(rim_name)
if not rim:
    ldata = bpy.data.lights.new(rim_name, type="SPOT")
    ldata.color = (0.35, 0.72, 1.0)
    ldata.energy = 4200.0
    ldata.spot_size = math.radians(65.0)
    ldata.spot_blend = 0.45
    rim = bpy.data.objects.new(rim_name, ldata)
    scene.collection.objects.link(rim)
rim.location = (-36.0, -26.0, 8.8)
rim.rotation_euler = (math.radians(15.0), 0.0, math.radians(-52.0))

print("[3/3] Saving updated Myrtle-Broadway stage...", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
print("DONE: BR0ADWAY cast anchors & rim light saved ->", blend_path, flush=True)
