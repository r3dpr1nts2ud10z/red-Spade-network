import bpy
import bmesh
import mathutils
from pathlib import Path

print("[1/3] Opening 01_myrtle_broadway_stage.blend...", flush=True)
blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/01_myrtle_broadway_stage.blend"
bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene

col_cast = bpy.data.collections.get("BR0ADWAY_Cast") or bpy.data.collections.new("BR0ADWAY_Cast")
if col_cast.name not in scene.collection.children:
    scene.collection.children.link(col_cast)

def make_mat(name, rgba, roughness=0.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    return m

cast_specs = [
    ("ANCHOR_BR0ADWAY_Lead", "BR0ADWAY_Cast_Lead", make_mat("Broadway_Coat_Bronze", (0.58, 0.24, 0.12, 1.0), 0.38)),
    ("ANCHOR_BR0ADWAY_CoStar_01", "BR0ADWAY_Cast_CoStar_01", make_mat("Broadway_Jacket_Slate", (0.14, 0.18, 0.24, 1.0), 0.48)),
    ("ANCHOR_BR0ADWAY_CoStar_02", "BR0ADWAY_Cast_CoStar_02", make_mat("Broadway_Hoodie_Ochre", (0.78, 0.48, 0.10, 1.0), 0.52)),
]

print("[2/3] Placing BR0ADWAY cast stand-ins on stage anchors...", flush=True)
for anchor_name, obj_name, mat in cast_specs:
    anchor = bpy.data.objects.get(anchor_name)
    if not anchor:
        continue
    old = bpy.data.objects.get(obj_name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)

    bm = bmesh.new()
    # Torso/coat volume
    ret_t = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.50, 0.28, 0.78), verts=ret_t["verts"])
    bmesh.ops.translate(bm, vec=(0.0, 0.0, 1.05), verts=ret_t["verts"])
    # Legs
    for lx in (-0.14, 0.14):
        ret_l = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.17, 0.19, 0.68), verts=ret_l["verts"])
        bmesh.ops.translate(bm, vec=(lx, 0.0, 0.34), verts=ret_l["verts"])
    # Head
    ret_h = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.19)
    for v in ret_h["verts"]:
        v.co.z += 1.62

    mesh = bpy.data.meshes.new(obj_name)
    bm.to_mesh(mesh)
    bm.free()

    char_obj = bpy.data.objects.new(obj_name, mesh)
    char_obj.location = anchor.location
    char_obj.rotation_euler = anchor.rotation_euler
    char_obj["teaser_title"] = "BR0ADWAY"
    char_obj.data.materials.append(mat)
    col_cast.objects.link(char_obj)

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

out_img = Path.home() / "redspade_assets/era_90s_nyc/renders/01_myrtle_broadway_0003.png"
out_img.parent.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.filepath = str(out_img)

print("[3/3] Rendering 01_myrtle_broadway_0003.png...", flush=True)
bpy.ops.render.render(write_still=True)
print("DONE: Rendered ->", out_img, flush=True)
