import bpy
import sys
from pathlib import Path

# Usage: blender --background --python ~/redspade_assets/era_90s_nyc/import_avatar_to_anchor.py -- <stage_blend> <avatar_file> <anchor_name>
argv = sys.argv
if "--" not in argv:
    raise SystemExit("Pass: -- <stage_blend> <avatar_file> <anchor_name>")

stage_path, avatar_path, anchor_name = [Path(x) if i < 2 else x for i, x in enumerate(argv[argv.index("--") + 1 :])]

print(f"[1/4] Opening stage: {stage_path}", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(stage_path))
scene = bpy.context.scene

anchor = bpy.data.objects.get(anchor_name)
if not anchor:
    raise SystemExit(f"Anchor not found: {anchor_name}")

before = set(bpy.data.objects)
ext = avatar_path.suffix.lower()

print(f"[2/4] Importing {ext} avatar: {avatar_path}", flush=True)
if ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=str(avatar_path))
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=str(avatar_path))
elif ext == ".blend":
    with bpy.data.libraries.load(str(avatar_path), link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)
    for obj in data_to.objects:
        if obj is not None:
            scene.collection.objects.link(obj)
else:
    raise SystemExit(f"Unsupported avatar format: {ext}")

added = [o for o in bpy.data.objects if o not in before]
roots = [o for o in added if o.parent is None]

print(f"[3/4] Snapping {len(roots)} root object(s) to {anchor_name}...", flush=True)
# Compute combined bounding height of imported meshes to normalize around 1.75m
min_z, max_z = float("inf"), float("-inf")
for o in added:
    if o.type == "MESH" and o.bound_box:
        for corner in o.bound_box:
            world_pt = o.matrix_world @ bpy.mathutils.Vector(corner)
            min_z = min(min_z, world_pt.z)
            max_z = max(max_z, world_pt.z)

height = max_z - min_z if max_z > min_z else 1.0
scale_factor = 1.75 / height

for r in roots:
    r.scale = (r.scale.x * scale_factor, r.scale.y * scale_factor, r.scale.z * scale_factor)
    r.location = anchor.location
    r.rotation_euler = anchor.rotation_euler

print("[4/4] Saving updated stage...", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(stage_path))
print(f"DONE: Attached {len(added)} object(s) to {anchor_name} -> {stage_path}", flush=True)
