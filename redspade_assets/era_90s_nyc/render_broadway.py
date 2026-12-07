import bpy
from pathlib import Path

print("[1/2] Opening 01_myrtle_broadway_stage.blend...", flush=True)
blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/01_myrtle_broadway_stage.blend"
out_img = Path.home() / "redspade_assets/era_90s_nyc/renders/01_myrtle_broadway_0002.png"
out_img.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.filepath = str(out_img)

print("[2/2] Rendering 01_myrtle_broadway_0002.png...", flush=True)
bpy.ops.render.render(write_still=True)
print("DONE: Rendered ->", out_img, flush=True)
