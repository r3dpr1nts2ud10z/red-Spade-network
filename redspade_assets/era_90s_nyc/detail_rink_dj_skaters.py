import bpy
import bmesh
from pathlib import Path

blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/00_bushwick_rink_teaser.blend"
bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene

col_dj = bpy.data.collections.get("DJ_Booth_RonG")
col_skaters = bpy.data.collections.get("Graff_R0QQ_Skaters")

mat_vinyl = bpy.data.materials.get("Vinyl_Platter_Mat") or bpy.data.materials.new("Vinyl_Platter_Mat")
mat_vinyl.use_nodes = True
mat_vinyl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1.0)
mat_vinyl.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25

mat_dj = bpy.data.materials.get("RonG_DJ_Silhouette") or bpy.data.materials.new("RonG_DJ_Silhouette")
mat_dj.use_nodes = True
mat_dj.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.12, 0.14, 1.0)
mat_dj.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5

# Dual turntable platters on DJ console (y = 13.8, z = 2.75)
for side, px in [("A", -1.1), ("B", 1.1)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.45, depth=0.06, location=(px, 13.8, 2.75))
    platter = bpy.context.active_object
    platter.name = f"Turntable_Platter_{side}"
    platter.data.materials.append(mat_vinyl)
    col_dj.objects.link(platter)
    scene.collection.objects.unlink(platter)

# Ron G DJ figure at ANCHOR_DJ_RonG (0.0, 15.0, 1.8)
if "RonG_DJ_Avatar" not in bpy.data.objects:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.56, 0.32, 0.85), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, 0.425), verts=bm.verts)
    ret_h = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.22)
    for v in ret_h["verts"]:
        v.co.z += 1.08
    m = bpy.data.meshes.new("RonG_DJ_Avatar")
    bm.to_mesh(m)
    bm.free()
    dj_obj = bpy.data.objects.new("RonG_DJ_Avatar", m)
    dj_obj.location = (0.0, 15.0, 1.8)
    dj_obj.data.materials.append(mat_dj)
    col_dj.objects.link(dj_obj)

# Add quad roller-skate blocks to each Graff R0QQ skater
if col_skaters:
    for sk in col_skaters.objects:
        if sk.name.startswith("GraffR0QQ_Skater_"):
            for sx_off in (-0.14, 0.14):
                bm = bmesh.new()
                bmesh.ops.create_cube(bm, size=1.0)
                bmesh.ops.scale(bm, vec=(0.14, 0.28, 0.14), verts=bm.verts)
                bmesh.ops.translate(bm, vec=(sx_off, 0.0, 0.07), verts=bm.verts)
                sm = bpy.data.meshes.new(f"{sk.name}_Skate")
                bm.to_mesh(sm)
                bm.free()
                s_obj = bpy.data.objects.new(f"{sk.name}_Skate", sm)
                s_obj.parent = sk
                s_obj.data.materials.append(mat_vinyl)
                col_skaters.objects.link(s_obj)

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
print("SUCCESS: Added DJ booth turntables, Ron G stand-in, and skates to rink stage")
