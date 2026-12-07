import bpy
from pathlib import Path

jobs = [
    ("stages/00_bushwick_rink_teaser.blend", "CAM_TEASER_GRAFF_R0QQ", "renders/00_bushwick_rink_0004.png"),
    ("stages/01_myrtle_broadway_stage.blend", "CAM_TEASER_BR0ADWAY", "renders/01_myrtle_broadway_0004.png"),
]

base = Path.home() / "redspade_assets/era_90s_nyc"
for idx, (blend_rel, cam_name, out_rel) in enumerate(jobs, 1):
    print(f"[{idx}/2] Rendering {out_rel} from {cam_name}...", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(base / blend_rel))
    scene = bpy.context.scene
    cam = bpy.data.objects.get(cam_name)
    if cam:
        scene.camera = cam
    out_path = base / out_rel
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 640
    scene.render.resolution_y = 360
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"DONE: {out_path}", flush=True)
