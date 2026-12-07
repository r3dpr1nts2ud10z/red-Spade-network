import bpy
import bmesh
import math
from pathlib import Path

blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/00_bushwick_rink_teaser.blend"
bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene
scene["game_section"] = "GRAFF_R0QQ"
scene["teaser_parent"] = "BR0ADWAY"
scene["studio_entity"] = "R3DPR1NT_S2UD10Z"

col_skaters = bpy.data.collections.get("Graff_R0QQ_Skaters") or bpy.data.collections.new("Graff_R0QQ_Skaters")
if col_skaters.name not in scene.collection.children:
    scene.collection.children.link(col_skaters)

palette = [
    ("Graff_Suit_Gold", (0.95, 0.62, 0.08, 1.0)),
    ("Graff_Suit_White", (0.88, 0.88, 0.90, 1.0)),
    ("Graff_Suit_Crimson", (0.78, 0.10, 0.14, 1.0)),
    ("Graff_Suit_ElectricBlue", (0.10, 0.42, 0.95, 1.0)),
]
mats = []
for mname, rgba in palette:
    m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
    mats.append(m)

# Clear prior placeholder skaters if re-running
for obj in list(col_skaters.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# Place 6 Graff R0QQ skater NPCs along the oval skate lane
angles = [0.2, 1.1, 2.0, 3.3, 4.2, 5.1]
for idx, ang in enumerate(angles):
    x = 19.5 * math.cos(ang)
    y = 10.2 * math.sin(ang)
    # Tangent heading along oval
    tx = -19.5 * math.sin(ang)
    ty = 10.2 * math.cos(ang)
    yaw = math.atan2(ty, tx)

    bm = bmesh.new()
    # Torso / tracksuit block
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.48, 0.28, 0.72), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, 1.05), verts=bm.verts)
    # Head + cap/crown volume
    ret_h = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.20)
    for v in ret_h["verts"]:
        v.co.z += 1.62

    mesh = bpy.data.meshes.new(f"GraffR0QQ_Skater_{idx:02d}")
    bm.to_mesh(mesh)
    bm.free()

    skater = bpy.data.objects.new(f"GraffR0QQ_Skater_{idx:02d}", mesh)
    skater.location = (x, y, 0.0)
    skater.rotation_euler = (0.0, 0.0, yaw)
    skater["mode"] = "GRAFF_R0QQ"
    skater["lap_index"] = idx
    skater.data.materials.append(mats[idx % len(mats)])
    col_skaters.objects.link(skater)

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
print("SUCCESS: Injected 6 GRAFF_R0QQ skater NPCs into", blend_path)
