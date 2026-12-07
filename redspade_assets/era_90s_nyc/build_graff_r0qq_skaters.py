import bpy
import bmesh
import math
from pathlib import Path

print("[1/3] Opening 00_bushwick_rink_teaser.blend...", flush=True)
blend_path = Path.home() / "redspade_assets/era_90s_nyc/stages/00_bushwick_rink_teaser.blend"
bpy.ops.wm.open_mainfile(filepath=str(blend_path))
scene = bpy.context.scene

col_skaters = bpy.data.collections.get("Graff_R0QQ_Skaters") or bpy.data.collections.new("Graff_R0QQ_Skaters")
if col_skaters.name not in scene.collection.children:
    scene.collection.children.link(col_skaters)

def make_mat(name, rgba, roughness=0.45, metallic=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m

mat_beanie = make_mat("Graff_Beanie_Cream", (0.86, 0.84, 0.78, 1.0), roughness=0.75)
mat_skin = make_mat("Graff_Skin_Warm", (0.36, 0.21, 0.13, 1.0), roughness=0.55)
mat_beard = make_mat("Graff_Beard_Dark", (0.04, 0.03, 0.03, 1.0), roughness=0.8)
mat_stripe = make_mat("Graff_Stripe_Dark", (0.06, 0.07, 0.09, 1.0), roughness=0.5)
mat_wheel = make_mat("Graff_Skate_Wheel", (0.88, 0.88, 0.86, 1.0), roughness=0.25)
mat_boot = make_mat("Graff_Skate_Boot", (0.03, 0.03, 0.035, 1.0), roughness=0.28)

suits = [
    ("Graff_Suit_Cream", (0.85, 0.83, 0.77, 1.0)),
    ("Graff_Suit_Gold", (0.95, 0.62, 0.08, 1.0)),
    ("Graff_Suit_Crimson", (0.78, 0.10, 0.14, 1.0)),
    ("Graff_Suit_ElectricBlue", (0.10, 0.42, 0.95, 1.0)),
]
suit_mats = [make_mat(n, c, roughness=0.52) for n, c in suits]

for obj in list(col_skaters.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

def add_part(bm, shape, size, loc, rot=(0.0, 0.0, 0.0)):
    mat_xform = mathutils.Matrix.Translation(loc) @ mathutils.Euler(rot, "XYZ").to_matrix().to_4x4()
    if shape == "box":
        ret = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=ret["verts"])
        bmesh.ops.transform(bm, matrix=mat_xform, verts=ret["verts"])
    elif shape == "sphere":
        ret = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
        bmesh.ops.scale(bm, vec=size, verts=ret["verts"])
        bmesh.ops.transform(bm, matrix=mat_xform, verts=ret["verts"])

import mathutils

print("[2/3] Building articulated Graff R0QQ skaters in glide pose...", flush=True)
angles = [0.2, 1.1, 2.0, 3.3, 4.2, 5.1]
for idx, ang in enumerate(angles):
    x = 19.5 * math.cos(ang)
    y = 10.2 * math.sin(ang)
    tx = -19.5 * math.sin(ang)
    ty = 10.2 * math.cos(ang)
    yaw = math.atan2(ty, tx)

    root = bpy.data.objects.new(f"GraffR0QQ_Skater_{idx:02d}", None)
    root.location = (x, y, 0.0)
    root.rotation_euler = (0.0, 0.0, yaw)
    root["mode"] = "GRAFF_R0QQ"
    root["archetype"] = "GLIDE_BEANIE_TRACKSUIT"
    root["lap_index"] = idx
    col_skaters.objects.link(root)

    # Multi-material mesh parts parented to root
    parts_spec = [
        # Torso leaning slightly forward & into turn (+Y side in local skater coords)
        (f"{root.name}_Torso", suit_mats[idx % len(suit_mats)], "box", (0.48, 0.28, 0.62), (0.04, 0.08, 1.02), (0.0, 0.14, 0.0)),
        # Side stripes
        (f"{root.name}_Stripe_L", mat_stripe, "box", (0.04, 0.30, 0.60), (0.24, 0.08, 1.02), (0.0, 0.14, 0.0)),
        (f"{root.name}_Stripe_R", mat_stripe, "box", (0.04, 0.30, 0.60), (-0.24, 0.08, 1.02), (0.0, 0.14, 0.0)),
        # Head, beard, and knit beanie
        (f"{root.name}_Head", mat_skin, "sphere", (0.19, 0.19, 0.21), (0.04, 0.13, 1.54), (0.0, 0.0, 0.0)),
        (f"{root.name}_Beard", mat_beard, "box", (0.28, 0.20, 0.14), (0.04, 0.17, 1.46), (0.0, 0.0, 0.0)),
        (f"{root.name}_Beanie", mat_beanie, "sphere", (0.21, 0.21, 0.14), (0.02, 0.12, 1.67), (0.0, 0.08, 0.0)),
        # Arms (one extended forward/low, one back for balance)
        (f"{root.name}_Arm_L", suit_mats[idx % len(suit_mats)], "box", (0.14, 0.14, 0.52), (0.34, 0.28, 0.95), (0.45, 0.25, 0.0)),
        (f"{root.name}_Arm_R", suit_mats[idx % len(suit_mats)], "box", (0.14, 0.14, 0.52), (-0.34, -0.14, 1.05), (-0.42, -0.18, 0.0)),
        # Legs in staggered skate glide
        (f"{root.name}_Leg_Front", suit_mats[idx % len(suit_mats)], "box", (0.18, 0.20, 0.68), (0.16, 0.18, 0.44), (0.12, 0.05, 0.0)),
        (f"{root.name}_Leg_Back", suit_mats[idx % len(suit_mats)], "box", (0.18, 0.20, 0.68), (-0.16, -0.22, 0.44), (-0.16, -0.05, 0.0)),
        # Quad skate boots + 4 wheels each
        (f"{root.name}_Boot_F", mat_boot, "box", (0.15, 0.30, 0.14), (0.16, 0.24, 0.11), (0.0, 0.0, 0.0)),
        (f"{root.name}_Boot_B", mat_boot, "box", (0.15, 0.30, 0.14), (-0.16, -0.16, 0.11), (0.0, 0.0, 0.0)),
    ]

    for pname, pmat, pshape, psize, ploc, prot in parts_spec:
        bm = bmesh.new()
        add_part(bm, pshape, psize, ploc, prot)
        mesh = bpy.data.meshes.new(pname)
        bm.to_mesh(mesh)
        bm.free()
        pobj = bpy.data.objects.new(pname, mesh)
        pobj.parent = root
        pobj.data.materials.append(pmat)
        col_skaters.objects.link(pobj)

    for tag, (bx, by) in [("F", (0.16, 0.24)), ("B", (-0.16, -0.16))]:
        for wy_off in (-0.09, 0.09):
            for wx_off in (-0.08, 0.08):
                bm = bmesh.new()
                bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=0.045, radius2=0.045, depth=0.04)
                # Rotate cylinder axle along X
                bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(math.pi / 2.0, 3, "Y"), verts=bm.verts)
                bmesh.ops.translate(bm, vec=(bx + wx_off, by + wy_off, 0.045), verts=bm.verts)
                wmesh = bpy.data.meshes.new(f"{root.name}_Wheel_{tag}_{wx_off:.2f}_{wy_off:.2f}")
                bm.to_mesh(wmesh)
                bm.free()
                wobj = bpy.data.objects.new(wmesh.name, wmesh)
                wobj.parent = root
                wobj.data.materials.append(mat_wheel)
                col_skaters.objects.link(wobj)

print("[3/3] Saving rink stage & rendering 00_bushwick_rink_0003.png...", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

out_img = Path.home() / "redspade_assets/era_90s_nyc/renders/00_bushwick_rink_0003.png"
out_img.parent.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.filepath = str(out_img)
bpy.ops.render.render(write_still=True)
print("DONE: Rendered ->", out_img, flush=True)
